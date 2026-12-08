
from app.models.investigation_schema import InvestigationResponse


def validate_evidence_sources(
    report: InvestigationResponse,
    evidence_catalog: list[dict[str, str]],
) -> None:

    available_ids = [
        item.get("evidence_id")
        for item in evidence_catalog
    ]

    if len(available_ids) != len(set(available_ids)):
        raise ValueError("Duplicate evidence IDs found in catalog.")

    for item in evidence_catalog:
        if not item.get("source") or not item.get("observation"):
            raise ValueError(
                f"Incomplete evidence record: {item.get('evidence_id')}"
            )

    referenced_ids = [
        item.evidence_id for item in report.evidence
    ]

    if len(referenced_ids) != len(set(referenced_ids)):
        raise ValueError("Duplicate evidence references found in report.")

    available_id_set = set(available_ids)

    for evidence_id in referenced_ids:
        if evidence_id not in available_id_set:
            raise ValueError(f"Unknown evidence ID: {evidence_id}")
