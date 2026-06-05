import os

from django.db import connection
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from agents.state import AgentState
from agents.tools.vector_search import search_domain_chunks
from apps.jobs.models import AgentEvent


def retriever_node(state: AgentState) -> dict:
    AgentEvent.objects.create(job_id=state["job_id"], agent_name="retriever", event_type="started")

    embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
    chunks_by_id = {}

    with connection.cursor() as cursor:
        for task in state.get("plan", []):
            vector = embeddings.embed_query(task)

            # Job-specific uploaded documents
            cursor.execute(
                """
                SELECT id AS chunk_id, content, source_url, metadata,
                       1 - (embedding <=> %s::vector) AS score
                FROM document_chunks
                WHERE job_id = %s
                ORDER BY score DESC
                LIMIT 5
                """,
                [_vector_literal(vector), state["job_id"]],
            )
            for chunk_id, content, source_url, _metadata, score in cursor.fetchall():
                chunks_by_id.setdefault(
                    str(chunk_id),
                    {
                        "chunk_id": str(chunk_id),
                        "chunk_text": content,
                        "source": source_url,
                        "score": float(score),
                    },
                )

            # Shared regulatory documents for this domain
            for item in search_domain_chunks(state["domain"], vector, limit=5):
                chunks_by_id.setdefault(item["chunk_id"], item)

    _optional_tavily_search(state)
    chunks = sorted(chunks_by_id.values(), key=lambda c: c["score"], reverse=True)[:10]

    AgentEvent.objects.create(
        job_id=state["job_id"],
        agent_name="retriever",
        event_type="completed",
        payload={"chunk_count": len(chunks)},
    )
    return {"retrieved_context": chunks}


def _optional_tavily_search(state: AgentState) -> None:
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return

    try:
        from tavily import TavilyClient

        client = TavilyClient(api_key=api_key)
        for task in state.get("plan", []):
            client.search(query=f"{state['domain']} regulatory source {task}", max_results=3)
    except Exception:
        return


def _vector_literal(vector: list[float]) -> str:
    return "[" + ",".join(str(value) for value in vector) + "]"
