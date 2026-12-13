from django.contrib import admin

from .models import InventoryItem, Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "generic_name", "supplier", "category", "price", "stock", "is_active")
    list_filter = ("category", "is_active", "supplier")
    search_fields = ("name", "generic_name")


@admin.register(InventoryItem)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ("pharmacy", "product", "quantity", "reorder_level")
    search_fields = ("pharmacy__username", "product__name")
