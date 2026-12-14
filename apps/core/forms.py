from django import forms

from .models import PilotInterest


class PilotInterestForm(forms.ModelForm):
    class Meta:
        model = PilotInterest
        fields = ("name", "role", "business_name", "governorate", "phone", "note")
        widgets = {
            "note": forms.Textarea(attrs={"rows": 3}),
        }
