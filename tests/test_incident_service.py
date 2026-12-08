
import pytest

from app.database.session import AsyncSessionLocal
from app.services.incident_service import (
    create_incident,
    get_incident,
)


@pytest.mark.asyncio
async def test_incident_crud():
    async with AsyncSessionLocal() as db:

        incident = await create_incident(
            db,
            title="Payment API response delay",
            description=(
                "The simulated payment API is responding "
                "slower than expected."
            ),
            service_name="payment-api",
            severity="high",
        )

        print("\nIncident created successfully")
        print("Incident ID:", incident.id)
        print("Title:", incident.title)
        print("Service:", incident.service_name)
        print("Severity:", incident.severity)

        retrieved = await get_incident(db, incident.id)

        assert retrieved is not None
        assert retrieved.id == incident.id
        assert retrieved.title == "Payment API response delay"

        print("\nIncident retrieved successfully")
        print("Database CRUD test passed!")
