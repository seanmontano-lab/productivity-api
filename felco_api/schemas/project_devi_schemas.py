from pydantic import BaseModel, Field


class ProjectDeviBase(BaseModel):
    project_devi_title: str = Field(..., max_length=255)


class ProjectDeviCreate(ProjectDeviBase):
    pass


class ProjectDeviUpdate(BaseModel):
    project_devi_title: str = Field(None, max_length=255)


class ProjectDeviResponse(ProjectDeviBase):
    id: int

    class Config:
        from_attributes = True
