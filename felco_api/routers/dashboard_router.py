from fastapi import APIRouter, Header
from typing import Optional
from felco_api.core.security import verify_token, get_user_from_db
from felco_api.core.database import get_db
from felco_api.services.dashboard_service import get_dashboard_summary_service, get_monthly_summary_service


router = APIRouter()


@router.get("/dashboard/summary")
def get_dashboard_summary(authorization: Optional[str] = Header(None)):
    decoded = verify_token(authorization)
    db = get_db()
    cursor = db.cursor(dictionary=True)
    user = get_user_from_db(cursor, decoded.get("email"))
    cursor.close()
    db.close()
    
    return get_dashboard_summary_service(user)


@router.get("/activities/monthly-summary")
def get_monthly_summary(year: int, authorization: Optional[str] = Header(None)):
    decoded = verify_token(authorization)
    db = get_db()
    cursor = db.cursor(dictionary=True)
    user = get_user_from_db(cursor, decoded.get("email"))
    cursor.close()
    db.close()
    
    return get_monthly_summary_service(user["id"], year)
