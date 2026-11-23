from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class AppointmentCreateRequest(BaseModel):
    patient_name: str = Field(..., min_length=2, max_length=120)
    phone: str = Field(..., min_length=6, max_length=30)
    service_id: int = Field(..., gt=0)
    scheduled_for: datetime
    status: Literal["scheduled", "completed", "cancelled"] = "scheduled"
    notes: str | None = Field(default=None, max_length=500)


class AppointmentUpdateRequest(BaseModel):
    scheduled_for: datetime | None = None
    status: Literal["scheduled", "completed", "cancelled"] | None = None
    notes: str | None = Field(default=None, max_length=500)


class AppointmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_name: str
    phone: str
    service_id: int
    scheduled_for: datetime
    status: str
    notes: str | None
    created_at: datetime