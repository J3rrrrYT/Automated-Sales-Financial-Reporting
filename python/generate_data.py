
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DATA_DIR.mkdir(exist_ok=True)

REGIONS = ["North", "South", "East", "West"]

CATEGORIES = [
    "Electronics",
    "Home Appliances",
    "Office Supplies",
    "Furniture",
    "Accessories"
]

CHANNELS = ["Online", "Retail", "Distributor", "Direct"]

# Generate product master data
products = []

for i in range(1, 51):
    price = round(random.uniform(500, 50000), 2)
    cost = round(price * random.uniform(0.45, 0.75), 2)

    products.append({
        "product_id": f"P{i:03d}",
        "product_name": f"Product {i:02d}",
        "category": CATEGORIES[(i - 1) % 5],
        "unit_price": price,
        "unit_cost": cost
    })

# Generate sales representatives
sales_reps = []

for i in range(1, 41):
    sales_reps.append({
        "sales_rep_id": f"SR{i:03d}",
        "sales_rep_name": f"Representative {i:02d}",
        "region": REGIONS[(i - 1) % 4]
    })

# Generate sales transactions
transactions = []
start_date = date(2025, 1, 1)

for i in range(1, 20001):
    product = random.choice(products)
    rep = random.choice(sales_reps)

    transaction_date = start_date + timedelta(
        days=random.randint(0, 364)
    )

    quantity = random.randint(1, 20)
    discount = random.choice([0, 5, 10, 15, 20])

    gross_sales = round(
        quantity * product["unit_price"], 2
    )

    discount_amount = round(
        gross_sales * discount / 100, 2
    )

    net_revenue = round(
        gross_sales - discount_amount, 2
    )

    total_cost = round(
        quantity * product["unit_cost"], 2
    )

    gross_profit = round(
        net_revenue - total_cost, 2
    )

    transactions.append({
        "transaction_id": f"TXN{i:06d}",
        "transaction_date": transaction_date.isoformat(),
        "product_id": product["product_id"],
        "sales_rep_id": rep["sales_rep_id"],
        "region": rep["region"],
        "sales_channel": random.choice(CHANNELS),
        "quantity": quantity,
        "unit_price": product["unit_price"],
        "unit_cost": product["unit_cost"],
        "discount_pct": discount,
        "gross_sales": gross_sales,
        "discount_amount": discount_amount,
        "net_revenue": net_revenue,
        "total_cost": total_cost,
        "gross_profit": gross_profit
    })

# Generate independent monthly budgets
budgets = []

for month in range(1, 13):
    for region in REGIONS:

        revenue_target = random.randint(
            85000000, 115000000
        )

        profit_target = round(
            revenue_target * random.uniform(0.25, 0.35), 2
        )

        budgets.append({
            "year": 2025,
            "month": month,
            "region": region,
            "budget_revenue": revenue_target,
            "budget_profit": profit_target
        })

# Export datasets to CSV
def export_csv(filename, records):
    filepath = DATA_DIR / filename

    with open(filepath, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file, fieldnames=records[0].keys()
        )
        writer.writeheader()
        writer.writerows(records)

    print(f"{filename}: {len(records):,} records generated")


export_csv("products.csv", products)
export_csv("sales_representatives.csv", sales_reps)
export_csv("sales_transactions.csv", transactions)
export_csv("monthly_budgets.csv", budgets)

print("\nDataset generation completed successfully.")
