
from app.agent.graph import investigation_graph


def test_investigation_workflow():
    initial_state = {
        "service_name": "payment-api",
        "symptoms": [
            "high response latency",
            "database connection timeout",
        ],
        "log_analysis": {},
        "health_analysis": {},
        "historical_results": {},
    }

    result = investigation_graph.invoke(initial_state)

    # Verify log analysis
    assert result["log_analysis"]["total_logs"] == 8
    assert result["log_analysis"]["error_count"] == 2

    # Verify health analysis
    assert result["health_analysis"]["found"] is True
    assert result["health_analysis"]["health"]["status"] == "degraded"

    # Verify historical search
    assert result["historical_results"]["total_matches"] == 1

    print("LangGraph investigation workflow passed!")
    print("Service:", result["log_analysis"]["service_name"])
    print("Log errors:", result["log_analysis"]["error_count"])
    print("Health status:", result["health_analysis"]["health"]["status"])
    print(
        "Historical matches:",
        result["historical_results"]["total_matches"],
    )


if __name__ == "__main__":
    test_investigation_workflow()
