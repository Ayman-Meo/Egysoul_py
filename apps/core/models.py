from django.db import models


class PilotInterest(models.Model):
    class Role(models.TextChoices):
        PHARMACY = "pharmacy", "Pharmacy"
        SUPPLIER = "supplier", "Supplier"

    name = models.CharField(max_length=150)
    role = models.CharField(max_length=12, choices=Role.choices)
    business_name = models.CharField(max_length=150)
    governorate = models.CharField(max_length=100)
    phone = models.CharField(max_length=40)
    note = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-submitted_at"]
        verbose_name_plural = "pilot interests"

    def __str__(self):
        return f"{self.name} — {self.business_name}"
