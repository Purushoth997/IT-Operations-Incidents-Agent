
from app.agent.investigation import run_investigation


def test_full_investigation():

    result = run_investigation(
        service_name="payment-api",
        symptoms=[
            "high response latency",
            "database connection timeout",
        ],
    )

    analysis = result["ai_analysis"]
    approval = result["approval"]
    evidence_catalog = result["evidence_catalog"]

    # 1. Verify investigation identity
    assert result["service_name"] == "payment-api"

    # 2. Verify evidence collection
    assert len(evidence_catalog) >= 1

    catalog_ids = [
        item["evidence_id"]
        for item in evidence_catalog
    ]

    assert len(catalog_ids) == len(set(catalog_ids))

    # 3. Verify AI analysis
    assert analysis["summary"].strip()
    assert analysis["suspected_root_cause"].strip()
    assert 0 <= analysis["confidence"] <= 1

    # 4. Verify AI evidence references
    analysis_evidence_ids = [
        item["evidence_id"]
        for item in analysis["evidence"]
    ]

    assert analysis_evidence_ids
    assert len(analysis_evidence_ids) == len(
        set(analysis_evidence_ids)
    )

    assert set(analysis_evidence_ids).issubset(
        set(catalog_ids)
    )

    # 5. Verify recommended next steps
    assert analysis["recommended_next_steps"]

    # 6. Verify human approval gate
    assert approval["status"] == "pending"
    assert result["can_proceed"] is False

    print("\nFull investigation pipeline passed!")
    print("Service:", result["service_name"])
    print("Evidence catalog:", len(evidence_catalog))
    print("Selected evidence:", len(analysis_evidence_ids))
    print("Root cause hypothesis:", analysis["suspected_root_cause"])
    print("Confidence:", analysis["confidence"])
    print("Approval status:", approval["status"])
    print("Can proceed:", result["can_proceed"])
