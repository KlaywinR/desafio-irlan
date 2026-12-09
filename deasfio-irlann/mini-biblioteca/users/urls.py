from django.urls import path

from .views import RegistrationView, UserLoginView, UserLogoutView

app_name = "users"

urlpatterns = [
    path("entrar/", UserLoginView.as_view(), name="login"),
    path("sair/", UserLogoutView.as_view(), name="logout"),
    path("cadastro/", RegistrationView.as_view(), name="signup"),
]
