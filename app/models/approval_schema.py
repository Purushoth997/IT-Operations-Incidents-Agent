
from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class ApprovalRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["pending", "approved", "rejected"] = "pending"

    reviewer: str | None = None

    comments: str | None = None

    reviewed_at: datetime | None = None


class ApprovalDecision(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decision: Literal["approved", "rejected"]

    reviewer: str = Field(min_length=2, max_length=100)

    comments: str | None = Field(default=None, max_length=1000)

    reviewed_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
