
import json
from typing import Any


def build_evidence_catalog(
    investigation_data: dict[str, Any],
) -> list[dict[str, str]]:

    catalog: list[dict[str, str]] = []

    def add_evidence(source: str, observation: str) -> None:
        catalog.append({
            "evidence_id": f"EV-{len(catalog) + 1:03d}",
            "source": source,
            "observation": observation,
        })

    # 1. Individual log entries
    log_analysis = investigation_data.get("log_analysis", {})
    logs = log_analysis.get("logs", [])

    for log in logs:
        observation = json.dumps(log, sort_keys=True)
        add_evidence("log_analysis", observation)

    # 2. Individual service health metrics
    health_analysis = investigation_data.get("health_analysis", {})
    health_data = health_analysis.get("health", {})

    for metric, value in health_data.items():
        observation = f"{metric}: {value}"
        add_evidence("health_analysis", observation)

    # 3. Individual health findings
    findings = health_analysis.get("findings", [])

    for finding in findings:
        add_evidence("health_analysis", str(finding))

    # 4. Individual historical incident matches
    historical_results = investigation_data.get(
        "historical_results", {}
    )

    matches = historical_results.get("matches", [])

    for match in matches:
        observation = json.dumps(match, sort_keys=True)
        add_evidence("historical_results", observation)

    return catalog
