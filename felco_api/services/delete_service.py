from sqlalchemy.orm import Session
from felco_api.repositories.activity_repository import batch_delete_activities
from felco_api.core.security import get_user_from_db


def process_delete_background(task_id, user_email, ids, delete_status):
    from felco_api.core.database import SessionLocal

    progress = delete_status[task_id]

    try:
        db = SessionLocal()
        user = get_user_from_db(db, user_email)

        deleted = batch_delete_activities(db, user["id"], ids)
        db.commit()

        db.close()
        progress["status"] = "completed"
        progress["deleted"] = deleted

    except Exception as e:
        progress["status"] = "failed"
        progress["error"] = str(e)