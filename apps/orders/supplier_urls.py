from django.urls import path

from . import views_supplier as views

urlpatterns = [
    path("", views.supplier_dashboard, name="supplier_dashboard"),
    path("orders/", views.supplier_orders, name="supplier_orders"),
    path("orders/<int:pk>/", views.supplier_order_detail, name="supplier_order_detail"),
    path("orders/<int:pk>/status/", views.supplier_order_status, name="supplier_order_status"),
    path("analytics/", views.supplier_analytics, name="supplier_analytics"),
    path("customers/", views.supplier_customers, name="supplier_customers"),
    path("search/", views.supplier_search, name="supplier_search"),
]
