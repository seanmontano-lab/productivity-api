from fastapi import HTTPException
from typing import Optional
from firebase_admin import auth
from sqlalchemy.orm import Session
from sqlalchemy import text


def verify_token(authorization: Optional[str]):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing token.")
    id_token = authorization.split("Bearer ")[1]
    try:
        return auth.verify_id_token(id_token)
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))


def get_user_from_db(db: Session, email: str):
    result = db.execute(
        text("SELECT * FROM pl_users WHERE email = :email AND is_active = TRUE"),
        {"email": email},
    )
    user = result.mappings().fetchone()
    if not user:
        raise HTTPException(
            status_code=403, detail="Access denied. Contact your administrator."
        )
    return dict(user)
