from __future__ import annotations

from typing import Any, TypedDict


class WorkflowState(TypedDict, total=False):
    task_type: str
    payload: dict[str, Any]
    retrieved_context: list[dict[str, Any]]
    analysis: dict[str, Any]
    draft: dict[str, Any]


try:
    from langgraph.graph import StateGraph, END
except Exception:  # pragma: no cover - optional dependency
    StateGraph = None
    END = '__end__'


def build_langgraph_workflow():
    """Optional LangGraph workflow stub.

    When LangGraph is installed, this can be extended into a real graph with nodes such as:
    retrieve_context -> analyze_request -> draft_output -> finalize_output.
    """
    if StateGraph is None:
        return None

    graph = StateGraph(WorkflowState)

    def retrieve_context(state: WorkflowState) -> WorkflowState:
        return {'retrieved_context': state.get('retrieved_context', [])}

    def analyze_request(state: WorkflowState) -> WorkflowState:
        return {'analysis': {'status': 'ready'}}

    def draft_output(state: WorkflowState) -> WorkflowState:
        return {'draft': {'status': 'ready'}}

    graph.add_node('retrieve_context', retrieve_context)
    graph.add_node('analyze_request', analyze_request)
    graph.add_node('draft_output', draft_output)
    graph.set_entry_point('retrieve_context')
    graph.add_edge('retrieve_context', 'analyze_request')
    graph.add_edge('analyze_request', 'draft_output')
    graph.add_edge('draft_output', END)
    return graph.compile()
