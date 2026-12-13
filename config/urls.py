from django.contrib import admin
from django.conf.urls.i18n import set_language
from django.urls import include, path

urlpatterns = [
    path("i18n/setlang/", set_language, name="set_language"),
    path("admin/", admin.site.urls),
    path("", include("apps.core.urls")),  # start -> land page
    path("accounts/", include("apps.accounts.urls")),  # sign_in / sign_up
    path("pharmacy/", include("apps.orders.pharmacy_urls")),
    path("supplier/", include("apps.orders.supplier_urls")),
    path("supplier/", include("apps.catalog.urls")),  # supplier selling page
]
