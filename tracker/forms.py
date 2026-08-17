from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import Interview, JobApplication


class StyledAuthenticationForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"


class JobApplicationForm(forms.ModelForm):
    class Meta:
        model = JobApplication
        fields = [
            "job_title",
            "company_name",
            "job_description",
            "location",
            "category",
            "salary",
            "job_url",
            "application_date",
            "status",
            "notes",
        ]
        widgets = {
            "job_title": forms.TextInput(attrs={"class": "form-control"}),
            "company_name": forms.TextInput(attrs={"class": "form-control"}),
            "job_description": forms.Textarea(attrs={"class": "form-control", "rows": 6}),
            "location": forms.TextInput(attrs={"class": "form-control"}),
            "category": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g. Backend, Remote"}
            ),
            "salary": forms.TextInput(attrs={"class": "form-control"}),
            "job_url": forms.URLInput(attrs={"class": "form-control"}),
            "application_date": forms.DateInput(
                attrs={"class": "form-control", "type": "date"}
            ),
            "status": forms.Select(attrs={"class": "form-select"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
        }


class InterviewForm(forms.ModelForm):
    class Meta:
        model = Interview
        fields = ["interview_datetime", "interview_type", "meeting_link", "notes"]
        widgets = {
            "interview_datetime": forms.DateTimeInput(
                attrs={"class": "form-control", "type": "datetime-local"}
            ),
            "interview_type": forms.Select(attrs={"class": "form-select"}),
            "meeting_link": forms.URLInput(attrs={"class": "form-control"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


class ResumeMatchForm(forms.Form):
    resume_text = forms.CharField(
        label="Paste your resume text",
        widget=forms.Textarea(
            attrs={"class": "form-control", "rows": 10, "placeholder": "Paste resume text here..."}
        ),
    )
