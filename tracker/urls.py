from django.urls import path

from . import views

urlpatterns = [
    # Auth
    path("register/", views.RegisterView.as_view(), name="register"),
    path("login/", views.UserLoginView.as_view(), name="login"),
    path("logout/", views.UserLogoutView.as_view(), name="logout"),
    # Dashboard
    path("", views.dashboard, name="dashboard"),
    # Applications
    path("applications/", views.application_list, name="application_list"),
    path("applications/new/", views.application_create, name="application_create"),
    path("applications/<int:pk>/", views.application_detail, name="application_detail"),
    path("applications/<int:pk>/edit/", views.application_update, name="application_update"),
    path("applications/<int:pk>/delete/", views.application_delete, name="application_delete"),
    # Interviews
    path(
        "applications/<int:application_pk>/interviews/new/",
        views.interview_create,
        name="interview_create",
    ),
    path("interviews/<int:pk>/edit/", views.interview_update, name="interview_update"),
    path("interviews/<int:pk>/delete/", views.interview_delete, name="interview_delete"),
    # AI features
    path("applications/<int:pk>/ai/analyze/", views.ai_analyze, name="ai_analyze"),
    path("applications/<int:pk>/ai/match/", views.ai_match, name="ai_match"),
    path("applications/<int:pk>/ai/questions/", views.ai_questions, name="ai_questions"),
]
