from fastapi import APIRouter, Header, HTTPException
from typing import Optional
from felco_api.core.security import verify_token
from felco_api.core.database import get_db
from felco_api.repositories.user_repository import get_user_by_email, update_user_firebase_uid


router = APIRouter()


@router.post("/auth/login")
def login(authorization: Optional[str] = Header(None)):
    decoded = verify_token(authorization)
    email = decoded.get("email")
    firebase_uid = decoded.get("uid")
    
    if not email:
        raise HTTPException(status_code=400, detail="No email in token.")
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    user = get_user_by_email(cursor, email)
    
    if not user["firebase_uid"]:
        update_user_firebase_uid(cursor, firebase_uid, email)
        db.commit()
    
    cursor.close()
    db.close()
    
    if not user["is_active"]:
        raise HTTPException(status_code=403, detail="Account deactivated.")
    
    return {
        "message": "Login successful",
        "user": {
            "id": str(user["id"]),
            "email": user["email"],
            "name": user["name"],
            "role": user["role"],
        }
    }
