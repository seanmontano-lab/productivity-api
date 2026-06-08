from pydantic import BaseModel
from typing import Optional as Opt
from typing import List


class ActivityRequest(BaseModel):
    category_id: int
    project_id: int
    task_id: int
    is_planned: bool
    date: str
    planned_hours: float
    actual_hours: Opt[float] = None
    week_number: int
    project_om_id: Opt[int] = None
    project_devi_id: Opt[int] = None
    remarks: Opt[str] = None


class ActualHoursRequest(BaseModel):
    actual_hours: float


class BatchDeleteRequest(BaseModel):
    ids: List[int]
