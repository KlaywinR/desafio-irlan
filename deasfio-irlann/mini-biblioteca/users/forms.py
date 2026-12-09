from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import User


class EmailAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(
        label="E-mail",
        widget=forms.EmailInput(attrs={"autofocus": True}),
    )


class RegistrationForm(UserCreationForm):
    error_messages = {
        "password_mismatch": "As senhas informadas não coincidem.",
    }

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")
        labels = {
            "first_name": "Nome",
            "last_name": "Sobrenome",
            "email": "E-mail",
        }
        error_messages = {
            "email": {
                "unique": "Este e-mail já está cadastrado.",
            },
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].label = "Senha"
        self.fields["password1"].help_text = (
            "Use pelo menos 8 caracteres. Evite senhas comuns, apenas numéricas "
            "ou parecidas com seus dados pessoais."
        )
        self.fields["password2"].label = "Confirme a senha"
        self.fields["password2"].help_text = "Digite a mesma senha novamente."
