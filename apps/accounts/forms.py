from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User


class SignUpForm(UserCreationForm):
    """
    Sign-up (the sign_up?? branch). The new user picks whether they are
    joining as a pharmacy or as a supplier; that choice is stored on the
    ``is_pharmacy`` flag used after sign-in.
    """

    ROLE_CHOICES = [
        ("pharmacy", "Pharmacy — I buy medicines for my pharmacy"),
        ("supplier", "Supplier — I sell medicines to pharmacies"),
    ]
    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        widget=forms.RadioSelect,
        label="I am joining as a",
        initial="pharmacy",
    )
    email = forms.EmailField(required=False)
    business_name = forms.CharField(
        max_length=150,
        required=False,
        label="Pharmacy / company name",
        help_text="Shown to the other side of the marketplace.",
    )
    phone = forms.CharField(max_length=30, required=False)
    city = forms.CharField(max_length=80, required=False)
    address = forms.CharField(max_length=255, required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "business_name", "phone", "city", "address")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_pharmacy = self.cleaned_data["role"] == "pharmacy"
        if commit:
            user.save()
        return user
