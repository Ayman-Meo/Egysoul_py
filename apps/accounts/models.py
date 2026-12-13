from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    One account type for both sides of the marketplace.

    The flowchart branches on ``is_pharmacy`` after sign-in:
      * ``is_pharmacy=True``  -> pharmacy dashboard
      * ``is_pharmacy=False`` -> supplier dashboard
    """

    is_pharmacy = models.BooleanField(
        default=True,
        help_text="True for a pharmacy account, False for a supplier account.",
    )
    business_name = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    city = models.CharField(max_length=80, blank=True)
    address = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["business_name", "username"]

    def __str__(self):
        return self.business_name or self.username

    @property
    def display_name(self):
        return self.business_name or self.get_full_name() or self.username

    @property
    def role(self):
        return "pharmacy" if self.is_pharmacy else "supplier"

    @property
    def role_display(self):
        return "Pharmacy" if self.is_pharmacy else "Supplier"

    def dashboard_url_name(self):
        """Where this user lands after sign-in (the sign_in?? -> is_pharmacy branch)."""
        return "pharmacy_dashboard" if self.is_pharmacy else "supplier_dashboard"
