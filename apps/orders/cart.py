"""Session-based cart for pharmacies. Keys are product ids (as strings)."""

from decimal import Decimal

from apps.catalog.models import Product

SESSION_KEY = "cart"


def _raw(request):
    cart = request.session.get(SESSION_KEY, {})
    return cart if isinstance(cart, dict) else {}


def _save(request, cart):
    request.session[SESSION_KEY] = cart
    request.session.modified = True


def add(request, product, quantity=1):
    cart = _raw(request)
    key = str(product.pk)
    cart[key] = min(cart.get(key, 0) + quantity, product.stock or cart.get(key, 0) + quantity)
    _save(request, cart)


def set_quantity(request, product, quantity):
    cart = _raw(request)
    key = str(product.pk)
    if quantity <= 0:
        cart.pop(key, None)
    else:
        cart[key] = quantity
    _save(request, cart)


def remove(request, product_id):
    cart = _raw(request)
    cart.pop(str(product_id), None)
    _save(request, cart)


def clear(request):
    request.session.pop(SESSION_KEY, None)


def count(request):
    return sum(_raw(request).values())


def items(request):
    """Resolved cart lines grouped by supplier: checkout makes one order per supplier."""
    cart = _raw(request)
    if not cart:
        return []
    products = Product.objects.filter(pk__in=[int(k) for k in cart], is_active=True)
    grouped = {}
    for product in products:
        qty = cart[str(product.pk)]
        line = {
            "product": product,
            "quantity": qty,
            "line_total": product.price * qty,
        }
        grouped.setdefault(product.supplier, []).append(line)
    result = []
    for supplier, lines in grouped.items():
        subtotal = sum((l["line_total"] for l in lines), Decimal("0"))
        result.append({"supplier": supplier, "lines": lines, "subtotal": subtotal})
    return result


def total(request):
    return sum((g["subtotal"] for g in items(request)), Decimal("0"))
