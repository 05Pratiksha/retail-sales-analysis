# Retail Sales and Customer Analysis (Python + SQL + Power BI)

An end to end analysis of 6,000 e-commerce orders (2023 to 2024): messy raw data in, business insights out.

## Business questions answered
1. How is revenue trending month over month, and when is the peak season?
2. Which categories, products and regions drive the most revenue?
3. Do discounts actually make customers buy more?
4. Who are the most valuable customers, and who is about to churn? (RFM segmentation)
5. Which payment methods are most used, and does delivery time differ by payment type?

## Tools
Python (Pandas, NumPy, Matplotlib), SQL (window functions, CTEs, run through SQLite), Power BI (dashboard)

## Project structure
```
data/raw_orders.csv        raw data with real world problems
generate_data.py           builds the practice dataset
analysis.py                cleaning, KPIs, charts, RFM, SQL execution
sql/queries.sql            5 business queries (LAG, RANK, CTE, subquery)
outputs/                   cleaned data, KPI summary, RFM table, charts
```

## Data cleaning performed
- Removed 100 duplicate orders
- Standardised 3 mixed date formats into one datetime column
- Fixed region text (case and extra spaces)
- Filled missing quantity and unit price using the median of the same product
- Replaced 40 impossible delivery values (-1 days) with nulls
- Labelled missing payment methods as "Unknown"
- Created revenue, month and year columns

## Key findings (from this dataset)
- Electronics is the top category with about 36% of revenue; Smartwatch is the top product.
- Revenue peaks in the Oct to Dec festive season.
- Discounts do not increase quantity per order (about 2.5 units at every discount level), while average order value falls from about Rs 3,435 at 0% to Rs 2,606 at 20%. Heavy discounting reduces revenue without lifting basket size.
- "Champions" are about 25% of customers but generate about 40% of revenue.

## Recommendations
- Reduce blanket discounts above 10% and test targeted offers instead.
- Run retention campaigns for the "At Risk" segment before they become "Lost".
- Plan inventory and ad spend ahead of the Q4 peak.

## How to run
```bash
pip install -r requirements.txt
python generate_data.py
python analysis.py
```

## Power BI dashboard
Load `outputs/cleaned_orders.csv` in Power BI Desktop. Add: revenue, orders and AOV cards, monthly trend line, category bar, region map or bar, and slicers for year, region and category. Add a screenshot here: `![Dashboard](dashboard.png)`

## Charts
![Monthly revenue](outputs/charts/monthly_revenue.png)
![Category](outputs/charts/revenue_by_category.png)
