
import pytest

from app.agent.evidence_validator import validate_evidence_sources
from app.models.investigation_schema import (
    InvestigationEvidence,
    InvestigationResponse,
)


def create_report(evidence_ids):
    return InvestigationResponse(
        summary="Payment API investigation completed.",
        suspected_root_cause="Possible database connection pool exhaustion.",
        confidence=0.75,
        evidence=[
            InvestigationEvidence(evidence_id=evidence_id)
            for evidence_id in evidence_ids
        ],
        recommended_next_steps=[
            "Review database connection metrics."
        ],
    )


def test_valid_evidence():
    catalog = [
        {
            "evidence_id": "EV-001",
            "source": "log_analysis",
            "observation": "Database connection timeout",
        }
    ]

    report = create_report(["EV-001"])

    validate_evidence_sources(report, catalog)

    print("Valid evidence test passed!")


def test_unknown_evidence():
    catalog = [
        {
            "evidence_id": "EV-001",
            "source": "log_analysis",
            "observation": "Database connection timeout",
        }
    ]

    report = create_report(["EV-999"])

    with pytest.raises(ValueError, match="Unknown evidence ID"):
        validate_evidence_sources(report, catalog)

    print("Unknown evidence rejection test passed!")


def test_duplicate_catalog_ids():
    catalog = [
        {
            "evidence_id": "EV-001",
            "source": "log_analysis",
            "observation": "First observation",
        },
        {
            "evidence_id": "EV-001",
            "source": "health_analysis",
            "observation": "Second observation",
        },
    ]

    report = create_report(["EV-001"])

    with pytest.raises(ValueError, match="Duplicate evidence IDs"):
        validate_evidence_sources(report, catalog)

    print("Duplicate catalog ID rejection test passed!")


def test_duplicate_report_references():
    catalog = [
        {
            "evidence_id": "EV-001",
            "source": "log_analysis",
            "observation": "Database connection timeout",
        }
    ]

    report = create_report(["EV-001", "EV-001"])

    with pytest.raises(
        ValueError,
        match="Duplicate evidence references",
    ):
        validate_evidence_sources(report, catalog)

    print("Duplicate report reference rejection test passed!")


if __name__ == "__main__":
    test_valid_evidence()
    test_unknown_evidence()
    test_duplicate_catalog_ids()
    test_duplicate_report_references()
