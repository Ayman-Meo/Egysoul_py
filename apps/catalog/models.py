from django.conf import settings
from django.db import models
from django.utils import timezone


class Category(models.TextChoices):
    TABLETS = "tablets", "Tablets"
    CAPSULES = "capsules", "Capsules"
    SYRUP = "syrup", "Syrup & liquids"
    INJECTION = "injection", "Injections"
    CREAM = "cream", "Creams & ointments"
    DROPS = "drops", "Eye / ear drops"
    VITAMINS = "vitamins", "Vitamins & supplements"
    OTHER = "other", "Other"


class Product(models.Model):
    """A medicine sold by a supplier on the selling page."""

    supplier = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="products",
        limit_choices_to={"is_pharmacy": False},
    )
    name = models.CharField(max_length=200)
    generic_name = models.CharField(max_length=200, blank=True)
    category = models.CharField(
        max_length=30, choices=Category.choices, default=Category.TABLETS
    )
    unit = models.CharField(max_length=40, default="pack", help_text="e.g. pack, bottle, vial, strip")
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    expiry_date = models.DateField(null=True, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.supplier})"

    @property
    def in_stock(self):
        return self.stock > 0

    @property
    def is_low_stock(self):
        return 0 < self.stock <= 10

    @property
    def is_expired(self):
        return bool(self.expiry_date and self.expiry_date < timezone.localdate())


class InventoryItem(models.Model):
    """
    A pharmacy's own stock. Created/updated when the pharmacy confirms
    receipt of a delivery, and adjustable manually from the inventory page.
    """

    pharmacy = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="inventory_items",
        limit_choices_to={"is_pharmacy": True},
    )
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="pharmacy_stock"
    )
    quantity = models.PositiveIntegerField(default=0)
    reorder_level = models.PositiveIntegerField(default=10)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["product__name"]
        constraints = [
            models.UniqueConstraint(
                fields=["pharmacy", "product"], name="unique_pharmacy_product_stock"
            )
        ]

    def __str__(self):
        return f"{self.pharmacy}: {self.product.name} x{self.quantity}"

    @property
    def needs_reorder(self):
        return self.quantity <= self.reorder_level
