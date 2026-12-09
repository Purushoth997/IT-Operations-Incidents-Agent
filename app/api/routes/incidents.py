
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.routes.auth import get_current_user, require_roles
from app.database.session import get_db
from app.models.schemas import (
    IncidentCreate,
    IncidentResponse,
    InvestigationReportResponse,
)
from app.models.user import User
from app.services.incident_service import (
    create_incident,
    get_incident,
    get_reports_for_incident,
)

router = APIRouter(prefix="/incidents", tags=["Incidents"])


@router.post(
    "/",
    response_model=IncidentResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("operator", "admin"))],
)
async def create_new_incident(
    incident_data: IncidentCreate,
    db: AsyncSession = Depends(get_db),
):
    return await create_incident(
        db,
        title=incident_data.title,
        description=incident_data.description,
        service_name=incident_data.service_name,
        severity=incident_data.severity,
    )


@router.get("/{incident_id}", response_model=IncidentResponse)
async def read_incident(
    incident_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    incident = await get_incident(db, incident_id)

    if incident is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found",
        )

    return incident


@router.get(
    "/{incident_id}/reports",
    response_model=list[InvestigationReportResponse],
)
async def read_incident_reports(
    incident_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    incident = await get_incident(db, incident_id)

    if incident is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found",
        )

    return await get_reports_for_incident(db, incident_id)
