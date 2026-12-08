
from app.agent.evidence_catalog import build_evidence_catalog


def test_evidence_catalog():

    investigation_data = {
        "log_analysis": {
            "logs": [
                {
                    "level": "ERROR",
                    "message": "Database connection timeout",
                },
                {
                    "level": "WARNING",
                    "message": "High API response latency",
                },
            ]
        },
        "health_analysis": {
            "health": {
                "status": "degraded",
                "connection_pool_usage_percent": 100,
            },
            "findings": [
                "Database connection pool usage is high."
            ],
        },
        "historical_results": {
            "matches": [
                {
                    "incident_id": "HIST-001",
                    "title": "Payment API database timeout",
                    "matched_symptoms": [
                        "database connection timeout"
                    ],
                }
            ]
        },
    }

    catalog = build_evidence_catalog(investigation_data)
    print("Actual catalog count:", len(catalog))
    print("Catalog contents:", catalog)
    
    assert len(catalog) == 6

    evidence_ids = [
        item["evidence_id"] for item in catalog
    ]

    assert evidence_ids == [
        "EV-001",
        "EV-002",
        "EV-003",
        "EV-004",
        "EV-005",
        "EV-006",
    ]

    assert any(
        "Database connection timeout" in item["observation"]
        for item in catalog
    )

    assert any(
        item["source"] == "historical_results"
        for item in catalog
    )

    print("Evidence catalog test passed!")
    print("Total evidence records:", len(catalog))

    for item in catalog:
        print(item)


if __name__ == "__main__":
    test_evidence_catalog()
