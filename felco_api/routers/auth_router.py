from fastapi import APIRouter, Header, HTTPException, Depends
from typing import Optional
from sqlalchemy.orm import Session
from felco_api.core.security import verify_token
from felco_api.core.database import get_db
from felco_api.repositories.user_repository import (
    get_user_by_email,
    update_user_firebase_uid,
)

router = APIRouter()


@router.post("/auth/login")
def login(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    decoded = verify_token(authorization)
    email = decoded.get("email")
    firebase_uid = decoded.get("uid")

    if not email:
        raise HTTPException(status_code=400, detail="No email in token.")

    user = get_user_by_email(db, email)

    if not user["firebase_uid"]:
        update_user_firebase_uid(db, firebase_uid, email)
        db.commit()

    if not user["is_active"]:
        raise HTTPException(status_code=403, detail="Account deactivated.")

    return {
        "message": "Login successful",
        "user": {
            "id": str(user["id"]),
            "email": user["email"],
            "name": user["name"],
            "role": user["role"],
        },
    }
