from fastapi import HTTPException, Header
from typing import Optional
from firebase_admin import auth


def verify_token(authorization: Optional[str]):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing token.")
    id_token = authorization.split("Bearer ")[1]
    try:
        return auth.verify_id_token(id_token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token.")


def get_user_from_db(cursor, email: str):
    cursor.execute(
        "SELECT * FROM pl_users WHERE email = %s AND is_active = TRUE",
        (email,)
    )
    user = cursor.fetchone()
    if not user:
        raise HTTPException(
            status_code=403,
            detail="Access denied. Contact your administrator."
        )
    return user
