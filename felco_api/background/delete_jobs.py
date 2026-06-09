from datetime import datetime
from uuid import uuid4

# Global dictionary to track deletion status
delete_status = {}


def start_delete_task(user_email, ids):
    task_id = str(uuid4())
    progress = {
        "task_id": task_id,
        "status": "processing",
        "total": len(ids),
        "deleted": 0,
        "started_at": datetime.now(),
    }
    delete_status[task_id] = progress
    return task_id


def get_delete_progress(task_id):
    if task_id not in delete_status:
        return None

    progress = delete_status[task_id]
    elapsed = (datetime.now() - progress["started_at"]).total_seconds()

    return {
        "task_id": task_id,
        "status": progress["status"],
        "total": progress["total"],
        "deleted": progress["deleted"],
        "progress_percent": (
            int((progress["deleted"] / progress["total"]) * 100)
            if progress["total"] > 0
            else 0
        ),
        "elapsed_seconds": elapsed,
    }
