import csv
from io import BytesIO
from datetime import datetime, time, timedelta
from django.http import HttpResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


def _get_dtr_rows(profile):
    """Build clean 8.00-hr weekday DTR rows from the student's DailyLog records."""
    logs = profile.daily_logs.order_by("log_date")
    rows = []
    for log in logs:
        hrs = min(float(log.hours_rendered), 8.0)
        start_dt = datetime.combine(log.log_date, time(8, 0))
        break_str = "12:00 PM - 01:00 PM" if hrs >= 6.0 else "None"
        total_mins = int(hrs * 60) + (60 if hrs >= 6.0 else 0)
        end_dt = start_dt + timedelta(minutes=total_mins)

        rows.append({
            "date": log.log_date.strftime("%b %d, %Y"),
            "time_in": start_dt.strftime("%I:%M %p"),
            "break_time": break_str,
            "time_out": end_dt.strftime("%I:%M %p"),
            "task": log.task_summary,
            "hours": f"{hrs:.2f}",
            "status": log.status,
        })
    return rows


def export_student_dtr_csv(profile):
    response = HttpResponse(content_type="text/csv")
    filename = f"DTR_{profile.student_number}_{profile.user.username}.csv"
    response["Content-Disposition"] = f'attachment; filename="{filename}"'

    writer = csv.writer(response)
    writer.writerow(["OJTFlow — Official Daily Time Record (DTR)"])
    writer.writerow(["Student Name", profile.user.full_name, "Student ID", profile.student_number])
    writer.writerow(["Host Organization", profile.organization.name, "Site Address", profile.organization.address])
    writer.writerow(["Approved Hours", f"{profile.approved_hours} / {profile.target_hours} hrs", "Completion", f"{profile.completion_percentage}%"])
    writer.writerow([])
    writer.writerow(["Date", "Time In", "Break Time", "Time Out", "Task Accomplished", "Hours Rendered", "Status"])

    for r in _get_dtr_rows(profile):
        writer.writerow([
            r["date"],
            r["time_in"],
            r["break_time"],
            r["time_out"],
            r["task"],
            r["hours"],
            r["status"],
        ])

    return response


def export_student_dtr_pdf(profile):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=0.5 * inch,
        leftMargin=0.5 * inch,
        topMargin=0.55 * inch,
        bottomMargin=0.55 * inch,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "DTRTitle",
        parent=styles["Heading1"],
        fontSize=15,
        textColor=colors.HexColor("#1e1b4b"),
        spaceAfter=4,
    )
    sub_style = ParagraphStyle(
        "DTRSub",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.HexColor("#475569"),
        spaceAfter=12,
    )
    cell_style = ParagraphStyle(
        "DTRCell",
        parent=styles["Normal"],
        fontSize=8,
        leading=10.5,
        textColor=colors.HexColor("#0f172a"),
    )

    elements = []
    elements.append(Paragraph("OJTFlow — Official Daily Time Record (DTR) &amp; Practicum Summary", title_style))
    elements.append(Paragraph("University of Southern Mindanao • College of Engineering and Information Technology (BSCS)", sub_style))

    # Student & Host Organization Summary Table
    meta_data = [
        ["Trainee Name:", profile.user.full_name, "Student ID:", profile.student_number],
        ["Host Organization:", profile.organization.name, "Supervisor:", profile.organization.supervisor_name],
        ["Site Address:", Paragraph(profile.organization.address, cell_style), "OJT Instructor:", profile.advisor.full_name if profile.advisor else "Lyca Juromay"],
        ["Approved Hours:", f"{profile.approved_hours} / {profile.target_hours} hrs", "Completion Rate:", f"{profile.completion_percentage}%"],
    ]
    meta_table = Table(meta_data, colWidths=[1.25 * inch, 2.55 * inch, 1.25 * inch, 2.45 * inch])
    meta_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f1f5f9")),
        ("BACKGROUND", (2, 0), (2, -1), colors.HexColor("#f1f5f9")),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    elements.append(meta_table)
    elements.append(Spacer(1, 0.2 * inch))

    # Daily Shift & Task Logs Table
    table_data = [["Date", "Time In", "Break", "Time Out", "Task Accomplished", "Hours", "Status"]]
    for r in _get_dtr_rows(profile):
        table_data.append([
            r["date"],
            r["time_in"],
            r["break_time"],
            r["time_out"],
            Paragraph(r["task"], cell_style),
            r["hours"],
            r["status"],
        ])

    dtr_table = Table(
        table_data,
        colWidths=[0.85 * inch, 0.72 * inch, 1.05 * inch, 0.72 * inch, 2.76 * inch, 0.55 * inch, 0.85 * inch],
        repeatRows=1,
    )
    dtr_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4f46e5")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 8.5),
        ("FONTSIZE", (0, 1), (-1, -1), 8),
        ("ALIGN", (5, 0), (6, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    elements.append(dtr_table)
    elements.append(Spacer(1, 0.35 * inch))

    # Sign-off Footer
    sig_data = [
        ["____________________________________", "____________________________________"],
        [f"{profile.organization.supervisor_name}\nHost Organization Supervisor", f"{profile.advisor.full_name if profile.advisor else 'Lyca Juromay'}\nOJT Practicum Instructor"],
    ]
    sig_table = Table(sig_data, colWidths=[3.75 * inch, 3.75 * inch])
    sig_table.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(sig_table)

    doc.build(elements)
    pdf_bytes = buffer.getvalue()
    buffer.close()

    response = HttpResponse(pdf_bytes, content_type="application/pdf")
    filename = f"DTR_{profile.student_number}_{profile.user.username}.pdf"
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response
