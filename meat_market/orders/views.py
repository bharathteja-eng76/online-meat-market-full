from decimal import Decimal
from django.contrib import messages
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from accounts.decorators import role_required
from catalog.models import Product, CuttingOption, Coupon
from .models import Order, OrderItem

def cart_count(request): return {"cart_n": len(request.session.get("cart", []))}

def _lines(request):
    out = []
    for i, l in enumerate(request.session.get("cart", [])):
        p = Product.objects.filter(pk=l["pid"], active=True).first()
        if p: cut = CuttingOption.objects.filter(pk=l["cut"]).first() if l["cut"] else None; out.append({**l, "i": i, "p": p, "cutobj": cut, "price": p.price_for(l["weight"], cut)})
    return out

@require_POST
def cart_add(request):
    try:
        p = get_object_or_404(Product, pk=int(request.POST["pid"]), active=True)
        w = int(request.POST.get("custom_weight") or request.POST["weight"]); assert 100 <= w <= 10000
        cut = int(request.POST["cut"]) if request.POST.get("cut") else None
        if cut: assert p.cuts.filter(pk=cut).exists()
        if Decimal(w)/1000 > p.stock_kg: raise ValueError("stock")
    except Exception:
        messages.error(request, "Invalid selection or not enough stock."); return redirect(request.META.get("HTTP_REFERER", "/"))
    cart = request.session.get("cart", [])
    cart.append({"pid": p.pk, "weight": w, "cut": cut, "size": request.POST.get("size", ""), "pieces": request.POST.get("pieces") or None,
        "cleaned": request.POST.get("cleaned", "1") == "1", "note": request.POST.get("note", "")[:300]})
    request.session["cart"] = cart; messages.success(request, f"{p.name} added to cart."); return redirect("cart")

def cart(request):
    lines = _lines(request); sub = sum(l["price"] for l in lines)
    return render(request, "orders/cart.html", {"lines": lines, "subtotal": sub})

@require_POST
def cart_remove(request, i):
    c = request.session.get("cart", [])
    if 0 <= i < len(c): c.pop(i); request.session["cart"] = c
    return redirect("cart")

@role_required("customer")
def checkout(request):
    lines = _lines(request)
    if not lines: return redirect("cart")
    sub = sum(l["price"] for l in lines); fee = Decimal("0") if sub >= 500 else Decimal("40"); disc = Decimal("0"); code = ""
    if request.method == "POST":
        c = Coupon.objects.filter(code__iexact=request.POST.get("coupon", "").strip(), active=True).first()
        if c: disc = (sub * c.percent / 100).quantize(Decimal("0.01")); code = c.code
        addr = request.user.addresses.filter(pk=request.POST.get("address") or 0).first()
        slot, pay = request.POST.get("slot"), request.POST.get("payment")
        if request.POST.get("action") == "apply": messages.info(request, f"Coupon applied: -₹{disc}" if c else "Invalid coupon.")
        elif not addr or slot not in ("8-10 AM","12-2 PM","6-8 PM") or pay not in ("cod","mock"): messages.error(request, "Choose address, slot and payment.")
        else:
            with transaction.atomic():
                o = Order.objects.create(customer=request.user, address=str(addr), slot=slot, coupon_code=code, subtotal=sub, discount=disc,
                    delivery_fee=fee, total=sub - disc + fee, payment_method=pay, paid=(pay == "mock"))
                for l in lines:
                    p = Product.objects.select_for_update().get(pk=l["pid"]); kg = Decimal(l["weight"]) / 1000
                    if kg > p.stock_kg: transaction.set_rollback(True); messages.error(request, f"{p.name} is out of stock."); return redirect("cart")
                    p.stock_kg -= kg; p.save()
                    OrderItem.objects.create(order=o, product=p, weight_g=l["weight"], cut=l["cutobj"], piece_size=l["size"],
                        pieces=l["pieces"], cleaned=l["cleaned"], instructions=l["note"], price=l["price"])
            request.session["cart"] = []; messages.success(request, "Order placed!"); return redirect("order_detail", pk=o.pk)
    return render(request, "orders/checkout.html", {"lines": lines, "subtotal": sub, "fee": fee, "addresses": request.user.addresses.all()})

@role_required("customer")
def order_detail(request, pk):
    return render(request, "orders/detail.html", {"o": get_object_or_404(Order, pk=pk, customer=request.user),
        "steps": ["placed","accepted","cutting","ready","dispatched","delivered"]})
