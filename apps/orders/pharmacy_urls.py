from django.urls import path

from . import views_pharmacy as views

urlpatterns = [
    path("", views.pharmacy_dashboard, name="pharmacy_dashboard"),
    path("search/", views.pharmacy_search, name="pharmacy_search"),
    path("product/<int:pk>/", views.pharmacy_product_detail, name="pharmacy_product_detail"),
    path("cart/", views.cart_view, name="pharmacy_cart"),
    path("cart/add/<int:pk>/", views.cart_add, name="pharmacy_cart_add"),
    path("cart/update/<int:pk>/", views.cart_update, name="pharmacy_cart_update"),
    path("cart/remove/<int:pk>/", views.cart_remove, name="pharmacy_cart_remove"),
    path("checkout/", views.checkout, name="pharmacy_checkout"),
    path("orders/", views.pharmacy_orders, name="pharmacy_orders"),
    path("orders/<int:pk>/", views.pharmacy_order_detail, name="pharmacy_order_detail"),
    path("orders/<int:pk>/cancel/", views.pharmacy_order_cancel, name="pharmacy_order_cancel"),
    path("orders/<int:pk>/receive/", views.pharmacy_order_receive, name="pharmacy_order_receive"),
    path("inventory/", views.pharmacy_inventory, name="pharmacy_inventory"),
    path("inventory/<int:pk>/adjust/", views.pharmacy_inventory_adjust, name="pharmacy_inventory_adjust"),
]
