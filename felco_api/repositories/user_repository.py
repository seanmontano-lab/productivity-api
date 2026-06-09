from sqlalchemy import text
from sqlalchemy.orm import Session


def get_user_by_email(db: Session, email: str):
    result = db.execute(
        text("SELECT * FROM pl_users WHERE email = :email AND is_active = TRUE"),
        {"email": email}
    )
    row = result.mappings().fetchone()
    return dict(row) if row else None


def update_user_firebase_uid(db: Session, firebase_uid: str, email: str):
    db.execute(
        text("UPDATE pl_users SET firebase_uid = :firebase_uid WHERE email = :email"),
        {"firebase_uid": firebase_uid, "email": email}
    )