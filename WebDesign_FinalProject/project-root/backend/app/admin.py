from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, HostOrganization, StudentProfile, ShiftLog, DailyLog, WeeklyReport, MilestoneEvaluation

admin.site.register(User, UserAdmin)
admin.site.register(HostOrganization)
admin.site.register(StudentProfile)
admin.site.register(ShiftLog)
admin.site.register(DailyLog)
admin.site.register(WeeklyReport)
admin.site.register(MilestoneEvaluation)
