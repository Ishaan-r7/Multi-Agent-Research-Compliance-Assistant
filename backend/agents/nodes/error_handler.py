from agents.state import AgentState
from apps.jobs.models import AgentEvent, ResearchJob


def error_handler_node(state: AgentState) -> dict:
    ResearchJob.objects.filter(id=state["job_id"]).update(status=ResearchJob.Status.FAILED)
    AgentEvent.objects.create(
        job_id=state["job_id"],
        agent_name="error_handler",
        event_type="error",
        payload={"error": state.get("error")},
    )
    return {}
