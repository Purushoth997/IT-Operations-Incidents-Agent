
import pytest

from app.database.session import AsyncSessionLocal, engine
from app.services.incident_service import (
    create_investigation_report,
    create_incident,
    get_reports_for_incident,
)


@pytest.mark.asyncio
async def test_investigation_report():
    # Prevent connections from a previous event loop
    # from being reused by this test.
    await engine.dispose()

    try:
        async with AsyncSessionLocal() as db:
            incident = await create_incident(
                db,
                title="Database connection timeout",
                description="Simulated database connection failures.",
                service_name="database-service",
                severity="high",
            )

            report = await create_investigation_report(
                db,
                incident_id=incident.id,
                summary="Database connection failures were observed.",
                suspected_root_cause=(
                    "Possible database connection pool exhaustion."
                ),
                confidence=0.75,
                evidence=[
                    "Simulated logs show repeated connection timeouts.",
                    "Connection pool usage is reported as elevated.",
                ],
                recommended_next_steps=[
                    "Review connection pool configuration.",
                    "Inspect database connection metrics.",
                ],
            )

            reports = await get_reports_for_incident(
                db,
                incident.id,
            )

            assert len(reports) == 1
            assert reports[0].id == report.id
            assert reports[0].incident_id == incident.id

            print("\nInvestigation report created successfully")
            print("Report ID:", report.id)
            print("Incident ID:", incident.id)
            print("Confidence:", report.confidence)
            print("Investigation service test passed!")

    finally:
        await engine.dispose()
