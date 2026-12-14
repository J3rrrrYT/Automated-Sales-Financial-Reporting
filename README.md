# Automated Sales & Financial Reporting

An end-to-end business analytics and financial reporting
project using Python, MySQL, SQL and Microsoft Excel.

## Project Overview

This project simulates an enterprise sales reporting
environment, transforming transaction-level data into
automated financial reports and an interactive executive
dashboard.

## Executive Dashboard

| Financial KPI | FY 2025 |
|---|---:|
| Net Revenue | INR 498.67 Cr |
| Gross Profit | INR 170.94 Cr |
| Gross Profit Margin | 34.28% |
| Revenue Budget | INR 472.28 Cr |
| Revenue Variance | INR 26.39 Cr |
| Target Achievement | 105.59% |
| Transactions | 20,000 |
| Units Sold | 211,215 |

[Download Excel Dashboard](dashboard/Sales_Financial_Dashboard.xlsx)

## Project Scale

- 20,000 sales transactions
- 50 products
- 40 sales representatives
- 48 monthly regional budgets
- 4 regions
- 5 product categories
- 4 sales channels
- 12 successful data quality checks
- 12 SQL reporting views
- 12 automated CSV reports
- 13 Excel worksheets
- 8 interactive KPI cards
- 6 financial charts

## Technology Stack

Python | MySQL | SQL | Excel | openpyxl | GitHub

## Data Pipeline

```mermaid
flowchart TD
    A[Synthetic Data Generation] --> B[Data Quality Validation]
    B --> C[MySQL Database]
    C --> D[SQL Reporting Views]
    D --> E[Automated CSV Reports]
    E --> F[Excel Executive Dashboard]
```

## Business Analysis

- Revenue and profitability analysis
- Budget versus actual performance
- Monthly and quarterly financial trends
- Regional sales performance
- Product category profitability
- Sales channel performance
- Sales representative rankings
- Discount and margin analysis

## Repository Structure

```text
Automated-Sales-Financial-Reporting/
    data/
    python/
    sql/
    reports/
    dashboard/
    documentation/
    requirements.txt
    README.md
```

## Reproducing the Project

Prerequisites: Python, MySQL Server and MySQL CLI.

Create a Python virtual environment and install
dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Generate and validate the dataset:

```bash
python python/generate_data.py
python python/validate_data.py
```

Execute sql/01_create_schema.sql in MySQL.

Import the dataset:

```bash
python python/import_data.py
```

Execute sql/02_financial_analysis.sql in MySQL.

Generate reports and the Excel dashboard:

```bash
python python/generate_reports.py
python python/generate_excel.py
```

Adjust the MySQL executable path where required
for your operating system.

## Documentation

- [Business Requirements](documentation/business_requirements.md)
- [Data Dictionary](documentation/data_dictionary.md)
- [Business Insights](documentation/business_insights.md)
- [Technical Documentation](documentation/technical_documentation.md)

## Skills Demonstrated

Business Analysis, Financial Reporting, Management
Reporting, SQL, Python Automation, Excel Dashboards,
Data Quality, KPI Analysis, Budget Variance Analysis,
Business Documentation and Data Visualisation.

## Disclaimer

This is an independent portfolio project using
synthetic financial data. It does not represent
the financial performance of an actual company.

## Author

Jishnu Mondal

- [LinkedIn](https://www.linkedin.com/in/jishnumondal2/)
- [Portfolio](https://www.jishnumondal.in/)

## Dashboard Preview

![Executive Dashboard](dashboard/dashboard_preview.png)
