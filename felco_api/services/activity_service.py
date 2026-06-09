from felco_api.repositories.activity_repository import (
    get_all_activities, get_activity_by_id, create_activity, update_activity,
    update_actual_hours, delete_activity
)
from felco_api.utils.formatter import format_activity
from felco_api.schemas import ActivityRequest
from felco_api.core.database import get_db


def add_activity_service(user_id, body: ActivityRequest):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    new_id = create_activity(
        cursor, user_id, body.category_id, body.project_id, body.task_id,
        body.is_planned, body.date, body.planned_hours, body.actual_hours,
        body.week_number, body.project_om_id, body.project_devi_id, body.remarks
    )
    db.commit()
    
    new_activity = get_activity_by_id(cursor, new_id, user_id)
    cursor.close()
    db.close()
    
    return {"message": "Activity added successfully.", "activity": format_activity(new_activity)}


def edit_activity_service(user_id, activity_id, body: ActivityRequest):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    update_activity(
        cursor, activity_id, user_id, body.category_id, body.project_id, body.task_id,
        body.is_planned, body.date, body.planned_hours, body.actual_hours,
        body.week_number, body.project_om_id, body.project_devi_id, body.remarks
    )
    db.commit()
    
    updated = get_activity_by_id(cursor, activity_id, user_id)
    cursor.close()
    db.close()
    
    return {"message": "Activity updated successfully.", "activity": format_activity(updated)}


def update_actual_hours_service(user_id, activity_id, actual_hours):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    update_actual_hours(cursor, activity_id, user_id, actual_hours)
    db.commit()
    
    updated = get_activity_by_id(cursor, activity_id, user_id)
    cursor.close()
    db.close()
    
    return {"message": "Actual hours updated.", "activity": format_activity(updated)}


def delete_activity_service(user_id, activity_id):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    delete_activity(cursor, activity_id, user_id)
    db.commit()
    
    cursor.close()
    db.close()
    
    return {"message": "Activity deleted successfully."}


def get_all_activities_service(user_id):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    activities = get_all_activities(cursor, user_id)
    cursor.close()
    db.close()
    
    return {"activities": [format_activity(a) for a in activities]}


def insert_default_entries_service(user_id, today, week_num):
    from felco_api.constants.defaults import DEFAULT_ENTRIES
    from felco_api.repositories.dashboard_repository import get_categories, get_all_projects, get_all_tasks
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    # Pre-load lookups
    cursor.execute("SELECT id, category_title FROM pl_categories")
    cats = {r['category_title'].strip().lower(): r['id'] for r in cursor.fetchall()}
    
    cursor.execute("SELECT id, project_title, category_id FROM pl_projects")
    projs = cursor.fetchall()
    
    cursor.execute("SELECT id, task_title FROM pl_tasks")
    task_map = {r['task_title'].strip().lower(): r['id'] for r in cursor.fetchall()}
    
    inserted = 0
    for entry in DEFAULT_ENTRIES:
        cat_id = cats.get(entry["category"].lower())
        if not cat_id:
            continue
        
        proj_id = None
        for p in projs:
            if (p['project_title'].strip().lower() == entry["project"].lower() and
                p['category_id'] == cat_id):
                proj_id = p['id']
                break
        if not proj_id:
            continue
        
        task_id = task_map.get(entry["task"].lower())
        if not task_id:
            # Fuzzy match
            for k, v in task_map.items():
                if entry["task"].lower() in k or k in entry["task"].lower():
                    task_id = v
                    break
        if not task_id:
            continue
        
        cursor.execute(
            """
            INSERT INTO pl_productivity_logs
            (user_id, category_id, project_id, task_id, is_planned, date,
             planned_hours, actual_hours, week_number, remarks, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (user_id, cat_id, proj_id, task_id, True, today, entry["planned_hours"],
             None, week_num, entry.get("remarks", None), today)
        )
        inserted += 1
    
    db.commit()
    cursor.close()
    db.close()
    
    return {"message": f"Inserted {inserted} default entries.", "inserted": inserted}
