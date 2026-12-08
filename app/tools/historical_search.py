
import json
from pathlib import Path
from typing import Any


HISTORY_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "incidents"
    / "historical_incidents.json"
)


def load_historical_incidents() -> list[dict[str, Any]]:
    """Load historical incident records."""

    with HISTORY_FILE.open("r", encoding="utf-8") as file:
        records = json.load(file)

    if not isinstance(records, list):
        raise ValueError("Historical incident data must be a JSON list.")

    return records


def search_historical_incidents(
    service_name: str,
    symptoms: list[str],
) -> dict[str, Any]:
    """Find historical incidents with matching symptoms."""

    records = load_historical_incidents()
    matches = []

    search_terms = {
        symptom.lower()
        for symptom in symptoms
        if symptom.strip()
    }

    for record in records:
        if record.get("service_name") != service_name:
            continue

        historical_symptoms = {
            symptom.lower()
            for symptom in record.get("symptoms", [])
        }

        matched_symptoms = sorted(
            search_terms.intersection(historical_symptoms)
        )

        if matched_symptoms:
            matches.append({
                **record,
                "matched_symptoms": matched_symptoms,
                "match_count": len(matched_symptoms),
            })

    matches.sort(
        key=lambda item: item["match_count"],
        reverse=True,
    )

    return {
        "service_name": service_name,
        "total_matches": len(matches),
        "matches": matches,
    }
