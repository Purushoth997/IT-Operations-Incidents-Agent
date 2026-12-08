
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

    print("Pending approval correctly blocks progression!")


def test_approved_report():

    decision = ApprovalDecision(
        decision="approved",
        reviewer="Incident Reviewer",
        comments="Investigation findings reviewed.",
    )

    approval = process_approval(decision)

    assert approval.status == "approved"
    assert can_proceed(approval) is True

    print("Approved report can proceed!")


def test_rejected_report():

    decision = ApprovalDecision(
        decision="rejected",
        reviewer="Incident Reviewer",
        comments="Additional investigation required.",
    )

    approval = process_approval(decision)

    assert approval.status == "rejected"
    assert can_proceed(approval) is False

    print("Rejected report correctly blocked!")


if __name__ == "__main__":
    test_pending_approval()
    test_approved_report()
    test_rejected_report()
