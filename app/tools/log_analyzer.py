
import json
from pathlib import Path
from typing import Any


LOG_DIRECTORY = Path(__file__).resolve().parents[2] / "data" / "logs"


def load_logs(service_name: str) -> list[dict[str, Any]]:
    """Load simulated logs for a specified service."""

    file_path = LOG_DIRECTORY / f"{service_name.replace('-', '_')}_logs.json"

    if not file_path.exists():
        return []

    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError("Log file must contain a JSON list.")

    return data


def analyze_logs(
    service_name: str,
    level: str | None = None,
) -> dict[str, Any]:
    """Analyze logs and return relevant incident evidence."""

    logs = load_logs(service_name)

    if level:
        logs = [
            log for log in logs
            if log.get("level", "").upper() == level.upper()
        ]

    error_logs = [
        log for log in logs
        if log.get("level", "").upper() == "ERROR"
    ]

    warning_logs = [
        log for log in logs
        if log.get("level", "").upper() == "WARNING"
    ]

    return {
        "service_name": service_name,
        "total_logs": len(logs),
        "error_count": len(error_logs),
        "warning_count": len(warning_logs),
        "logs": logs,
        "error_logs": error_logs,
        "warning_logs": warning_logs,
    }
