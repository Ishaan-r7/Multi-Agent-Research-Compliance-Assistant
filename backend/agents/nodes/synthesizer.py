import re

from agents.state import AgentState
from apps.jobs.models import ResearchJob
from apps.reports.models import ComplianceReport


def synthesizer_node(state: AgentState) -> dict:
    job = ResearchJob.objects.get(id=state["job_id"])
    text = state.get("hitl_modified_output") or state.get("verified_analysis", "")
    sections = _parse_sections(text)

    report = ComplianceReport.objects.create(
        job=job,
        executive_summary=sections.get("executive_summary", ""),
        findings=sections.get("findings", []),
        recommendations=[],
        citations=state.get("citations", []),
        confidence_score=state.get("confidence", 0.0),
        hitl_interventions=1 if state.get("hitl_decision") else 0,
    )

    job.status = ResearchJob.Status.COMPLETED
    job.save(update_fields=["status"])
    return {"final_report": {"report_id": str(report.id)}}


def _parse_sections(text: str) -> dict:
    sections = {
        "executive_summary": _section(text, "Executive Summary", ["Key Findings"]),
        "findings": _findings(_section(text, "Key Findings", ["Identified Gaps", "Risk Assessment"])),
    }
    return sections


def _section(text: str, header: str, next_headers: list[str]) -> str:
    next_pattern = "|".join(re.escape(next_header) for next_header in next_headers)
    pattern = rf"{re.escape(header)}\s*(.*?)(?={next_pattern}|$)"
    match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
    if not match:
        return ""
    return match.group(1).strip(" \n:-")


def _findings(text: str) -> list[dict]:
    lines = [line.strip(" -") for line in text.splitlines() if line.strip(" -")]
    return [{"section": "Key Findings", "finding": line, "risk_level": "", "citations": []} for line in lines]
