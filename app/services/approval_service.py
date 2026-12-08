
from datetime import datetime, timezone

from app.models.approval_schema import (
    ApprovalDecision,
    ApprovalRequest,
)


def create_pending_approval() -> ApprovalRequest:
    return ApprovalRequest(
        status="pending",
    )


def process_approval(
    decision: ApprovalDecision,
) -> ApprovalRequest:

    return ApprovalRequest(
        status=decision.decision,
        reviewer=decision.reviewer,
        comments=decision.comments,
        reviewed_at=decision.reviewed_at,
    )


def can_proceed(
    approval: ApprovalRequest,
) -> bool:

    return approval.status == "approved"
