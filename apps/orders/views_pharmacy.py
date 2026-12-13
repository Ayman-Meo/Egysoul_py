from decimal import Decimal

from django.contrib import messages
from django.db import transaction
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from apps.accounts.decorators import pharmacy_required
from apps.accounts.models import User
from apps.catalog.forms import InventoryAdjustForm
from apps.catalog.models import Category, InventoryItem, Product

from . import cart
from .models import ALLOWED_TRANSITIONS, Order, OrderItem, OrderStatus


@pharmacy_required
def pharmacy_dashboard(request):
    inventory = InventoryItem.objects.filter(pharmacy=request.user)
    orders = Order.objects.filter(pharmacy=request.user)
    return render(
        request,
        "pharmacy/dashboard.html",
        {
            "inventory_count": inventory.count(),
            "low_stock": [i for i in inventory if i.needs_reorder][:6],
            "pending_orders": orders.filter(status=OrderStatus.PENDING).count(),
            "total_spent": orders.exclude(status=OrderStatus.CANCELLED).aggregate(s=Sum("total"))["s"] or Decimal("0"),
            "recent_orders": orders.select_related("supplier")[:5],
            "stats": {
                "suppliers": orders.values("supplier").distinct().count(),
            },
        },
    )


@pharmacy_required
def pharmacy_search(request):
    """Search online: browse products from every supplier."""
    q = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    supplier_id = request.GET.get("supplier", "")
    in_stock_only = request.GET.get("in_stock") == "1"

    products = Product.objects.filter(is_active=True).select_related("supplier")
    if q:
        products = products.filter(
            Q(name__icontains=q)
            | Q(generic_name__icontains=q)
            | Q(supplier__business_name__icontains=q)
            | Q(supplier__username__icontains=q)
        )
    if category:
        products = products.filter(category=category)
    if supplier_id:
        products = products.filter(supplier_id=supplier_id)
    if in_stock_only:
        products = products.filter(stock__gt=0)

    return render(
        request,
        "pharmacy/search.html",
        {
            "products": products,
            "q": q,
            "category": category,
            "supplier_id": supplier_id,
            "in_stock_only": in_stock_only,
            "categories": Category.choices,
            "suppliers": User.objects.filter(is_pharmacy=False, is_active=True),
        },
    )


@pharmacy_required
def pharmacy_product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    return render(request, "pharmacy/product_detail.html", {"product": product})


@pharmacy_required
@require_POST
def cart_add(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    try:
        quantity = max(1, int(request.POST.get("quantity", 1)))
    except ValueError:
        quantity = 1
    if product.stock == 0:
        messages.error(request, f"“{product.name}” is out of stock.")
        return redirect(reverse("pharmacy_search"))
    if quantity > product.stock:
        messages.warning(request, f"Only {product.stock} × “{product.name}” available.")
        quantity = product.stock
    cart.add(request, product, quantity)
    messages.success(request, f"Added {quantity} × “{product.name}” to your cart.")
    return redirect(request.POST.get("next") or reverse("pharmacy_cart"))


@pharmacy_required
def cart_view(request):
    return render(
        request,
        "pharmacy/cart.html",
        {"groups": cart.items(request), "cart_total": cart.total(request)},
    )


@pharmacy_required
@require_POST
def cart_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    try:
        quantity = int(request.POST.get("quantity", 0))
    except ValueError:
        quantity = 0
    if quantity > product.stock:
        messages.warning(request, f"Only {product.stock} available for “{product.name}”.")
        quantity = product.stock
    cart.set_quantity(request, product, quantity)
    return redirect(reverse("pharmacy_cart"))


@pharmacy_required
@require_POST
def cart_remove(request, pk):
    cart.remove(request, pk)
    return redirect(reverse("pharmacy_cart"))


@pharmacy_required
def checkout(request):
    groups = cart.items(request)
    if request.method == "POST":
        if not groups:
            messages.error(request, "Your cart is empty.")
            return redirect(reverse("pharmacy_cart"))
        # Validate stock before creating anything.
        for group in groups:
            for line in group["lines"]:
                if line["quantity"] > line["product"].stock:
                    messages.error(
                        request,
                        f"Not enough stock for “{line['product'].name}” "
                        f"(requested {line['quantity']}, available {line['product'].stock}).",
                    )
                    return redirect(reverse("pharmacy_cart"))
        notes = request.POST.get("notes", "").strip()
        created = []
        with transaction.atomic():
            for group in groups:
                order = Order.objects.create(
                    pharmacy=request.user, supplier=group["supplier"], notes=notes
                )
                for line in group["lines"]:
                    OrderItem.objects.create(
                        order=order,
                        product=line["product"],
                        quantity=line["quantity"],
                        unit_price=line["product"].price,
                    )
                order.total = order.recalculate_total()
                order.save(update_fields=["total"])
                created.append(order)
        cart.clear(request)
        messages.success(
            request,
            f"Order placed! {len(created)} order(s) sent to your supplier(s).",
        )
        return redirect(reverse("pharmacy_orders"))
    return render(
        request, "pharmacy/checkout.html", {"groups": groups, "cart_total": cart.total(request)}
    )


@pharmacy_required
def pharmacy_orders(request):
    status_filter = request.GET.get("status", "")
    orders = Order.objects.filter(pharmacy=request.user).select_related("supplier")
    if status_filter:
        orders = orders.filter(status=status_filter)
    return render(
        request,
        "pharmacy/orders.html",
        {"orders": orders, "status_filter": status_filter, "statuses": OrderStatus.choices},
    )


@pharmacy_required
def pharmacy_order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.prefetch_related("items__product"), pk=pk, pharmacy=request.user
    )
    return render(request, "pharmacy/order_detail.html", {"order": order})


@pharmacy_required
@require_POST
def pharmacy_order_cancel(request, pk):
    order = get_object_or_404(Order, pk=pk, pharmacy=request.user)
    if not order.can_pharmacy_cancel:
        messages.error(request, "This order can no longer be cancelled.")
    else:
        order.status = OrderStatus.CANCELLED
        order.save(update_fields=["status", "updated_at"])
        messages.success(request, f"Order #{order.pk} cancelled.")
    return redirect(reverse("pharmacy_order_detail", args=[pk]))


@pharmacy_required
@require_POST
def pharmacy_order_receive(request, pk):
    """Confirm receipt: delivery lands in the pharmacy's inventory."""
    order = get_object_or_404(Order, pk=pk, pharmacy=request.user)
    if not order.can_pharmacy_receive:
        messages.error(request, "Only shipped orders can be marked as received.")
        return redirect(reverse("pharmacy_order_detail", args=[pk]))
    with transaction.atomic():
        order.status = OrderStatus.DELIVERED
        order.save(update_fields=["status", "updated_at"])
        for item in order.items.select_related("product"):
            stock, _ = InventoryItem.objects.get_or_create(
                pharmacy=request.user, product=item.product
            )
            stock.quantity += item.quantity
            stock.save(update_fields=["quantity", "updated_at"])
    messages.success(request, "Delivery received — stock added to your inventory.")
    return redirect(reverse("pharmacy_inventory"))


@pharmacy_required
def pharmacy_inventory(request):
    items = InventoryItem.objects.filter(pharmacy=request.user).select_related("product")
    return render(
        request,
        "pharmacy/inventory.html",
        {
            "items": items,
            "low_stock": [i for i in items if i.needs_reorder],
            "forms": {i.pk: InventoryAdjustForm(instance=i) for i in items},
        },
    )


@pharmacy_required
@require_POST
def pharmacy_inventory_adjust(request, pk):
    item = get_object_or_404(InventoryItem, pk=pk, pharmacy=request.user)
    form = InventoryAdjustForm(request.POST, instance=item)
    if form.is_valid():
        form.save()
        messages.success(request, f"Inventory updated for “{item.product.name}”.")
    else:
        messages.error(request, "Please check the quantities and try again.")
    return redirect(reverse("pharmacy_inventory"))
