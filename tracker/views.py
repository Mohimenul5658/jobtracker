from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView

from . import ai_utils
from .forms import (
    InterviewForm,
    JobApplicationForm,
    RegisterForm,
    ResumeMatchForm,
    StyledAuthenticationForm,
)
from .models import AIAnalysis, Interview, JobApplication


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------
class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = "registration/register.html"
    success_url = reverse_lazy("login")

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Account created successfully. Please log in.")
        return response


class UserLoginView(LoginView):
    template_name = "registration/login.html"
    authentication_form = StyledAuthenticationForm


class UserLogoutView(LogoutView):
    next_page = reverse_lazy("login")


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------
@login_required
def dashboard(request):
    applications = JobApplication.objects.filter(user=request.user)

    status_counts = {
        key: applications.filter(status=key).count()
        for key, _label in JobApplication.STATUS_CHOICES
    }

    recent_applications = applications.order_by("-created_at")[:5]

    upcoming_interviews = (
        Interview.objects.filter(
            application__user=request.user, interview_datetime__gte=timezone.now()
        )
        .select_related("application")
        .order_by("interview_datetime")[:5]
    )

    context = {
        "total_applications": applications.count(),
        "status_counts": status_counts,
        "status_choices": JobApplication.STATUS_CHOICES,
        "recent_applications": recent_applications,
        "upcoming_interviews": upcoming_interviews,
    }
    return render(request, "tracker/dashboard.html", context)


# ---------------------------------------------------------------------------
# Job Application CRUD
# ---------------------------------------------------------------------------
@login_required
def application_list(request):
    applications = JobApplication.objects.filter(user=request.user)

    query = request.GET.get("q", "").strip()
    status_filter = request.GET.get("status", "").strip()
    location_filter = request.GET.get("location", "").strip()
    category_filter = request.GET.get("category", "").strip()

    if query:
        applications = applications.filter(
            Q(job_title__icontains=query) | Q(company_name__icontains=query)
        )
    if status_filter:
        applications = applications.filter(status=status_filter)
    if location_filter:
        applications = applications.filter(location__icontains=location_filter)
    if category_filter:
        applications = applications.filter(category__icontains=category_filter)

    context = {
        "applications": applications,
        "status_choices": JobApplication.STATUS_CHOICES,
        "query": query,
        "status_filter": status_filter,
        "location_filter": location_filter,
        "category_filter": category_filter,
    }
    return render(request, "tracker/application_list.html", context)


@login_required
def application_detail(request, pk):
    application = get_object_or_404(JobApplication, pk=pk, user=request.user)
    interviews = application.interviews.all()
    ai_analysis = getattr(application, "ai_analysis", None)
    resume_form = ResumeMatchForm()
    return render(
        request,
        "tracker/application_detail.html",
        {
            "application": application,
            "interviews": interviews,
            "ai_analysis": ai_analysis,
            "resume_form": resume_form,
        },
    )


@login_required
def application_create(request):
    if request.method == "POST":
        form = JobApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.save()
            messages.success(request, "Job application created.")
            return redirect("application_detail", pk=application.pk)
    else:
        form = JobApplicationForm()
    return render(request, "tracker/application_form.html", {"form": form, "is_edit": False})


@login_required
def application_update(request, pk):
    application = get_object_or_404(JobApplication, pk=pk, user=request.user)
    if request.method == "POST":
        form = JobApplicationForm(request.POST, instance=application)
        if form.is_valid():
            form.save()
            messages.success(request, "Job application updated.")
            return redirect("application_detail", pk=application.pk)
    else:
        form = JobApplicationForm(instance=application)
    return render(
        request,
        "tracker/application_form.html",
        {"form": form, "is_edit": True, "application": application},
    )


@login_required
def application_delete(request, pk):
    application = get_object_or_404(JobApplication, pk=pk, user=request.user)
    if request.method == "POST":
        application.delete()
        messages.success(request, "Job application deleted.")
        return redirect("application_list")
    return render(request, "tracker/application_confirm_delete.html", {"application": application})


# ---------------------------------------------------------------------------
# Interview management
# ---------------------------------------------------------------------------
@login_required
def interview_create(request, application_pk):
    application = get_object_or_404(JobApplication, pk=application_pk, user=request.user)
    if request.method == "POST":
        form = InterviewForm(request.POST)
        if form.is_valid():
            interview = form.save(commit=False)
            interview.application = application
            interview.save()
            messages.success(request, "Interview added.")
            return redirect("application_detail", pk=application.pk)
    else:
        form = InterviewForm()
    return render(
        request,
        "tracker/interview_form.html",
        {"form": form, "application": application, "is_edit": False},
    )


@login_required
def interview_update(request, pk):
    interview = get_object_or_404(Interview, pk=pk, application__user=request.user)
    if request.method == "POST":
        form = InterviewForm(request.POST, instance=interview)
        if form.is_valid():
            form.save()
            messages.success(request, "Interview updated.")
            return redirect("application_detail", pk=interview.application.pk)
    else:
        form = InterviewForm(instance=interview)
    return render(
        request,
        "tracker/interview_form.html",
        {"form": form, "application": interview.application, "is_edit": True},
    )


@login_required
def interview_delete(request, pk):
    interview = get_object_or_404(Interview, pk=pk, application__user=request.user)
    application_pk = interview.application.pk
    if request.method == "POST":
        interview.delete()
        messages.success(request, "Interview removed.")
        return redirect("application_detail", pk=application_pk)
    return render(request, "tracker/interview_confirm_delete.html", {"interview": interview})


# ---------------------------------------------------------------------------
# AI Features
# ---------------------------------------------------------------------------
@login_required
def ai_analyze(request, pk):
    """Run (or re-run) the AI job description analyzer for an application."""
    application = get_object_or_404(JobApplication, pk=pk, user=request.user)

    if request.method == "POST":
        result = ai_utils.analyze_job_description(application.job_description)

        if "error" in result:
            messages.error(request, f"AI analysis failed: {result['error']}")
            return redirect("application_detail", pk=application.pk)

        analysis, _created = AIAnalysis.objects.get_or_create(application=application)
        analysis.summary = result.get("summary", "")
        analysis.required_skills = result.get("required_skills", "")
        analysis.required_experience = result.get("required_experience", "")
        analysis.important_technologies = result.get("important_technologies", "")
        analysis.interview_prep = result.get("interview_prep", "")
        analysis.save()
        messages.success(request, "AI analysis complete.")

    return redirect("application_detail", pk=application.pk)


@login_required
def ai_match(request, pk):
    """Optional AI feature: compare a pasted resume against the job description."""
    application = get_object_or_404(JobApplication, pk=pk, user=request.user)

    if request.method == "POST":
        form = ResumeMatchForm(request.POST)
        if form.is_valid():
            result = ai_utils.match_resume_to_job(
                application.job_description, form.cleaned_data["resume_text"]
            )
            analysis, _created = AIAnalysis.objects.get_or_create(application=application)
            analysis.match_analysis = result
            analysis.save()
            messages.success(request, "Resume match analysis complete.")

    return redirect("application_detail", pk=application.pk)


@login_required
def ai_questions(request, pk):
    """Optional AI feature: generate likely interview questions for the role."""
    application = get_object_or_404(JobApplication, pk=pk, user=request.user)

    if request.method == "POST":
        result = ai_utils.generate_interview_questions(application.job_description)
        analysis, _created = AIAnalysis.objects.get_or_create(application=application)
        analysis.interview_questions = result
        analysis.save()
        messages.success(request, "Interview questions generated.")

    return redirect("application_detail", pk=application.pk)
