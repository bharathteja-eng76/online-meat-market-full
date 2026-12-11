from django.conf import settings
from django.db import models
from catalog.models import Product, CuttingOption
class Order(models.Model):
    STATUS = [("placed","Placed"),("accepted","Accepted"),("rejected","Rejected"),("cutting","Cutting"),("ready","Ready for packing"),("dispatched","Dispatched"),("delivered","Delivered")]
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="orders")
    butcher = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="butcher_orders")
    address = models.CharField(max_length=300); slot = models.CharField(max_length=30)
    coupon_code = models.CharField(max_length=20, blank=True)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2); discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    delivery_fee = models.DecimalField(max_digits=6, decimal_places=2, default=0); total = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=10, choices=[("cod","Cash on delivery"),("mock","Mock online payment")])
    paid = models.BooleanField(default=False); status = models.CharField(max_length=12, choices=STATUS, default="placed")
    created = models.DateTimeField(auto_now_add=True)
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    weight_g = models.PositiveIntegerField(); cut = models.ForeignKey(CuttingOption, null=True, on_delete=models.SET_NULL)
    piece_size = models.CharField(max_length=10, blank=True); pieces = models.PositiveIntegerField(null=True, blank=True)
    cleaned = models.BooleanField(default=True); instructions = models.CharField(max_length=300, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
