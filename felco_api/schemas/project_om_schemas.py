from pydantic import BaseModel, Field


class ProjectOMBase(BaseModel):
    project_om_title: str = Field(..., max_length=255)


class ProjectOMCreate(ProjectOMBase):
    pass


class ProjectOMUpdate(BaseModel):
    project_om_title: str = Field(None, max_length=255)


class ProjectOMResponse(ProjectOMBase):
    id: int

    class Config:
        from_attributes = True
