from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from datetime import datetime
import os


def generate_weekly_pptx(activities, user_name, week_number):
    now = datetime.now()
    month_year = now.strftime("%B %Y")
    month_name = now.strftime("%B")
    report_date = now.strftime("%m/%d/%Y")

    if activities:
        try:
            first_date = activities[0]["date"]
            if isinstance(first_date, str):
                first_date = datetime.strptime(first_date, "%Y-%m-%d")
            month_year = first_date.strftime("%B %Y")
            month_name = first_date.strftime("%B")
        except:
            pass

    # ── Colors ────────────────────────────────────────────
    NAVY = RGBColor(14, 25, 49)
    BLUE_DARK = RGBColor(36, 53, 110)
    GOLD = RGBColor(245, 166, 35)
    WHITE = RGBColor(255, 255, 255)
    LIGHT_GRAY = RGBColor(248, 249, 250)
    GREEN_BG = RGBColor(235, 250, 240)
    GREEN_FG = RGBColor(34, 161, 89)
    BLUE_BG = RGBColor(235, 244, 255)
    BLUE_FG = RGBColor(38, 114, 237)

    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    # ── TITLE SLIDE ───────────────────────────────────────
    def make_title_slide():
        layout = prs.slide_layouts[6]
        slide = prs.slides.add_slide(layout)

        # White background
        bg = slide.shapes.add_shape(1, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = WHITE
        bg.line.fill.background()

        # Left dark panel
        panel = slide.shapes.add_shape(1, 0, 0, Inches(5.5), prs.slide_height)
        panel.fill.solid()
        panel.fill.fore_color.rgb = BLUE_DARK
        panel.line.fill.background()

        # Gold accent bar on left panel
        acc = slide.shapes.add_shape(1, 0, 0, Inches(0.12), prs.slide_height)
        acc.fill.solid()
        acc.fill.fore_color.rgb = GOLD
        acc.line.fill.background()

        # Title text
        tf = slide.shapes.add_textbox(
            Inches(0.4), Inches(1.8), Inches(4.8), Inches(2.0)
        )
        tf.text_frame.word_wrap = True
        p = tf.text_frame.paragraphs[0]
        p.text = "Weekly\nProductivity\nUpdate"
        p.font.size = Pt(38)
        p.font.bold = True
        p.font.color.rgb = WHITE

        # Meta info
        tf2 = slide.shapes.add_textbox(
            Inches(0.4), Inches(4.2), Inches(4.8), Inches(1.8)
        )
        meta_lines = [
            f"Month: {month_name}",
            f"Week No: {week_number}",
            f"Reporting Date: {report_date}",
            "",
            f"Presented By: {user_name}",
        ]
        tf2.text_frame.word_wrap = True
        for i, line in enumerate(meta_lines):
            p2 = (
                tf2.text_frame.paragraphs[i]
                if i < len(tf2.text_frame.paragraphs)
                else tf2.text_frame.add_paragraph()
            )
            p2.text = line
            p2.font.size = Pt(13)
            p2.font.color.rgb = GOLD if line.startswith("Presented") else WHITE
            if line.startswith("Presented"):
                p2.font.bold = True

        # Right panel — placeholder for logo/badge
        logo_path = "assets/images/felco_logo.png"
        if os.path.exists(logo_path):
            slide.shapes.add_picture(
                logo_path, Inches(6.0), Inches(1.0), Inches(2.5), Inches(1.0)
            )

        summit_path = "assets/images/summit_badge.png"
        if os.path.exists(summit_path):
            slide.shapes.add_picture(
                summit_path, Inches(9.5), Inches(1.5), Inches(3.0), Inches(3.0)
            )

        return slide

    # ── CONTENT SLIDE TEMPLATE ────────────────────────────
    def make_content_slide(title_text, part_label):
        layout = prs.slide_layouts[6]
        slide = prs.slides.add_slide(layout)

        # White background
        bg = slide.shapes.add_shape(1, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = WHITE
        bg.line.fill.background()

        # Top navy bar
        top = slide.shapes.add_shape(1, 0, 0, prs.slide_width, Inches(0.75))
        top.fill.solid()
        top.fill.fore_color.rgb = BLUE_DARK
        top.line.fill.background()

        # Gold left accent
        acc = slide.shapes.add_shape(1, 0, 0, Inches(0.06), Inches(0.75))
        acc.fill.solid()
        acc.fill.fore_color.rgb = GOLD
        acc.line.fill.background()

        # Part label badge
        badge = slide.shapes.add_shape(
            1, Inches(0.2), Inches(0.12), Inches(1.2), Inches(0.45)
        )
        badge.fill.solid()
        badge.fill.fore_color.rgb = GOLD
        badge.line.fill.background()
        tf_b = badge.text_frame
        tf_b.margin_left = Inches(0.05)
        tf_b.margin_right = Inches(0.05)
        p_b = tf_b.paragraphs[0]
        p_b.text = part_label
        p_b.font.size = Pt(9)
        p_b.font.bold = True
        p_b.font.color.rgb = BLUE_DARK
        p_b.alignment = 1  # center

        # Title
        tf = slide.shapes.add_textbox(
            Inches(1.6), Inches(0.1), Inches(10), Inches(0.55)
        )
        p = tf.text_frame.paragraphs[0]
        p.text = title_text
        p.font.size = Pt(15)
        p.font.bold = True
        p.font.color.rgb = WHITE

        return slide

    # ── TABLE HELPER ──────────────────────────────────────
    def add_styled_table(
        slide,
        headers,
        rows,
        x,
        y,
        w,
        planned_cols=None,
        actual_cols=None,
        has_total=False,
    ):
        planned_cols = planned_cols or []
        actual_cols = actual_cols or []

        all_rows = list(rows)
        row_count = len(all_rows) + 1
        col_count = len(headers)

        # Auto row height
        row_h = min(0.38, 5.5 / (row_count + 1))
        tbl_h = row_h * row_count

        shape = slide.shapes.add_table(row_count, col_count, x, y, w, Inches(tbl_h))
        tbl = shape.table

        # Header row
        for ci, h in enumerate(headers):
            cell = tbl.cell(0, ci)
            cell.text = h
            cell.fill.solid()
            cell.fill.fore_color.rgb = BLUE_DARK
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            cell.margin_left = Inches(0.06)
            cell.margin_right = Inches(0.06)
            for para in cell.text_frame.paragraphs:
                para.alignment = 1
                for run in para.runs:
                    run.font.color.rgb = WHITE
                    run.font.bold = True
                    run.font.size = Pt(9)

        # Data rows
        for ri, row in enumerate(all_rows):
            is_total = has_total and ri == len(all_rows) - 1
            is_even = ri % 2 == 0

            for ci, val in enumerate(row):
                cell = tbl.cell(ri + 1, ci)
                cell.text = str(val)
                cell.margin_top = Inches(0.03)
                cell.margin_bottom = Inches(0.03)
                cell.margin_left = Inches(0.06)
                cell.margin_right = Inches(0.06)

                if is_total:
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = BLUE_DARK
                    for para in cell.text_frame.paragraphs:
                        for run in para.runs:
                            run.font.color.rgb = GOLD if ci > 0 else WHITE
                            run.font.bold = True
                            run.font.size = Pt(9)
                elif ci in planned_cols:
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = BLUE_BG
                    for para in cell.text_frame.paragraphs:
                        for run in para.runs:
                            run.font.color.rgb = BLUE_FG
                            run.font.size = Pt(9)
                elif ci in actual_cols:
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = GREEN_BG
                    for para in cell.text_frame.paragraphs:
                        for run in para.runs:
                            run.font.color.rgb = GREEN_FG
                            run.font.size = Pt(9)
                else:
                    if not is_even:
                        cell.fill.solid()
                        cell.fill.fore_color.rgb = LIGHT_GRAY
                    for para in cell.text_frame.paragraphs:
                        for run in para.runs:
                            run.font.size = Pt(9)
                            run.font.color.rgb = RGBColor(30, 41, 59)

        return Inches(tbl_h)

    # ── CHUNKED TABLE ─────────────────────────────────────
    def add_table_with_overflow(
        part_label,
        slide_title,
        headers,
        rows,
        x,
        y,
        w,
        planned_cols=None,
        actual_cols=None,
        has_total=False,
        rows_per_slide=14,
    ):
        planned_cols = planned_cols or []
        actual_cols = actual_cols or []

        # Split data rows into chunks
        data_rows = rows[:-1] if has_total else rows
        total_row = [rows[-1]] if has_total else []

        chunks = [
            data_rows[i : i + rows_per_slide]
            for i in range(0, len(data_rows), rows_per_slide)
        ] or [[]]

        total_pages = len(chunks)

        for page_idx, chunk in enumerate(chunks):
            page_label = f"Page {page_idx+1}/{total_pages}" if total_pages > 1 else ""
            full_title = f"{slide_title}  {page_label}".strip()

            slide = make_content_slide(full_title, part_label)

            # On last page, add total row
            page_rows = chunk
            is_last = page_idx == total_pages - 1
            if is_last and total_row:
                page_rows = chunk + total_row

            add_styled_table(
                slide,
                headers,
                page_rows,
                x,
                y,
                w,
                planned_cols=planned_cols,
                actual_cols=actual_cols,
                has_total=is_last and bool(total_row),
            )

    # ── BUILD PRESENTATION ────────────────────────────────
    make_title_slide()

    # ── PART 1.1 — Planned ────────────────────────────────
    planned = [a for a in activities if a["is_planned"]]
    if planned:
        # Summary by category
        cat_summary = {}
        for a in planned:
            cat = a["category"]
            cat_summary.setdefault(cat, {"p": 0.0, "a": 0.0})
            cat_summary[cat]["p"] += float(a["planned_hours"] or 0)
            cat_summary[cat]["a"] += float(a["actual_hours"] or 0)

        cat_rows = [
            [cat, f"{v['p']:.2f}", f"{v['a']:.2f}"] for cat, v in cat_summary.items()
        ]
        tp = sum(v["p"] for v in cat_summary.values())
        ta = sum(v["a"] for v in cat_summary.values())
        cat_rows.append(["TOTAL", f"{tp:.2f}", f"{ta:.2f}"])

        # Detail rows
        det_rows = []
        for a in planned:
            det_rows.append(
                [
                    a["category"],
                    a["project"][:35] + "…" if len(a["project"]) > 35 else a["project"],
                    (
                        a["activity_task"][:35] + "…"
                        if len(a["activity_task"]) > 35
                        else a["activity_task"]
                    ),
                    f"{float(a['planned_hours'] or 0):.2f}",
                    (
                        f"{float(a['actual_hours'] or 0):.2f}"
                        if float(a.get("actual_hours") or 0) > 0
                        else "—"
                    ),
                ]
            )
        tp2 = sum(float(a["planned_hours"] or 0) for a in planned)
        ta2 = sum(float(a["actual_hours"] or 0) for a in planned)
        det_rows.append(["TOTAL", "", "", f"{tp2:.2f}", f"{ta2:.2f}"])

        slide11 = make_content_slide(
            f"Part 1.1: Weekly Work Summary (Planned) — {month_year} Week {week_number}",
            "1.1",
        )

        # Summary small table (top left)
        add_styled_table(
            slide11,
            ["Category", "Planned Hrs", "Actual Hrs"],
            cat_rows,
            x=Inches(0.3),
            y=Inches(0.85),
            w=Inches(4.2),
            planned_cols=[1],
            actual_cols=[2],
            has_total=True,
        )

        # Detail table (right side)
        add_table_with_overflow(
            "1.1",
            f"Part 1.1: Weekly Work Summary (Planned) — {month_year} Week {week_number}",
            ["Category", "Project / App", "Task/Activity", "Planned", "Actual"],
            det_rows,
            x=Inches(4.7),
            y=Inches(0.85),
            w=Inches(8.4),
            planned_cols=[3],
            actual_cols=[4],
            has_total=True,
        )

    # ── PART 1.2 — Actual ─────────────────────────────────
    with_actual = [a for a in activities if float(a.get("actual_hours") or 0) > 0]

    if with_actual:
        total_act = sum(float(a["actual_hours"]) for a in with_actual)

        rows12 = []
        for a in with_actual:
            ah = float(a["actual_hours"])
            pct = ah / total_act * 100 if total_act > 0 else 0
            rows12.append(
                [
                    a["category"],
                    a["project"][:35] + "…" if len(a["project"]) > 35 else a["project"],
                    (
                        a["activity_task"][:35] + "…"
                        if len(a["activity_task"]) > 35
                        else a["activity_task"]
                    ),
                    f"{ah:.2f}",
                    f"{pct:.1f}%",
                ]
            )
        rows12.append(["TOTAL", "", "", f"{total_act:.2f}", "100.0%"])

        add_table_with_overflow(
            "1.2",
            f"Part 1.2: Weekly Work Summary (Actual) — {month_year} Week {week_number}",
            [
                "Category",
                "Application/Domain",
                "Task/Activity",
                "Actual Hrs",
                "% of Time",
            ],
            rows12,
            x=Inches(0.3),
            y=Inches(0.85),
            w=Inches(12.7),
            actual_cols=[3],
            has_total=True,
        )

    # ── PART 1.3 — Planned vs Actual ──────────────────────
    if activities:
        tp = ta = 0.0
        rows13 = []
        for a in activities:
            ph = float(a["planned_hours"] or 0)
            ah = float(a["actual_hours"] or 0)
            tp += ph
            ta += ah
            rows13.append(
                [
                    a["category"],
                    a["project"][:25] + "…" if len(a["project"]) > 25 else a["project"],
                    (
                        a["activity_task"][:25] + "…"
                        if len(a["activity_task"]) > 25
                        else a["activity_task"]
                    ),
                    "Planned" if a["is_planned"] else "Unplanned",
                    f"{ph:.2f}",
                    f"{ah:.2f}" if ah > 0 else "—",
                    (a.get("remarks") or "—")[:30],
                ]
            )
        rows13.append(["TOTAL", "", "", "", f"{tp:.2f}", f"{ta:.2f}", ""])

        add_table_with_overflow(
            "1.3",
            f"Part 1.3: Weekly Planned vs Actual Analysis — {month_year} Week {week_number}",
            [
                "Category",
                "Project/App",
                "Task/Activity",
                "P/U",
                "Planned",
                "Actual",
                "Remarks",
            ],
            rows13,
            x=Inches(0.3),
            y=Inches(0.85),
            w=Inches(12.7),
            planned_cols=[4],
            actual_cols=[5],
            has_total=True,
        )

    return prs
