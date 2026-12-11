from django.core.management.base import BaseCommand
from accounts.models import User
from catalog.models import *
DATA = {"Chicken":["Country Chicken","Broiler Chicken","Skinless Chicken","Chicken Breast","Chicken Wings"],
"Mutton":["Goat Meat","Lamb Meat","Boneless Mutton","Mutton Liver"],
"Fish and Seafood":["Vanjaram","Rohu","Katla","Tilapia","Seer Fish"],
"Prawns":["Freshwater Prawns","Tiger Prawns","White Prawns"],
"Eggs":["Country Eggs","White Eggs"],"Ready-to-Cook Meat":["Marinated Chicken","Chicken Kebab"],"Meat Combos":["Family Combo"]}
PRICE = {"Chicken":240,"Mutton":820,"Fish and Seafood":420,"Prawns":560,"Eggs":150,"Ready-to-Cook Meat":380,"Meat Combos":900}
class Command(BaseCommand):
    def handle(self, *a, **k):
        cuts = [CuttingOption.objects.get_or_create(name=n, defaults={"extra_per_kg": x})[0] for n, x in
          [("Whole",0),("Curry cut",10),("Biryani cut",10),("Boneless pieces",60),("Small pieces",10),("Medium pieces",10),("Large pieces",10),("Fillet cut",40),("Slices",20),("Minced meat",30)]]
        for u, r in [("seller1","seller"),("butcher1","butcher"),("customer1","customer")]:
            if not User.objects.filter(username=u).exists(): User.objects.create_user(u, f"{u}@example.com", "meat12345", role=r)
        seller = User.objects.get(username="seller1")
        for c, names in DATA.items():
            cat, _ = Category.objects.get_or_create(name=c, defaults={"slug": c.lower().replace(" ", "-")})
            for i, n in enumerate(names):
                sp, _ = Species.objects.get_or_create(category=cat, name=n)
                p, made = Product.objects.get_or_create(seller=seller, name=n, defaults={"category": cat, "species": sp,
                    "price_per_kg": PRICE[c] + i*20, "discount_pct": 10 if i % 2 == 0 else 0, "stock_kg": 50, "description": f"Fresh {n}."})
                if made: p.cuts.set(cuts)
        Coupon.objects.get_or_create(code="MEAT10", defaults={"percent": 10})
        self.stdout.write("Seeded. Logins: seller1 / butcher1 / customer1, password meat12345 | coupon MEAT10")
