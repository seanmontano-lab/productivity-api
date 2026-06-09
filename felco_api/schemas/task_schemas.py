from pydantic import BaseModel, Field
from typing import Optional as Opt
from typing import List


class TaskBase(BaseModel):
    task_title: str = Field(..., max_length=255)


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    task_title: Opt[str] = Field(None, max_length=255)


class TaskResponse(TaskBase):
    id: int

    class Config:
        from_attributes = True


class TaskWithProjects(TaskResponse):
    projects: List['ProjectResponse'] = []


# Forward reference
from felco_api.schemas.project_schemas import ProjectResponse
TaskWithProjects.model_rebuild()
