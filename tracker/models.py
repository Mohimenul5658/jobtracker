from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone


class JobApplication(models.Model):
    """A single job application tracked by a user."""

    STATUS_WISHLIST = "wishlist"
    STATUS_APPLIED = "applied"
    STATUS_SCREENING = "screening"
    STATUS_INTERVIEW = "interview"
    STATUS_SELECTED = "selected"
    STATUS_REJECTED = "rejected"

    STATUS_CHOICES = [
        (STATUS_WISHLIST, "Wishlist"),
        (STATUS_APPLIED, "Applied"),
        (STATUS_SCREENING, "Screening"),
        (STATUS_INTERVIEW, "Interview"),
        (STATUS_SELECTED, "Selected"),
        (STATUS_REJECTED, "Rejected"),
    ]

    # Simple, user-editable category/tag field (comma separated tags allowed)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="applications"
    )
    job_title = models.CharField(max_length=200)
    company_name = models.CharField(max_length=200)
    job_description = models.TextField(blank=True)
    location = models.CharField(max_length=200, blank=True)
    category = models.CharField(
        max_length=150, blank=True, help_text="e.g. Backend, Remote, Internship (comma separated)"
    )
    salary = models.CharField(max_length=100, blank=True)
    job_url = models.URLField(max_length=500, blank=True)
    application_date = models.DateField(default=timezone.localdate)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_WISHLIST)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.job_title} @ {self.company_name}"

    def get_absolute_url(self):
        return reverse("application_detail", kwargs={"pk": self.pk})

    @property
    def tag_list(self):
        return [t.strip() for t in self.category.split(",") if t.strip()]

    @property
    def status_badge_class(self):
        return {
            self.STATUS_WISHLIST: "secondary",
            self.STATUS_APPLIED: "info",
            self.STATUS_SCREENING: "primary",
            self.STATUS_INTERVIEW: "warning",
            self.STATUS_SELECTED: "success",
            self.STATUS_REJECTED: "danger",
        }.get(self.status, "secondary")


class Interview(models.Model):
    """An interview round attached to a job application."""

    TYPE_PHONE = "phone"
    TYPE_VIDEO = "video"
    TYPE_ONSITE = "onsite"
    TYPE_TECHNICAL = "technical"
    TYPE_HR = "hr"
    TYPE_OTHER = "other"

    TYPE_CHOICES = [
        (TYPE_PHONE, "Phone Screen"),
        (TYPE_VIDEO, "Video Call"),
        (TYPE_ONSITE, "Onsite"),
        (TYPE_TECHNICAL, "Technical Round"),
        (TYPE_HR, "HR Round"),
        (TYPE_OTHER, "Other"),
    ]

    application = models.ForeignKey(
        JobApplication, on_delete=models.CASCADE, related_name="interviews"
    )
    interview_datetime = models.DateTimeField()
    interview_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default=TYPE_VIDEO)
    meeting_link = models.URLField(max_length=500, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["interview_datetime"]

    def __str__(self):
        return f"{self.get_interview_type_display()} - {self.application}"

    @property
    def is_upcoming(self):
        return self.interview_datetime >= timezone.now()


class AIAnalysis(models.Model):
    """Stores the result of AI analysis performed on a job description."""

    application = models.OneToOneField(
        JobApplication, on_delete=models.CASCADE, related_name="ai_analysis"
    )
    summary = models.TextField(blank=True)
    required_skills = models.TextField(blank=True)
    required_experience = models.TextField(blank=True)
    important_technologies = models.TextField(blank=True)
    interview_prep = models.TextField(blank=True)

    # Optional AI features
    match_analysis = models.TextField(blank=True)
    interview_questions = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"AI Analysis for {self.application}"
