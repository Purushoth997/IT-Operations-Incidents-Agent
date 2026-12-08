
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class IncidentCreate(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: str = Field(min_length=5)
    service_name: str = Field(min_length=2, max_length=100)
    severity: str = "medium"


class IncidentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    description: str
    service_name: str
    severity: str
    status: str
    created_at: datetime


class InvestigationReportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    incident_id: UUID
    summary: str
    suspected_root_cause: str
    confidence: float
    evidence: list
    recommended_next_steps: list
    created_at: datetime
