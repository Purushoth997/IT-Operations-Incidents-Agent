
from typing import Any


EVIDENCE_WEIGHTS = {
    "database connection acquisition timeout": 10,
    "payment request processing failed": 10,
    "connection pool usage": 9,
    "database connection timeout": 9,
    "payment request failures": 8,
    "response latency increased": 6,
    "delayed responses": 5,
    "response_time_ms": 4,
    "error_rate_percent": 4,
    "degraded": 3,
    "above normal": 3,
    "elevated": 2,
}


def select_relevant_evidence(
    evidence_catalog: list[dict[str, Any]],
    max_items: int = 8,
) -> list[dict[str, Any]]:
    """
    Rank evidence by relevance and return the strongest records.

    Original evidence IDs are preserved.
    """

    scored_evidence = []

    for index, item in enumerate(evidence_catalog):
        observation = str(
            item.get("observation", "")
        ).lower()

        score = 0

        for keyword, weight in EVIDENCE_WEIGHTS.items():
            if keyword in observation:
                score += weight

        # Historical evidence is useful context,
        # but it must not outweigh direct current evidence.
        if item.get("source") == "historical_results":
            score = min(score, 5)

        if score > 0:
            scored_evidence.append(
                (score, index, item)
            )

    scored_evidence.sort(
        key=lambda entry: (-entry[0], entry[1])
    )

    selected = [
        item
        for _, _, item in scored_evidence[:max_items]
    ]

    if not selected:
        raise ValueError(
            "No relevant evidence found for this investigation."
        )

    return selected
