from django import forms
from .models import Product
class ProductForm(forms.ModelForm):
    class Meta:
        model = Product; fields = ("category","species","name","description","image","price_per_kg","discount_pct","stock_kg","cuts")
