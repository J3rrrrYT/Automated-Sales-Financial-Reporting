
import csv
from pathlib import Path
from datetime import date
from math import isclose

DATA_DIR = Path(__file__).resolve().parents[1] / "data"

def load_csv(filename):
    with open(DATA_DIR / filename, encoding="utf-8") as file:
        return list(csv.DictReader(file))

products = load_csv("products.csv")
reps = load_csv("sales_representatives.csv")
sales = load_csv("sales_transactions.csv")
budgets = load_csv("monthly_budgets.csv")

product_ids = {row["product_id"] for row in products}
rep_ids = {row["sales_rep_id"] for row in reps}

results = []

def check(name, condition):
    results.append(condition)
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {name}")

def close(a, b):
    return isclose(a, b, rel_tol=0, abs_tol=0.011)

# 1. Record count
check("Transaction count", len(sales) == 20000)

# 2. Duplicate transactions
check(
    "Unique transaction IDs",
    len({r["transaction_id"] for r in sales}) == len(sales)
)

# 3. Missing values
check(
    "No missing values",
    all(
        value is not None and str(value).strip() != ""
        for dataset in [products, reps, sales, budgets]
        for row in dataset
        for value in row.values()
    )
)

# 4. Product integrity
check(
    "Valid product IDs",
    all(r["product_id"] in product_ids for r in sales)
)

# 5. Sales representative integrity
check(
    "Valid sales representative IDs",
    all(r["sales_rep_id"] in rep_ids for r in sales)
)

# 6. Reporting period
check(
    "Valid transaction dates",
    all(
        date(2025, 1, 1)
        <= date.fromisoformat(r["transaction_date"])
        <= date(2025, 12, 31)
        for r in sales
    )
)

# 7. Quantity and pricing
check(
    "Valid quantities and prices",
    all(
        int(r["quantity"]) > 0
        and float(r["unit_price"]) > 0
        and float(r["unit_cost"]) > 0
        and 0 <= float(r["discount_pct"]) <= 100
        and close(
            float(r["gross_sales"]),
            int(r["quantity"]) * float(r["unit_price"])
        )
        for r in sales
    )
)

# 8. Discount accuracy
check(
    "Accurate discount calculations",
    all(
        close(
            float(r["discount_amount"]),
            float(r["gross_sales"])
            * float(r["discount_pct"]) / 100
        )
        for r in sales
    )
)

# 9. Net revenue accuracy
check(
    "Accurate net revenue",
    all(
        close(
            float(r["net_revenue"]),
            float(r["gross_sales"])
            - float(r["discount_amount"])
        )
        for r in sales
    )
)

# 10. Cost accuracy
check(
    "Accurate total cost",
    all(
        close(
            float(r["total_cost"]),
            int(r["quantity"]) * float(r["unit_cost"])
        )
        for r in sales
    )
)

# 11. Gross profit accuracy
check(
    "Accurate gross profit",
    all(
        close(
            float(r["gross_profit"]),
            float(r["net_revenue"])
            - float(r["total_cost"])
        )
        for r in sales
    )
)

# 12. Budget completeness
expected_budgets = {
    (2025, month, region)
    for month in range(1, 13)
    for region in ["North", "South", "East", "West"]
}

actual_budgets = {
    (int(r["year"]), int(r["month"]), r["region"])
    for r in budgets
}

check(
    "Complete and valid regional budgets",
    len(budgets) == 48
    and actual_budgets == expected_budgets
    and all(
        0 < float(r["budget_profit"])
        <= float(r["budget_revenue"])
        for r in budgets
    )
)

# Validation summary
passed = sum(results)
total = len(results)

print("\n" + "=" * 45)
print("DATA QUALITY VALIDATION SUMMARY")
print("=" * 45)
print(f"Total checks: {total}")
print(f"Passed: {passed}")
print(f"Failed: {total - passed}")
print(f"Validation score: {passed / total * 100:.2f}%")

if passed == total:
    print("STATUS: READY FOR DATABASE IMPORT")
else:
    print("STATUS: DATA QUALITY ISSUES DETECTED")
    raise SystemExit(1)
