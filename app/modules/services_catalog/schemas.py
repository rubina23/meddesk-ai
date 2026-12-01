from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ServiceCreateRequest(BaseModel):
    code: str = Field(..., min_length=2, max_length=30)
    name: str = Field(..., min_length=2, max_length=150)
    department: str = Field(..., min_length=2, max_length=80)
    description: str = Field(..., min_length=5)
    price: float = Field(..., gt=0)
    turnaround_hours: int = Field(default=24, ge=1, le=240)


class ServiceUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    department: str | None = Field(default=None, min_length=2, max_length=80)
    description: str | None = Field(default=None, min_length=5)
    price: float | None = Field(default=None, gt=0)
    turnaround_hours: int | None = Field(default=None, ge=1, le=240)


class ServiceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    department: str
    description: str
    price: float
    turnaround_hours: int
    created_at: datetime
    