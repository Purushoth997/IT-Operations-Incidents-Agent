
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from conftest import TestSessionLocal
from app.api.routes.auth import get_current_user
from app.main import app
from app.models.approval import Approval
from app.models.incident import Incident
from app.models.investigation import InvestigationReport
from app.models.user import User


@pytest_asyncio.fixture
async def api_client():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        yield client

    app.dependency_overrides.pop(get_current_user, None)


@pytest_asyncio.fixture
async def rbac_records():
    async with TestSessionLocal() as db:
        incident = Incident(
            title="RBAC test incident",
            description="Incident created for RBAC testing.",
            service_name="payment-api",
            severity="medium",
        )
        db.add(incident)
        await db.flush()

        report_without_approval = InvestigationReport(
            incident_id=incident.id,
            summary="Test investigation report without approval.",
            suspected_root_cause="Test database connection issue.",
            confidence=0.6,
            evidence=[],
            recommended_next_steps=["Review service metrics"],
        )

        report_with_approval = InvestigationReport(
            incident_id=incident.id,
            summary="Test investigation report with approval.",
            suspected_root_cause="Test database connection issue.",
            confidence=0.7,
            evidence=[],
            recommended_next_steps=["Review service metrics"],
        )

        admin = User(
            email=f"{uuid4()}@example.com",
            hashed_password="test-password-hash",
            role="admin",
            is_active=True,
        )

        db.add_all([report_without_approval, report_with_approval, admin])
        await db.flush()

        approval = Approval(
            report_id=report_with_approval.id,
            status="pending",
        )
        db.add(approval)

        await db.commit()

        records = {
            "incident_id": incident.id,
            "report_id": report_without_approval.id,
            "pending_report_id": report_with_approval.id,
            "admin_id": admin.id,
        }

    yield records

    async with TestSessionLocal() as db:
        incident = await db.get(Incident, records["incident_id"])
        admin = await db.get(User, records["admin_id"])

        if incident is not None:
            await db.delete(incident)

        if admin is not None:
            await db.delete(admin)

        await db.commit()


def authenticate_as(role: str, user_id=None):
    app.dependency_overrides[get_current_user] = lambda: (
        SimpleNamespace(
            id=user_id or uuid4(),
            role=role,
            is_active=True,
        )
    )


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
                "Review service metrics"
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
async def test_unauthenticated_investigation_returns_401(
    api_client, rbac_records
):
    response = await api_client.post(
        "/api/v1/investigations/",
        json={
            "incident_id": str(rbac_records["incident_id"]),
            "service_name": "payment-api",
            "symptoms": ["High response latency"],
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_viewer_cannot_start_investigation(
    api_client, rbac_records
):
    authenticate_as("viewer")

    response = await api_client.post(
        "/api/v1/investigations/",
        json={
            "incident_id": str(rbac_records["incident_id"]),
            "service_name": "payment-api",
            "symptoms": ["High response latency"],
        },
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_operator_can_start_investigation(
    api_client, rbac_records
):
    authenticate_as("operator")

    with patch(
        "app.api.routes.investigations.run_investigation",
        side_effect=mock_investigation,
    ):
        response = await api_client.post(
            "/api/v1/investigations/",
            json={
                "incident_id": str(rbac_records["incident_id"]),
                "service_name": "payment-api",
                "symptoms": ["High response latency"],
            },
        )

    assert response.status_code == 201
    data = response.json()
    assert data["incident_id"] == str(rbac_records["incident_id"])
    assert data["report_id"]
    assert data["approval"]["status"] == "pending"


@pytest.mark.asyncio
async def test_viewer_cannot_create_approval(
    api_client, rbac_records
):
    authenticate_as("viewer")

    response = await api_client.post(
        f"/api/v1/approvals/{rbac_records['report_id']}/create"
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_operator_can_create_approval(
    api_client, rbac_records
):
    authenticate_as("operator")

    response = await api_client.post(
        f"/api/v1/approvals/{rbac_records['report_id']}/create"
    )

    assert response.status_code == 201
    assert response.json()["status"] == "pending"


@pytest.mark.asyncio
async def test_unauthenticated_user_cannot_view_approval(
    api_client, rbac_records
):
    response = await api_client.get(
        f"/api/v1/approvals/{rbac_records['pending_report_id']}"
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_operator_cannot_submit_approval_decision(
    api_client, rbac_records
):
    authenticate_as("operator")

    response = await api_client.post(
        f"/api/v1/approvals/{rbac_records['pending_report_id']}/decision",
        json={
            "decision": "approved",
            "comments": "Operator decision attempt",
        },
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_admin_can_submit_approval_decision(
    api_client, rbac_records
):
    authenticate_as("admin", rbac_records["admin_id"])

    response = await api_client.post(
        f"/api/v1/approvals/{rbac_records['pending_report_id']}/decision",
        json={
            "decision": "approved",
            "comments": "Approved for testing",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "approved"
    assert data["reviewer_id"] == str(rbac_records["admin_id"])
    assert data["comments"] == "Approved for testing"
