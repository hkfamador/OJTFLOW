from decimal import Decimal
from django.db import models
from django.db.models import Sum
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator


class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = "STUDENT", "Student Trainee"
        FACULTY = "FACULTY", "Faculty Advisor / Industry Mentor"

    role = models.CharField(max_length=16, choices=Role.choices, default=Role.STUDENT, db_index=True)
    full_name = models.CharField(max_length=150)

    class Meta:
        db_table = "users"

    def __str__(self):
        return f"{self.full_name} ({self.role})"


class HostOrganization(models.Model):
    """3NF lookup table for partner companies/agencies to avoid transitive dependencies."""
    name = models.CharField(max_length=150, unique=True)
    industry = models.CharField(max_length=100)
    address = models.CharField(max_length=255)
    supervisor_name = models.CharField(max_length=120)

    class Meta:
        db_table = "host_organizations"

    def __str__(self):
        return self.name


class StudentProfile(models.Model):
    """3NF extension of User for Student Trainees."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="student_profile")
    student_number = models.CharField(max_length=32, unique=True, db_index=True)
    program = models.CharField(max_length=80, default="BS Computer Science")
    organization = models.ForeignKey(HostOrganization, on_delete=models.PROTECT, related_name="trainees")
    advisor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={"role": User.Role.FACULTY},
        related_name="advisees",
    )
    target_hours = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal("486.00"))

    class Meta:
        db_table = "student_profiles"

    @property
    def approved_hours(self) -> Decimal:
        total = self.daily_logs.filter(status=DailyLog.Status.APPROVED).aggregate(s=Sum("hours_rendered"))["s"]
        return total or Decimal("0.00")

    @property
    def pending_hours(self) -> Decimal:
        total = self.daily_logs.filter(status=DailyLog.Status.PENDING).aggregate(s=Sum("hours_rendered"))["s"]
        return total or Decimal("0.00")

    @property
    def remaining_hours(self) -> Decimal:
        rem = self.target_hours - self.approved_hours
        return rem if rem > Decimal("0.00") else Decimal("0.00")

    @property
    def completion_percentage(self) -> float:
        if self.target_hours <= 0:
            return 0.0
        pct = float((self.approved_hours / self.target_hours) * 100)
        return round(min(pct, 100.0), 1)

    @property
    def risk_status(self) -> str:
        pct = self.completion_percentage
        if pct >= 55.0:
            return "ON_TRACK"
        if pct >= 35.0:
            return "NEEDS_ATTENTION"
        return "AT_RISK"

    def __str__(self):
        return f"{self.student_number} - {self.user.full_name}"


class ShiftLog(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="shift_logs")
    clock_in = models.DateTimeField(db_index=True)
    clock_out = models.DateTimeField(null=True, blank=True)
    computed_hours = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("0.00"))

    class Meta:
        db_table = "shift_logs"
        ordering = ["-clock_in"]


class DailyLog(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending Review"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="daily_logs")
    log_date = models.DateField(db_index=True)
    task_summary = models.TextField()
    hours_rendered = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.50")), MaxValueValidator(Decimal("16.00"))],
    )
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING, db_index=True)
    advisor_remarks = models.CharField(max_length=255, blank=True, default="")
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="reviewed_logs")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "daily_logs"
        ordering = ["-log_date", "-created_at"]


class WeeklyReport(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="weekly_reports")
    week_number = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(24)])
    pdf_file = models.FileField(upload_to="weekly_reports/%Y/%m/")
    original_filename = models.CharField(max_length=255)
    file_size_bytes = models.PositiveIntegerField()
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "weekly_reports"
        unique_together = ("student", "week_number")
        ordering = ["-week_number"]


class MilestoneEvaluation(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="evaluations")
    evaluator = models.ForeignKey(User, on_delete=models.PROTECT, related_name="given_evaluations")
    milestone_name = models.CharField(max_length=100)
    score = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(0), MaxValueValidator(100)])
    feedback = models.TextField()
    evaluated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "milestone_evaluations"
        ordering = ["-evaluated_at"]
