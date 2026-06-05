import json
import re
from statistics import mean

from langchain_google_genai import ChatGoogleGenerativeAI

from agents.hallucination.citation_enforcer import enforce_citations
from agents.state import AgentState
from apps.jobs.models import AgentEvent


CITATION_PATTERN = re.compile(r"\[SOURCE_(\d+)\]")
SENTENCE_PATTERN = re.compile(r"(?<=[.!?])\s+")


def verifier_node(state: AgentState) -> dict:
    AgentEvent.objects.create(job_id=state["job_id"], agent_name="verifier", event_type="started")

    analysis = state.get("analysis", "")
    contexts = _citation_contexts(analysis)
    checks = []
    unsupported_sentences = set()
    citations = []

    for source_number, sentence in contexts:
        chunk = _chunk_for_source(state.get("retrieved_context", []), source_number)
        if chunk is None:
            checks.append({"supported": False, "confidence": 0.0, "reason": "Source not found."})
            unsupported_sentences.add(sentence)
            continue

        result = _verify_claim(sentence, chunk["chunk_text"])
        checks.append(result)
        if result.get("supported") is True:
            citations.append(
                {
                    "claim": sentence,
                    "source": chunk["source"],
                    "excerpt": chunk["chunk_text"],
                }
            )
        else:
            unsupported_sentences.add(sentence)

    confidences = [float(check.get("confidence", 0.0)) for check in checks]
    mean_confidence = mean(confidences) if confidences else 0.0
    cleaned_text = _strip_sentences(analysis, unsupported_sentences)
    cleaned_text = enforce_citations(cleaned_text, state.get("retrieved_context", []))

    AgentEvent.objects.create(
        job_id=state["job_id"],
        agent_name="verifier",
        event_type="completed",
        payload={"confidence": mean_confidence},
        confidence=mean_confidence,
    )
    return {
        "verified_analysis": cleaned_text,
        "citations": citations,
        "confidence": mean_confidence,
    }


def _citation_contexts(text: str) -> list[tuple[int, str]]:
    contexts = []
    seen = set()
    for sentence in SENTENCE_PATTERN.split(text):
        for match in CITATION_PATTERN.finditer(sentence):
            key = (int(match.group(1)), sentence.strip())
            if key not in seen:
                seen.add(key)
                contexts.append(key)
    return contexts


def _chunk_for_source(retrieved_context: list[dict], source_number: int) -> dict | None:
    index = source_number - 1
    if index < 0 or index >= len(retrieved_context):
        return None
    return retrieved_context[index]


def _verify_claim(sentence: str, chunk_text: str) -> dict:
    prompt = f"""Given this claim context: "{sentence}"
And this source excerpt: "{chunk_text}"

Does the source directly support the claim?
Respond ONLY with JSON: {{"supported": true/false, "confidence": 0.0-1.0, "reason": "..."}}"""
    response = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0).invoke(prompt)
    response_text = response.content if isinstance(response.content, str) else str(response.content)
    try:
        result = json.loads(response_text)
    except json.JSONDecodeError:
        return {"supported": False, "confidence": 0.0, "reason": "Verifier returned invalid JSON."}

    return {
        "supported": bool(result.get("supported")),
        "confidence": float(result.get("confidence", 0.0)),
        "reason": str(result.get("reason", "")),
    }


def _strip_sentences(text: str, sentences_to_strip: set[str]) -> str:
    cleaned = text
    for sentence in sentences_to_strip:
        cleaned = cleaned.replace(sentence, "")
    return cleaned
