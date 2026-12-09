from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class InvestigationRunRequest(BaseModel):
    incident_id: UUID

    service_name: Literal[
        "payment-api",
        "database-service",
    ]

    symptoms: list[str] = Field(
        min_length=1,
        max_length=10,
    )

    @field_validator("symptoms")
    @classmethod
    def validate_symptoms(cls, values: list[str]) -> list[str]:
        cleaned = [value.strip() for value in values]

        if any(not value for value in cleaned):
            raise ValueError("Symptoms cannot be empty.")

        if any(len(value) > 300 for value in cleaned):
            raise ValueError(
                "Each symptom must be 300 characters or fewer."
            )

        return cleaned