
from fastapi import APIRouter, HTTPException, status

from app.models.approval_schema import (
    ApprovalDecision,
    ApprovalRequest,
)
from app.services.approval_service import (
    create_pending_approval,
    process_approval,
    can_proceed,
)

router = APIRouter(prefix="/approvals", tags=["Approvals"])

# Temporary in-memory storage.
# PostgreSQL persistence will be implemented later.
approval_records: dict[str, ApprovalRequest] = {}


@router.post(
    "/{report_id}/create",
    response_model=ApprovalRequest,
    status_code=status.HTTP_201_CREATED,
)
async def create_approval(report_id: str):

    if report_id in approval_records:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Approval record already exists",
        )

    approval = create_pending_approval()
    approval_records[report_id] = approval

    return approval


@router.get(
    "/{report_id}",
    response_model=ApprovalRequest,
)
async def get_approval(report_id: str):

    approval = approval_records.get(report_id)

    if approval is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Approval record not found",
        )

    return approval


@router.post(
    "/{report_id}/decision",
    response_model=ApprovalRequest,
)
async def submit_approval_decision(
    report_id: str,
    decision: ApprovalDecision,
):

    existing = approval_records.get(report_id)

    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Approval record not found",
        )

    if existing.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Approval has already been decided",
        )

    approval = process_approval(decision)
    approval_records[report_id] = approval

    return approval


@router.get("/{report_id}/status")
async def get_approval_status(report_id: str):

    approval = approval_records.get(report_id)

    if approval is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Approval record not found",
        )

    return {
        "report_id": report_id,
        "status": approval.status,
        "can_proceed": can_proceed(approval),
    }
