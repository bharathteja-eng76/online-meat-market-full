from django.urls import path
from . import views as v
urlpatterns = [path("cart/", v.cart, name="cart"), path("cart/add/", v.cart_add, name="cart_add"),
 path("cart/remove/<int:i>/", v.cart_remove, name="cart_remove"), path("checkout/", v.checkout, name="checkout"),
 path("orders/<int:pk>/", v.order_detail, name="order_detail")]
