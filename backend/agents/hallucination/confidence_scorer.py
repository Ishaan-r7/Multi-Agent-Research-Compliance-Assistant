from agents.state import AgentState


def confidence_check_node(state: AgentState) -> dict:
    hitl_required = any(
        [
            state.get("confidence", 0.0) < 0.80,
            "INSUFFICIENT SOURCE EVIDENCE" in state.get("analysis", ""),
            len(state.get("retrieved_context", [])) < 3,
        ]
    )
    return {"hitl_required": hitl_required}
