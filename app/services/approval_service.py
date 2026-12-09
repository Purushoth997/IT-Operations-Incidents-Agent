from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.approval import Approval
from app.models.approval_schema import (
    ApprovalDecision,
    ApprovalRequest,
)
from app.models.investigation import InvestigationReport


def create_pending_approval() -> ApprovalRequest:
    """Create the agent's internal pending approval state."""
    return ApprovalRequest(status="pending")


def process_approval(
    decision: ApprovalDecision,
) -> ApprovalRequest:
    """Process an internal approval decision."""
    return ApprovalRequest(
        status=decision.decision,
        comments=decision.comments,
        reviewed_at=datetime.now(timezone.utc),
    )


def can_proceed(approval: Approval | ApprovalRequest) -> bool:
    """Allow progression only after approval."""
    return approval.status == "approved"


async def create_approval_record(
    db: AsyncSession,
    report_id: UUID,
) -> Approval | None:
    """Create an approval only when its report exists."""

    report_result = await db.execute(
        select(InvestigationReport).where(
            InvestigationReport.id == report_id
        )
    )

    report = report_result.scalar_one_or_none()

    if report is None:
        return None

    approval = Approval(
        report_id=report_id,
        status="pending",
    )

    db.add(approval)
    await db.flush()
    await db.refresh(approval)

    return approval


async def get_approval_record(
    db: AsyncSession,
    report_id: UUID,
) -> Approval | None:
    """Retrieve approval by investigation report ID."""

    result = await db.execute(
        select(Approval).where(
            Approval.report_id == report_id
        )
    )

    return result.scalar_one_or_none()


async def decide_approval(
    db: AsyncSession,
    *,
    report_id: UUID,
    reviewer_id: UUID,
    decision: ApprovalDecision,
) -> Approval | None:
    """Persist an admin decision against a pending approval."""

    result = await db.execute(
        select(Approval)
        .where(
            Approval.report_id == report_id,
            Approval.status == "pending",
        )
        .with_for_update()
    )

    approval = result.scalar_one_or_none()

    if approval is None:
        return None

    approval.status = decision.decision
    approval.reviewer_id = reviewer_id
    approval.comments = decision.comments
    approval.reviewed_at = datetime.now(timezone.utc)

    await db.flush()
    await db.refresh(approval)

    return approval