
from app.tools.historical_search import search_historical_incidents


def test_historical_search():
    result = search_historical_incidents(
        service_name="payment-api",
        symptoms=[
            "high response latency",
            "database connection timeout",
        ],
    )

    assert result["total_matches"] == 1

    match = result["matches"][0]

    assert match["incident_id"] == "HIST-001"
    assert match["match_count"] == 2

    print("Historical incident search passed")
    print("Matching incidents:", result["total_matches"])
    print("Best match:", match["title"])
    print("Matched symptoms:", match["matched_symptoms"])


if __name__ == "__main__":
    test_historical_search()
