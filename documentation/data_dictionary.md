# Data Dictionary

## Database
sales_financial_reporting

## Source Tables

| Table | Records | Description |
|---|---:|---|
| products | 50 | Product master data |
| sales_representatives | 40 | Sales representative master data |
| sales_transactions | 20,000 | Transaction-level sales and financial data |
| monthly_budgets | 48 | Monthly regional financial targets |

## Key Financial Metrics

| Metric | Definition |
|---|---|
| Gross Sales | Sales value before discounts |
| Total Discounts | Total reduction in gross sales |
| Net Revenue | Gross sales minus discounts |
| Total Cost | Cost associated with products sold |
| Gross Profit | Net revenue minus total cost |
| Gross Profit Margin | Gross profit divided by net revenue |
| Revenue Variance | Actual revenue minus budget revenue |
| Target Achievement | Actual revenue divided by budget revenue |
| MoM Growth | Revenue change against the previous month |
| Average Transaction Value | Net revenue divided by transaction count |
| Revenue Contribution | Segment revenue divided by total revenue |

## Reporting Dimensions
- Transaction date
- Month and quarter
- Region
- Product and category
- Sales channel
- Sales representative
- Discount percentage

## Data Coverage
- Financial year: January to December 2025
- Currency: INR
- Regions: North, South, East and West
- Product categories: 5
- Sales channels: 4
- Budget granularity: Month and region

## Data Classification
All records are synthetic and intended for portfolio
demonstration. No confidential customer data is used.

## Detailed Schema
Refer to sql/01_create_schema.sql for database
column definitions, data types and constraints.
