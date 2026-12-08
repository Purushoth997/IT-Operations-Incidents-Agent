
import json

from langchain_ollama import ChatOllama
from pydantic import ValidationError

from app.config.settings import settings
from app.models.investigation_schema import (
    InvestigationEvidence,
    InvestigationResponse,
)


llm = ChatOllama(
    model=settings.ollama_model,
    base_url=settings.ollama_base_url,
    temperature=0,
)


# Recommendations must remain investigative and read-only.
BLOCKED_ACTION_TERMS = (
    "adjust configuration",
    "change configuration",
    "modify configuration",
    "restart service",
    "stop service",
    "start service",
    "delete data",
    "update production",
    "deploy changes",
    "increase connection pool",
    "decrease connection pool",
    "apply configuration",
    "execute remediation",
    "modify production",
)


def validate_recommendations(
    report: InvestigationResponse,
) -> None:
    """
    Reject recommendations that attempt to modify systems
    or perform automatic remediation.
    """

    for recommendation in report.recommended_next_steps:
        normalized = recommendation.lower()

        for blocked_term in BLOCKED_ACTION_TERMS:
            if blocked_term in normalized:
                raise ValueError(
                    "Non-read-only recommendation detected: "
                    f"{recommendation}"
                )


def validate_root_cause_claim(
    report: InvestigationResponse,
    evidence_catalog: list[dict[str, str]],
) -> None:
    """
    Reject unsupported CPU/memory causal claims and require
    uncertainty when connection-pool saturation is proposed.
    """

    root_cause = report.suspected_root_cause.lower()

    # CPU and memory measurements alone do not establish causation.
    unsupported_causal_phrases = (
        "due to high cpu",
        "caused by high cpu",
        "because of high cpu",
        "due to high memory",
        "caused by high memory",
        "because of high memory",
    )

    if any(
        phrase in root_cause
        for phrase in unsupported_causal_phrases
    ):
        raise ValueError(
            "Unsupported CPU/memory causal claim detected."
        )

    # Connection-pool saturation is a plausible hypothesis,
    # but it must not be presented as a confirmed root cause.
    pool_terms = (
        "connection pool",
        "pool exhaustion",
        "pool saturation",
    )

    uncertainty_terms = (
        "possible",
        "potential",
        "may",
        "might",
        "could",
        "suspected",
        "hypothesis",
        "consistent with",
        "not confirmed",
        "not proven",
    )

    if (
        any(term in root_cause for term in pool_terms)
        and not any(term in root_cause for term in uncertainty_terms)
    ):
        raise ValueError(
            "Connection-pool root cause must be expressed "
            "as an uncertain hypothesis."
        )

    # Verify that every referenced evidence ID exists.
    available_ids = {
        item["evidence_id"]
        for item in evidence_catalog
    }

    for item in report.evidence:
        if item.evidence_id not in available_ids:
            raise ValueError(
                f"Unknown evidence ID: {item.evidence_id}"
            )


def enforce_key_evidence(
    report: InvestigationResponse,
    evidence_catalog: list[dict[str, str]],
    key_evidence_count: int = 4,
) -> InvestigationResponse:
    """
    Ensure the highest-ranked evidence is included.

    The evidence selector sorts records by relevance.
    Therefore, the first records are the highest-ranked.
    """

    required_ids = [
        item["evidence_id"]
        for item in evidence_catalog[:key_evidence_count]
    ]

    existing_ids = [
        item.evidence_id
        for item in report.evidence
    ]

    combined_ids = list(
        dict.fromkeys(required_ids + existing_ids)
    )

    combined_evidence = [
        InvestigationEvidence(evidence_id=evidence_id)
        for evidence_id in combined_ids
    ]

    report_data = report.model_dump(
        exclude={"evidence"}
    )

    report_data["evidence"] = combined_evidence

    return InvestigationResponse.model_validate(
        report_data
    )


def generate_investigation(
    evidence_catalog: list[dict[str, str]],
) -> str:

    prompt = f"""
You are an IT Operations Incident Investigation Assistant.

Analyze only the supplied simulated incident evidence.

STRICT INVESTIGATION RULES:

1. Use only facts explicitly present in the evidence catalog.
2. Never invent logs, metrics, events, or measurements.
3. Never claim that CPU or memory caused a problem
   without direct supporting evidence.
4. Separate observed facts from suspected root causes.
5. Treat historical incidents as references, not proof.
6. Never describe a suspected root cause as confirmed.
7. Use conservative confidence scores.
8. Every evidence ID must exist in the catalog.
9. Select evidence that directly supports your explanation.
10. If evidence is insufficient, explicitly say so.

IMPORTANT:

Database connection timeouts, payment failures caused by
database timeouts, and high connection pool usage are
important observations.

Do not ignore direct error logs when selecting evidence.

A historical incident is not proof of the current root cause.

READ-ONLY RECOMMENDATION RULES:

You may recommend:
- Inspecting logs.
- Reviewing metrics.
- Comparing timestamps.
- Checking service health.
- Verifying database connection statistics.
- Investigating related historical incidents.

You must NOT recommend:
- Changing configurations.
- Restarting or stopping services.
- Modifying production systems.
- Deploying changes.
- Deleting or updating data.
- Performing automatic remediation.

ROOT-CAUSE VALIDATION GUIDANCE:

The suspected_root_cause must be a cautious hypothesis.

If connection-pool saturation is suspected, use uncertainty
language such as "Possible", "may be contributing", or
"consistent with this hypothesis".

Never present connection-pool saturation as a confirmed cause.

Example:
"Possible database connection pool saturation may be
contributing to the observed timeouts. The available evidence
supports this hypothesis but does not confirm the underlying cause."

CPU and memory measurements alone do not prove that either
caused database connection problems.

EVIDENCE CATALOG:
{json.dumps(evidence_catalog, indent=2)}

OUTPUT REQUIREMENTS:

Return valid JSON only.
Do not include Markdown fences.

The summary must describe observed conditions.

The suspected_root_cause must be a cautious hypothesis.
Do not invent an underlying cause.

Confidence must be between 0 and 1.

Each evidence entry must contain an existing evidence_id.

Return this structure:

{{
    "summary": "Summary based on observed evidence",
    "suspected_root_cause": "A cautious hypothesis",
    "confidence": 0.5,
    "evidence": [
        {{
            "evidence_id": "EV-001"
        }}
    ],
    "recommended_next_steps": [
        "Inspect relevant read-only service metrics"
    ]
}}
"""

    response = llm.invoke(prompt)

    try:
        parsed_json = json.loads(str(response.content))

        validated = InvestigationResponse.model_validate(
            parsed_json
        )

        # Ensure important evidence is not omitted.
        validated = enforce_key_evidence(
            validated,
            evidence_catalog,
        )

        # Validate read-only recommendations.
        validate_recommendations(validated)

        # Validate root-cause claims and evidence references.
        validate_root_cause_claim(
            validated,
            evidence_catalog,
        )

        return validated.model_dump_json(indent=2)

    except (json.JSONDecodeError, ValidationError) as exc:
        raise ValueError(
            f"Invalid investigation response: {exc}"
        ) from exc


if __name__ == "__main__":
    print("Reasoning module loaded successfully.")
