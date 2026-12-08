
from pydantic import BaseModel, Field, ConfigDict


class InvestigationEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid")

    evidence_id: str = Field(min_length=1)


class InvestigationResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    summary: str = Field(min_length=10)

    suspected_root_cause: str = Field(min_length=10)

    confidence: float = Field(ge=0.0, le=1.0)

    evidence: list[InvestigationEvidence] = Field(min_length=1)

    recommended_next_steps: list[str] = Field(min_length=1)
