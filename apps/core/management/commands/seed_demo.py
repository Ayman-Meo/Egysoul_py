"""Create demo supplier/pharmacy accounts with sample products and orders.

Usage:  python manage.py seed_demo
Idempotent: running it again reuses the same accounts/products.
Demo passwords (local dev only):  demo12345
"""

from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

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
    user, created = User.objects.get_or_create(
        username=username,
        defaults={"email": email, "business_name": business, "city": city, "is_pharmacy": is_pharmacy},
    )
    if created:
        user.set_password("demo12345")
        user.save()
    return user


class Command(BaseCommand):
    help = "Seed demo supplier/pharmacy accounts, products and orders."

    def handle(self, *args, **options):
        supplier = _user("supplier_demo", "supplier@demo.test", "MediSupply Co.", "Cairo", False)
        supplier2 = _user("supplier2_demo", "supplier2@demo.test", "PharmaWest Ltd.", "Alexandria", False)
        pharmacy = _user("pharmacy_demo", "pharmacy@demo.test", "City Pharmacy", "Cairo", True)
        pharmacy2 = _user("pharmacy2_demo", "pharmacy2@demo.test", "Green Cross Pharmacy", "Giza", True)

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
        self.stdout.write("  Supplier : supplier_demo / demo12345  (supplier2_demo for a second supplier)")
        self.stdout.write("  Pharmacy : pharmacy_demo / demo12345  (pharmacy2_demo for a second pharmacy)")
