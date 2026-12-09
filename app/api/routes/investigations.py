
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from app.agent.investigation import run_investigation
from app.api.routes.auth import require_roles
from app.database.session import get_db
from app.models.approval import Approval
from app.models.approval_schema import ApprovalResponse
from app.models.incident import Incident
from app.models.investigation import InvestigationReport
from app.models.investigation_api_schema import InvestigationRunRequest

router = APIRouter(
    prefix="/investigations",
    tags=["Investigations"],
)


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
)
async def start_investigation(
    request: InvestigationRunRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_roles("operator", "admin")),
):
    try:
        # Step 1: Verify the incident exists.
        incident_result = await db.execute(
            select(Incident).where(
                Incident.id == request.incident_id
            )
        )
        incident = incident_result.scalar_one_or_none()

        if incident is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Incident not found.",
            )

        # Step 2: Verify the requested service matches the incident.
        if incident.service_name != request.service_name:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Service name does not match the incident.",
            )

        # Step 3: Run the existing investigation agent.
        result = await run_in_threadpool(
            run_investigation,
            request.service_name,
            request.symptoms,
        )

        analysis = result["ai_analysis"]

        # Step 4: Create the persistent investigation report.
        report = InvestigationReport(
            incident_id=incident.id,
            summary=analysis["summary"],
            suspected_root_cause=analysis["suspected_root_cause"],
            confidence=analysis["confidence"],
            evidence=analysis["evidence"],
            recommended_next_steps=analysis[
                "recommended_next_steps"
            ],
        )

        db.add(report)

        # Generate the report ID before creating its approval.
        await db.flush()

        # Step 5: Create the persistent pending approval.
        approval = Approval(
            report_id=report.id,
            status="pending",
        )

        db.add(approval)

        # Step 6: Save both records in one transaction.
        await db.commit()

        await db.refresh(report)
        await db.refresh(approval)

        return {
            **result,
            "incident_id": str(incident.id),
            "report_id": str(report.id),
            "approval": ApprovalResponse.model_validate(
                approval
            ).model_dump(mode="json"),
            "can_proceed": False,
        }

    except HTTPException:
        await db.rollback()
        raise

    except ValueError as exc:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Investigation failed. Check application logs.",
        ) from exc
