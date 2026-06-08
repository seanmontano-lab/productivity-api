from felco_api.repositories.activity_repository import batch_delete_activities
from felco_api.core.database import get_db


def process_delete_background(task_id, user_email, ids, delete_status):
    from datetime import datetime
    from felco_api.core.security import get_user_from_db
    
    progress = delete_status[task_id]
    
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)
        user = get_user_from_db(cursor, user_email)
        
        deleted = batch_delete_activities(cursor, user["id"], ids)
        db.commit()
        
        cursor.close()
        db.close()
        progress["status"] = "completed"
        progress["deleted"] = deleted
    
    except Exception as e:
        progress["status"] = "failed"
        progress["error"] = str(e)
