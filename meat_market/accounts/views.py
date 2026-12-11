from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum
from django.views.decorators.http import require_POST
from .forms import RegisterForm, AddressForm
from .decorators import role_required
from catalog.forms import ProductForm
from catalog.models import Product
from orders.models import Order, OrderItem

def register(request):
    f = RegisterForm(request.POST or None)
    if request.method == "POST" and f.is_valid():
        login(request, f.save()); return redirect("dashboard")
    return render(request, "accounts/register.html", {"form": f})

@login_required
def dashboard(request):
    return redirect({"customer":"customer_dash","seller":"seller_dash","butcher":"butcher_dash"}[request.user.role])

@role_required("customer")
def customer_dash(request):
    f = AddressForm(request.POST or None)
    if request.method == "POST" and f.is_valid():
        a = f.save(commit=False); a.user = request.user; a.save(); messages.success(request, "Address saved."); return redirect("customer_dash")
    return render(request, "accounts/customer.html", {"orders": request.user.orders.all(), "form": f, "addresses": request.user.addresses.all()})

@role_required("seller")
def seller_dash(request):
    f = ProductForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and f.is_valid():
        p = f.save(commit=False); p.seller = request.user; p.save(); f.save_m2m(); messages.success(request, "Product added."); return redirect("seller_dash")
    items = OrderItem.objects.filter(product__seller=request.user)
    orders = Order.objects.filter(items__product__seller=request.user).distinct().order_by("-created")
    earnings = items.exclude(order__status__in=["rejected","placed"]).aggregate(s=Sum("price"))["s"] or 0
    return render(request, "accounts/seller.html", {"form": f, "products": Product.objects.filter(seller=request.user),
        "orders": orders, "earnings": earnings, "butchers": __import__("accounts.models", fromlist=["User"]).User.objects.filter(role="butcher")})

@role_required("seller")
@require_POST
def seller_order_update(request, pk):
    o = get_object_or_404(Order, pk=pk, items__product__seller=request.user)
    action = request.POST.get("action")
    if action == "accept" and o.status == "placed":
        o.status = "accepted"
        bid = request.POST.get("butcher")
        if bid: o.butcher_id = int(bid)
    elif action == "reject" and o.status == "placed":
        o.status = "rejected"
        for i in o.items.all(): i.product.stock_kg += i.weight_g/1000; i.product.save()
    elif action == "dispatch" and o.status == "ready": o.status = "dispatched"
    elif action == "deliver" and o.status == "dispatched": o.status = "delivered"; o.paid = True
    o.save(); return redirect("seller_dash")

@role_required("butcher")
def butcher_dash(request):
    orders = Order.objects.filter(butcher=request.user).prefetch_related("items__cut","items__product").order_by("-created")
    return render(request, "accounts/butcher.html", {"active": orders.filter(status__in=["accepted","cutting"]), "done": orders.filter(status__in=["ready","dispatched","delivered"])})

@role_required("butcher")
@require_POST
def butcher_update(request, pk):
    o = get_object_or_404(Order, pk=pk, butcher=request.user)
    if request.POST.get("action") == "start" and o.status == "accepted": o.status = "cutting"
    elif request.POST.get("action") == "ready" and o.status == "cutting": o.status = "ready"
    o.save(); return redirect("butcher_dash")
