from langgraph.graph import StateGraph, END

from app.graph.state import WorkflowState
from app.graph.nodes import (
    orchestrator_node,
    researcher_node,
    validate_sources_node,
    analyst_node,
    validate_data_node,
    report_node,
    action_node,
    execute_action_node,
    error_node,
)


def _route_after_orchestrator(state: WorkflowState) -> str:
    return "researcher"


def _route_after_researcher(state: WorkflowState) -> str:
    return "validate_sources"


def _route_after_validate_sources(state: WorkflowState) -> str:
    status = state.get("status", "")
    retry = state.get("retry_count", 0)
    if status == "insufficient_research" and retry < 3:
        return "researcher"
    return "analyst"


def _route_after_analyst(state: WorkflowState) -> str:
    return "validate_data"


def _route_after_validate_data(state: WorkflowState) -> str:
    status = state.get("status", "")
    retry = state.get("retry_count", 0)
    if status == "data_incomplete" and retry < 3:
        return "researcher"
    return "report"


def _route_after_report(state: WorkflowState) -> str:
    return "action"


def _route_after_action(state: WorkflowState) -> str:
    # After drafting actions, pause for external human approval.
    # The API re-invokes execution via /approve once the user approves.
    return END


def build_workflow():
    graph = StateGraph(WorkflowState)
    graph.add_node("orchestrator", orchestrator_node)
    graph.add_node("researcher", researcher_node)
    graph.add_node("validate_sources", validate_sources_node)
    graph.add_node("analyst", analyst_node)
    graph.add_node("validate_data", validate_data_node)
    graph.add_node("report", report_node)
    graph.add_node("action", action_node)
    graph.add_node("execute", execute_action_node)
    graph.add_node("error", error_node)

    graph.set_entry_point("orchestrator")
    graph.add_edge("orchestrator", "researcher")
    graph.add_edge("researcher", "validate_sources")
    graph.add_conditional_edges("validate_sources", _route_after_validate_sources, {
        "researcher": "researcher",
        "analyst": "analyst",
    })
    graph.add_edge("analyst", "validate_data")
    graph.add_conditional_edges("validate_data", _route_after_validate_data, {
        "researcher": "researcher",
        "report": "report",
    })
    graph.add_edge("report", "action")
    graph.add_conditional_edges("action", _route_after_action, {
        END: END,
    })

    graph.add_edge("error", END)

    return graph.compile()


workflow = build_workflow()
