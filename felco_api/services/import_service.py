import io
import csv
import traceback
from datetime import datetime, timedelta
from openpyxl import load_workbook
from felco_api.core.database import get_db
from felco_api.utils.date_utils import get_week_number


def import_csv_service(file, user_email, contents=None):
    FIXED_COLUMNS = [
        'Month', 'Week No', 'Planned Hours',
        'Actual Hours Consumed', 'Planned', 'Category',
        'Project', 'Activity/Task',
        'Project (For O&M)',
        'Reason for Deviation (if any)',
        'Remarks (Optional)', 'Date Created'
    ]
    
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)
        
        cursor.execute("SELECT * FROM pl_users WHERE email = %s AND is_active = TRUE", (user_email,))
        user = cursor.fetchone()
        
        if contents is None:
            contents = file.read()
        now_dt = datetime.now()
        today = now_dt.date()
        
        raw_rows = []
        filename = file.filename.lower()
        
        # ── CSV ───────────────────────────────────────────
        if filename.endswith('.csv'):
            try:
                text = contents.decode('utf-8-sig')
            except Exception:
                text = contents.decode('utf-8')
            
            lines = text.splitlines()
            header_idx = None
            
            for idx, line in enumerate(lines):
                low = line.lower()
                if ('month' in low and 'week no' in low and 'planned hours' in low):
                    header_idx = idx
                    break
            
            if header_idx is not None:
                data_text = '\n'.join(lines[header_idx:])
                reader = csv.DictReader(io.StringIO(data_text))
                raw_rows = [r for r in reader if any(str(v).strip() for v in r.values())]
            else:
                # No header — fixed column order
                for line in lines:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        parts = next(csv.reader([line]))
                    except Exception:
                        parts = line.split(',')
                    parts = [p.strip().strip('"') for p in parts]
                    
                    if len(parts) < 4:
                        continue
                    
                    first = parts[0].lower()
                    is_month = (
                        '_' in first or
                        first[:3] in ['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec'] or
                        (first.isdigit() and 1 <= int(first) <= 12)
                    )
                    if not is_month:
                        continue
                    
                    row_dict = {}
                    for ci, col_name in enumerate(FIXED_COLUMNS):
                        row_dict[col_name] = parts[ci] if ci < len(parts) else ''
                    if any(v.strip() for v in row_dict.values()):
                        raw_rows.append(row_dict)
        
        # ── XLSX / XLS ────────────────────────────────────
        elif filename.endswith(('.xlsx', '.xls')):
            try:
                wb = load_workbook(io.BytesIO(contents), data_only=True)
                ws = wb.active
                
                header_row_idx = None
                headers = []
                
                # Scan first 20 rows for header
                for r in range(1, 21):
                    row_vals = [
                        str(cell.value).strip().lower() if cell.value is not None else ''
                        for cell in ws[r]
                    ]
                    if ('month' in row_vals and any('week' in v for v in row_vals) and
                        any('planned' in v for v in row_vals)):
                        header_row_idx = r
                        headers = [
                            str(cell.value).strip() if cell.value is not None else ''
                            for cell in ws[r]
                        ]
                        break
                
                if header_row_idx:
                    # Has headers
                    for r in range(header_row_idx + 1, ws.max_row + 1):
                        row_data = {}
                        has_data = False
                        for c_idx, cell in enumerate(ws[r]):
                            if c_idx < len(headers) and headers[c_idx]:
                                val = cell.value
                                if isinstance(val, datetime):
                                    val = val.strftime('%Y-%m-%d')
                                row_data[headers[c_idx]] = str(val).strip() if val is not None else ''
                                if val:
                                    has_data = True
                        if has_data:
                            raw_rows.append(row_data)
                else:
                    # No header — fixed column order
                    data_start = 1
                    for r in range(1, min(21, ws.max_row + 1)):
                        first_cell = ws.cell(r, 1).value
                        if first_cell is None:
                            continue
                        fc = str(first_cell).strip().lower()
                        is_month = (
                            '_' in fc or
                            fc[:3] in ['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec'] or
                            (fc.isdigit() and 1 <= int(fc) <= 12)
                        )
                        if is_month:
                            data_start = r
                            break
                    
                    for r in range(data_start, ws.max_row + 1):
                        row_data = {}
                        has_data = False
                        for c_idx, col_name in enumerate(FIXED_COLUMNS):
                            cell = ws.cell(r, c_idx + 1)
                            val = cell.value
                            if isinstance(val, datetime):
                                val = val.strftime('%Y-%m-%d')
                            row_data[col_name] = str(val).strip() if val is not None else ''
                            if val:
                                has_data = True
                        if has_data:
                            raw_rows.append(row_data)
            
            except Exception as e:
                cursor.close()
                db.close()
                raise Exception(f"Failed to parse file: {str(e)}\n{traceback.format_exc()}")
        else:
            cursor.close()
            db.close()
            raise Exception("Only .csv, .xlsx, .xls supported.")
        
        if not raw_rows:
            cursor.close()
            db.close()
            raise Exception("No data rows found in the file.")
        
        # ── Pre-load lookups ──────────────────────────────
        cursor.execute("SELECT id, category_title FROM pl_categories")
        categories_db = cursor.fetchall()
        
        cursor.execute("SELECT id, project_title, category_id FROM pl_projects")
        projects_db = cursor.fetchall()
        
        cursor.execute("SELECT id, task_title FROM pl_tasks")
        tasks_db = cursor.fetchall()
        
        cursor.execute("SELECT id, project_om_title FROM pl_project_om")
        project_oms_db = cursor.fetchall()
        
        cursor.execute("SELECT id, project_devi_title FROM pl_project_devi")
        project_devis_db = cursor.fetchall()
        
        # ── Helper functions ──────────────────────────────
        def fuzzy_match(name, items, key):
            if not name:
                return None
            nc = name.strip().lower()
            # Exact
            for item in items:
                if item[key].strip().lower() == nc:
                    return item['id']
            # Contains
            for item in items:
                ic = item[key].strip().lower()
                if nc in ic or ic in nc:
                    return item['id']
            # Word overlap
            nw = set(nc.split())
            best_id = None
            best_score = 0
            for item in items:
                iw = set(item[key].strip().lower().split())
                ov = len(nw & iw)
                if ov > best_score:
                    best_score = ov
                    best_id = item['id']
            return best_id if best_score >= 1 else None
        
        month_map = {
            'jan':1,'feb':2,'mar':3,'apr':4,'may':5,'jun':6,'jul':7,'aug':8,'sep':9,'oct':10,'nov':11,'dec':12,
            'january':1,'february':2,'march':3,'april':4,'june':6,'july':7,'august':8,'september':9,'october':10,'november':11,'december':12,
        }
        
        def parse_month_col(val):
            if not val:
                return None
            val = str(val).strip()
            if '_' in val:
                parts = val.split('_')
                try:
                    return int(parts[0])
                except Exception:
                    return month_map.get(parts[-1].lower()[:3])
            try:
                n = int(val)
                if 1 <= n <= 12:
                    return n
            except Exception:
                pass
            return month_map.get(val.lower()[:3])
        
        def parse_week_col(val):
            if not val:
                return None
            val = (str(val).strip().lower().replace('week', '').strip())
            try:
                return int(float(val))
            except Exception:
                return None
        
        def parse_float_col(val):
            if not val:
                return 0.0
            try:
                return float(str(val).replace(',', '').strip())
            except Exception:
                return 0.0
        
        def build_date(month_num, week_num, year=None):
            if not month_num:
                return None
            yr = year or today.year
            first_day = datetime(yr, month_num, 1).date()
            first_monday = first_day
            while first_monday.weekday() != 0:
                first_monday += timedelta(days=1)
            wk = max(1, week_num or 1)
            target = first_monday + timedelta(weeks=wk - 1)
            if target.month != month_num:
                import calendar
                last = calendar.monthrange(yr, month_num)[1]
                target = datetime(yr, month_num, last).date()
            return target
        
        def get_col(row, *keys):
            for k in keys:
                for col in row.keys():
                    if (col.strip().lower() == k.strip().lower()):
                        v = row[col]
                        return (str(v).strip() if v else '')
            return ''
        
        imported = skipped = 0
        errors = []
        
        for i, row in enumerate(raw_rows, start=2):
            try:
                # Skip empty rows
                all_vals = [str(v).strip() for v in row.values()]
                if not any(all_vals):
                    continue
                
                # ── Month + Week ──────────────────────
                month_raw = get_col(row, 'month')
                month_num = parse_month_col(month_raw)
                week_raw = get_col(row, 'week no', 'week number', 'week')
                week_num = parse_week_col(week_raw)
                
                # ── Date ─────────────────────────────
                date_raw = get_col(row, 'date created', 'Date Created')
                activity_date = None
                
                if date_raw and date_raw != str(today):
                    for fmt in [
                        '%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y',
                        '%Y-%m-%d %H:%M:%S', '%m-%d-%Y',
                        '%B %d, %Y', '%b %d, %Y',
                    ]:
                        try:
                            activity_date = datetime.strptime(date_raw, fmt).date()
                            break
                        except Exception:
                            continue
                
                # Build from Month + Week if no date
                if not activity_date and month_num:
                    activity_date = build_date(month_num, week_num)
                
                if not activity_date:
                    activity_date = today
                
                week_num_db = get_week_number(activity_date)
                
                # ── Hours ─────────────────────────────
                planned_hours = parse_float_col(get_col(row, 'planned hours', 'planned_hours', 'planned hrs'))
                actual_raw = get_col(row, 'actual hours consumed', 'actual hours', 'actual_hours', 'actual hrs')
                actual_hours = parse_float_col(actual_raw)
                if actual_hours == 0.0:
                    actual_hours = None
                
                # ── Planned/Unplanned ─────────────────
                planned_str = get_col(row, 'planned', 'status', 'planned/unplanned').lower().strip()
                is_planned = 'unplanned' not in planned_str
                
                # ── Category ──────────────────────────
                cat_name = get_col(row, 'category')
                category_id = fuzzy_match(cat_name, categories_db, 'category_title')
                if not category_id:
                    errors.append(f"Row {i}: Category '{cat_name}' not found")
                    skipped += 1
                    continue
                
                # ── Project ───────────────────────────
                proj_name = get_col(row, 'project')
                cat_projects = [p for p in projects_db if p['category_id'] == category_id]
                project_id = fuzzy_match(proj_name, cat_projects, 'project_title')
                if not project_id:
                    project_id = fuzzy_match(proj_name, projects_db, 'project_title')
                if not project_id:
                    errors.append(f"Row {i}: Project '{proj_name}' not found")
                    skipped += 1
                    continue
                
                # ── Task ──────────────────────────────
                task_name = get_col(row, 'activity/task', 'activity task', 'task', 'activity_task', 'task/activity')
                
                cursor.execute(
                    """
                    SELECT t.id, t.task_title
                    FROM pl_tasks t
                    JOIN pl_project_tasks pt ON t.id = pt.task_id
                    WHERE pt.project_id = %s
                    """,
                    (project_id,)
                )
                project_tasks = cursor.fetchall()
                task_id = fuzzy_match(task_name, project_tasks, 'task_title')
                if not task_id:
                    task_id = fuzzy_match(task_name, tasks_db, 'task_title')
                if not task_id:
                    errors.append(f"Row {i}: Task '{task_name}' not found")
                    skipped += 1
                    continue
                
                # ── Optional fields ───────────────────
                om_name = get_col(row, 'project (for o&m)', 'project for o&m', 'o&m project', 'project_om', 'project (for om)')
                project_om_id = fuzzy_match(om_name, project_oms_db, 'project_om_title') if om_name else None
                
                devi_name = get_col(row, 'reason for deviation (if any)', 'reason for deviation', 'deviation', 'reason_deviation')
                project_devi_id = fuzzy_match(devi_name, project_devis_db, 'project_devi_title') if devi_name else None
                
                remarks = get_col(row, 'remarks (optional)', 'remarks') or None
                
                # ── INSERT ────────────────────────────
                cursor.execute(
                    """
                    INSERT INTO pl_productivity_logs
                      (user_id, category_id, project_id, task_id, is_planned, date,
                       planned_hours, actual_hours, week_number, project_om_id,
                       project_devi_id, remarks, created_at)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                    """,
                    (user["id"], category_id, project_id, task_id, is_planned, activity_date,
                     planned_hours, actual_hours, week_num_db, project_om_id, project_devi_id,
                     remarks, now_dt)
                )
                imported += 1
            
            except Exception as e:
                errors.append(f"Row {i}: {str(e)}")
                skipped += 1
                continue
        
        db.commit()
        cursor.close()
        db.close()
        
        return {
            "message": f"Import complete: {imported} imported, {skipped} skipped.",
            "imported": imported,
            "skipped": skipped,
            "errors": errors[:20],
        }
    
    except Exception as e:
        raise Exception(f"Import failed: {str(e)}")
