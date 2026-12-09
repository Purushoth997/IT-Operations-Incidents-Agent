
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete, select

from app.api.routes.auth import get_current_user
from conftest import TestSessionLocal
from app.main import app
from app.models.approval import Approval
from app.models.incident import Incident
from app.models.investigation import InvestigationReport


@pytest_asyncio.fixture
async def api_client():
    app.dependency_overrides[get_current_user] = lambda: (
        SimpleNamespace(
            role="operator",
            is_active=True,
        )
    )

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        yield client

    app.dependency_overrides.pop(get_current_user, None)


@pytest_asyncio.fixture
async def test_incident():
    async with TestSessionLocal() as db:
        incident = Incident(
            title="Test payment API incident",
            description="Test incident for investigation persistence.",
            service_name="payment-api",
            severity="medium",
        )

        db.add(incident)
        await db.commit()
        await db.refresh(incident)

        incident_id = incident.id

    yield incident_id

    async with TestSessionLocal() as db:
        await db.execute(
            delete(Incident).where(Incident.id == incident_id)
        )
        await db.commit()


def mock_investigation(service_name, symptoms):
    return {
        "service_name": service_name,
        "evidence": {},
        "evidence_catalog": [],
        "ai_analysis": {
            "summary": "Test investigation completed successfully.",
            "suspected_root_cause": "Test database connection issue.",
            "confidence": 0.6,
            "evidence": [],
            "recommended_next_steps": [
                "Inspect relevant read-only service metrics"
            ],
        },
        "approval": {
            "status": "pending",
            "reviewer": None,
            "comments": None,
            "reviewed_at": None,
        },
        "can_proceed": False,
    }


@pytest.mark.asyncio
async def test_valid_investigation_request(
    api_client,
    test_incident,
):
    with patch(
        "app.api.routes.investigations.run_investigation",
        side_effect=mock_investigation,
    ) as mocked:
        response = await api_client.post(
            "/api/v1/investigations/",
            json={
                "incident_id": str(test_incident),
                "service_name": "payment-api",
                "symptoms": ["High response latency"],
            },
        )

    assert response.status_code == 201

    data = response.json()

    assert data["service_name"] == "payment-api"
    assert data["incident_id"] == str(test_incident)
    assert data["report_id"]
    assert data["approval"]["status"] == "pending"
    assert data["approval"]["report_id"] == data["report_id"]
    assert data["can_proceed"] is False

    report_id = data["report_id"]

    async with TestSessionLocal() as db:
        report_result = await db.execute(
            select(InvestigationReport).where(
                InvestigationReport.id == report_id
            )
        )
        report = report_result.scalar_one_or_none()

        approval_result = await db.execute(
            select(Approval).where(
                Approval.report_id == report_id
            )
        )
        approval = approval_result.scalar_one_or_none()

        assert report is not None
        assert report.incident_id == test_incident
        assert report.summary == "Test investigation completed successfully."

        assert approval is not None
        assert approval.status == "pending"

    mocked.assert_called_once_with(
        "payment-api",
        ["High response latency"],
    )


@pytest.mark.asyncio
async def test_nonexistent_incident_returns_404(api_client):
    response = await api_client.post(
        "/api/v1/investigations/",
        json={
            "incident_id": str(uuid4()),
            "service_name": "payment-api",
            "symptoms": ["High response latency"],
        },
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_service_name_mismatch_returns_409(
    api_client,
    test_incident,
):
    response = await api_client.post(
        "/api/v1/investigations/",
        json={
            "incident_id": str(test_incident),
            "service_name": "database-service",
            "symptoms": ["High response latency"],
        },
    )

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_unsupported_service_name(api_client):
    response = await api_client.post(
        "/api/v1/investigations/",
        json={
            "incident_id": str(uuid4()),
            "service_name": "unknown-service",
            "symptoms": ["High response latency"],
        },
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_empty_symptoms_list(api_client):
    response = await api_client.post(
        "/api/v1/investigations/",
        json={
            "incident_id": str(uuid4()),
            "service_name": "payment-api",
            "symptoms": [],
        },
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_too_many_symptoms(api_client):
    response = await api_client.post(
        "/api/v1/investigations/",
        json={
            "incident_id": str(uuid4()),
            "service_name": "payment-api",
            "symptoms": [
                f"Symptom number {number}"
                for number in range(11)
            ],
        },
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_missing_required_fields(api_client):
    response = await api_client.post(
        "/api/v1/investigations/",
        json={
            "service_name": "payment-api",
            "symptoms": ["High response latency"],
        },
    )

    assert response.status_code == 422
