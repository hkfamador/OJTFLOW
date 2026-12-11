import json
from decimal import Decimal, InvalidOperation
from datetime import date, datetime, time, timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST, require_GET
from django.db.models import Q

from .models import User, HostOrganization, StudentProfile, ShiftLog, DailyLog, WeeklyReport, MilestoneEvaluation
from .pdf_exporter import export_student_dtr_csv, export_student_dtr_pdf


def _attach_shift_times(logs):
    log_list = list(logs)
    if not log_list:
        return log_list
    student_ids = {l.student_id for l in log_list}
    shifts = ShiftLog.objects.filter(student_id__in=student_ids).order_by("-clock_in")
    shift_map = {}
    for s in shifts:
        local_in = timezone.localtime(s.clock_in)
        key = (s.student_id, local_in.date())
        if key not in shift_map:
            shift_map[key] = s

    for l in log_list:
        s = shift_map.get((l.student_id, l.log_date))
        if s:
            local_in = timezone.localtime(s.clock_in)
            l.display_time_in = local_in.strftime("%I:%M:%S %p")
            if s.clock_out:
                l.display_time_out = timezone.localtime(s.clock_out).strftime("%I:%M:%S %p")
            else:
                l.display_time_out = "Active Shift (In Progress)"
            l.display_break_time = "12:00 PM – 01:00 PM (1.0 hr)" if float(l.hours_rendered) >= 6 else "None (Short shift)"
            l.display_source = "Recorded via Live Shift Clock-In/Out"
        else:
            start_dt = datetime.combine(l.log_date, time(8, 0))
            total_mins = int(float(l.hours_rendered) * 60) + (60 if float(l.hours_rendered) >= 6 else 0)
            end_dt = start_dt + timedelta(minutes=total_mins)
            l.display_time_in = start_dt.strftime("%I:%M %p")
            l.display_time_out = end_dt.strftime("%I:%M %p")
            l.display_break_time = "12:00 PM – 01:00 PM (1.0 hr)" if float(l.hours_rendered) >= 6 else "None (Short shift)"
            l.display_source = "Standard Shift Schedule (Manual Entry)"
    return log_list


def landing_view(request):
    if request.user.is_authenticated:
        return redirect("/student/dashboard/" if request.user.role == User.Role.STUDENT else "/faculty/dashboard/")
    return render(request, "landing.html")


@require_http_methods(["GET", "POST"])
def auth_view(request):
    if request.user.is_authenticated:
        return redirect("/student/dashboard/" if request.user.role == User.Role.STUDENT else "/faculty/dashboard/")

    if request.method == "POST":
        action = request.POST.get("action", "login")
        if action == "login":
            username = request.POST.get("username", "").strip()
            password = request.POST.get("password", "")
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect("/student/dashboard/" if user.role == User.Role.STUDENT else "/faculty/dashboard/")
            messages.error(request, "Invalid username or password. Try the demo credentials or register a new account.")
        elif action == "register":
            full_name = request.POST.get("full_name", "").strip()
            username = request.POST.get("username", "").strip()
            email = request.POST.get("email", "").strip()
            password = request.POST.get("password", "")
            role = request.POST.get("role", User.Role.STUDENT)
            student_number = request.POST.get("student_number", "").strip()
            company_name = request.POST.get("company_name", "USM Information & Communications Technology Office").strip()

            if len(password) < 8 or not full_name or not username:
                messages.error(request, "Please fill all required fields and use at least an 8-character password.")
            elif User.objects.filter(username=username).exists():
                messages.error(request, "That username is already taken.")
            else:
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    full_name=full_name,
                    role=role if role in (User.Role.STUDENT, User.Role.FACULTY) else User.Role.STUDENT,
                )
                if user.role == User.Role.STUDENT:
                    org, _ = HostOrganization.objects.get_or_create(
                        name=company_name or "USM ICT Office",
                        defaults={"industry": "Information Technology", "address": "Kabacan, Cotabato", "supervisor_name": "HR Supervisor"},
                    )
                    advisor = User.objects.filter(role=User.Role.FACULTY).first()
                    StudentProfile.objects.create(
                        user=user,
                        student_number=student_number or f"2023-{user.id:05d}",
                        organization=org,
                        advisor=advisor,
                    )
                login(request, user)
                return redirect("/student/dashboard/" if user.role == User.Role.STUDENT else "/faculty/dashboard/")

    return render(request, "auth.html")


@require_http_methods(["GET", "POST"])
def logout_view(request):
    logout(request)
    request.session.flush()
    return redirect("/")


@require_GET
def student_dashboard(request):
    profile = get_object_or_404(StudentProfile, user=request.user)
    active_shift = profile.shift_logs.filter(clock_out__isnull=True).first()
    daily_logs = _attach_shift_times(profile.daily_logs.all())
    context = {
        "profile": profile,
        "active_shift": active_shift,
        "shift_logs": profile.shift_logs.all()[:8],
        "daily_logs": daily_logs,
        "weekly_reports": profile.weekly_reports.all(),
        "evaluations": profile.evaluations.all(),
        "today": date.today().isoformat(),
    }
    return render(request, "student_dashboard.html", context)


@require_GET
def faculty_dashboard(request):
    students = StudentProfile.objects.select_related("user", "organization").all()
    pending_qs = DailyLog.objects.select_related("student__user", "student__organization").filter(status=DailyLog.Status.PENDING)
    pending_logs = _attach_shift_times(pending_qs)
    evaluations = MilestoneEvaluation.objects.select_related("student__user").all()[:10]
    context = {
        "students": students,
        "pending_logs": pending_logs,
        "evaluations": evaluations,
        "total_students": students.count(),
        "pending_count": len(pending_logs),
        "on_track_count": sum(1 for s in students if s.risk_status == "ON_TRACK"),
        "at_risk_count": sum(1 for s in students if s.risk_status == "AT_RISK"),
    }
    return render(request, "faculty_dashboard.html", context)


@require_POST
def api_student_toggle_shift(request):
    profile = get_object_or_404(StudentProfile, user=request.user)
    now = timezone.now()
    active_shift = profile.shift_logs.filter(clock_out__isnull=True).first()

    if active_shift is None:
        shift = ShiftLog.objects.create(student=profile, clock_in=now)
        return JsonResponse({
            "state": "CLOCKED_IN",
            "shift_id": shift.id,
            "clock_in": shift.clock_in.strftime("%I:%M:%S %p"),
            "clock_in_iso": shift.clock_in.isoformat(),
            "message": "Shift started. Timer is running.",
        })
    else:
        active_shift.clock_out = now
        elapsed_seconds = max((now - active_shift.clock_in).total_seconds(), 1800)
        hours = round(Decimal(elapsed_seconds) / Decimal(3600), 2)
        active_shift.computed_hours = hours
        active_shift.save()
        return JsonResponse({
            "state": "CLOCKED_OUT",
            "hours_logged": float(hours),
            "message": f"Clocked out. {hours:.2f} hrs recorded.",
        })


@require_POST
def api_student_create_log(request):
    profile = get_object_or_404(StudentProfile, user=request.user)
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON payload."}, status=400)

    log_date_str = str(payload.get("log_date", "")).strip()
    task_summary = str(payload.get("task_summary", "")).strip()
    try:
        hours_rendered = Decimal(str(payload.get("hours_rendered", "0")))
    except InvalidOperation:
        return JsonResponse({"error": "Invalid hours format."}, status=400)

    if not log_date_str or len(task_summary) < 10:
        return JsonResponse({"error": "Task description must be at least 10 characters."}, status=400)
    if hours_rendered < Decimal("0.50") or hours_rendered > Decimal("16.00"):
        return JsonResponse({"error": "Hours must be between 0.50 and 16.00."}, status=400)

    log = DailyLog.objects.create(
        student=profile,
        log_date=log_date_str,
        task_summary=task_summary,
        hours_rendered=hours_rendered,
    )
    _attach_shift_times([log])
    return JsonResponse({
        "id": log.id,
        "student_name": profile.user.full_name,
        "log_date": str(log.log_date),
        "task_summary": log.task_summary,
        "hours_rendered": float(log.hours_rendered),
        "status": log.status,
        "time_in": log.display_time_in,
        "time_out": log.display_time_out,
        "break_time": log.display_break_time,
        "time_source": log.display_source,
        "pending_hours": float(profile.pending_hours),
    }, status=201)


@require_http_methods(["DELETE"])
def api_student_delete_log(request, log_id):
    profile = get_object_or_404(StudentProfile, user=request.user)
    log = get_object_or_404(DailyLog, id=log_id, student=profile)
    if log.status == DailyLog.Status.APPROVED:
        return JsonResponse({"error": "Approved logs cannot be deleted."}, status=400)
    log.delete()
    return JsonResponse({"deleted_id": log_id, "pending_hours": float(profile.pending_hours)})


@require_POST
def api_student_upload_pdf(request):
    profile = get_object_or_404(StudentProfile, user=request.user)
    uploaded = request.FILES.get("pdf_file")
    week_number = request.POST.get("week_number", "1")

    if not uploaded:
        return JsonResponse({"error": "No PDF file provided."}, status=400)
    if uploaded.size > 5 * 1024 * 1024:
        return JsonResponse({"error": "File exceeds maximum 5 MB limit."}, status=400)
    if uploaded.content_type != "application/pdf" or not uploaded.name.lower().endswith(".pdf"):
        return JsonResponse({"error": "Invalid MIME type. Only PDF files are accepted."}, status=400)

    header = uploaded.read(5)
    uploaded.seek(0)
    if header != b"%PDF-":
        return JsonResponse({"error": "File signature check failed. Corrupted or spoofed PDF."}, status=400)

    report, _ = WeeklyReport.objects.update_or_create(
        student=profile,
        week_number=int(week_number),
        defaults={
            "pdf_file": uploaded,
            "original_filename": uploaded.name,
            "file_size_bytes": uploaded.size,
        },
    )
    return JsonResponse({
        "id": report.id,
        "week_number": report.week_number,
        "filename": report.original_filename,
        "size_kb": round(report.file_size_bytes / 1024, 1),
    }, status=201)


@require_GET
def api_student_chart_data(request):
    profile = get_object_or_404(StudentProfile, user=request.user)
    logs = profile.daily_logs.order_by("log_date")[:10]
    return JsonResponse({
        "labels": [l.log_date.strftime("%b %d") for l in logs],
        "approved": [float(l.hours_rendered) if l.status == DailyLog.Status.APPROVED else 0 for l in logs],
        "pending": [float(l.hours_rendered) if l.status == DailyLog.Status.PENDING else 0 for l in logs],
    })


@require_GET
def api_faculty_students(request):
    risk = request.GET.get("risk", "ALL").upper()
    query = request.GET.get("q", "").strip()

    qs = StudentProfile.objects.select_related("user", "organization").all().order_by("user__full_name")
    if query:
        qs = qs.filter(
            Q(user__full_name__icontains=query) | Q(user__username__icontains=query)
            | Q(student_number__icontains=query)
            | Q(organization__name__icontains=query)
            | Q(organization__supervisor_name__icontains=query)
            | Q(organization__address__icontains=query)
        )

    results = []
    counts = {"ON_TRACK": 0, "NEEDS_ATTENTION": 0, "AT_RISK": 0}
    for s in qs:
        status = s.risk_status
        counts[status] += 1
        if risk != "ALL" and status != risk:
            continue
        results.append({
            "id": s.id,
            "student_number": s.student_number,
            "full_name": s.user.full_name,
            "organization": s.organization.name,
            "org_industry": s.organization.industry,
            "org_address": s.organization.address,
            "org_supervisor": s.organization.supervisor_name,
            "approved_hours": float(s.approved_hours),
            "target_hours": float(s.target_hours),
            "completion_pct": s.completion_percentage,
            "risk_status": status,
        })

    return JsonResponse({"students": results, "distribution": counts})


@require_POST
def api_faculty_review_log(request, log_id):
    log = get_object_or_404(DailyLog, id=log_id)
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON."}, status=400)

    decision = payload.get("decision", "").upper()
    remarks = str(payload.get("remarks", "")).strip()
    if decision not in (DailyLog.Status.APPROVED, DailyLog.Status.REJECTED):
        return JsonResponse({"error": "Decision must be APPROVED or REJECTED."}, status=400)

    log.status = decision
    log.advisor_remarks = remarks
    log.reviewed_by = request.user
    log.save()

    return JsonResponse({
        "log_id": log.id,
        "status": log.status,
        "student_approved_hours": float(log.student.approved_hours),
        "student_completion_pct": log.student.completion_percentage,
    })


@require_POST
def api_faculty_grade_milestone(request):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON."}, status=400)

    student = get_object_or_404(StudentProfile, id=payload.get("student_id"))
    milestone_name = str(payload.get("milestone_name", "")).strip()
    feedback = str(payload.get("feedback", "")).strip()
    try:
        score = Decimal(str(payload.get("score", "0")))
    except InvalidOperation:
        return JsonResponse({"error": "Invalid numeric score."}, status=400)

    if not milestone_name or score < 0 or score > 100:
        return JsonResponse({"error": "Milestone name required and score must be 0-100."}, status=400)

    ev = MilestoneEvaluation.objects.create(
        student=student,
        evaluator=request.user,
        milestone_name=milestone_name,
        score=score,
        feedback=feedback,
    )
    return JsonResponse({
        "id": ev.id,
        "student_name": student.user.full_name,
        "milestone_name": ev.milestone_name,
        "score": float(ev.score),
    }, status=201)


@require_GET
def export_report_view(request, fmt):
    if request.user.role == User.Role.STUDENT:
        profile = get_object_or_404(StudentProfile, user=request.user)
    else:
        student_id = request.GET.get("student_id")
        profile = get_object_or_404(StudentProfile, id=student_id) if student_id else StudentProfile.objects.first()

    if fmt == "csv":
        return export_student_dtr_csv(profile)
    return export_student_dtr_pdf(profile)


