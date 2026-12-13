from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from apps.accounts.decorators import supplier_required

from .forms import ProductForm
from .models import Product


@supplier_required
def product_list(request):
    """Supplier selling page: everything this supplier sells."""
    q = request.GET.get("q", "").strip()
    products = request.user.products.all()
    if q:
        products = products.filter(name__icontains=q) | products.filter(generic_name__icontains=q)
    low_stock = products.filter(stock__gt=0, stock__lte=10).count()
    out_of_stock = products.filter(stock=0).count()
    return render(
        request,
        "supplier/products.html",
        {
            "products": products,
            "q": q,
            "low_stock": low_stock,
            "out_of_stock": out_of_stock,
            "active": products.filter(is_active=True).count(),
        },
    )


@supplier_required
def product_create(request):
    form = ProductForm(request.POST or None)
    if form.is_valid():
        product = form.save(commit=False)
        product.supplier = request.user
        product.save()
        messages.success(request, f"“{product.name}” added to your selling page.")
        return redirect(reverse("supplier_products"))
    return render(request, "supplier/product_form.html", {"form": form, "title": "Add product"})


@supplier_required
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk, supplier=request.user)
    form = ProductForm(request.POST or None, instance=product)
    if form.is_valid():
        form.save()
        messages.success(request, f"“{product.name}” updated.")
        return redirect(reverse("supplier_products"))
    return render(
        request, "supplier/product_form.html", {"form": form, "title": "Edit product", "product": product}
    )


@supplier_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk, supplier=request.user)
    if request.method == "POST":
        # Products referenced by orders are protected at the DB level;
        # in that case deactivate instead of hard-deleting.
        from django.db.models import ProtectedError

        try:
            product.delete()
            messages.success(request, f"“{product.name}” deleted.")
        except ProtectedError:
            product.is_active = False
            product.save(update_fields=["is_active"])
            messages.info(request, f"“{product.name}” has orders, so it was deactivated instead of deleted.")
        return redirect(reverse("supplier_products"))
    return render(request, "supplier/product_confirm_delete.html", {"product": product})
