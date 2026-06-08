from felco_api.constants.queries import ACTIVITY_QUERY


def get_all_activities(cursor, user_id):
    cursor.execute(
        ACTIVITY_QUERY +
        " WHERE pl.user_id = %s ORDER BY pl.date DESC, pl.created_at DESC",
        (user_id,)
    )
    return cursor.fetchall()


def get_activity_by_id(cursor, activity_id, user_id):
    cursor.execute(
        ACTIVITY_QUERY + " WHERE pl.id = %s",
        (activity_id,)
    )
    return cursor.fetchone()


def get_activities_by_week(cursor, user_id, week_number):
    cursor.execute(
        ACTIVITY_QUERY +
        " WHERE pl.user_id = %s AND pl.week_number = %s ORDER BY pl.date",
        (user_id, week_number)
    )
    return cursor.fetchall()


def create_activity(cursor, user_id, category_id, project_id, task_id, is_planned, date,
                   planned_hours, actual_hours, week_number, project_om_id, project_devi_id, remarks):
    cursor.execute(
        """
        INSERT INTO pl_productivity_logs
          (user_id, category_id, project_id, task_id,
           is_planned, date, planned_hours, actual_hours,
           week_number, project_om_id, project_devi_id, remarks)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """,
        (user_id, category_id, project_id, task_id, is_planned, date, planned_hours,
         actual_hours, week_number, project_om_id, project_devi_id, remarks)
    )
    return cursor.lastrowid


def update_activity(cursor, activity_id, user_id, category_id, project_id, task_id, is_planned,
                   date, planned_hours, actual_hours, week_number, project_om_id, project_devi_id, remarks):
    cursor.execute(
        """
        UPDATE pl_productivity_logs SET
          category_id=%s, project_id=%s, task_id=%s,
          is_planned=%s, date=%s, planned_hours=%s,
          actual_hours=%s, week_number=%s,
          project_om_id=%s, project_devi_id=%s, remarks=%s
        WHERE id=%s AND user_id=%s
        """,
        (category_id, project_id, task_id, is_planned, date, planned_hours, actual_hours,
         week_number, project_om_id, project_devi_id, remarks, activity_id, user_id)
    )


def update_actual_hours(cursor, activity_id, user_id, actual_hours):
    cursor.execute(
        "UPDATE pl_productivity_logs SET actual_hours = %s WHERE id = %s AND user_id = %s",
        (actual_hours, activity_id, user_id)
    )


def delete_activity(cursor, activity_id, user_id):
    cursor.execute(
        "DELETE FROM pl_productivity_logs WHERE id = %s AND user_id = %s",
        (activity_id, user_id)
    )


def batch_delete_activities(cursor, user_id, ids):
    batch_size = 100
    deleted = 0
    for i in range(0, len(ids), batch_size):
        batch_ids = ids[i:i + batch_size]
        format_strings = ','.join(['%s'] * len(batch_ids))
        query = f"DELETE FROM pl_productivity_logs WHERE user_id = %s AND id IN ({format_strings})"
        cursor.execute(query, [user_id] + batch_ids)
        deleted += cursor.rowcount
    return deleted


def get_activity_count_today(cursor, user_id, date):
    cursor.execute(
        "SELECT COUNT(*) as count FROM pl_productivity_logs WHERE user_id = %s AND date = %s",
        (user_id, date)
    )
    return cursor.fetchone()["count"]


def get_activity_count_week(cursor, user_id, week_number, year):
    cursor.execute(
        """
        SELECT COUNT(*) as count FROM pl_productivity_logs
        WHERE user_id = %s AND week_number = %s AND YEAR(date) = %s
        """,
        (user_id, week_number, year)
    )
    return cursor.fetchone()["count"]


def get_total_hours_week(cursor, user_id, week_number, year):
    cursor.execute(
        """
        SELECT COALESCE(SUM(actual_hours), 0) as total
        FROM pl_productivity_logs
        WHERE user_id = %s AND week_number = %s AND YEAR(date) = %s
        """,
        (user_id, week_number, year)
    )
    return float(cursor.fetchone()["total"])


def get_most_productive_day_week(cursor, user_id, week_number, year):
    cursor.execute(
        """
        SELECT DAYNAME(date) as day_name, SUM(actual_hours) as total_hours
        FROM pl_productivity_logs
        WHERE user_id = %s AND week_number = %s AND YEAR(date) = %s
        GROUP BY date ORDER BY total_hours DESC LIMIT 1
        """,
        (user_id, week_number, year)
    )
    return cursor.fetchone()


def get_recent_activities(cursor, user_id, limit=5):
    cursor.execute(
        ACTIVITY_QUERY +
        " WHERE pl.user_id = %s ORDER BY pl.date DESC, pl.created_at DESC LIMIT %s",
        (user_id, limit)
    )
    return cursor.fetchall()
