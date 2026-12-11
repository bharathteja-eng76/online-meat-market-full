from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Q
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Category, Species, Product, Review, CuttingOption

def home(request):
    qs = Product.objects.filter(active=True, stock_kg__gt=0).select_related("category","species")
    q = request.GET.get("q", "").strip(); cat = request.GET.get("category"); sp = request.GET.get("species")
    if q: qs = qs.filter(Q(name__icontains=q) | Q(species__name__icontains=q))
    if cat: qs = qs.filter(category__slug=cat)
    if sp and sp.isdigit(): qs = qs.filter(species_id=sp)
    return render(request, "catalog/home.html", {"products": qs, "categories": Category.objects.all(),
        "deals": qs.filter(discount_pct__gt=0)[:4], "reviews": Review.objects.select_related("user","product")[:3], "q": q, "cat": cat})

def species_api(request):
    return JsonResponse(list(Species.objects.filter(category_id=request.GET.get("category") or 0).values("id","name")), safe=False)

def product_detail(request, pk):
    p = get_object_or_404(Product, pk=pk, active=True)
    return render(request, "catalog/product.html", {"p": p, "cuts": p.cuts.all(), "reviews": p.reviews.select_related("user"),
        "avg": p.reviews.aggregate(a=Avg("rating"))["a"]})

def price_api(request, pk):
    p = get_object_or_404(Product, pk=pk)
    try: w = int(request.GET.get("weight", 500)); assert 100 <= w <= 10000
    except (ValueError, AssertionError): return JsonResponse({"error": "Invalid weight (100-10000 g)"}, status=400)
    cut = CuttingOption.objects.filter(pk=request.GET.get("cut") or 0, product=p).first()
    return JsonResponse({"price": str(p.price_for(w, cut))})

@login_required
def add_review(request, pk):
    p = get_object_or_404(Product, pk=pk)
    if request.method == "POST" and request.user.role == "customer":
        try:
            r = int(request.POST["rating"]); assert 1 <= r <= 5
            Review.objects.update_or_create(product=p, user=request.user, defaults={"rating": r, "comment": request.POST.get("comment", "")[:500]})
            messages.success(request, "Thanks for your review!")
        except (KeyError, ValueError, AssertionError): messages.error(request, "Invalid rating.")
    return redirect("product", pk=pk)
