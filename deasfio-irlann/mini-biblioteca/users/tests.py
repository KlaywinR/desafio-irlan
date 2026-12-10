from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from biblioteca.models import Author, Book


class AuthenticationTests(TestCase):
    def test_registration_form_is_in_portuguese(self):
        response = self.client.get(reverse("users:signup"))

        self.assertContains(response, "<label for=\"id_first_name\">Nome:</label>")
        self.assertContains(response, "<label for=\"id_last_name\">Sobrenome:</label>")
        self.assertContains(response, "<label for=\"id_email\">E-mail:</label>")
        self.assertContains(response, "<label for=\"id_password1\">Senha:</label>")
        self.assertContains(
            response,
            "<label for=\"id_password2\">Confirme a senha:</label>",
        )
        self.assertContains(response, "Use pelo menos 8 caracteres.")
        self.assertNotContains(response, "Password")

    def test_registration_password_mismatch_error_is_in_portuguese(self):
        response = self.client.post(
            reverse("users:signup"),
            {
                "email": "senhas@example.com",
                "password1": "Senha-segura-123",
                "password2": "Senha-diferente-456",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "As senhas informadas não coincidem.")

    def test_header_shows_actions_for_visitors_and_name_for_signed_in_users(self):
        response = self.client.get(reverse("users:login"))
        self.assertContains(response, "Entrar")
        self.assertContains(response, "Cadastre-se")

        user = get_user_model().objects.create_user(
            email="nome@example.com",
            password="Senha-segura-123",
            first_name="Leitor",
        )
        self.client.force_login(user)

        response = self.client.get(reverse("book_list"))
        self.assertContains(response, "Leitor")
        self.assertContains(response, "Sair")
        self.assertNotContains(response, "Cadastre-se")

    def test_registration_requires_unique_email(self):
        signup_url = reverse("users:signup")
        first_response = self.client.post(
            signup_url,
            {
                "email": "leitor@example.com",
                "password1": "Senha-segura-123",
                "password2": "Senha-segura-123",
            },
        )

        self.assertRedirects(first_response, reverse("users:login"))
        self.assertTrue(
            get_user_model().objects.filter(email="leitor@example.com").exists()
        )

        duplicate_response = self.client.post(
            signup_url,
            {
                "email": "leitor@example.com",
                "password1": "Senha-segura-123",
                "password2": "Senha-segura-123",
            },
        )
        self.assertEqual(duplicate_response.status_code, 200)
        self.assertIn("email", duplicate_response.context["form"].errors)

    def test_login_uses_email_and_redirects_to_book_list(self):
        get_user_model().objects.create_user(
            email="login@example.com",
            password="Senha-segura-123",
        )

        response = self.client.post(
            reverse("users:login"),
            {"username": "login@example.com", "password": "Senha-segura-123"},
        )

        self.assertRedirects(response, reverse("book_list"))
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_login_accepts_csrf_token_from_login_page(self):
        user = get_user_model().objects.create_user(
            email="csrf-login@example.com",
            password="Senha-segura-123",
        )
        client = Client(enforce_csrf_checks=True)
        login_url = reverse("users:login")

        page = client.get(login_url)

        self.assertEqual(page.status_code, 200)
        self.assertIn("csrftoken", page.cookies)
        self.assertContains(page, 'name="csrfmiddlewaretoken"')

        response = client.post(
            login_url,
            {
                "username": user.email,
                "password": "Senha-segura-123",
                "csrfmiddlewaretoken": page.cookies["csrftoken"].value,
            },
        )

        self.assertRedirects(response, reverse("book_list"))

    def test_logout_redirects_to_login(self):
        user = get_user_model().objects.create_user(
            email="logout@example.com",
            password="Senha-segura-123",
        )
        self.client.force_login(user)

        response = self.client.post(reverse("users:logout"))

        self.assertRedirects(response, reverse("users:login"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_all_library_views_require_authentication(self):
        author = Author.objects.create(name="Autora")
        book = Book.objects.create(title="Livro", year_of_publication=2020)
        urls = [
            reverse("book_list"),
            reverse("author_create"),
            reverse("author_detail", args=[author.pk]),
            reverse("book_create"),
            reverse("book_edit", args=[book.pk]),
            reverse("book_delete", args=[book.pk]),
            reverse("sobre"),
        ]

        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertRedirects(
                    response,
                    f"{reverse('users:login')}?next={url}",
                )
