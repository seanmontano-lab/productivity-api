from datetime import datetime
from felco_api.repositories.activity_repository import (
    get_activity_count_today, get_activity_count_week, get_total_hours_week,
    get_most_productive_day_week, get_recent_activities
)
from felco_api.repositories.dashboard_repository import get_monthly_summary, get_available_years
from felco_api.utils.formatter import format_activity
from felco_api.utils.date_utils import get_week_number
from felco_api.core.database import get_db


def get_dashboard_summary_service(user):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    user_id = user["id"]
    today = datetime.now().date()
    
    current_week = get_week_number(today)
    
    today_count = get_activity_count_today(cursor, user_id, today)
    week_count = get_activity_count_week(cursor, user_id, current_week, today.year)
    last_week = current_week - 1
    last_week_count = get_activity_count_week(cursor, user_id, last_week, today.year)
    total_hours = get_total_hours_week(cursor, user_id, current_week, today.year)
    productive_day = get_most_productive_day_week(cursor, user_id, current_week, today.year)
    recent = get_recent_activities(cursor, user_id)
    
    cursor.close()
    db.close()
    
    week_change = round(
        ((week_count - last_week_count) / last_week_count) * 100
    ) if last_week_count > 0 else 0
    
    return {
        "user": {"name": user["name"], "role": user["role"]},
        "stats": {
            "today_count": today_count,
            "week_count": week_count,
            "week_change_percent": week_change,
            "total_hours": total_hours,
            "current_week": current_week,
            "most_productive_day": productive_day["day_name"] if productive_day else "N/A",
        },
        "recent_activities": [format_activity(a) for a in recent],
    }


def get_monthly_summary_service(user_id, year):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    rows = get_monthly_summary(cursor, user_id, year)
    years = get_available_years(cursor, user_id)
    
    cursor.close()
    db.close()
    
    months_present = sorted(set(r["month_num"] for r in rows))
    
    category_data = {}
    for r in rows:
        cat = r["category"]
        mn = r["month_num"]
        if cat not in category_data:
            category_data[cat] = {}
        if mn not in category_data[cat]:
            category_data[cat][mn] = {"planned": 0.0, "actual": 0.0}
        category_data[cat][mn]["planned"] += float(r["total_planned"])
        category_data[cat][mn]["actual"] += float(r["total_actual"])
    
    project_data = {}
    for r in rows:
        proj = r["project"]
        mn = r["month_num"]
        if proj not in project_data:
            project_data[proj] = {}
        if mn not in project_data[proj]:
            project_data[proj][mn] = {"planned": 0.0, "actual": 0.0}
        project_data[proj][mn]["planned"] += float(r["total_planned"])
        project_data[proj][mn]["actual"] += float(r["total_actual"])
    
    return {
        "year": year,
        "available_years": years,
        "months_present": months_present,
        "category_pivot": {cat: {str(mn): v for mn, v in months.items()}
                           for cat, months in category_data.items()},
        "project_pivot": {proj: {str(mn): v for mn, v in months.items()}
                          for proj, months in project_data.items()},
    }
