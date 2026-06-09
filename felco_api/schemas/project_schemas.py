from pydantic import BaseModel, Field
from typing import Optional as Opt
from typing import List


class ProjectBase(BaseModel):
    project_title: str = Field(..., max_length=255)
    category_id: int


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    project_title: Opt[str] = Field(None, max_length=255)
    category_id: Opt[int] = None


class ProjectResponse(ProjectBase):
    id: int

    class Config:
        from_attributes = True


class ProjectWithTasks(ProjectResponse):
    tasks: List['TaskResponse'] = []


class ProjectWithCategory(ProjectResponse):
    category: 'CategoryResponse'


# Forward references
from felco_api.schemas.task_schemas import TaskResponse
from felco_api.schemas.category_schemas import CategoryResponse
ProjectWithTasks.model_rebuild()
ProjectWithCategory.model_rebuild()
