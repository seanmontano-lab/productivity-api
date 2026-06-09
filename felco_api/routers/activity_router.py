from fastapi import APIRouter, Header, HTTPException, Depends
from typing import Optional
from sqlalchemy.orm import Session
from felco_api.core.security import verify_token, get_user_from_db
from felco_api.core.database import get_db
from felco_api.services.activity_service import (
    add_activity_service, edit_activity_service, update_actual_hours_service,
    delete_activity_service, get_all_activities_service, insert_default_entries_service
)
from felco_api.models.activity_models import ActivityRequest, ActualHoursRequest
from felco_api.repositories.dashboard_repository import (
    get_categories, get_projects, get_tasks, get_project_om, get_project_devi
)
from datetime import datetime
from sqlalchemy import text


router = APIRouter()


@router.get("/activities")
def get_all_activities(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    decoded = verify_token(authorization)
    user = get_user_from_db(db, decoded.get("email"))
    return get_all_activities_service(db, user["id"])


@router.post("/activities/add")
def add_activity(body: ActivityRequest, authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    decoded = verify_token(authorization)
    user = get_user_from_db(db, decoded.get("email"))
    return add_activity_service(db, user["id"], body)


@router.put("/activities/{activity_id}")
def edit_activity(activity_id: int, body: ActivityRequest, authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    decoded = verify_token(authorization)
    user = get_user_from_db(db, decoded.get("email"))

    result = db.execute(
        text("SELECT id FROM pl_productivity_logs WHERE id = :id AND user_id = :user_id"),
        {"id": activity_id, "user_id": user["id"]}
    )
    if not result.fetchone():
        raise HTTPException(status_code=404, detail="Activity not found.")

    return edit_activity_service(db, user["id"], activity_id, body)


@router.patch("/activities/{activity_id}/actual-hours")
def update_actual_hours(
    activity_id: int,
    body: ActualHoursRequest,
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    decoded = verify_token(authorization)
    user = get_user_from_db(db, decoded.get("email"))

    result = db.execute(
        text("SELECT id FROM pl_productivity_logs WHERE id = :id AND user_id = :user_id"),
        {"id": activity_id, "user_id": user["id"]}
    )
    if not result.fetchone():
        raise HTTPException(status_code=404, detail="Activity not found.")

    return update_actual_hours_service(db, user["id"], activity_id, body.actual_hours)


@router.delete("/activities/{activity_id}")
def delete_activity(activity_id: int, authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    decoded = verify_token(authorization)
    user = get_user_from_db(db, decoded.get("email"))

    result = db.execute(
        text("SELECT id FROM pl_productivity_logs WHERE id = :id AND user_id = :user_id"),
        {"id": activity_id, "user_id": user["id"]}
    )
    if not result.fetchone():
        raise HTTPException(status_code=404, detail="Activity not found.")

    return delete_activity_service(db, user["id"], activity_id)


@router.post("/activities/insert-defaults")
def insert_default_entries(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    decoded = verify_token(authorization)
    user = get_user_from_db(db, decoded.get("email"))

    today = datetime.now().date()
    from felco_api.utils.date_utils import get_week_number
    week_num = get_week_number(today)

    return insert_default_entries_service(db, user["id"], today, week_num)


# DROPDOWNS
@router.get("/activities/categories")
def get_categories_route(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    verify_token(authorization)
    result = get_categories(db)
    return {"categories": result}


@router.get("/activities/projects")
def get_projects_route(category_id: int, authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    verify_token(authorization)
    result = get_projects(db, category_id)
    return {"projects": result}


@router.get("/activities/tasks")
def get_tasks_route(project_id: int, authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    verify_token(authorization)
    result = get_tasks(db, project_id)
    return {"tasks": result}


@router.get("/activities/project-om")
def get_project_om_route(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    verify_token(authorization)
    result = get_project_om(db)
    return {"project_om": result}


@router.get("/activities/project-devi")
def get_project_devi_route(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    verify_token(authorization)
    result = get_project_devi(db)
    return {"project_devi": result}