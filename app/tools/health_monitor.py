
import json
from pathlib import Path
from typing import Any


HEALTH_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "incidents"
    / "service_health.json"
)


def load_service_health() -> dict[str, Any]:
    """Load simulated service-health information."""

    if not HEALTH_FILE.exists():
        raise FileNotFoundError(
            f"Service health file not found: {HEALTH_FILE}"
        )

    with HEALTH_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def check_service_health(service_name: str) -> dict[str, Any]:
    """Inspect the health of a specified service."""

    health_data = load_service_health()
    service = health_data.get(service_name)

    if service is None:
        return {
            "service_name": service_name,
            "found": False,
            "message": "No health information available.",
        }

    findings = []

    if service.get("status") != "healthy":
        findings.append("Service status is not healthy.")

    if service.get("response_time_ms", 0) > service.get(
        "normal_response_time_ms", float("inf")
    ):
        findings.append("Response time is above normal.")

    if service.get("connection_pool_usage_percent", 0) >= 90:
        findings.append("Database connection pool usage is high.")

    if service.get("error_rate_percent", 0) >= 5:
        findings.append("Service error rate is elevated.")

    return {
        "service_name": service_name,
        "found": True,
        "health": service,
        "findings": findings,
    }
