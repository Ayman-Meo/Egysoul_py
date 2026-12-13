from django.urls import path

from . import views

urlpatterns = [
    path("products/", views.product_list, name="supplier_products"),
    path("products/new/", views.product_create, name="supplier_product_create"),
    path("products/<int:pk>/edit/", views.product_update, name="supplier_product_update"),
    path("products/<int:pk>/delete/", views.product_delete, name="supplier_product_delete"),
]
