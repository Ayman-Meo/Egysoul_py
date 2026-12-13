from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.catalog.models import Category, InventoryItem, Product
from apps.orders.models import Order, OrderItem, OrderStatus

PASSWORD = "Str0ng!Pass99"


class MarketplaceTests(TestCase):
    def setUp(self):
        self.supplier = User.objects.create_user(
            "supp", password=PASSWORD, is_pharmacy=False,
            business_name="MediSupply", city="Cairo")
        self.supplier2 = User.objects.create_user(
            "supp2", password=PASSWORD, is_pharmacy=False,
            business_name="PharmaWest", city="Alexandria")
        self.pharmacy = User.objects.create_user(
            "pharm", password=PASSWORD, is_pharmacy=True,
            business_name="City Pharmacy", city="Cairo")
        self.other_pharmacy = User.objects.create_user(
            "pharm2", password=PASSWORD, is_pharmacy=True,
            business_name="Other Pharmacy", city="Giza")

        self.p1 = Product.objects.create(
            supplier=self.supplier, name="Paracetamol 500mg", generic_name="Paracetamol",
            category=Category.TABLETS, unit="pack", price=Decimal("4.50"), stock=100)
        self.p2 = Product.objects.create(
            supplier=self.supplier2, name="Cetirizine 10mg", generic_name="Cetirizine",
            category=Category.TABLETS, unit="pack", price=Decimal("3.90"), stock=50)
        self.p3 = Product.objects.create(
            supplier=self.supplier, name="Cough Syrup", generic_name="Dextromethorphan",
            category=Category.SYRUP, unit="bottle", price=Decimal("6.20"), stock=0)

    # --- Supplier selling page ---
    def test_supplier_can_create_and_edit_product(self):
        self.client.force_login(self.supplier)
        response = self.client.post(reverse("supplier_product_create"), {
            "name": "Vitamin D3", "generic_name": "Cholecalciferol",
            "category": Category.VITAMINS, "unit": "bottle",
            "price": "12.00", "stock": "40", "is_active": "on",
        })
        self.assertRedirects(response, reverse("supplier_products"))
        product = Product.objects.get(name="Vitamin D3")
        self.assertEqual(product.supplier, self.supplier)

        response = self.client.post(reverse("supplier_product_update", args=[product.pk]), {
            "name": "Vitamin D3 Forte", "generic_name": "Cholecalciferol",
            "category": Category.VITAMINS, "unit": "bottle",
            "price": "13.00", "stock": "35", "is_active": "on",
        })
        self.assertRedirects(response, reverse("supplier_products"))
        product.refresh_from_db()
        self.assertEqual(product.name, "Vitamin D3 Forte")

    def test_supplier_cannot_edit_another_suppliers_product(self):
        self.client.force_login(self.supplier2)
        response = self.client.get(reverse("supplier_product_update", args=[self.p1.pk]))
        self.assertEqual(response.status_code, 404)

    # --- Pharmacy search online ---
    def test_pharmacy_search_filters(self):
        self.client.force_login(self.pharmacy)
        response = self.client.get(reverse("pharmacy_search"), {"q": "paracet"})
        self.assertContains(response, "Paracetamol 500mg")
        self.assertNotContains(response, "Cetirizine 10mg")

        response = self.client.get(reverse("pharmacy_search"), {"in_stock": "1"})
        self.assertNotContains(response, "Cough Syrup")

        response = self.client.get(reverse("pharmacy_search"), {"category": Category.SYRUP})
        self.assertContains(response, "Cough Syrup")
        self.assertNotContains(response, "Paracetamol 500mg")

        response = self.client.get(reverse("pharmacy_search"), {"supplier": self.supplier2.pk})
        self.assertContains(response, "Cetirizine 10mg")
        self.assertNotContains(response, "Paracetamol 500mg")

    # --- Cart & checkout ---
    def _add(self, product, qty):
        return self.client.post(reverse("pharmacy_cart_add", args=[product.pk]),
                                {"quantity": qty})

    def test_checkout_creates_one_order_per_supplier(self):
        self.client.force_login(self.pharmacy)
        self._add(self.p1, 10)
        self._add(self.p2, 5)
        response = self.client.post(reverse("pharmacy_checkout"), {"notes": "leave at door"})
        self.assertRedirects(response, reverse("pharmacy_orders"))

        orders = Order.objects.filter(pharmacy=self.pharmacy)
        self.assertEqual(orders.count(), 2)
        by_supplier = {o.supplier: o for o in orders}
        self.assertEqual(by_supplier[self.supplier].total, Decimal("45.00"))
        self.assertEqual(by_supplier[self.supplier2].total, Decimal("19.50"))
        self.assertEqual(by_supplier[self.supplier].status, OrderStatus.PENDING)
        # Cart cleared
        self.assertEqual(self.client.get(reverse("pharmacy_cart")).context["groups"], [])

    def test_checkout_rejects_quantity_above_stock(self):
        self.client.force_login(self.pharmacy)
        self._add(self.p2, 2)
        # Simulate stock drop after adding to cart
        self.p2.stock = 1
        self.p2.save()
        self.client.post(reverse("pharmacy_checkout"), {})
        self.assertEqual(Order.objects.count(), 0)

    def test_cart_add_rejects_out_of_stock(self):
        self.client.force_login(self.pharmacy)
        self._add(self.p3, 1)
        response = self.client.get(reverse("pharmacy_cart"))
        self.assertEqual(response.context["groups"], [])

    # --- Order lifecycle ---
    def _make_order(self, pharmacy=None, status=OrderStatus.PENDING, qty=4):
        order = Order.objects.create(
            pharmacy=pharmacy or self.pharmacy, supplier=self.supplier, status=status)
        OrderItem.objects.create(order=order, product=self.p1, quantity=qty,
                                 unit_price=self.p1.price)
        order.total = order.recalculate_total()
        order.save(update_fields=["total"])
        return order

    def test_supplier_status_flow_and_invalid_transition(self):
        order = self._make_order()
        self.client.force_login(self.supplier)
        # pending -> shipped directly is not allowed
        self.client.post(reverse("supplier_order_status", args=[order.pk]),
                         {"status": OrderStatus.SHIPPED})
        order.refresh_from_db()
        self.assertEqual(order.status, OrderStatus.PENDING)

        for new_status in (OrderStatus.CONFIRMED, OrderStatus.SHIPPED):
            response = self.client.post(reverse("supplier_order_status", args=[order.pk]),
                                        {"status": new_status})
            self.assertRedirects(response, reverse("supplier_order_detail", args=[order.pk]))
            order.refresh_from_db()
            self.assertEqual(order.status, new_status)

    def test_pharmacy_receive_adds_to_inventory(self):
        order = self._make_order(status=OrderStatus.SHIPPED, qty=7)
        existing = InventoryItem.objects.create(
            pharmacy=self.pharmacy, product=self.p1, quantity=3)
        self.client.force_login(self.pharmacy)
        response = self.client.post(reverse("pharmacy_order_receive", args=[order.pk]))
        self.assertRedirects(response, reverse("pharmacy_inventory"))
        order.refresh_from_db()
        self.assertEqual(order.status, OrderStatus.DELIVERED)
        existing.refresh_from_db()
        self.assertEqual(existing.quantity, 10)

    def test_pharmacy_can_cancel_pending_but_not_shipped(self):
        pending = self._make_order()
        shipped = self._make_order(status=OrderStatus.SHIPPED)
        self.client.force_login(self.pharmacy)
        self.client.post(reverse("pharmacy_order_cancel", args=[pending.pk]))
        pending.refresh_from_db()
        self.assertEqual(pending.status, OrderStatus.CANCELLED)

        self.client.post(reverse("pharmacy_order_cancel", args=[shipped.pk]))
        shipped.refresh_from_db()
        self.assertEqual(shipped.status, OrderStatus.SHIPPED)

    def test_other_pharmacy_cannot_view_order(self):
        order = self._make_order()
        self.client.force_login(self.other_pharmacy)
        response = self.client.get(reverse("pharmacy_order_detail", args=[order.pk]))
        self.assertEqual(response.status_code, 404)

    # --- Supplier analysis / customers / search ---
    def test_supplier_pages_render_and_regular_customers(self):
        self._make_order(status=OrderStatus.DELIVERED, qty=10)
        self._make_order(status=OrderStatus.DELIVERED, qty=5)
        self.client.force_login(self.supplier)

        self.assertEqual(self.client.get(reverse("supplier_dashboard")).status_code, 200)
        self.assertEqual(self.client.get(reverse("supplier_analytics")).status_code, 200)
        self.assertEqual(self.client.get(reverse("supplier_orders")).status_code, 200)

        response = self.client.get(reverse("supplier_customers"))
        self.assertContains(response, "City Pharmacy")
        self.assertContains(response, "Regular")

        response = self.client.get(reverse("supplier_search"), {"q": "Giza"})
        self.assertContains(response, "Other Pharmacy")
        self.assertContains(response, "Not a customer yet")
