from decimal import Decimal

from django.contrib import messages
from django.db.models import Count, Max, Q, Sum
from django.db.models.functions import TruncMonth
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.accounts.decorators import supplier_required
from apps.accounts.models import User
from apps.catalog.models import Product

from .models import (
    ALLOWED_TRANSITIONS,
    REVENUE_STATUSES,
    Order,
    OrderItem,
    OrderStatus,
)


def _supplier_orders(request):
    return Order.objects.filter(supplier=request.user).select_related("pharmacy")


@supplier_required
def supplier_dashboard(request):
    orders = _supplier_orders(request)
    revenue = (
        orders.filter(status__in=REVENUE_STATUSES).aggregate(s=Sum("total"))["s"]
        or Decimal("0")
    )
    return render(
        request,
        "supplier/dashboard.html",
        {
            "revenue": revenue,
            "pending_orders": orders.filter(status=OrderStatus.PENDING).count(),
            "total_orders": orders.count(),
            "customers_count": orders.values("pharmacy").distinct().count(),
            "products_count": request.user.products.count(),
            "low_stock_products": request.user.products.filter(stock__gt=0, stock__lte=10)[:5],
            "recent_orders": orders[:5],
        },
    )


@supplier_required
def supplier_orders(request):
    status_filter = request.GET.get("status", "")
    orders = _supplier_orders(request)
    if status_filter:
        orders = orders.filter(status=status_filter)
    return render(
        request,
        "supplier/orders.html",
        {"orders": orders, "status_filter": status_filter, "statuses": OrderStatus.choices},
    )


@supplier_required
def supplier_order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.prefetch_related("items__product"), pk=pk, supplier=request.user
    )
    allowed = [
        (value, label)
        for value, label in OrderStatus.choices
        if value in ALLOWED_TRANSITIONS.get(order.status, [])
    ]
    return render(
        request,
        "supplier/order_detail.html",
        {"order": order, "allowed_statuses": allowed},
    )


@supplier_required
@require_POST
def supplier_order_status(request, pk):
    order = get_object_or_404(Order, pk=pk, supplier=request.user)
    new_status = request.POST.get("status", "")
    allowed_values = [v for v, _ in OrderStatus.choices if v in ALLOWED_TRANSITIONS.get(order.status, [])]
    if new_status not in allowed_values:
        messages.error(request, "That status change is not allowed for this order.")
    else:
        order.status = new_status
        order.save(update_fields=["status", "updated_at"])
        messages.success(request, f"Order #{order.pk} is now “{order.get_status_display()}”.")
    return redirect(reverse("supplier_order_detail", args=[pk]))


def _regular_customers(supplier):
    """Pharmacies ranked by how much / how often they buy from this supplier."""
    revenue_filter = Q(
        orders_as_pharmacy__supplier=supplier,
        orders_as_pharmacy__status__in=REVENUE_STATUSES,
    )
    return (
        User.objects.filter(is_pharmacy=True, orders_as_pharmacy__supplier=supplier)
        .annotate(
            order_count=Count("orders_as_pharmacy", filter=revenue_filter, distinct=True),
            total_spent=Sum("orders_as_pharmacy__total", filter=revenue_filter),
            last_order=Max("orders_as_pharmacy__created_at"),
        )
        .distinct()
        .order_by("-total_spent", "-order_count")
    )


@supplier_required
def supplier_customers(request):
    """Regular customers page."""
    customers = _regular_customers(request.user)
    for c in customers:
        c.total_spent = c.total_spent or Decimal("0")
        c.is_regular = c.order_count >= 2
    return render(request, "supplier/customers.html", {"customers": customers})


@supplier_required
def supplier_search(request):
    """Search online: find pharmacies (potential new customers) by name/city."""
    q = request.GET.get("q", "").strip()
    pharmacies = User.objects.filter(is_pharmacy=True, is_active=True)
    if q:
        pharmacies = pharmacies.filter(
            Q(business_name__icontains=q)
            | Q(username__icontains=q)
            | Q(city__icontains=q)
            | Q(email__icontains=q)
        )
    # Annotate with how much they already buy from this supplier.
    revenue_filter = Q(
        orders_as_pharmacy__supplier=request.user,
        orders_as_pharmacy__status__in=REVENUE_STATUSES,
    )
    pharmacies = pharmacies.annotate(
        order_count=Count("orders_as_pharmacy", filter=revenue_filter, distinct=True),
        total_spent=Sum("orders_as_pharmacy__total", filter=revenue_filter),
    ).order_by("business_name", "username")
    for p in pharmacies:
        p.total_spent = p.total_spent or Decimal("0")
    return render(
        request, "supplier/search.html", {"pharmacies": pharmacies, "q": q}
    )


@supplier_required
def supplier_analytics(request):
    """Analysis dashboard: revenue trend, top products, order funnel, best customers."""
    orders = _supplier_orders(request)
    revenue_qs = orders.filter(status__in=REVENUE_STATUSES)

    revenue = revenue_qs.aggregate(s=Sum("total"))["s"] or Decimal("0")
    units_sold = (
        OrderItem.objects.filter(order__supplier=request.user, order__status__in=REVENUE_STATUSES)
        .aggregate(s=Sum("quantity"))["s"]
        or 0
    )

    # Revenue per month for the last 6 months (zero-filled).
    now = timezone.now()
    months = []
    start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    # Walk back 5 months.
    cursor = start
    month_starts = []
    for _ in range(6):
        month_starts.append(cursor)
        # previous month
        year = cursor.year - (1 if cursor.month == 1 else 0)
        month = 12 if cursor.month == 1 else cursor.month - 1
        cursor = cursor.replace(year=year, month=month)
    month_starts.reverse()

    by_month = {
        d["month"].strftime("%Y-%m"): d["revenue"] or Decimal("0")
        for d in revenue_qs.annotate(month=TruncMonth("created_at"))
        .values("month")
        .annotate(revenue=Sum("total"))
    }
    chart = []
    max_revenue = Decimal("0")
    for ms in month_starts:
        key = ms.strftime("%Y-%m")
        value = by_month.get(key, Decimal("0"))
        max_revenue = max(max_revenue, value)
        chart.append({"label": ms.strftime("%b %Y"), "value": value})
    for row in chart:
        row["percent"] = int((row["value"] / max_revenue * 100)) if max_revenue else 0

    top_products = (
        OrderItem.objects.filter(order__supplier=request.user, order__status__in=REVENUE_STATUSES)
        .values("product__name", "product__unit")
        .annotate(units=Sum("quantity"), revenue=Sum("order__total"))
        .order_by("-units")[:5]
    )
    # revenue per product needs line totals; recompute in python for correctness
    top = {}
    for item in OrderItem.objects.filter(
        order__supplier=request.user, order__status__in=REVENUE_STATUSES
    ).select_related("product"):
        entry = top.setdefault(
            item.product.name, {"name": item.product.name, "unit": item.product.unit, "units": 0, "revenue": Decimal("0")}
        )
        entry["units"] += item.quantity
        entry["revenue"] += item.line_total
    top_products = sorted(top.values(), key=lambda e: e["units"], reverse=True)[:5]

    status_rows = [
        {"value": status, "label": label, "count": orders.filter(status=status).count()}
        for status, label in OrderStatus.choices
    ]

    customers = _regular_customers(request.user)[:5]
    for c in customers:
        c.total_spent = c.total_spent or Decimal("0")

    return render(
        request,
        "supplier/analytics.html",
        {
            "revenue": revenue,
            "units_sold": units_sold,
            "total_orders": orders.count(),
            "customers_count": orders.values("pharmacy").distinct().count(),
            "chart": chart,
            "top_products": top_products,
            "status_rows": status_rows,
            "top_customers": customers,
        },
    )
