from django.contrib.auth.views import LoginView
from django.urls import include, path
from django.views.generic import TemplateView

from .forms import LoginForm
from .views import ProfileView, SignupView

urlpatterns = [
    path("signup/", SignupView.as_view(), name="signup"),
    path(
        "signup/done/",
        TemplateView.as_view(template_name="registration/signup_done.html"),
        name="signup_done",
    ),
    path("profile/", ProfileView.as_view(), name="profile"),
    path(
        "login/",
        LoginView.as_view(authentication_form=LoginForm),
        name="login",
    ),
    path("", include("django.contrib.auth.urls")),
]
