def get_monthly_summary(cursor, user_id, year):
    cursor.execute(
        """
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
        WHERE pl.user_id = %s AND YEAR(pl.date) = %s
        GROUP BY pl.category_id, c.category_title,
                 p.project_title, MONTH(pl.date), MONTHNAME(pl.date)
        ORDER BY MONTH(pl.date), c.category_title, p.project_title
        """,
        (user_id, year)
    )
    return cursor.fetchall()


def get_available_years(cursor, user_id):
    cursor.execute(
        """
        SELECT DISTINCT YEAR(date) AS yr
        FROM pl_productivity_logs
        WHERE user_id = %s
        ORDER BY yr DESC
        """,
        (user_id,)
    )
    return [r["yr"] for r in cursor.fetchall()]


def get_categories(cursor):
    cursor.execute("SELECT id, category_title FROM pl_categories ORDER BY id")
    return cursor.fetchall()


def get_projects(cursor, category_id):
    cursor.execute(
        "SELECT id, project_title FROM pl_projects WHERE category_id = %s ORDER BY project_title",
        (category_id,)
    )
    return cursor.fetchall()


def get_tasks(cursor, project_id):
    cursor.execute(
        """
        SELECT t.id, t.task_title FROM pl_tasks t
        JOIN pl_project_tasks pt ON t.id = pt.task_id
        WHERE pt.project_id = %s ORDER BY t.task_title
        """,
        (project_id,)
    )
    return cursor.fetchall()


def get_project_om(cursor):
    cursor.execute("SELECT id, project_om_title FROM pl_project_om ORDER BY id")
    return cursor.fetchall()


def get_project_devi(cursor):
    cursor.execute("SELECT id, project_devi_title FROM pl_project_devi ORDER BY id")
    return cursor.fetchall()


def get_all_tasks(cursor):
    cursor.execute("SELECT id, task_title FROM pl_tasks")
    return cursor.fetchall()


def get_all_projects(cursor):
    cursor.execute("SELECT id, project_title, category_id FROM pl_projects")
    return cursor.fetchall()
