
import csv
import subprocess
import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"

MYSQL = os.environ.get(
    "MYSQL_BIN", "/usr/local/mysql/bin/mysql"
)

DATABASE = "sales_financial_reporting"

TABLES = [
    "products",
    "sales_representatives",
    "sales_transactions",
    "monthly_budgets"
]

def sql_value(value):
    return "'" + value.replace("'", "''") + "'"

statements = [
    "SET SESSION sql_mode = 'STRICT_TRANS_TABLES,NO_BACKSLASH_ESCAPES';",
    "START TRANSACTION;"
]

# Remove existing project records to prevent duplicates
for table in reversed(TABLES):
    statements.append(f"DELETE FROM `{table}`;")

# Generate SQL insert statements from CSV files
for table in TABLES:
    filepath = DATA_DIR / f"{table}.csv"

    with open(filepath, encoding="utf-8") as file:
        reader = csv.DictReader(file)
        columns = ", ".join(
            f"`{column}`" for column in reader.fieldnames
        )

        rows = list(reader)

        for start in range(0, len(rows), 500):
            batch = rows[start:start + 500]

            values = [
                "(" + ", ".join(
                    sql_value(value)
                    for value in row.values()
                ) + ")"
                for row in batch
            ]

            statements.append(
                f"INSERT INTO `{table}` ({columns}) VALUES "
                + ",\n".join(values) + ";"
            )

        print(f"Prepared {table}: {len(rows):,} records")

statements.append("COMMIT;")

# Verify imported record counts
for table in TABLES:
    statements.append(
        f"SELECT '{table}' AS table_name, "
        f"COUNT(*) AS total_records FROM `{table}`;"
    )

print("\nConnecting to MySQL...", flush=True)

subprocess.run(
    [
        MYSQL,
        "-u", "root",
        "-p",
        "-D", DATABASE,
        "--batch"
    ],
    input="\n".join(statements),
    text=True,
    check=True
)

print("\nDATA IMPORT COMPLETED SUCCESSFULLY")
