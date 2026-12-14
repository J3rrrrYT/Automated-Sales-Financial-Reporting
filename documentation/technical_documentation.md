# Technical Documentation

## Technology Stack
- Python
- MySQL
- SQL
- openpyxl
- Microsoft Excel
- Git and GitHub

## Reporting Architecture

Synthetic Data Generation
        |
Data Quality Validation
        |
MySQL Data Import
        |
SQL Reporting Views
        |
Automated CSV Export
        |
Excel Dashboard Generation

## SQL Techniques
- Common Table Expressions
- Joins and aggregations
- Window functions
- Ranking functions
- Conditional calculations
- Budget variance analysis
- Month-on-month growth calculations
- Reusable reporting views

## Python Automation
- generate_data.py: Synthetic dataset generation
- validate_data.py: Data quality validation
- import_data.py: MySQL data loading
- generate_reports.py: Automated SQL report export
- generate_excel.py: Excel workbook generation

## Excel Features
- Eight formula-driven KPI cards
- Regional selection dropdown
- Six company-wide financial charts
- Structured reporting tables
- Conditional formatting
- Financial number formatting
- Worksheet filters and frozen headers

## Security
Database credentials must not be stored in source code.
MySQL authentication is requested during execution.

## Dependencies
Python dependencies are documented in requirements.txt.
The project uses the MySQL command-line client.

## Limitations
- Synthetic data rather than production data.
- Regional selection updates KPI cards only.
- Dashboard charts represent company-wide performance.
- Reports are refreshed by rerunning the automation scripts.
- Excel formulas require a compatible spreadsheet application.
