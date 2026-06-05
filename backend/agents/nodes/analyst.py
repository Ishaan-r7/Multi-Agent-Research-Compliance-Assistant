from langchain_google_genai import ChatGoogleGenerativeAI

from agents.hallucination.output_validator import validate_output
from agents.state import AgentState
from apps.jobs.models import AgentEvent


def analyst_node(state: AgentState) -> dict:
    AgentEvent.objects.create(job_id=state["job_id"], agent_name="analyst", event_type="started")

    prompt = _build_prompt(state)
    response_text = _invoke(prompt)

    if not validate_output(response_text):
        retry_prompt = (
            f"{prompt}\n\nYour previous response was missing required sections. "
            "Reformat correctly."
        )
        response_text = _invoke(retry_prompt)

    AgentEvent.objects.create(
        job_id=state["job_id"],
        agent_name="analyst",
        event_type="completed",
        payload={},
    )
    return {"analysis": response_text}


def _build_prompt(state: AgentState) -> str:
    formatted_sources = "\n".join(
        f"[SOURCE_{index}] {chunk['chunk_text']} (from {chunk['source']})"
        for index, chunk in enumerate(state.get("retrieved_context", []), start=1)
    )
    return f"""You are a compliance analyst. Using ONLY the provided source excerpts below,
analyze the following compliance query. For every claim you make, include an
inline citation in the format [SOURCE_N] where N matches the source index.

Domain: {state["domain"]}
Query: {state["query"]}

Sources:
{formatted_sources}

Produce a structured analysis with these sections:
1. Executive Summary (2-3 sentences)
2. Key Findings (bullet list, each with citations)
3. Identified Gaps (what is missing or non-compliant)
4. Risk Assessment (High/Medium/Low per gap)

If you cannot find evidence for a claim in the sources, write
"INSUFFICIENT SOURCE EVIDENCE" rather than speculating."""


def _invoke(prompt: str) -> str:
    response = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0).invoke(prompt)
    return response.content if isinstance(response.content, str) else str(response.content)
