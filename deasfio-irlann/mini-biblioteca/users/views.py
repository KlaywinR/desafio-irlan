from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy
from django.views.generic import CreateView

from .forms import EmailAuthenticationForm, RegistrationForm


class UserLoginView(LoginView):
    authentication_form = EmailAuthenticationForm
    template_name = "users/login.html"


class UserLogoutView(LogoutView):
    next_page = reverse_lazy("users:login")


class RegistrationView(CreateView):
    form_class = RegistrationForm
    template_name = "users/signup.html"
    success_url = reverse_lazy("users:login")
