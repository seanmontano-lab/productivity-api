from fastapi import APIRouter, Header, HTTPException, BackgroundTasks
from typing import Optional
from felco_api.core.security import verify_token, get_user_from_db
from felco_api.core.database import get_db
from felco_api.services.export_service import (
    export_activities_csv_service, export_activities_pptx_service,
    export_weekly_pptx_service, export_weekly_csv_service,
    export_monthly_pptx_service, export_monthly_csv_service
)
from felco_api.services.delete_service import process_delete_background
from felco_api.background.delete_jobs import start_delete_task, get_delete_progress
from felco_api.models.activity_models import BatchDeleteRequest


router = APIRouter()


@router.get("/activities/export-activities-csv")
def export_activities_csv(authorization: Optional[str] = Header(None)):
    decoded = verify_token(authorization)
    db = get_db()
    cursor = db.cursor(dictionary=True)
    user = get_user_from_db(cursor, decoded.get("email"))
    cursor.close()
    db.close()
    
    return export_activities_csv_service(user["id"])


@router.get("/activities/export-activities-pptx")
def export_activities_pptx(authorization: Optional[str] = Header(None)):
    try:
        decoded = verify_token(authorization)
        db = get_db()
        cursor = db.cursor(dictionary=True)
        user = get_user_from_db(cursor, decoded.get("email"))
        cursor.close()
        db.close()
        
        return export_activities_pptx_service(user["id"], user["name"])
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/activities/export-pptx")
def export_pptx(
    week_number: int,
    authorization: Optional[str] = Header(None)
):
    try:
        decoded = verify_token(authorization)
        db = get_db()
        cursor = db.cursor(dictionary=True)
        user = get_user_from_db(cursor, decoded.get("email"))
        cursor.close()
        db.close()
        
        return export_weekly_pptx_service(user["id"], user["name"], week_number)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/activities/export-csv")
def export_csv(week_number: int, authorization: Optional[str] = Header(None)):
    decoded = verify_token(authorization)
    db = get_db()
    cursor = db.cursor(dictionary=True)
    user = get_user_from_db(cursor, decoded.get("email"))
    cursor.close()
    db.close()
    
    return export_weekly_csv_service(user["id"], week_number)


@router.get("/activities/export-monthly-pptx")
def export_monthly_pptx(
    year: int,
    authorization: Optional[str] = Header(None)
):
    try:
        decoded = verify_token(authorization)
        db = get_db()
        cursor = db.cursor(dictionary=True)
        user = get_user_from_db(cursor, decoded.get("email"))
        cursor.close()
        db.close()
        
        return export_monthly_pptx_service(user["id"], user["name"], year)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/activities/export-monthly-csv")
def export_monthly_csv(
    year: int,
    authorization: Optional[str] = Header(None)
):
    decoded = verify_token(authorization)
    db = get_db()
    cursor = db.cursor(dictionary=True)
    user = get_user_from_db(cursor, decoded.get("email"))
    cursor.close()
    db.close()
    
    return export_monthly_csv_service(user["id"], year)


@router.post("/batch-delete")
async def batch_delete_activities(
    req: BatchDeleteRequest,
    authorization: Optional[str] = Header(None),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """Start background deletion and return immediately."""
    from felco_api.background.delete_jobs import delete_status
    
    decoded = verify_token(authorization)
    user_email = decoded.get("email")
    
    if not req.ids:
        return {"message": "No IDs provided"}
    
    task_id = start_delete_task(user_email, req.ids)
    
    # Add background task
    background_tasks.add_task(
        process_delete_background,
        task_id=task_id,
        user_email=user_email,
        ids=req.ids,
        delete_status=delete_status
    )
    
    return {
        "task_id": task_id,
        "status": "queued",
        "message": "Deletion started. Check /delete-status/{task_id} for progress"
    }


@router.get("/delete-status/{task_id}")
async def get_delete_status(
    task_id: str,
    authorization: Optional[str] = Header(None)
):
    """Check deletion progress."""
    verify_token(authorization)
    
    progress = get_delete_progress(task_id)
    if not progress:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return progress
