from django.urls import path
from . import views

urlpatterns = [
    path("", views.landing_view, name="landing"),
    path("auth/", views.auth_view, name="auth"),
    path("logout/", views.logout_view, name="logout"),

    path("student/dashboard/", views.student_dashboard, name="student_dashboard"),
    path("faculty/dashboard/", views.faculty_dashboard, name="faculty_dashboard"),

    path("api/student/shift/toggle/", views.api_student_toggle_shift, name="api_student_toggle_shift"),
    path("api/student/logs/", views.api_student_create_log, name="api_student_create_log"),
    path("api/student/logs/<int:log_id>/", views.api_student_delete_log, name="api_student_delete_log"),
    path("api/student/reports/upload/", views.api_student_upload_pdf, name="api_student_upload_pdf"),
    path("api/student/chart/", views.api_student_chart_data, name="api_student_chart_data"),

    path("api/faculty/students/", views.api_faculty_students, name="api_faculty_students"),
    path("api/faculty/logs/<int:log_id>/review/", views.api_faculty_review_log, name="api_faculty_review_log"),
    path("api/faculty/milestones/", views.api_faculty_grade_milestone, name="api_faculty_grade_milestone"),

    path("reports/export/<str:fmt>/", views.export_report_view, name="export_report"),
]
