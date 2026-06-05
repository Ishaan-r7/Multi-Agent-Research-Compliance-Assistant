from langgraph.types import interrupt

from agents.state import AgentState
from apps.hitl.models import HITLReview
from apps.jobs.models import AgentEvent, ResearchJob


def hitl_interrupt_node(state: AgentState) -> dict:
    review = HITLReview.objects.filter(job_id=state["job_id"], triggered_by="confidence_check").order_by("-created_at").first()
    if review and review.decision != HITLReview.Decision.PENDING:
        return _decision_payload(review)

    if review is None:
        review = HITLReview.objects.create(
            job_id=state["job_id"],
            triggered_by="confidence_check",
            agent_output={
                "verified_analysis": state.get("verified_analysis", ""),
                "confidence": state.get("confidence", 0.0),
                "citations": state.get("citations", []),
            },
            decision=HITLReview.Decision.PENDING,
        )

    ResearchJob.objects.filter(id=state["job_id"]).update(status=ResearchJob.Status.AWAITING_REVIEW)
    AgentEvent.objects.create(
        job_id=state["job_id"],
        agent_name="hitl",
        event_type="interrupted",
        payload={"review_id": str(review.id), "confidence": state.get("confidence", 0.0)},
        confidence=state.get("confidence"),
    )

    interrupt({"review_id": str(review.id)})
    review.refresh_from_db()

    return _decision_payload(review)


def _decision_payload(review: HITLReview) -> dict:
    return {
        "hitl_decision": review.decision,
        "hitl_modified_output": review.modified_output.get("text") if review.modified_output else None,
    }
