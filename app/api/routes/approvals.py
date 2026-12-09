from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.routes.auth import get_current_user, require_roles
from app.database.session import get_db
from app.models.approval_schema import ApprovalDecision, ApprovalResponse
from app.models.user import User
from app.services.approval_service import (
    can_proceed,
    create_approval_record,
    decide_approval,
    get_approval_record,
)

router = APIRouter(prefix="/approvals", tags=["Approvals"])


@router.post(
    "/{report_id}/create",
    response_model=ApprovalResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_approval(
    report_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles("operator", "admin")),
):
    existing = await get_approval_record(db, report_id)

    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Approval record already exists",
        )

    try:
        approval = await create_approval_record(db, report_id)

        if approval is None:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Investigation report not found",
            )

        await db.commit()
        await db.refresh(approval)
        return approval

    except HTTPException:
        raise
    except Exception:
        await db.rollback()
        raise


@router.get(
    "/{report_id}",
    response_model=ApprovalResponse,
)
async def get_approval(
    report_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    approval = await get_approval_record(db, report_id)

    if approval is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Approval record not found",
        )

    return approval


@router.post(
    "/{report_id}/decision",
    response_model=ApprovalResponse,
)
async def submit_approval_decision(
    report_id: UUID,
    decision: ApprovalDecision,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    try:
        approval = await decide_approval(
            db,
            report_id=report_id,
            reviewer_id=current_user.id,
            decision=decision,
        )

        if approval is None:
            await db.rollback()

            existing = await get_approval_record(db, report_id)

            if existing is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Approval record not found",
                )

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Approval has already been decided",
            )

        await db.commit()
        await db.refresh(approval)
        return approval

    except HTTPException:
        raise
    except Exception:
        await db.rollback()
        raise


@router.get("/{report_id}/status")
async def get_approval_status(
    report_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    approval = await get_approval_record(db, report_id)

    if approval is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Approval record not found",
        )

    return {
        "report_id": str(report_id),
        "status": approval.status,
        "can_proceed": can_proceed(approval),
    }