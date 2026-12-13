from django import forms

from .models import InventoryItem, Product


class ProductForm(forms.ModelForm):
    expiry_date = forms.DateField(
        required=False, widget=forms.DateInput(attrs={"type": "date"})
    )

    class Meta:
        model = Product
        fields = [
            "name",
            "generic_name",
            "category",
            "unit",
            "price",
            "stock",
            "expiry_date",
            "description",
            "is_active",
        ]


class InventoryAdjustForm(forms.ModelForm):
    class Meta:
        model = InventoryItem
        fields = ["quantity", "reorder_level"]
