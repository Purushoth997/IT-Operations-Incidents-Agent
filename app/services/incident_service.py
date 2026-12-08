
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.incident import Incident
from app.models.investigation import InvestigationReport


async def create_incident(
    db: AsyncSession,
    *,
    title: str,
    description: str,
    service_name: str,
    severity: str = "medium",
) -> Incident:
    """Create and save a new incident."""
    incident = Incident(
        title=title,
        description=description,
        service_name=service_name,
        severity=severity,
    )

    db.add(incident)
    await db.commit()
    await db.refresh(incident)

    return incident


async def get_incident(
    db: AsyncSession,
    incident_id: UUID,
) -> Incident | None:
    """Retrieve an incident by its ID."""
    result = await db.execute(
        select(Incident).where(Incident.id == incident_id)
    )
    return result.scalar_one_or_none()


async def create_investigation_report(
    db: AsyncSession,
    *,
    incident_id: UUID,
    summary: str,
    suspected_root_cause: str,
    confidence: float,
    evidence: list,
    recommended_next_steps: list,
) -> InvestigationReport:
    """Save an investigation report for an incident."""
    report = InvestigationReport(
        incident_id=incident_id,
        summary=summary,
        suspected_root_cause=suspected_root_cause,
        confidence=confidence,
        evidence=evidence,
        recommended_next_steps=recommended_next_steps,
    )

    db.add(report)
    await db.commit()
    await db.refresh(report)

    return report


async def get_reports_for_incident(
    db: AsyncSession,
    incident_id: UUID,
) -> list[InvestigationReport]:
    """Retrieve all reports belonging to an incident."""
    result = await db.execute(
        select(InvestigationReport)
        .where(InvestigationReport.incident_id == incident_id)
        .order_by(InvestigationReport.created_at.desc())
    )
    return list(result.scalars().all())
