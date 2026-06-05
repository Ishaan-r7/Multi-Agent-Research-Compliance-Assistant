import json

from langchain_core.messages import AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from agents.state import AgentState
from apps.jobs.models import AgentEvent


def planner_node(state: AgentState) -> dict:
    AgentEvent.objects.create(job_id=state["job_id"], agent_name="planner", event_type="started")

    prompt = f"""You are a compliance research planner. Given the user's compliance query and domain,
produce a JSON list of 3-5 specific research sub-tasks. Each sub-task should be a
concrete question answerable by searching regulatory documents.

Domain: {state["domain"]}
Query: {state["query"]}

Respond ONLY with a JSON array of strings. No preamble, no markdown fences."""

    response = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0).invoke(prompt)
    response_text = response.content if isinstance(response.content, str) else str(response.content)

    try:
        plan = json.loads(response_text)
    except json.JSONDecodeError:
        return {"error": "Planner failed to produce valid JSON"}

    if not isinstance(plan, list) or not all(isinstance(item, str) for item in plan):
        return {"error": "Planner failed to produce valid JSON"}

    AgentEvent.objects.create(
        job_id=state["job_id"],
        agent_name="planner",
        event_type="completed",
        payload={"plan": plan},
    )
    return {"plan": plan, "messages": [AIMessage(content=response_text)]}
