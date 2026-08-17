from django.contrib import admin

from .models import AIAnalysis, Interview, JobApplication


class InterviewInline(admin.TabularInline):
    model = Interview
    extra = 0


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ("job_title", "company_name", "user", "status", "application_date")
    list_filter = ("status", "location")
    search_fields = ("job_title", "company_name", "user__username")
    inlines = [InterviewInline]


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ("application", "interview_type", "interview_datetime")
    list_filter = ("interview_type",)


@admin.register(AIAnalysis)
class AIAnalysisAdmin(admin.ModelAdmin):
    list_display = ("application", "created_at", "updated_at")
