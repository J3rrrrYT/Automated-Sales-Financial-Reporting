
import csv
import os
import subprocess
from pathlib import Path
from datetime import datetime
from io import StringIO

ROOT_DIR = Path(__file__).resolve().parents[1]
REPORTS_DIR = ROOT_DIR / "reports"
REPORTS_DIR.mkdir(exist_ok=True)

MYSQL = os.environ.get(
    "MYSQL_BIN", "/usr/local/mysql/bin/mysql"
)

DATABASE = "sales_financial_reporting"

REPORTS = {
    "executive_kpis": "vw_executive_kpis",
    "monthly_performance": "vw_monthly_performance",
    "budget_variance": "vw_budget_variance",
    "regional_performance": "vw_regional_performance",
    "category_performance": "vw_category_performance",
    "channel_performance": "vw_channel_performance",
    "sales_rep_performance": "vw_sales_rep_performance",
    "discount_analysis": "vw_discount_analysis",
    "quarterly_performance": "vw_quarterly_performance",
    "product_performance": "vw_product_performance",
    "annual_budget_summary": "vw_annual_budget_summary",
    "dashboard_data": "vw_dashboard_data"
}

print("AUTOMATED SALES & FINANCIAL REPORTING")
print("=" * 50)

# Retrieve all reports in one database session
queries = []

for name, view in REPORTS.items():
    queries.append(f"SELECT '__REPORT__{name}';")
    queries.append(f"SELECT * FROM `{view}`;")

result = subprocess.run(
    [
        MYSQL,
        "-u", "root",
        "-p",
        "-D", DATABASE,
        "--batch",
        "--raw"
    ],
    input="\n".join(queries),
    text=True,
    stdout=subprocess.PIPE,
    check=True
)

# Separate the query results
report_data = {}
current_report = None

for line in result.stdout.splitlines():

    if line.startswith("'__REPORT__"):
        continue

    if line.startswith("__REPORT__"):
        current_report = line.replace("__REPORT__", "", 1)
        report_data[current_report] = []
        continue

    if current_report:
        report_data[current_report].append(line)

# Verify all reports were retrieved
if set(report_data) != set(REPORTS):
    raise RuntimeError("One or more reports are missing.")

# Export reports as CSV files
summary = []

for name, lines in report_data.items():

    filepath = REPORTS_DIR / f"{name}.csv"

    reader = csv.reader(
        StringIO("\n".join(lines)),
        delimiter="\t"
    )

    rows = list(reader)

    with open(filepath, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        for row in rows:
            writer.writerow([
                "" if value == "NULL" else value
                for value in row
            ])

    count = len(rows) - 1

    message = f"{name}.csv: {count:,} records"
    summary.append(message)
    print(message)

# Save reporting execution log
log = [
    "AUTOMATED FINANCIAL REPORTING",
    f"Generated: {datetime.now().isoformat()}",
    f"Reports generated: {len(summary)}",
    "",
    *summary
]

(REPORTS_DIR / "reporting_log.txt").write_text(
    "\n".join(log),
    encoding="utf-8"
)

print("=" * 50)
print("ALL FINANCIAL REPORTS GENERATED SUCCESSFULLY")
