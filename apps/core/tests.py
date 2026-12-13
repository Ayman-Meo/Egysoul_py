from django.test import TestCase


class HealthCheckTests(TestCase):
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
        self.assertContains(landing, "تسجيل الدخول")
        self.assertContains(landing, "انضم كموزّع")
