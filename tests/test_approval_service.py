from app.models.approval_schema import ApprovalDecision
from app.services.approval_service import (
    create_pending_approval,
    process_approval,
    can_proceed,
)


def test_pending_approval():
    approval = create_pending_approval()

    assert approval.status == "pending"
    assert can_proceed(approval) is False


def test_approved_report():
    decision = ApprovalDecision(
        decision="approved",
        comments="Investigation findings reviewed.",
    )

    approval = process_approval(decision)

    assert approval.status == "approved"
    assert approval.comments == "Investigation findings reviewed."
    assert approval.reviewed_at is not None
    assert can_proceed(approval) is True


def test_rejected_report():
    decision = ApprovalDecision(
        decision="rejected",
        comments="Additional investigation required.",
    )

    approval = process_approval(decision)

    assert approval.status == "rejected"
    assert approval.comments == "Additional investigation required."
    assert approval.reviewed_at is not None
    assert can_proceed(approval) is False