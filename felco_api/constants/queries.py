ACTIVITY_QUERY = """
    SELECT
        pl.id, pl.planned_hours, pl.actual_hours,
        pl.is_planned, pl.date, pl.week_number,
        pl.project_om_id, pl.project_devi_id,
        pl.remarks, pl.created_at,
        pl.category_id, pl.project_id, pl.task_id,
        c.category_title  AS category,
        p.project_title   AS project,
        t.task_title      AS activity_task,
        om.project_om_title   AS project_om,
        dv.project_devi_title AS reason_deviation
    FROM pl_productivity_logs pl
    JOIN pl_categories c ON pl.category_id = c.id
    JOIN pl_projects   p ON pl.project_id  = p.id
    JOIN pl_tasks      t ON pl.task_id     = t.id
    LEFT JOIN pl_project_om   om ON pl.project_om_id   = om.id
    LEFT JOIN pl_project_devi dv ON pl.project_devi_id = dv.id
"""
