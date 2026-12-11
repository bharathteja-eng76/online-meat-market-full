from decimal import Decimal
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
class Category(models.Model):
    name = models.CharField(max_length=60, unique=True); slug = models.SlugField(unique=True)
    class Meta: verbose_name_plural = "categories"
    def __str__(self): return self.name
class Species(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="species")
    name = models.CharField(max_length=60)
    class Meta: unique_together = ("category","name"); verbose_name_plural = "species"
    def __str__(self): return self.name
class CuttingOption(models.Model):
    name = models.CharField(max_length=40, unique=True)
    extra_per_kg = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    def __str__(self): return self.name
class Product(models.Model):
    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, limit_choices_to={"role":"seller"})
    category = models.ForeignKey(Category, on_delete=models.PROTECT)
    species = models.ForeignKey(Species, on_delete=models.PROTECT)
    name = models.CharField(max_length=120); description = models.TextField(blank=True)
    image = models.ImageField(upload_to="products/", blank=True)
    price_per_kg = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(Decimal("1"))])
    discount_pct = models.PositiveSmallIntegerField(default=0, validators=[MaxValueValidator(90)])
    stock_kg = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    cuts = models.ManyToManyField(CuttingOption, blank=True)
    active = models.BooleanField(default=True); created = models.DateTimeField(auto_now_add=True)
    def clean(self):
        from django.core.exceptions import ValidationError
        if self.species_id and self.species.category_id != self.category_id:
            raise ValidationError("Species does not belong to the selected category.")
    @property
    def unit_price(self): return (self.price_per_kg * (100 - self.discount_pct) / 100).quantize(Decimal("0.01"))
    def price_for(self, weight_g, cut=None):
        kg = Decimal(weight_g) / 1000
        return ((self.unit_price + (cut.extra_per_kg if cut else 0)) * kg).quantize(Decimal("0.01"))
    def __str__(self): return self.name
class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField(blank=True); created = models.DateTimeField(auto_now_add=True)
    class Meta: unique_together = ("product","user")
class Coupon(models.Model):
    code = models.CharField(max_length=20, unique=True)
    percent = models.PositiveSmallIntegerField(validators=[MaxValueValidator(100)])
    active = models.BooleanField(default=True)
