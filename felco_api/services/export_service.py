import io
import csv
from datetime import datetime
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from fastapi.responses import StreamingResponse
from felco_api.repositories.activity_repository import get_all_activities, get_activities_by_week
from felco_api.repositories.dashboard_repository import get_monthly_summary
from felco_api.utils.ppt_generator import generate_weekly_pptx
from felco_api.core.database import get_db


def export_activities_csv_service(user_id):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    activities = get_all_activities(cursor, user_id)
    cursor.close()
    db.close()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Header — matches the import format exactly
    writer.writerow([
        'Month', 'Week No', 'Planned Hours', 'Actual Hours Consumed',
        'Planned', 'Category', 'Project', 'Activity/Task',
        'Project (For O&M)', 'Reason for Deviation (if any)',
        'Remarks (Optional)', 'Date Created'
    ])
    
    for a in activities:
        activity_date = datetime.strptime(str(a['date']), '%Y-%m-%d') if isinstance(a['date'], str) else a['date']
        month_label = activity_date.strftime('%m_%b') if activity_date else ''
        
        # created_at formatting
        created_raw = a.get('created_at', '')
        try:
            created_dt = datetime.strptime(str(created_raw), '%Y-%m-%d %H:%M:%S')
            created_str = created_dt.strftime('%Y-%m-%d')
        except:
            created_str = str(created_raw)[:10] if created_raw else ''
        
        writer.writerow([
            month_label,
            f"Week {a['week_number']}",
            f"{float(a['planned_hours'] or 0):.2f}",
            f"{float(a['actual_hours'] or 0):.2f}" if a.get('actual_hours') else '',
            'Planned' if a['is_planned'] else 'Unplanned',
            a['category'],
            a['project'],
            a['activity_task'],
            a.get('project_om') or '',
            a.get('reason_deviation') or '',
            a.get('remarks') or '',
            created_str,
        ])
    
    buf = io.BytesIO(output.getvalue().encode('utf-8-sig'))
    now = datetime.now().strftime("%Y%m%d_%H%M%S")
    return StreamingResponse(
        buf, media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="All_Activities_{now}.csv"'}
    )


def export_activities_pptx_service(user_id, user_name):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    activities = get_all_activities(cursor, user_id)
    cursor.close()
    db.close()
    
    PRIMARY_NAVY = RGBColor(14, 25, 49)
    ACCENT_ORANGE = RGBColor(238, 167, 48)
    BG_LIGHT = RGBColor(248, 249, 250)
    
    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)
    
    # Title slide
    layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(layout)
    bg = slide.shapes.add_shape(1, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = PRIMARY_NAVY
    bg.line.fill.background()
    tf = slide.shapes.add_textbox(Inches(1), Inches(2.5), Inches(11), Inches(1.5))
    p = tf.text_frame.add_paragraph()
    p.text = "All Activities Report"
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = RGBColor(255, 255, 255)
    tf2 = slide.shapes.add_textbox(Inches(1), Inches(3.8), Inches(11), Inches(0.5))
    p2 = tf2.text_frame.add_paragraph()
    p2.text = f"{user_name} • {datetime.now().strftime('%B %Y')}"
    p2.font.size = Pt(18)
    p2.font.bold = True
    p2.font.color.rgb = ACCENT_ORANGE
    
    # Split into chunks of 20 per slide
    chunk_size = 20
    chunks = [activities[i:i+chunk_size] for i in range(0, len(activities), chunk_size)]
    
    headers = ['Date', 'Week', 'Category', 'Project', 'Task', 'Status', 'Planned', 'Actual', 'Remarks']
    
    for idx, chunk in enumerate(chunks):
        layout = prs.slide_layouts[6]
        slide = prs.slides.add_slide(layout)
        
        # Orange top bar
        bar = slide.shapes.add_shape(1, 0, 0, prs.slide_width, Inches(0.08))
        bar.fill.solid()
        bar.fill.fore_color.rgb = ACCENT_ORANGE
        bar.line.fill.background()
        
        # Title
        tf = slide.shapes.add_textbox(Inches(0.4), Inches(0.15), Inches(12), Inches(0.5))
        p = tf.text_frame.add_paragraph()
        p.text = f"All Activities — Page {idx + 1} of {len(chunks)}"
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = PRIMARY_NAVY
        
        # Table
        row_count = len(chunk) + 1
        col_count = len(headers)
        tbl_shape = slide.shapes.add_table(
            row_count, col_count,
            Inches(0.4), Inches(0.8),
            Inches(12.5), Inches(0.32 * row_count)
        )
        tbl = tbl_shape.table
        
        # Header row
        for ci, h in enumerate(headers):
            cell = tbl.cell(0, ci)
            cell.text = h
            cell.fill.solid()
            cell.fill.fore_color.rgb = PRIMARY_NAVY
            for para in cell.text_frame.paragraphs:
                for run in para.runs:
                    run.font.color.rgb = RGBColor(255, 255, 255)
                    run.font.bold = True
                    run.font.size = Pt(9)
        
        # Data rows
        for ri, a in enumerate(chunk):
            row_data = [
                str(a['date']),
                str(a['week_number']),
                a['category'],
                a['project'][:30] + '...' if len(a['project']) > 30 else a['project'],
                a['activity_task'][:30] + '...' if len(a['activity_task']) > 30 else a['activity_task'],
                'Planned' if a['is_planned'] else 'Unplanned',
                f"{float(a['planned_hours'] or 0):.1f}",
                f"{float(a['actual_hours'] or 0):.1f}",
                (a.get('remarks') or '—')[:20],
            ]
            for ci, val in enumerate(row_data):
                cell = tbl.cell(ri + 1, ci)
                cell.text = str(val)
                if ri % 2 == 1:
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = BG_LIGHT
                for para in cell.text_frame.paragraphs:
                    for run in para.runs:
                        run.font.size = Pt(8)
    
    buf = io.BytesIO()
    prs.save(buf)
    buf.seek(0)
    now = datetime.now().strftime("%Y%m%d_%H%M%S")
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        headers={"Content-Disposition": f'attachment; filename="All_Activities_{now}.pptx"'}
    )


def export_weekly_pptx_service(user_id, user_name, week_number):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    activities = get_activities_by_week(cursor, user_id, week_number)
    cursor.close()
    db.close()
    
    prs = generate_weekly_pptx(activities, user_name, week_number)
    
    buf = io.BytesIO()
    prs.save(buf)
    buf.seek(0)
    
    now = datetime.now()
    month_year = now.strftime("%B %Y")
    if activities:
        try:
            first_date = activities[0]["date"]
            if isinstance(first_date, str):
                first_date = datetime.strptime(first_date, "%Y-%m-%d")
            month_year = first_date.strftime("%B %Y")
        except: pass
    
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        headers={"Content-Disposition": f'attachment; filename="Week{week_number}_{month_year.replace(" ","_")}.pptx"'}
    )


def export_weekly_csv_service(user_id, week_number):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    activities = get_activities_by_week(cursor, user_id, week_number)
    cursor.close()
    db.close()
    
    # Month/Year Logic
    now = datetime.now()
    month_year = now.strftime("%B %Y")
    if activities:
        try:
            first_date = activities[0]["date"]
            if isinstance(first_date, str):
                first_date = datetime.strptime(first_date, "%Y-%m-%d")
            month_year = first_date.strftime("%B %Y")
        except: pass
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Part 1.1
    writer.writerow([f"Part 1.1: Weekly Work Summary (Planned) — {month_year} Week {week_number}"])
    writer.writerow(["Category", "Application/Domain", "Planned Hours", "Actual Hours"])
    p_total, a_total = 0.0, 0.0
    for a in [act for act in activities if act["is_planned"]]:
        ph, ah = float(a["planned_hours"] or 0), float(a["actual_hours"] or 0)
        p_total += ph
        a_total += ah
        writer.writerow([a["category"], a["activity_task"], f"{ph:.2f}", f"{ah:.2f}"])
    writer.writerow(["TOTAL", "", f"{p_total:.2f}", f"{a_total:.2f}"])
    writer.writerow([])
    
    # Part 1.2
    writer.writerow([f"Part 1.2: Weekly Work Summary (Actual) — {month_year} Week {week_number}"])
    writer.writerow(["Category", "Application/Domain", "Productive Hours", "% of Time"])
    with_actual = [act for act in activities if act.get("actual_hours") and act["actual_hours"] > 0]
    total_act = sum(float(act["actual_hours"]) for act in with_actual)
    for a in with_actual:
        ah = float(a["actual_hours"])
        pct = (ah / total_act * 100) if total_act > 0 else 0
        writer.writerow([a["category"], a["activity_task"], f"{ah:.2f}", f"{pct:.2f}%"])
    writer.writerow(["TOTAL", "", f"{total_act:.2f}", "100.00%"])
    writer.writerow([])
    
    # Part 1.3
    writer.writerow([f"Part 1.3: Weekly Planned vs Actual Analysis — {month_year} Week {week_number}"])
    writer.writerow(["Category", "Application/Domain", "Task/Activity", "Planned/Unplanned", "Planned", "Actual", "Remarks"])
    p_sum, a_sum = 0.0, 0.0
    for a in activities:
        ph, ah = float(a["planned_hours"] or 0), float(a["actual_hours"] or 0)
        p_sum += ph
        a_sum += ah
        writer.writerow([a["category"], a["project"], a["activity_task"], "Planned" if a["is_planned"] else "Unplanned", f"{ph:.2f}", f"{ah:.2f}", a["remarks"] or "—"])
    writer.writerow(["TOTAL", "", "", "", f"{p_sum:.2f}", f"{a_sum:.2f}", ""])
    
    buf = io.BytesIO(output.getvalue().encode('utf-8'))
    return StreamingResponse(buf, media_type="text/csv", headers={"Content-Disposition": f'attachment; filename="Week{week_number}_{month_year.replace(" ","_")}_Summary.csv"'})


def export_monthly_pptx_service(user_id, user_name, year):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    rows = get_monthly_summary(cursor, user_id, year)
    cursor.close()
    db.close()
    
    months_present = sorted(set(r["month_num"] for r in rows))
    month_names_map = {r["month_num"]: r["month_name"][:3] for r in rows}
    
    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)
    PRIMARY_NAVY = RGBColor(14, 25, 49)
    ACCENT_ORANGE = RGBColor(238, 167, 48)
    HEADER_BLUE = RGBColor(31, 72, 161)
    BG_LIGHT = RGBColor(248, 249, 250)
    
    def _title_slide():
        layout = prs.slide_layouts[6]
        slide = prs.slides.add_slide(layout)
        bg = slide.shapes.add_shape(1, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = PRIMARY_NAVY
        bg.line.fill.background()
        tf = slide.shapes.add_textbox(Inches(1), Inches(2.5), Inches(11), Inches(1.5))
        p = tf.text_frame.add_paragraph()
        p.text = f"Monthly Productivity Report — {year}"
        p.font.size = Pt(32)
        p.font.bold = True
        p.font.color.rgb = RGBColor(255, 255, 255)
        tf2 = slide.shapes.add_textbox(Inches(1), Inches(3.8), Inches(11), Inches(0.5))
        p2 = tf2.text_frame.add_paragraph()
        p2.text = user_name
        p2.font.size = Pt(18)
        p2.font.color.rgb = ACCENT_ORANGE
        p2.font.bold = True
    
    def _pivot_slide(title, pivot_data, row_label):
        layout = prs.slide_layouts[6]
        slide = prs.slides.add_slide(layout)
        bar = slide.shapes.add_shape(1, 0, 0, prs.slide_width, Inches(0.08))
        bar.fill.solid()
        bar.fill.fore_color.rgb = ACCENT_ORANGE
        bar.line.fill.background()
        tf = slide.shapes.add_textbox(Inches(0.4), Inches(0.2), Inches(12), Inches(0.5))
        p = tf.text_frame.add_paragraph()
        p.text = title
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = PRIMARY_NAVY
        
        # Build columns: row_label + per-month (planned, actual) pairs
        col_count = 1 + len(months_present) * 2
        row_keys = list(pivot_data.keys())
        row_count = len(row_keys) + 2  # +1 header +1 total
        
        tbl_shape = slide.shapes.add_table(
            row_count, col_count,
            Inches(0.4), Inches(0.9),
            Inches(12.5), Inches(0.38 * row_count)
        )
        tbl = tbl_shape.table
        
        # Header row 0: category/project then month names (spanning 2)
        tbl.cell(0, 0).text = row_label
        ci = 1
        for mn in months_present:
            mn_abbr = month_names_map.get(mn, f"M{mn}")
            tbl.cell(0, ci).text = f"{mn:02d}_{mn_abbr} P"
            tbl.cell(0, ci + 1).text = f"{mn:02d}_{mn_abbr} A"
            ci += 2
        
        # Style header
        for ci2 in range(col_count):
            cell = tbl.cell(0, ci2)
            cell.fill.solid()
            cell.fill.fore_color.rgb = PRIMARY_NAVY
            for para in cell.text_frame.paragraphs:
                for run in para.runs:
                    run.font.color.rgb = RGBColor(255, 255, 255)
                    run.font.bold = True
                    run.font.size = Pt(8)
        
        # Data rows
        grand_p = {mn: 0.0 for mn in months_present}
        grand_a = {mn: 0.0 for mn in months_present}
        
        for ri, key in enumerate(row_keys):
            tbl.cell(ri + 1, 0).text = key
            ci = 1
            for mn in months_present:
                ph = pivot_data[key].get(mn, {}).get("planned", 0.0)
                ah = pivot_data[key].get(mn, {}).get("actual", 0.0)
                grand_p[mn] += ph
                grand_a[mn] += ah
                tbl.cell(ri + 1, ci).text = f"{ph:.2f}" if ph > 0 else ""
                tbl.cell(ri + 1, ci + 1).text = f"{ah:.2f}" if ah > 0 else ""
                ci += 2
            if ri % 2 == 1:
                for ci2 in range(col_count):
                    tbl.cell(ri + 1, ci2).fill.solid()
                    tbl.cell(ri + 1, ci2).fill.fore_color.rgb = BG_LIGHT
        
        # Grand total row
        total_ri = len(row_keys) + 1
        tbl.cell(total_ri, 0).text = "Grand Total"
        ci = 1
        for mn in months_present:
            tbl.cell(total_ri, ci).text = f"{grand_p[mn]:.2f}"
            tbl.cell(total_ri, ci + 1).text = f"{grand_a[mn]:.2f}"
            ci += 2
        for ci2 in range(col_count):
            tbl.cell(total_ri, ci2).fill.solid()
            tbl.cell(total_ri, ci2).fill.fore_color.rgb = PRIMARY_NAVY
            for para in tbl.cell(total_ri, ci2).text_frame.paragraphs:
                for run in para.runs:
                    run.font.color.rgb = RGBColor(255, 255, 255)
                    run.font.bold = True
                    run.font.size = Pt(9)
        
        # Style all data cells font
        for ri2 in range(1, total_ri):
            for ci2 in range(col_count):
                for para in tbl.cell(ri2, ci2).text_frame.paragraphs:
                    for run in para.runs:
                        run.font.size = Pt(9)
                        if ci2 == 0:
                            run.font.bold = True
                            run.font.color.rgb = PRIMARY_NAVY
    
    _title_slide()
    
    # Build pivot dicts
    cat_pivot = {}
    proj_pivot = {}
    for r in rows:
        cat = r["category"]
        proj = r["project"]
        mn = r["month_num"]
        ph = float(r["total_planned"])
        ah = float(r["total_actual"])
        if cat not in cat_pivot:
            cat_pivot[cat] = {}
        if proj not in proj_pivot:
            proj_pivot[proj] = {}
        if mn not in cat_pivot[cat]:
            cat_pivot[cat][mn] = {"planned": 0.0, "actual": 0.0}
        if mn not in proj_pivot[proj]:
            proj_pivot[proj][mn] = {"planned": 0.0, "actual": 0.0}
        cat_pivot[cat][mn]["planned"] += ph
        cat_pivot[cat][mn]["actual"] += ah
        proj_pivot[proj][mn]["planned"] += ph
        proj_pivot[proj][mn]["actual"] += ah
    
    _pivot_slide(
        f"Summary of Monthly Productivity Report — {year} (By Category)",
        cat_pivot, "Category"
    )
    _pivot_slide(
        f"Summary of Monthly Productivity Report — {year} (By Project)",
        proj_pivot, "Project"
    )
    
    buf = io.BytesIO()
    prs.save(buf)
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        headers={"Content-Disposition": f'attachment; filename="Monthly_{year}_Summary.pptx"'}
    )


def export_monthly_csv_service(user_id, year):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    rows = get_monthly_summary(cursor, user_id, year)
    cursor.close()
    db.close()
    
    months_present = sorted(set(r["month_num"] for r in rows))
    month_names_map = {r["month_num"]: r["month_name"] for r in rows}
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    def write_pivot(title, pivot_data, row_label):
        writer.writerow([title])
        # Header
        header = [row_label]
        for mn in months_present:
            mn_name = month_names_map.get(mn, f"Month {mn}")
            header += [f"{mn:02d}_{mn_name[:3]} Planned", f"{mn:02d}_{mn_name[:3]} Actual"]
        writer.writerow(header)
        
        grand_p = {mn: 0.0 for mn in months_present}
        grand_a = {mn: 0.0 for mn in months_present}
        
        for key, month_data in pivot_data.items():
            row = [key]
            for mn in months_present:
                ph = month_data.get(mn, {}).get("planned", 0.0)
                ah = month_data.get(mn, {}).get("actual", 0.0)
                grand_p[mn] += ph
                grand_a[mn] += ah
                row += [f"{ph:.2f}" if ph > 0 else "", f"{ah:.2f}" if ah > 0 else ""]
            writer.writerow(row)
        
        total_row = ["Grand Total"]
        for mn in months_present:
            total_row += [f"{grand_p[mn]:.2f}", f"{grand_a[mn]:.2f}"]
        writer.writerow(total_row)
        writer.writerow([])
    
    # Build pivots
    cat_pivot = {}
    proj_pivot = {}
    for r in rows:
        cat = r["category"]
        proj = r["project"]
        mn = r["month_num"]
        ph = float(r["total_planned"])
        ah = float(r["total_actual"])
        if cat not in cat_pivot:
            cat_pivot[cat] = {}
        if proj not in proj_pivot:
            proj_pivot[proj] = {}
        if mn not in cat_pivot[cat]:
            cat_pivot[cat][mn] = {"planned": 0.0, "actual": 0.0}
        if mn not in proj_pivot[proj]:
            proj_pivot[proj][mn] = {"planned": 0.0, "actual": 0.0}
        cat_pivot[cat][mn]["planned"] += ph
        cat_pivot[cat][mn]["actual"] += ah
        proj_pivot[proj][mn]["planned"] += ph
        proj_pivot[proj][mn]["actual"] += ah
    
    write_pivot(
        f"Summary of Monthly Productivity Report — {year} (By Category)",
        cat_pivot, "Category"
    )
    write_pivot(
        f"Summary of Monthly Productivity Report — {year} (By Project)",
        proj_pivot, "Project"
    )
    
    buf = io.BytesIO(output.getvalue().encode("utf-8"))
    return StreamingResponse(
        buf, media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="Monthly_{year}_Summary.csv"'}
    )
