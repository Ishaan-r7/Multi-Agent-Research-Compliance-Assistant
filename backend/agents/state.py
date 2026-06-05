from typing import Annotated, List, Optional, TypedDict

from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    job_id: str
    query: str
    domain: str
    document_chunks: List[dict]
    plan: List[str]
    retrieved_context: List[dict]
    analysis: str
    verified_analysis: str
    citations: List[dict]
    confidence: float
    hitl_required: bool
    hitl_decision: Optional[str]
    hitl_modified_output: Optional[str]
    final_report: Optional[dict]
    error: Optional[str]
    messages: Annotated[list, add_messages]
