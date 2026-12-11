from django.contrib import admin
from .models import *
for m in (Category, Species, CuttingOption, Product, Review, Coupon): admin.site.register(m)
