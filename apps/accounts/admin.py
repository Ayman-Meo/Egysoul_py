from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class SoulUserAdmin(UserAdmin):
    list_display = ("username", "business_name", "is_pharmacy", "city", "is_staff")
    list_filter = ("is_pharmacy", "is_staff", "is_active")
    fieldsets = UserAdmin.fieldsets + (
        ("Marketplace", {"fields": ("is_pharmacy", "business_name", "phone", "city", "address")}),
    )
