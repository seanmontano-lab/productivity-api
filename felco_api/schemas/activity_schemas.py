from pydantic import BaseModel, Field
from typing import Optional as Opt
from datetime import date, datetime


class ActivityRequest(BaseModel):
    category_id: int
    project_id: int
    task_id: int
    is_planned: bool
    date: date
    planned_hours: float = Field(..., ge=0)
    actual_hours: Opt[float] = Field(None, ge=0)
    week_number: int = Field(..., ge=1, le=53)
    project_om_id: Opt[int] = None
    project_devi_id: Opt[int] = None
    remarks: Opt[str] = Field(None, max_length=1000)

    class Config:
        json_schema_extra = {
            "example": {
                "category_id": 1,
                "project_id": 1,
                "task_id": 1,
                "is_planned": True,
                "date": "2026-06-09",
                "planned_hours": 8.0,
                "actual_hours": 7.5,
                "week_number": 23,
                "project_om_id": 1,
                "project_devi_id": 1,
                "remarks": "Completed task ahead of schedule"
            }
        }


class ActivityResponse(BaseModel):
    id: int
    user_id: int
    category_id: int
    project_id: int
    task_id: int
    is_planned: bool
    date: date
    planned_hours: float
    actual_hours: Opt[float]
    week_number: int
    project_om_id: Opt[int]
    project_devi_id: Opt[int]
    remarks: Opt[str]
    created_at: datetime

    class Config:
        from_attributes = True


class ActualHoursRequest(BaseModel):
    actual_hours: float = Field(..., ge=0)


class ActivityUpdateRequest(BaseModel):
    category_id: Opt[int] = None
    project_id: Opt[int] = None
    task_id: Opt[int] = None
    is_planned: Opt[bool] = None
    date: Opt[date] = None
    planned_hours: Opt[float] = Field(None, ge=0)
    actual_hours: Opt[float] = Field(None, ge=0)
    week_number: Opt[int] = Field(None, ge=1, le=53)
    project_om_id: Opt[int] = None
    project_devi_id: Opt[int] = None
    remarks: Opt[str] = Field(None, max_length=1000)


class BatchDeleteRequest(BaseModel):
    ids: list[int]
