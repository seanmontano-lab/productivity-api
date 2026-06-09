from sqlalchemy.orm import Session
from felco_api.repositories.activity_repository import (
    get_all_activities, get_activity_by_id, create_activity, update_activity,
    update_actual_hours, delete_activity
)
from felco_api.utils.formatter import format_activity
from felco_api.models.activity_models import ActivityRequest


def add_activity_service(db: Session, user_id, body: ActivityRequest):
    new_id = create_activity(
        db, user_id, body.category_id, body.project_id, body.task_id,
        body.is_planned, body.date, body.planned_hours, body.actual_hours,
        body.week_number, body.project_om_id, body.project_devi_id, body.remarks
    )
    db.commit()

    new_activity = get_activity_by_id(db, new_id)
    return {"message": "Activity added successfully.", "activity": format_activity(new_activity)}


def edit_activity_service(db: Session, user_id, activity_id, body: ActivityRequest):
    update_activity(
        db, activity_id, user_id, body.category_id, body.project_id, body.task_id,
        body.is_planned, body.date, body.planned_hours, body.actual_hours,
        body.week_number, body.project_om_id, body.project_devi_id, body.remarks
    )
    db.commit()

    updated = get_activity_by_id(db, activity_id)
    return {"message": "Activity updated successfully.", "activity": format_activity(updated)}


def update_actual_hours_service(db: Session, user_id, activity_id, actual_hours):
    update_actual_hours(db, activity_id, user_id, actual_hours)
    db.commit()

    updated = get_activity_by_id(db, activity_id)
    return {"message": "Actual hours updated.", "activity": format_activity(updated)}


def delete_activity_service(db: Session, user_id, activity_id):
    delete_activity(db, activity_id, user_id)
    db.commit()
    return {"message": "Activity deleted successfully."}


def get_all_activities_service(db: Session, user_id):
    activities = get_all_activities(db, user_id)
    return {"activities": [format_activity(a) for a in activities]}


def insert_default_entries_service(db: Session, user_id, today, week_num):
    from felco_api.constants.defaults import DEFAULT_ENTRIES
    from felco_api.repositories.dashboard_repository import get_categories, get_all_projects, get_all_tasks
    from sqlalchemy import text

    # Pre-load lookups
    cats = {r['category_title'].strip().lower(): r['id'] for r in get_categories(db)}

    projs = get_all_projects(db)

    tasks = get_all_tasks(db)
    task_map = {r['task_title'].strip().lower(): r['id'] for r in tasks}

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

        db.execute(
            text("""
                INSERT INTO pl_productivity_logs
                (user_id, category_id, project_id, task_id, is_planned, date,
                 planned_hours, actual_hours, week_number, remarks, created_at)
                VALUES (:user_id, :cat_id, :proj_id, :task_id, :is_planned, :date,
                        :planned_hours, :actual_hours, :week_number, :remarks, :created_at)
            """),
            {
                "user_id": user_id, "cat_id": cat_id, "proj_id": proj_id, "task_id": task_id,
                "is_planned": True, "date": today, "planned_hours": entry["planned_hours"],
                "actual_hours": None, "week_number": week_num,
                "remarks": entry.get("remarks", None), "created_at": today
            }
        )
        inserted += 1

    db.commit()
    return {"message": f"Inserted {inserted} default entries.", "inserted": inserted}