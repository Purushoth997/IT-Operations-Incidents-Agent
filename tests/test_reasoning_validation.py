
import pytest

from app.agent.reasoning import (
    validate_recommendations,
    validate_root_cause_claim,
)
from app.models.investigation_schema import InvestigationResponse


EVIDENCE_CATALOG = [
    {
        "evidence_id": "EV-001",
        "source": "log_analysis",
        "observation": "Database connection acquisition timeout",
    },
    {
        "evidence_id": "EV-002",
        "source": "health_analysis",
        "observation": "Connection pool usage: 85%",
    },
]


def create_report(
    root_cause: str,
    evidence_ids: list[str] | None = None,
    recommendations: list[str] | None = None,
) -> InvestigationResponse:
    return InvestigationResponse(
        summary="Database timeouts and elevated API latency were observed.",
        suspected_root_cause=root_cause,
        confidence=0.4,
        evidence=[
            {"evidence_id": evidence_id}
            for evidence_id in (evidence_ids or ["EV-001"])
        ],
        recommended_next_steps=(
            recommendations
            or ["Inspect read-only service metrics"]
        ),
    )


def test_cautious_pool_hypothesis_passes():
    report = create_report(
        "Possible connection-pool saturation may be contributing "
        "to the observed timeouts."
    )

    validate_root_cause_claim(report, EVIDENCE_CATALOG)


def test_confirmed_pool_claim_is_rejected():
    report = create_report(
        "Connection pool exhaustion caused the incident."
    )

    with pytest.raises(ValueError):
        validate_root_cause_claim(report, EVIDENCE_CATALOG)


def test_unsupported_cpu_causal_claim_is_rejected():
    report = create_report(
        "The incident occurred due to high CPU usage."
    )

    with pytest.raises(ValueError):
        validate_root_cause_claim(report, EVIDENCE_CATALOG)


def test_unknown_evidence_id_is_rejected():
    report = create_report(
        "Possible database connection pool saturation.",
        evidence_ids=["EV-999"],
    )

    with pytest.raises(ValueError):
        validate_root_cause_claim(report, EVIDENCE_CATALOG)


def test_read_only_recommendation_passes():
    report = create_report(
        "Possible connection-pool saturation.",
        recommendations=[
            "Inspect database connection statistics"
        ],
    )

    validate_recommendations(report)


def test_restart_recommendation_is_rejected():
    report = create_report(
        "Possible connection-pool saturation.",
        recommendations=[
            "Restart service to resolve the incident"
        ],
    )

    with pytest.raises(ValueError):
        validate_recommendations(report)


def test_configuration_change_is_rejected():
    report = create_report(
        "Possible connection-pool saturation.",
        recommendations=[
            "Adjust configuration to increase capacity"
        ],
    )

    with pytest.raises(ValueError):
        validate_recommendations(report)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
