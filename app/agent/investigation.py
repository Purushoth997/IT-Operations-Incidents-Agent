
import json
from typing import Any

from app.agent.graph import investigation_graph
from app.agent.reasoning import generate_investigation
from app.agent.evidence_catalog import build_evidence_catalog
from app.agent.evidence_validator import validate_evidence_sources

from app.models.investigation_schema import InvestigationResponse

from app.services.approval_service import (
    create_pending_approval,
    can_proceed,
)


def run_investigation(
    service_name: str,
    symptoms: list[str],
) -> dict[str, Any]:

    initial_state = {
        "service_name": service_name,
        "symptoms": symptoms,
        "log_analysis": {},
        "health_analysis": {},
        "historical_results": {},
    }

    # Step 1: Collect evidence
    evidence = investigation_graph.invoke(initial_state)

    # Step 2: Build evidence catalog
    evidence_catalog = build_evidence_catalog(evidence)

    # Step 3: Generate AI analysis
    ai_analysis = generate_investigation(evidence_catalog)

    # Step 4: Validate AI response
    report = InvestigationResponse.model_validate(
        json.loads(ai_analysis)
    )

    # Step 5: Validate evidence references
    validate_evidence_sources(report, evidence_catalog)

    # Step 6: Create pending approval
    approval = create_pending_approval()

    return {
        "service_name": service_name,
        "evidence": evidence,
        "evidence_catalog": evidence_catalog,
        "ai_analysis": report.model_dump(mode="json"),
        "approval": approval.model_dump(mode="json"),
        "can_proceed": can_proceed(approval),
    }
