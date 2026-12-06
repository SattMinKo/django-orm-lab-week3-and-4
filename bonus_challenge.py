import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "training_system.settings")
django.setup()

from decimal import Decimal
from django.db.models import Q, F, Case, When, DecimalField
from django.db.models.lookups import GreaterThan
from core.models import Category, Product

# ---------- Sample data (reset on every run) ----------
Product.objects.all().delete()
Category.objects.all().delete()

elec = Category.objects.create(name="Electronics")
gadg = Category.objects.create(name="Gadgets")
cloth = Category.objects.create(name="Clothing")


def make(name, cat, price, max_price, stock, reorder, promo, status, country):
    return Product.objects.create(
        name=name, category=cat, price=Decimal(price), max_allowed_price=Decimal(max_price),
        stock_quantity=stock, reorder_level=reorder, is_promotional=promo,
        status=status, warehouse_country=country,
    )


laptop = make("Laptop Pro", elec, "45000", "50000", 5, 10, False, "NORMAL", "Taiwan")
make("Phone X", elec, "8000", "9000", 40, 10, False, "DISCOUNTED", "China")
make("Smart TV", elec, "12000", "15000", 30, 10, False, "DISCOUNTED", "Japan")
make("Smartwatch", gadg, "1000", "1100", 18, 10, True, "NORMAL", "Korea")
make("Earbuds", gadg, "800", "1500", 15, 10, True, "NORMAL", "China")
make("Power Bank", gadg, "500", "520", 8, 10, False, "NORMAL", "Vietnam")
make("T-Shirt", cloth, "300", "400", 100, 10, False, "DISCOUNTED", "China")
make("Jacket", cloth, "1500", "2000", 50, 10, False, "DISCOUNTED", "Vietnam")

# ---------- Challenge 1: nested Q logic ----------
print("=== Challenge 1 ===")
c1 = Product.objects.filter(
    Q(category__name="Electronics", price__gt=10000)
    | (Q(status="DISCOUNTED") & ~Q(warehouse_country="China"))
)
print([p.name for p in c1])
print(c1.query)

# ---------- Challenge 2: dynamic stock alert ----------
print("\n=== Challenge 2 ===")
c2 = Product.objects.filter(
    Q(stock_quantity__lte=F("reorder_level"))
    | Q(is_promotional=True, stock_quantity__lt=F("reorder_level") * 2)
)
print([p.name for p in c2])

# ---------- Challenge 3: capped 15% price increase ----------
print("\n=== Challenge 3 ===")
new_price = F("price") * Decimal("1.15")
Product.objects.filter(category__name="Gadgets").update(
    price=Case(
        When(GreaterThan(new_price, F("max_allowed_price")), then=F("max_allowed_price")),
        default=new_price,
        output_field=DecimalField(max_digits=10, decimal_places=2),
    )
)
for p in Product.objects.filter(category__name="Gadgets"):
    print(f"{p.name}: price={p.price} (max {p.max_allowed_price})")


# ---------- Challenge 4: atomic purchase guard ----------
def purchase(product_id, quantity):
    updated = Product.objects.filter(
        pk=product_id, stock_quantity__gte=quantity
    ).update(
        stock_quantity=F("stock_quantity") - quantity,
        total_sold=F("total_sold") + quantity,
        total_revenue=F("total_revenue") + F("price") * quantity,
    )
    return updated == 1


print("\n=== Challenge 4 ===")
print("Buy 3 (stock 5):", "SUCCESS" if purchase(laptop.pk, 3) else "FAILED")
laptop.refresh_from_db()
print(f"  stock={laptop.stock_quantity}, sold={laptop.total_sold}, revenue={laptop.total_revenue}")
print("Buy 3 again (stock 2):", "SUCCESS" if purchase(laptop.pk, 3) else "FAILED")
laptop.refresh_from_db()
print(f"  stock={laptop.stock_quantity}, sold={laptop.total_sold}, revenue={laptop.total_revenue}")