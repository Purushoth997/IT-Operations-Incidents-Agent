
import json

from app.agent.graph import investigation_graph
from app.agent.evidence_catalog import build_evidence_catalog
from app.agent.evidence_selector import select_relevant_evidence
from app.agent.reasoning import generate_investigation
from app.models.investigation_schema import InvestigationResponse


def test_llm_investigation():
    initial_state = {
        "service_name": "payment-api",
        "symptoms": [
            "high response latency",
            "database connection timeout",
        ],
        "log_analysis": {},
        "health_analysis": {},
        "historical_results": {},
    }

    evidence = investigation_graph.invoke(initial_state)

    complete_catalog = build_evidence_catalog(evidence)

    selected_catalog = select_relevant_evidence(
        complete_catalog
    )

    print("\nComplete Evidence Count:", len(complete_catalog))
    print("Selected Evidence Count:", len(selected_catalog))

    print("\nSelected Evidence:")
    for item in selected_catalog:
        print(item)

    response = generate_investigation(selected_catalog)

    validated = InvestigationResponse.model_validate(
        json.loads(response)
    )

    available_ids = {
        item["evidence_id"]
        for item in selected_catalog
    }

    for item in validated.evidence:
        assert item.evidence_id in available_ids

    print("\nEvidence ID validation passed!")
    print("\nLLM Investigation Response:")
    print(validated.model_dump_json(indent=2))


if __name__ == "__main__":
    test_llm_investigation()
