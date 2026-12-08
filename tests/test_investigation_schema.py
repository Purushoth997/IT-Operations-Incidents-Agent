
import pytest
from pydantic import ValidationError

from app.models.investigation_schema import (
    InvestigationEvidence,
    InvestigationResponse,
)


def test_valid_investigation_response():
    response = InvestigationResponse(
        summary="Payment API is experiencing elevated response latency.",
        suspected_root_cause=(
            "Database connection pool exhaustion is a possible cause."
        ),
        confidence=0.6,
        evidence=[
            InvestigationEvidence(evidence_id="EV-001"),
            InvestigationEvidence(evidence_id="EV-002"),
        ],
        recommended_next_steps=[
            "Inspect database connection usage and connection acquisition timings."
        ],
    )

    assert response.confidence == 0.6
    assert len(response.evidence) == 2
    assert response.evidence[0].evidence_id == "EV-001"


def test_invalid_confidence():
    with pytest.raises(ValidationError):
        InvestigationResponse(
            summary="Payment API is experiencing elevated response latency.",
            suspected_root_cause="Possible database connection pool saturation.",
            confidence=1.5,
            evidence=[
                InvestigationEvidence(evidence_id="EV-001")
            ],
            recommended_next_steps=[
                "Inspect database connection statistics."
            ],
        )


def test_missing_evidence_id():
    with pytest.raises(ValidationError):
        InvestigationEvidence()


def test_extra_evidence_fields_rejected():
    with pytest.raises(ValidationError):
        InvestigationEvidence(
            evidence_id="EV-001",
            observation="Database connection timeout",
            source="log_analysis",
        )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
