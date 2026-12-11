from django.contrib.auth.models import AbstractUser
from django.db import models
class User(AbstractUser):
    ROLES = [("customer","Customer"),("seller","Seller"),("butcher","Butcher")]
    role = models.CharField(max_length=10, choices=ROLES, default="customer")
    phone = models.CharField(max_length=15, blank=True)
class Address(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="addresses")
    line = models.CharField(max_length=255); city = models.CharField(max_length=80)
    pincode = models.CharField(max_length=6)
    def __str__(self): return f"{self.line}, {self.city} {self.pincode}"
