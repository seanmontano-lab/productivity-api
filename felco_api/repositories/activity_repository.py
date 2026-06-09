from sqlalchemy import text
from sqlalchemy.orm import Session
from felco_api.constants.queries import ACTIVITY_QUERY


def get_all_activities(db: Session, user_id):
    result = db.execute(
        text(ACTIVITY_QUERY + " WHERE pl.user_id = :user_id ORDER BY pl.date DESC, pl.created_at DESC"),
        {"user_id": user_id}
    )
    return [dict(row) for row in result.mappings().fetchall()]


def get_activity_by_id(db: Session, activity_id):
    result = db.execute(
        text(ACTIVITY_QUERY + " WHERE pl.id = :id"),
        {"id": activity_id}
    )
    row = result.mappings().fetchone()
    return dict(row) if row else None


def get_activities_by_week(db: Session, user_id, week_number):
    result = db.execute(
        text(ACTIVITY_QUERY + " WHERE pl.user_id = :user_id AND pl.week_number = :week_number ORDER BY pl.date"),
        {"user_id": user_id, "week_number": week_number}
    )
    return [dict(row) for row in result.mappings().fetchall()]


def create_activity(db: Session, user_id, category_id, project_id, task_id, is_planned, date,
                    planned_hours, actual_hours, week_number, project_om_id, project_devi_id, remarks):
    db.execute(
        text("""
        INSERT INTO pl_productivity_logs
          (user_id, category_id, project_id, task_id,
           is_planned, date, planned_hours, actual_hours,
           week_number, project_om_id, project_devi_id, remarks)
        VALUES (:user_id, :category_id, :project_id, :task_id,
                :is_planned, :date, :planned_hours, :actual_hours,
                :week_number, :project_om_id, :project_devi_id, :remarks)
        """),
        {
            "user_id": user_id, "category_id": category_id, "project_id": project_id,
            "task_id": task_id, "is_planned": is_planned, "date": date,
            "planned_hours": planned_hours, "actual_hours": actual_hours,
            "week_number": week_number, "project_om_id": project_om_id,
            "project_devi_id": project_devi_id, "remarks": remarks
        }
    )
    result = db.execute(text("SELECT LAST_INSERT_ID() as id"))
    return result.mappings().fetchone()["id"]


def update_activity(db: Session, activity_id, user_id, category_id, project_id, task_id, is_planned,
                    date, planned_hours, actual_hours, week_number, project_om_id, project_devi_id, remarks):
    db.execute(
        text("""
        UPDATE pl_productivity_logs SET
          category_id=:category_id, project_id=:project_id, task_id=:task_id,
          is_planned=:is_planned, date=:date, planned_hours=:planned_hours,
          actual_hours=:actual_hours, week_number=:week_number,
          project_om_id=:project_om_id, project_devi_id=:project_devi_id, remarks=:remarks
        WHERE id=:activity_id AND user_id=:user_id
        """),
        {
            "category_id": category_id, "project_id": project_id, "task_id": task_id,
            "is_planned": is_planned, "date": date, "planned_hours": planned_hours,
            "actual_hours": actual_hours, "week_number": week_number,
            "project_om_id": project_om_id, "project_devi_id": project_devi_id,
            "remarks": remarks, "activity_id": activity_id, "user_id": user_id
        }
    )


def update_actual_hours(db: Session, activity_id, user_id, actual_hours):
    db.execute(
        text("UPDATE pl_productivity_logs SET actual_hours = :actual_hours WHERE id = :id AND user_id = :user_id"),
        {"actual_hours": actual_hours, "id": activity_id, "user_id": user_id}
    )


def delete_activity(db: Session, activity_id, user_id):
    db.execute(
        text("DELETE FROM pl_productivity_logs WHERE id = :id AND user_id = :user_id"),
        {"id": activity_id, "user_id": user_id}
    )


def batch_delete_activities(db: Session, user_id, ids):
    batch_size = 100
    deleted = 0
    for i in range(0, len(ids), batch_size):
        batch_ids = ids[i:i + batch_size]
        placeholders = ", ".join(f":id_{j}" for j in range(len(batch_ids)))
        params = {f"id_{j}": bid for j, bid in enumerate(batch_ids)}
        params["user_id"] = user_id
        result = db.execute(
            text(f"DELETE FROM pl_productivity_logs WHERE user_id = :user_id AND id IN ({placeholders})"),
            params
        )
        deleted += result.rowcount
    return deleted


def get_activity_count_today(db: Session, user_id, date):
    result = db.execute(
        text("SELECT COUNT(*) as count FROM pl_productivity_logs WHERE user_id = :user_id AND date = :date"),
        {"user_id": user_id, "date": date}
    )
    return result.mappings().fetchone()["count"]


def get_activity_count_week(db: Session, user_id, week_number, year):
    result = db.execute(
        text("""
            SELECT COUNT(*) as count FROM pl_productivity_logs
            WHERE user_id = :user_id AND week_number = :week_number AND YEAR(date) = :year
        """),
        {"user_id": user_id, "week_number": week_number, "year": year}
    )
    return result.mappings().fetchone()["count"]


def get_total_hours_week(db: Session, user_id, week_number, year):
    result = db.execute(
        text("""
            SELECT COALESCE(SUM(actual_hours), 0) as total
            FROM pl_productivity_logs
            WHERE user_id = :user_id AND week_number = :week_number AND YEAR(date) = :year
        """),
        {"user_id": user_id, "week_number": week_number, "year": year}
    )
    return float(result.mappings().fetchone()["total"])


def get_most_productive_day_week(db: Session, user_id, week_number, year):
    result = db.execute(
        text("""
            SELECT DAYNAME(date) as day_name, SUM(actual_hours) as total_hours
            FROM pl_productivity_logs
            WHERE user_id = :user_id AND week_number = :week_number AND YEAR(date) = :year
            GROUP BY date ORDER BY total_hours DESC LIMIT 1
        """),
        {"user_id": user_id, "week_number": week_number, "year": year}
    )
    row = result.mappings().fetchone()
    return dict(row) if row else None


def get_recent_activities(db: Session, user_id, limit=5):
    result = db.execute(
        text(ACTIVITY_QUERY + " WHERE pl.user_id = :user_id ORDER BY pl.date DESC, pl.created_at DESC LIMIT :limit"),
        {"user_id": user_id, "limit": limit}
    )
    return [dict(row) for row in result.mappings().fetchall()]