from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ApprovalRequest(BaseModel):
    """Internal pending approval representation for the agent."""

    model_config = ConfigDict(extra="forbid")

    status: Literal["pending", "approved", "rejected"] = "pending"
    reviewer: str | None = None
    comments: str | None = None
    reviewed_at: datetime | None = None


class ApprovalDecision(BaseModel):
    """Admin's approval decision request."""

    model_config = ConfigDict(extra="forbid")

    decision: Literal["approved", "rejected"]

    comments: str | None = Field(
        default=None,
        max_length=1000,
    )


class ApprovalResponse(BaseModel):
    """Persistent approval response from PostgreSQL."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    report_id: UUID
    status: Literal["pending", "approved", "rejected"]
    reviewer_id: UUID | None
    comments: str | None
    created_at: datetime
    reviewed_at: datetime | None