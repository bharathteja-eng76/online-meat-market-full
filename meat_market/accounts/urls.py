from django.urls import path
from django.contrib.auth import views as av
from . import views as v
urlpatterns = [path("register/", v.register, name="register"),
 path("login/", av.LoginView.as_view(template_name="accounts/login.html"), name="login"),
 path("logout/", av.LogoutView.as_view(), name="logout"),
 path("dashboard/", v.dashboard, name="dashboard"), path("dashboard/customer/", v.customer_dash, name="customer_dash"),
 path("dashboard/seller/", v.seller_dash, name="seller_dash"), path("dashboard/seller/order/<int:pk>/", v.seller_order_update, name="seller_order_update"),
 path("dashboard/butcher/", v.butcher_dash, name="butcher_dash"), path("dashboard/butcher/order/<int:pk>/", v.butcher_update, name="butcher_update")]
