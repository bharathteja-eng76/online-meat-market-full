from django.contrib.auth.forms import UserCreationForm
from django import forms
from .models import User, Address
class RegisterForm(UserCreationForm):
    role = forms.ChoiceField(choices=User.ROLES)
    class Meta: model = User; fields = ("username","email","phone","role")
class AddressForm(forms.ModelForm):
    class Meta: model = Address; fields = ("line","city","pincode")
    def clean_pincode(self):
        p = self.cleaned_data["pincode"]
        if not (p.isdigit() and len(p)==6): raise forms.ValidationError("Enter a 6-digit pincode.")
        return p
