from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.sessions.middleware import SessionMiddleware
from django.core.management import call_command
from django.core.management.base import CommandError
from django.http import HttpResponse
from django.test import Client, RequestFactory, TestCase, override_settings
from django.urls import reverse


class HealthCheckTests(TestCase):
    def test_login_page_does_not_disclose_demo_credentials(self):
        response = self.client.get(reverse("accounts:login"))

        self.assertNotContains(response, "demo_")

    @override_settings(DEBUG=False)
    def test_python_source_paths_are_not_served_as_web_pages(self):
        for path in ("/manage.py", "/config/settings.py", "/apps/core/views.py"):
            with self.subTest(path=path):
                response = self.client.get(path)

                self.assertEqual(response.status_code, 404)
                self.assertNotContains(response, "Traceback", status_code=404)
                self.assertNotContains(response, "SECRET_KEY", status_code=404)

    @override_settings(DEPLOYMENT_MODE="cloudflare_quick_tunnel", DEBUG=False)
    def test_public_publisher_disables_seeded_demo_accounts(self):
        user = get_user_model().objects.create_user(
            username="pharmacy_demo",
            email="pharmacy@demo.test",
            password="local-only-password",
            is_pharmacy=True,
        )

        call_command("disable_demo_accounts")

        user.refresh_from_db()
        self.assertFalse(user.is_active)

    @override_settings(DEPLOYMENT_MODE="cloudflare_quick_tunnel", DEBUG=False)
    def test_demo_seed_command_is_rejected_outside_development(self):
        with self.assertRaises(CommandError):
            call_command("seed_demo")

    def test_health_without_trailing_slash(self):
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok", "database": "ok"})

    def test_health_with_trailing_slash(self):
        response = self.client.get("/health/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_health_needs_no_login(self):
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)

    def test_language_switch_enables_arabic_rtl_layout(self):
        response = self.client.post(
            "/i18n/setlang/",
            {"language": "ar", "next": "/"},
        )

        self.assertRedirects(response, "/", fetch_redirect_response=False)
        self.assertEqual(response.cookies["django_language"].value, "ar")

        landing = self.client.get("/", HTTP_COOKIE="django_language=ar")
        self.assertContains(landing, '<html lang="ar" dir="rtl">')
        self.assertContains(landing, "اعثر على ما تحتاجه.")
        self.assertContains(landing, "تسجيل الدخول")
        self.assertContains(landing, "انضم كموزّع")

    def test_local_development_host_is_allowed(self):
        response = self.client.get("/health", HTTP_HOST="localhost")

        self.assertEqual(response.status_code, 200)

    @override_settings(
        ALLOWED_HOSTS=[".trycloudflare.com"],
        CSRF_TRUSTED_ORIGINS=["https://*.trycloudflare.com"],
        SESSION_COOKIE_SECURE=True,
        CSRF_COOKIE_SECURE=True,
        LANGUAGE_COOKIE_SECURE=True,
        SECURE_PROXY_SSL_HEADER=("HTTP_X_FORWARDED_PROTO", "https"),
    )
    def test_host_header_outside_configured_domains_is_rejected(self):
        response = self.client.get("/health", HTTP_HOST="attacker.example")

        self.assertEqual(response.status_code, 400)

    @override_settings(
        ALLOWED_HOSTS=[".trycloudflare.com"],
        CSRF_TRUSTED_ORIGINS=["https://*.trycloudflare.com"],
        SESSION_COOKIE_SECURE=True,
        CSRF_COOKIE_SECURE=True,
        LANGUAGE_COOKIE_SECURE=True,
        SECURE_PROXY_SSL_HEADER=("HTTP_X_FORWARDED_PROTO", "https"),
    )
    def test_language_switch_accepts_a_dynamic_tunnel_hostname(self):
        origin = "https://freshly-generated-name.trycloudflare.com"
        host = origin.removeprefix("https://")
        self.assertTrue(settings.SESSION_COOKIE_SECURE)
        client = Client(enforce_csrf_checks=True)
        client.get("/", secure=True, HTTP_HOST=host)
        csrf_token = client.cookies["csrftoken"].value
        response = client.post(
            "/i18n/setlang/",
            {"language": "ar", "next": "/"},
            secure=True,
            HTTP_HOST=host,
            HTTP_ORIGIN=origin,
            HTTP_X_CSRFTOKEN=csrf_token,
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.cookies["django_language"].value, "ar")
        self.assertTrue(response.cookies["django_language"]["secure"])
        self.assertTrue(client.cookies["csrftoken"]["secure"])

    @override_settings(
        ALLOWED_HOSTS=[".trycloudflare.com"],
        SECURE_SSL_REDIRECT=True,
        SECURE_PROXY_SSL_HEADER=("HTTP_X_FORWARDED_PROTO", "https"),
    )
    def test_cloudflare_forwarded_https_prevents_redirect_loop(self):
        response = self.client.get(
            "/health",
            HTTP_HOST="freshly-generated-name.trycloudflare.com",
            HTTP_X_FORWARDED_PROTO="https",
        )

        self.assertEqual(response.status_code, 200)

    @override_settings(SESSION_COOKIE_SECURE=True, SESSION_COOKIE_SAMESITE="Lax")
    def test_session_cookie_is_secure_and_same_site(self):
        request = RequestFactory().get("/")
        middleware = SessionMiddleware(lambda _: HttpResponse())
        middleware.process_request(request)
        request.session["presentation"] = "active"
        response = middleware.process_response(request, HttpResponse())

        session_cookie = response.cookies[settings.SESSION_COOKIE_NAME]
        self.assertTrue(session_cookie["secure"])
        self.assertEqual(session_cookie["samesite"], "Lax")

    @override_settings(
        ALLOWED_HOSTS=[".trycloudflare.com"],
        CSRF_TRUSTED_ORIGINS=["https://*.trycloudflare.com"],
    )
    def test_language_switch_rejects_an_untrusted_origin(self):
        host = "freshly-generated-name.trycloudflare.com"
        client = Client(enforce_csrf_checks=True)
        client.get("/", secure=True, HTTP_HOST=host)
        csrf_token = client.cookies["csrftoken"].value

        response = client.post(
            "/i18n/setlang/",
            {"language": "ar", "next": "/"},
            secure=True,
            HTTP_HOST=host,
            HTTP_ORIGIN="https://attacker.example",
            HTTP_X_CSRFTOKEN=csrf_token,
        )

        self.assertEqual(response.status_code, 403)
        self.assertNotIn("django_language", response.cookies)

    @override_settings(
        ALLOWED_HOSTS=[".trycloudflare.com"],
        CSRF_TRUSTED_ORIGINS=["https://*.trycloudflare.com"],
    )
    def test_language_switch_does_not_redirect_to_an_external_url(self):
        response = self.client.post(
            "/i18n/setlang/",
            {"language": "ar", "next": "https://attacker.example/"},
            secure=True,
            HTTP_HOST="freshly-generated-name.trycloudflare.com",
            HTTP_ORIGIN="https://freshly-generated-name.trycloudflare.com",
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/")
