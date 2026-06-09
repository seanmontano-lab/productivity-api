from fastapi import APIRouter, Header, Depends
from typing import Optional
from sqlalchemy.orm import Session
from felco_api.core.security import verify_token, get_user_from_db
from felco_api.core.database import get_db
from felco_api.services.dashboard_service import get_dashboard_summary_service, get_monthly_summary_service


router = APIRouter()


@router.get("/dashboard/summary")
def get_dashboard_summary(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    decoded = verify_token(authorization)
    user = get_user_from_db(db, decoded.get("email"))
    return get_dashboard_summary_service(db, user)


@router.get("/activities/monthly-summary")
def get_monthly_summary(year: int, authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    decoded = verify_token(authorization)
    user = get_user_from_db(db, decoded.get("email"))
    return get_monthly_summary_service(db, user["id"], year)