
import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import (
    Font, PatternFill, Alignment
)
from openpyxl.chart import (
    BarChart, LineChart, Reference
)
from openpyxl.formatting.rule import CellIsRule
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
OUTPUT = ROOT / "dashboard"

OUTPUT.mkdir(exist_ok=True)

NAVY = "14283F"
BLUE = "2563EB"
GREEN = "16865C"
WHITE = "FFFFFF"
LIGHT = "EAF0F7"
RED = "FCE8E6"

CURRENCY = '#,##0.00;[Red](#,##0.00)'
CRORE = '0.00" Cr"'
NUMBER = '#,##0'
PERCENT = '0.00"%"'

wb = Workbook()
dashboard = wb.active
dashboard.title = "Executive Dashboard"

REPORT_MAP = {
    "executive_kpis": "Executive KPIs",
    "monthly_performance": "Monthly Performance",
    "budget_variance": "Budget Variance",
    "regional_performance": "Regional Performance",
    "category_performance": "Category Performance",
    "channel_performance": "Channel Performance",
    "sales_rep_performance": "Sales Representatives",
    "discount_analysis": "Discount Analysis",
    "quarterly_performance": "Quarterly Performance",
    "product_performance": "Product Performance",
    "annual_budget_summary": "Annual Budget",
    "dashboard_data": "Transaction Data"
}

SORT_COLUMNS = {
    "monthly_performance": "month",
    "budget_variance": "month",
    "regional_performance": "revenue_rank",
    "category_performance": "profitability_rank",
    "channel_performance": "channel_rank",
    "sales_rep_performance": "overall_rank",
    "discount_analysis": "discount_pct",
    "quarterly_performance": "quarter",
    "product_performance": "profitability_rank"
}

def convert(value, header):
    if value == "":
        return None

    if header in {
        "transaction_id", "product_id",
        "sales_rep_id", "year_month",
        "transaction_date"
    }:
        return value

    try:
        return int(value)
    except ValueError:
        try:
            return float(value)
        except ValueError:
            return value


def format_report(ws, headers):
    ws.freeze_panes = "B2"
    ws.sheet_view.showGridLines = False

    for cell in ws[1]:
        cell.fill = PatternFill("solid", fgColor=NAVY)
        cell.font = Font(
            name="Calibri",
            bold=True,
            color=WHITE
        )
        cell.alignment = Alignment(
            vertical="center",
            wrap_text=True
        )

    ws.row_dimensions[1].height = 34

    for index, header in enumerate(headers, 1):
        letter = get_column_letter(index)

        ws.column_dimensions[letter].width = max(
            16, min(len(header) + 5, 32)
        )

        if "pct" in header:
            number_format = PERCENT

        elif any(
            word in header
            for word in [
                "revenue", "profit", "cost",
                "sales", "discount_amount",
                "total_discounts", "value",
                "unit_price", "variance"
            ]
        ) and "rank" not in header:
            number_format = CURRENCY

        else:
            number_format = NUMBER

        for row in ws.iter_rows(
            min_row=2,
            min_col=index,
            max_col=index
        ):
            cell = row[0]

            if isinstance(cell.value, (int, float)):
                cell.number_format = number_format

        if "variance" in header:
            cell_range = (
                f"{letter}2:{letter}{ws.max_row}"
            )

            ws.conditional_formatting.add(
                cell_range,
                CellIsRule(
                    operator="lessThan",
                    formula=["0"],
                    fill=PatternFill(
                        "solid", fgColor=RED
                    )
                )
            )

            ws.conditional_formatting.add(
                cell_range,
                CellIsRule(
                    operator="greaterThan",
                    formula=["0"],
                    fill=PatternFill(
                        "solid", fgColor="E2F0D9"
                    )
                )
            )


# Import all SQL reports into Excel

for index, (filename, sheet_name) in enumerate(
    REPORT_MAP.items(), 1
):
    filepath = REPORTS / f"{filename}.csv"

    with open(
        filepath, encoding="utf-8", newline=""
    ) as file:
        reader = csv.DictReader(file)
        headers = reader.fieldnames
        records = list(reader)

    sort_column = SORT_COLUMNS.get(filename)

    if sort_column:
        records.sort(
            key=lambda row: convert(
                row[sort_column], sort_column
            )
        )

    ws = wb.create_sheet(sheet_name)
    ws.append(headers)

    for record in records:
        ws.append([
            convert(record[header], header)
            for header in headers
        ])

    format_report(ws, headers)

    table = Table(
        displayName=f"FinancialReport{index}",
        ref=ws.dimensions
    )

    table.tableStyleInfo = TableStyleInfo(
        name="TableStyleMedium2",
        showFirstColumn=False,
        showLastColumn=False,
        showRowStripes=True,
        showColumnStripes=False
    )

    ws.add_table(table)

    print(
        f"Created {sheet_name}: "
        f"{len(records):,} records"
    )


# Executive dashboard layout

dashboard.sheet_view.showGridLines = False
dashboard.sheet_view.zoomScale = 80

for column in range(1, 17):
    dashboard.column_dimensions[
        get_column_letter(column)
    ].width = 12

dashboard.merge_cells("A1:P2")

dashboard["A1"] = "SALES & FINANCIAL PERFORMANCE"
dashboard["A1"].font = Font(
    name="Calibri",
    size=24,
    bold=True,
    color=WHITE
)

dashboard["A1"].fill = PatternFill(
    "solid", fgColor=NAVY
)

dashboard["A1"].alignment = Alignment(
    horizontal="center",
    vertical="center"
)

dashboard.merge_cells("A3:P3")

dashboard["A3"] = (
    "EXECUTIVE DASHBOARD | FY 2025 | INR | "
    "SYNTHETIC DATA"
)

dashboard["A3"].font = Font(
    size=12, bold=True, color=NAVY
)

dashboard["A3"].alignment = Alignment(
    horizontal="center"
)

dashboard["A5"] = "Region"
dashboard["B5"] = "All"

dashboard["B5"].fill = PatternFill(
    "solid", fgColor="DBEAFE"
)

dashboard["B5"].font = Font(
    bold=True, color=BLUE
)

region_filter = DataValidation(
    type="list",
    formula1='"All,North,South,East,West"',
    allow_blank=False
)

region_filter.showErrorMessage = True
region_filter.errorTitle = "Invalid region"
region_filter.error = "Select a region from the list."

dashboard.add_data_validation(region_filter)
region_filter.add(dashboard["B5"])


# Dynamic regional KPI formulas

regional = wb["Regional Performance"]

regional_headers = {
    cell.value: cell.column_letter
    for cell in regional[1]
}

last_row = regional.max_row

def regional_formula(header):
    column = regional_headers[header]

    value_range = (
        f"'Regional Performance'!"
        f"${column}$2:${column}${last_row}"
    )

    region_range = (
        f"'Regional Performance'!"
        f"$A$2:$A${last_row}"
    )

    return (
        f'IF($B$5="All",SUM({value_range}),'
        f'SUMIF({region_range},$B$5,{value_range}))'
    )


revenue = regional_formula("actual_revenue")
profit = regional_formula("actual_profit")
budget = regional_formula("budget_revenue")
transactions = regional_formula("transactions")
units = regional_formula("units_sold")


def kpi_card(label_range, value_range,
             label, formula, number_format):

    dashboard.merge_cells(label_range)
    dashboard.merge_cells(value_range)

    label_cell = dashboard[label_range.split(":")[0]]
    value_cell = dashboard[value_range.split(":")[0]]

    label_cell.value = label
    label_cell.font = Font(
        bold=True, size=12, color=WHITE
    )
    label_cell.fill = PatternFill(
        "solid", fgColor=NAVY
    )
    label_cell.alignment = Alignment(
        horizontal="center",
        vertical="center"
    )

    value_cell.value = formula
    value_cell.font = Font(
        bold=True, size=23, color=BLUE
    )
    value_cell.fill = PatternFill(
        "solid", fgColor=LIGHT
    )
    value_cell.alignment = Alignment(
        horizontal="center",
        vertical="center"
    )
    value_cell.number_format = number_format


kpi_card(
    "A7:D7", "A8:D10",
    "NET REVENUE (INR)",
    f"=({revenue})/10000000",
    CRORE
)

kpi_card(
    "E7:H7", "E8:H10",
    "GROSS PROFIT (INR)",
    f"=({profit})/10000000",
    CRORE
)

kpi_card(
    "I7:L7", "I8:L10",
    "GROSS PROFIT MARGIN",
    f"=IFERROR(({profit})/({revenue}),0)",
    "0.00%"
)

kpi_card(
    "M7:P7", "M8:P10",
    "TOTAL TRANSACTIONS",
    f"={transactions}",
    NUMBER
)

kpi_card(
    "A12:D12", "A13:D15",
    "REVENUE BUDGET (INR)",
    f"=({budget})/10000000",
    CRORE
)

kpi_card(
    "E12:H12", "E13:H15",
    "REVENUE VARIANCE (INR)",
    f"=(({revenue})-({budget}))/10000000",
    CRORE
)

kpi_card(
    "I12:L12", "I13:L15",
    "TARGET ACHIEVEMENT",
    f"=IFERROR(({revenue})/({budget}),0)",
    "0.00%"
)

kpi_card(
    "M12:P12", "M13:P15",
    "UNITS SOLD",
    f"={units}",
    NUMBER
)


# Dashboard charts

dashboard.merge_cells("A17:P17")
dashboard["A17"] = (
    "COMPANY-WIDE FINANCIAL ANALYSIS | ALL REGIONS"
)

dashboard["A17"].font = Font(
    bold=True, size=13, color=NAVY
)

def add_chart(sheet_name, category, metrics,
              title, anchor, chart_type="bar",
              axis_title="INR"):

    source = wb[sheet_name]

    columns = {
        cell.value: cell.column
        for cell in source[1]
    }

    if chart_type == "line":
        chart = LineChart()
    else:
        chart = BarChart()
        chart.type = "col"

    chart.title = title
    chart.style = 10
    chart.width = 16
    chart.height = 9
    chart.y_axis.title = axis_title
    chart.x_axis.tickLblPos = "low"
    chart.y_axis.title = axis_title
    chart.x_axis.tickLblPos = "low"
    chart.y_axis.tickLblPos = "nextTo"
    chart.x_axis.delete = False
    chart.y_axis.delete = False
    chart.y_axis.scaling.min = 0

    if chart.legend is not None:
        chart.legend.position = "b"

    for metric in metrics:
        data = Reference(
            source,
            min_col=columns[metric],
            min_row=1,
            max_row=source.max_row
        )

        chart.add_data(
            data, titles_from_data=True
        )

    categories = Reference(
        source,
        min_col=columns[category],
        min_row=2,
        max_row=source.max_row
    )

    chart.set_categories(categories)

    if len(metrics) == 1:
        chart.legend = None

    if axis_title == "INR":
        chart.y_axis.numFmt = '#,##0,,"M"'

    dashboard.add_chart(chart, anchor)


add_chart(
    "Monthly Performance",
    "month",
    ["revenue", "gross_profit"],
    "Monthly Revenue & Gross Profit",
    "A19",
    "line"
)

add_chart(
    "Regional Performance",
    "region",
    ["actual_revenue", "budget_revenue"],
    "Regional Budget vs Actual",
    "I19"
)

add_chart(
    "Category Performance",
    "category",
    ["gross_profit"],
    "Category Profitability",
    "A38"
)

add_chart(
    "Channel Performance",
    "sales_channel",
    ["net_revenue"],
    "Revenue by Sales Channel",
    "I38"
)

add_chart(
    "Quarterly Performance",
    "quarter",
    ["net_revenue", "gross_profit"],
    "Quarterly Financial Performance",
    "A57"
)

add_chart(
    "Discount Analysis",
    "discount_pct",
    ["profit_margin_pct"],
    "Discount vs Profit Margin",
    "I57",
    "line",
    "Margin (%)"
)

dashboard.merge_cells("A76:P76")

dashboard["A76"] = (
    "Source: MySQL reporting views | "
    "Automated using Python and openpyxl"
)

dashboard["A76"].font = Font(
    italic=True, color="64748B"
)

dashboard.freeze_panes = "A6"
dashboard.sheet_properties.tabColor = BLUE

wb.active = 0

# Save final workbook

output_file = (
    OUTPUT / "Sales_Financial_Dashboard.xlsx"
)

wb.save(output_file)

print("=" * 55)
print("EXCEL DASHBOARD GENERATED SUCCESSFULLY")
print(f"Workbook: {output_file}")
print(f"Total worksheets: {len(wb.sheetnames)}")
print("Dashboard charts: 6")
print("=" * 55)
