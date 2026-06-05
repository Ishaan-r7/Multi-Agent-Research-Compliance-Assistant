from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from agents.hallucination.confidence_scorer import confidence_check_node
from agents.nodes.analyst import analyst_node
from agents.nodes.error_handler import error_handler_node
from agents.nodes.hitl_interrupt import hitl_interrupt_node
from agents.nodes.planner import planner_node
from agents.nodes.retriever import retriever_node
from agents.nodes.synthesizer import synthesizer_node
from agents.nodes.verifier import verifier_node
from agents.state import AgentState


def build_compliance_graph():
    builder = StateGraph(AgentState)

    builder.add_node("planner", planner_node)
    builder.add_node("retriever", retriever_node)
    builder.add_node("analyst", analyst_node)
    builder.add_node("verifier", verifier_node)
    builder.add_node("confidence_check", confidence_check_node)
    builder.add_node("hitl_interrupt", hitl_interrupt_node)
    builder.add_node("synthesizer", synthesizer_node)
    builder.add_node("error_handler", error_handler_node)

    builder.add_edge(START, "planner")
    builder.add_conditional_edges("planner", _route_after_planner)
    builder.add_conditional_edges("retriever", _route_after_retriever)
    builder.add_conditional_edges("analyst", _route_after_analyst)
    builder.add_conditional_edges("verifier", _route_after_verifier)
    builder.add_conditional_edges(
        "confidence_check",
        lambda state: "hitl_interrupt" if state["hitl_required"] else "synthesizer",
    )
    builder.add_edge("hitl_interrupt", "synthesizer")
    builder.add_conditional_edges("synthesizer", _route_after_synthesizer)
    builder.add_edge("error_handler", END)

    checkpointer = MemorySaver()
    return builder.compile(checkpointer=checkpointer)


def _route_after_planner(state: AgentState) -> str:
    return "error_handler" if state.get("error") else "retriever"


def _route_after_retriever(state: AgentState) -> str:
    return "error_handler" if state.get("error") else "analyst"


def _route_after_analyst(state: AgentState) -> str:
    return "error_handler" if state.get("error") else "verifier"


def _route_after_verifier(state: AgentState) -> str:
    return "error_handler" if state.get("error") else "confidence_check"


def _route_after_synthesizer(state: AgentState) -> str:
    return "error_handler" if state.get("error") else END
