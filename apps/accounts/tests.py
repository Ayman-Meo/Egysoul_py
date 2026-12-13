from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User

PASSWORD = "Str0ng!Pass99"


def make_user(username, is_pharmacy, **kw):
    user = User.objects.create_user(
        username=username, password=PASSWORD, is_pharmacy=is_pharmacy, **kw
    )
    return user


class LandingAndAuthFlowTests(TestCase):
    def test_landing_page_for_anonymous(self):
        response = self.client.get(reverse("core:landing"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sign in")

    def test_signed_in_user_skips_landing_to_their_dashboard(self):
        pharmacy = make_user("pharm1", True)
        self.client.force_login(pharmacy)
        response = self.client.get(reverse("core:landing"))
        self.assertRedirects(response, reverse("pharmacy_dashboard"))

        supplier = make_user("supp1", False)
        self.client.force_login(supplier)
        response = self.client.get(reverse("core:landing"))
        self.assertRedirects(response, reverse("supplier_dashboard"))

    def test_signup_as_pharmacy_sets_is_pharmacy_and_redirects(self):
        response = self.client.post(reverse("accounts:signup"), {
            "role": "pharmacy", "username": "newpharm",
            "password1": PASSWORD, "password2": PASSWORD,
            "business_name": "New Pharmacy", "city": "Cairo",
        })
        self.assertRedirects(response, reverse("pharmacy_dashboard"))
        user = User.objects.get(username="newpharm")
        self.assertTrue(user.is_pharmacy)

    def test_signup_as_supplier_sets_is_pharmacy_false(self):
        response = self.client.post(reverse("accounts:signup"), {
            "role": "supplier", "username": "newsupp",
            "password1": PASSWORD, "password2": PASSWORD,
            "business_name": "New Supplier Co",
        })
        self.assertRedirects(response, reverse("supplier_dashboard"))
        user = User.objects.get(username="newsupp")
        self.assertFalse(user.is_pharmacy)

    def test_signin_branches_on_is_pharmacy(self):
        make_user("loginpharm", True)
        make_user("loginsupp", False)

        response = self.client.post(reverse("accounts:login"),
                                    {"username": "loginpharm", "password": PASSWORD})
        self.assertRedirects(response, reverse("pharmacy_dashboard"))
        self.client.logout()

        response = self.client.post(reverse("accounts:login"),
                                    {"username": "loginsupp", "password": PASSWORD})
        self.assertRedirects(response, reverse("supplier_dashboard"))

    def test_role_guards_send_users_to_their_own_dashboard(self):
        supplier = make_user("guardsupp", False)
        pharmacy = make_user("guardpharm", True)

        self.client.force_login(supplier)
        response = self.client.get(reverse("pharmacy_search"))
        self.assertRedirects(response, reverse("supplier_dashboard"))

        self.client.force_login(pharmacy)
        response = self.client.get(reverse("supplier_products"))
        self.assertRedirects(response, reverse("pharmacy_dashboard"))

    def test_anonymous_is_sent_to_login(self):
        response = self.client.get(reverse("pharmacy_dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response.url)
