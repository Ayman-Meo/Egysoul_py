"""Create local demo supplier/pharmacy accounts, products, and orders."""

from decimal import Decimal

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from django.utils.crypto import get_random_string

from apps.accounts.models import User
from apps.catalog.models import Category, InventoryItem, Product
from apps.orders.models import Order, OrderItem, OrderStatus

PRODUCTS = [
    ("Paracetamol 500mg", "Paracetamol", Category.TABLETS, "pack of 20", "4.50", 240),
    ("Amoxicillin 250mg", "Amoxicillin", Category.CAPSULES, "pack of 21", "9.75", 120),
    ("Cough Relief Syrup 120ml", "Dextromethorphan", Category.SYRUP, "bottle", "6.20", 85),
    ("Vitamin D3 1000 IU", "Cholecalciferol", Category.VITAMINS, "bottle of 60", "12.00", 60),
    ("Ibuprofen Gel 50g", "Ibuprofen", Category.CREAM, "tube", "5.80", 8),
    ("Saline Eye Drops 10ml", "Sodium chloride", Category.DROPS, "bottle", "3.40", 150),
    ("Insulin Glargine 100ml", "Insulin glargine", Category.INJECTION, "vial", "28.00", 0),
]


def _user(username, email, business, city, is_pharmacy):
    user, _ = User.objects.get_or_create(
        username=username,
        defaults={"email": email, "business_name": business, "city": city, "is_pharmacy": is_pharmacy},
    )
    password = get_random_string(32)
    user.set_password(password)
    user.is_active = True
    user.save(update_fields=["password", "is_active"])
    return user, password


class Command(BaseCommand):
    help = "Seed local demo accounts, products, and orders with random passwords."

    def handle(self, *args, **options):
        if settings.DEPLOYMENT_MODE != "development" or not settings.DEBUG:
            raise CommandError(
                "seed_demo is available only in development mode with DEBUG enabled."
            )

        supplier, supplier_password = _user(
            "supplier_demo", "supplier@demo.test", "MediSupply Co.", "Cairo", False
        )
        supplier2, supplier2_password = _user(
            "supplier2_demo",
            "supplier2@demo.test",
            "PharmaWest Ltd.",
            "Alexandria",
            False,
        )
        pharmacy, pharmacy_password = _user(
            "pharmacy_demo", "pharmacy@demo.test", "City Pharmacy", "Cairo", True
        )
        pharmacy2, pharmacy2_password = _user(
            "pharmacy2_demo",
            "pharmacy2@demo.test",
            "Green Cross Pharmacy",
            "Giza",
            True,
        )

        for name, generic, category, unit, price, stock in PRODUCTS:
            Product.objects.get_or_create(
                supplier=supplier,
                name=name,
                defaults={
                    "generic_name": generic,
                    "category": category,
                    "unit": unit,
                    "price": Decimal(price),
                    "stock": stock,
                },
            )
        Product.objects.get_or_create(
            supplier=supplier2,
            name="Cetirizine 10mg",
            defaults={
                "generic_name": "Cetirizine",
                "category": Category.TABLETS,
                "unit": "pack of 10",
                "price": Decimal("3.90"),
                "stock": 300,
            },
        )

        def make_order(pharm, supp, lines, status):
            # Idempotency: skip only if an identical order (same items) already exists.
            wanted = {(name, qty) for name, qty in lines}
            for existing in Order.objects.filter(pharmacy=pharm, supplier=supp, status=status):
                have = {(i.product.name, i.quantity) for i in existing.items.all()}
                if have == wanted:
                    return None
            order = Order.objects.create(pharmacy=pharm, supplier=supp, status=status)
            for product_name, qty in lines:
                product = Product.objects.get(supplier=supp, name=product_name)
                OrderItem.objects.create(
                    order=order, product=product, quantity=qty, unit_price=product.price
                )
            order.total = order.recalculate_total()
            order.save(update_fields=["total"])
            return order

        make_order(pharmacy, supplier, [("Paracetamol 500mg", 20), ("Vitamin D3 1000 IU", 5)], OrderStatus.DELIVERED)
        make_order(pharmacy, supplier, [("Amoxicillin 250mg", 10)], OrderStatus.DELIVERED)
        make_order(pharmacy2, supplier, [("Cough Relief Syrup 120ml", 12)], OrderStatus.SHIPPED)
        make_order(pharmacy, supplier, [("Ibuprofen Gel 50g", 6)], OrderStatus.PENDING)

        # Some inventory for the demo pharmacy, from the delivered order above.
        for product_name, qty in [("Paracetamol 500mg", 18), ("Vitamin D3 1000 IU", 3)]:
            product = Product.objects.get(supplier=supplier, name=product_name)
            InventoryItem.objects.get_or_create(
                pharmacy=pharmacy, product=product, defaults={"quantity": qty}
            )

        self.stdout.write(self.style.SUCCESS("Demo data ready:"))
        self.stdout.write("Local-only credentials (regenerated each time this command runs):")
        for username, password in [
            ("supplier_demo", supplier_password),
            ("supplier2_demo", supplier2_password),
            ("pharmacy_demo", pharmacy_password),
            ("pharmacy2_demo", pharmacy2_password),
        ]:
            self.stdout.write(f"  {username}: {password}")
