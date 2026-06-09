from pydantic import BaseModel, Field
from typing import Optional as Opt
from typing import List


class CategoryBase(BaseModel):
    category_title: str = Field(..., max_length=255)


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    category_title: Opt[str] = Field(None, max_length=255)


class CategoryResponse(CategoryBase):
    id: int

    class Config:
        from_attributes = True


class CategoryWithProjects(CategoryResponse):
    projects: List['ProjectResponse'] = []


# Forward references for circular imports
from felco_api.schemas.project_schemas import ProjectResponse
CategoryWithProjects.model_rebuild()
