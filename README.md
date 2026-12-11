# E-commerce Exploratory Data Analysis (EDA)

## Objective
Explore the Kaggle Online Retail dataset, create eight charts, and explain the business insights.

## Input data
Copy `cleaned_online_retail.csv` from your previous data-cleaning project into this project's `data/` folder.
If you do not have it, place the original Kaggle CSV there as `online_retail.csv`.
The dataset itself is not included in this ZIP.

## Setup (VS Code / Windows)
```powershell
python -m venv .venv
.venv\\Scripts\\activate
python -m pip install -r requirements.txt
python src/eda.py
```
If activation is blocked:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\\Scripts\\activate
```

## Eight charts
1. Monthly revenue trend
2. Top 10 best-selling products
3. Top 10 countries by revenue
4. Distribution of orders per customer
5. Revenue by day of week
6. Order value distribution (box plot)
7. Sales vs return/cancellation flagged activity
8. Customer order frequency vs revenue

## Outputs
- Eight PNG charts in `charts/`
- `reports/eda_business_insights.md`
- `reports/eda_business_insights.pdf`
- Supporting CSV summaries in `reports/`

## Analysis rules
Positive-sales analysis excludes cancellation invoices, negative quantities and non-positive prices.
Returns and cancellation-flagged activity are analyzed separately. Missing CustomerID rows remain in overall sales analysis but are excluded from customer-specific charts.
The return/cancellation comparison is exploratory, not an accounting reconciliation.

## Submission checklist
- [ ] Run the Python script successfully
- [ ] Check all eight charts
- [ ] Read the generated business insights
- [ ] Review the PDF report
- [ ] Take screenshots of terminal output and charts
- [ ] Submit code, charts, report and a short reflection
