from datetime import datetime, timedelta


def get_week_number(date_obj) -> int:
    # Monday = start of week
    week_start = date_obj - timedelta(days=date_obj.weekday())

    # If week started in previous month,
    # belongs to previous month's final week → return 5
    if week_start.month != date_obj.month:
        return 5

    # First Monday inside current month
    first_day = date_obj.replace(day=1)
    first_monday = first_day
    while first_monday.weekday() != 0:  # 0 = Monday
        first_monday += timedelta(days=1)

    # Count weeks from first Monday
    diff_days = (week_start - first_monday).days
    return (diff_days // 7) + 1
