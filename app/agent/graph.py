
from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from app.tools.log_analyzer import analyze_logs
from app.tools.health_monitor import check_service_health
from app.tools.historical_search import search_historical_incidents


class InvestigationState(TypedDict):
    service_name: str
    symptoms: list[str]
    log_analysis: dict[str, Any]
    health_analysis: dict[str, Any]
    historical_results: dict[str, Any]


def analyze_service_logs(
    state: InvestigationState,
) -> dict[str, Any]:
    """Collect log evidence."""

    result = analyze_logs(state["service_name"])

    return {"log_analysis": result}


def inspect_service_health(
    state: InvestigationState,
) -> dict[str, Any]:
    """Collect service health evidence."""

    result = check_service_health(state["service_name"])

    return {"health_analysis": result}


def search_incident_history(
    state: InvestigationState,
) -> dict[str, Any]:
    """Search for similar historical incidents."""

    result = search_historical_incidents(
        service_name=state["service_name"],
        symptoms=state["symptoms"],
    )

    return {"historical_results": result}


def build_investigation_graph():
    """Build and compile the investigation workflow."""

    workflow = StateGraph(InvestigationState)

    workflow.add_node("analyze_logs", analyze_service_logs)
    workflow.add_node("check_health", inspect_service_health)
    workflow.add_node("search_history", search_incident_history)

    workflow.add_edge(START, "analyze_logs")
    workflow.add_edge("analyze_logs", "check_health")
    workflow.add_edge("check_health", "search_history")
    workflow.add_edge("search_history", END)

    return workflow.compile()


investigation_graph = build_investigation_graph()
