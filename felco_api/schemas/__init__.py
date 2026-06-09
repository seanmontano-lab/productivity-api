from felco_api.schemas.activity_schemas import (
    ActivityRequest,
    ActivityResponse,
    ActivityUpdateRequest,
    ActualHoursRequest,
    BatchDeleteRequest
)
from felco_api.schemas.user_schemas import (
    UserBase,
    UserCreate,
    UserUpdate,
    UserResponse,
    UserAuthResponse
)
from felco_api.schemas.category_schemas import (
    CategoryBase,
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse,
    CategoryWithProjects
)
from felco_api.schemas.project_schemas import (
    ProjectBase,
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    ProjectWithTasks,
    ProjectWithCategory
)
from felco_api.schemas.task_schemas import (
    TaskBase,
    TaskCreate,
    TaskUpdate,
    TaskResponse,
    TaskWithProjects
)
from felco_api.schemas.project_om_schemas import (
    ProjectOMBase,
    ProjectOMCreate,
    ProjectOMUpdate,
    ProjectOMResponse
)
from felco_api.schemas.project_devi_schemas import (
    ProjectDeviBase,
    ProjectDeviCreate,
    ProjectDeviUpdate,
    ProjectDeviResponse
)

__all__ = [
    # Activity schemas
    "ActivityRequest",
    "ActivityResponse",
    "ActivityUpdateRequest",
    "ActualHoursRequest",
    "BatchDeleteRequest",
    # User schemas
    "UserBase",
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "UserAuthResponse",
    # Category schemas
    "CategoryBase",
    "CategoryCreate",
    "CategoryUpdate",
    "CategoryResponse",
    "CategoryWithProjects",
    # Project schemas
    "ProjectBase",
    "ProjectCreate",
    "ProjectUpdate",
    "ProjectResponse",
    "ProjectWithTasks",
    "ProjectWithCategory",
    # Task schemas
    "TaskBase",
    "TaskCreate",
    "TaskUpdate",
    "TaskResponse",
    "TaskWithProjects",
    # Project OM schemas
    "ProjectOMBase",
    "ProjectOMCreate",
    "ProjectOMUpdate",
    "ProjectOMResponse",
    # Project Devi schemas
    "ProjectDeviBase",
    "ProjectDeviCreate",
    "ProjectDeviUpdate",
    "ProjectDeviResponse",
]
