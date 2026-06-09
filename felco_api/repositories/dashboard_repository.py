from sqlalchemy import text
from sqlalchemy.orm import Session


def get_monthly_summary(db: Session, user_id, year):
    result = db.execute(
        text("""
            SELECT
                pl.category_id,
                c.category_title AS category,
                p.project_title  AS project,
                MONTH(pl.date)   AS month_num,
                MONTHNAME(pl.date) AS month_name,
                COALESCE(SUM(pl.planned_hours), 0) AS total_planned,
                COALESCE(SUM(pl.actual_hours),  0) AS total_actual
            FROM pl_productivity_logs pl
            JOIN pl_categories c ON pl.category_id = c.id
            JOIN pl_projects   p ON pl.project_id  = p.id
            WHERE pl.user_id = :user_id AND YEAR(pl.date) = :year
            GROUP BY pl.category_id, c.category_title,
                     p.project_title, MONTH(pl.date), MONTHNAME(pl.date)
            ORDER BY MONTH(pl.date), c.category_title, p.project_title
        """),
        {"user_id": user_id, "year": year}
    )
    return [dict(row) for row in result.mappings().fetchall()]


def get_available_years(db: Session, user_id):
    result = db.execute(
        text("""
            SELECT DISTINCT YEAR(date) AS yr
            FROM pl_productivity_logs
            WHERE user_id = :user_id
            ORDER BY yr DESC
        """),
        {"user_id": user_id}
    )
    return [r["yr"] for r in result.mappings().fetchall()]


def get_categories(db: Session):
    result = db.execute(text("SELECT id, category_title FROM pl_categories ORDER BY id"))
    return [dict(row) for row in result.mappings().fetchall()]


def get_projects(db: Session, category_id):
    result = db.execute(
        text("SELECT id, project_title FROM pl_projects WHERE category_id = :category_id ORDER BY project_title"),
        {"category_id": category_id}
    )
    return [dict(row) for row in result.mappings().fetchall()]


def get_tasks(db: Session, project_id):
    result = db.execute(
        text("""
            SELECT t.id, t.task_title FROM pl_tasks t
            JOIN pl_project_tasks pt ON t.id = pt.task_id
            WHERE pt.project_id = :project_id ORDER BY t.task_title
        """),
        {"project_id": project_id}
    )
    return [dict(row) for row in result.mappings().fetchall()]


def get_project_om(db: Session):
    result = db.execute(text("SELECT id, project_om_title FROM pl_project_om ORDER BY id"))
    return [dict(row) for row in result.mappings().fetchall()]


def get_project_devi(db: Session):
    result = db.execute(text("SELECT id, project_devi_title FROM pl_project_devi ORDER BY id"))
    return [dict(row) for row in result.mappings().fetchall()]


def get_all_tasks(db: Session):
    result = db.execute(text("SELECT id, task_title FROM pl_tasks"))
    return [dict(row) for row in result.mappings().fetchall()]


def get_all_projects(db: Session):
    result = db.execute(text("SELECT id, project_title, category_id FROM pl_projects"))
    return [dict(row) for row in result.mappings().fetchall()]