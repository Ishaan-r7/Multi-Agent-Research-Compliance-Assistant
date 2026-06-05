import logging
import json
import time

from asgiref.sync import async_to_sync
from celery import shared_task
from channels.layers import get_channel_layer

from agents.graph import build_compliance_graph
from agents.tools.document_loader import chunk_text, extract_text
from agents.tools.vector_search import embed_and_store
from apps.hitl.models import HITLReview

from .models import AgentEvent, ResearchJob, UploadedDocument


logger = logging.getLogger(__name__)


def _broadcast(job_id: str, payload: dict) -> None:
    channel_layer = get_channel_layer()
    if channel_layer is None:
        return
    async_to_sync(channel_layer.group_send)(
        f"job_{job_id}",
        {"type": "agent_update", "payload": payload},
    )


@shared_task(bind=True)
def ingest_document(self, document_id: str):
    try:
        document = UploadedDocument.objects.select_related("job").get(id=document_id)
        extracted_text = extract_text(document.file.path)
        chunks = chunk_text(extracted_text)

        embed_and_store(
            job_id=str(document.job_id),
            document_id=str(document.id),
            chunks=chunks,
            source_url=document.file.url,
        )

        document.content_text = extracted_text
        document.embedded = True
        document.save(update_fields=["content_text", "embedded"])
    except Exception:
        logger.exception("Failed to ingest document %s", document_id)
        raise


@shared_task(bind=True, max_retries=0)
def run_agent_pipeline(self, job_id: str):
    try:
        job = ResearchJob.objects.get(id=job_id)
        job.status = ResearchJob.Status.RUNNING
        job.save(update_fields=["status"])
        _broadcast(job_id, {"type": "job_started", "job_id": job_id, "status": "running"})

        graph = build_compliance_graph()
        config = {"configurable": {"thread_id": job_id}}
        initial_state = {
            "job_id": job_id,
            "query": job.query,
            "domain": job.domain,
            "document_chunks": [],
            "plan": [],
            "retrieved_context": [],
            "analysis": "",
            "verified_analysis": "",
            "citations": [],
            "confidence": 0.0,
            "hitl_required": False,
            "hitl_decision": None,
            "hitl_modified_output": None,
            "final_report": None,
            "error": None,
            "messages": [],
        }

        _stream_and_log(graph, initial_state, config, job_id)
        graph_state = graph.get_state(config)
        if graph_state.next and "hitl_interrupt" in graph_state.next:
            _broadcast(job_id, {"type": "hitl_required", "job_id": job_id, "status": "hitl_pending"})
            _wait_for_hitl_and_resume(graph, config, job_id)

        ResearchJob.objects.filter(id=job_id).update(status=ResearchJob.Status.COMPLETED)
        _broadcast(job_id, {"type": "job_completed", "job_id": job_id, "status": "completed"})
    except Exception as exc:
        ResearchJob.objects.filter(id=job_id).update(status=ResearchJob.Status.FAILED)
        AgentEvent.objects.create(
            job_id=job_id,
            agent_name="run_agent_pipeline",
            event_type="error",
            payload={"error": str(exc)},
        )
        _broadcast(job_id, {"type": "job_failed", "job_id": job_id, "status": "failed", "error": str(exc)})
        logger.exception("Agent pipeline failed for job %s", job_id)
        raise


def _wait_for_hitl_and_resume(graph, config: dict, job_id: str) -> None:
    timeout_seconds = 600
    poll_interval = 2
    elapsed = 0

    while elapsed < timeout_seconds:
        review = HITLReview.objects.filter(job_id=job_id, decision=HITLReview.Decision.PENDING).order_by("-created_at").first()

        if review is None or review.decision != HITLReview.Decision.PENDING:
            _stream_and_log(graph, None, config, job_id)
            return

        time.sleep(poll_interval)
        elapsed += poll_interval

    ResearchJob.objects.filter(id=job_id).update(status=ResearchJob.Status.FAILED)
    AgentEvent.objects.create(
        job_id=job_id,
        agent_name="hitl",
        event_type="error",
        payload={"error": "HITL review timed out after 10 minutes"},
    )


def _stream_and_log(graph, initial_state: dict | None, config: dict, job_id: str) -> None:
    for event in graph.stream(initial_state, config, stream_mode="updates"):
        for node_name, node_output in event.items():
            safe_payload = _json_safe_payload(node_output)
            AgentEvent.objects.create(
                job_id=job_id,
                agent_name=node_name,
                event_type="update",
                payload=safe_payload,
            )
            _broadcast(job_id, {"type": "agent_node_update", "job_id": job_id, "node": node_name, "payload": safe_payload})


def _json_safe_payload(node_output) -> dict:
    if not isinstance(node_output, dict):
        return {}
    return json.loads(json.dumps(node_output, default=str))
