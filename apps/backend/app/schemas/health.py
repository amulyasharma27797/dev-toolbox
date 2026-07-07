from typing import Literal

from pydantic import BaseModel, Field


class HealthData(BaseModel):
    status: str = Field(description="Service status", examples=["ok"])


class HealthSuccessEnvelope(BaseModel):
    success: Literal[True] = True
    data: HealthData
    error: None = None
    meta: None = None
