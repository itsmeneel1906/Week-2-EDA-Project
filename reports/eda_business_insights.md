# E-commerce EDA Business Insights

**Input:** data.csv
**Rows loaded:** 541,909
**Positive sales rows:** 530,104
**Return/cancellation flagged rows:** 10,624

## 1. Monthly Revenue Trend
Monthly revenue peaked in 2011-11 (1,509,496.33) and was lowest in 2011-02 (523,631.89). Investigate seasonal demand and plan inventory and campaigns accordingly.
![Monthly Revenue Trend](../charts/01_monthly_revenue.png)

## 2. Top Products
The highest-volume product is PAPER CRAFT , LITTLE BIRDIE (80,995 units). Check its stock availability and profit margin before prioritizing it.
![Top Products](../charts/02_top_products.png)

## 3. Revenue by Country
United Kingdom generated the highest revenue (9,025,222.08) among the countries in the dataset. Compare customer counts, order values and delivery costs before expanding a market.
![Revenue by Country](../charts/03_country_revenue.png)

## 4. Customer Order Frequency
The median identified customer placed 2 order(s); 65.6% placed at least two orders. This helps assess repeat purchasing and retention opportunities.
![Customer Order Frequency](../charts/04_customer_distribution.png)

## 5. Revenue by Weekday
Thursday had the highest recorded revenue (2,203,161.24). Consider this pattern when planning promotions and staffing, while also checking transaction volumes.
![Revenue by Weekday](../charts/05_weekday_sales.png)

## 6. Order Value Distribution
Median order value was 303.84, compared with a mean of 534.40. A higher mean may indicate a small number of unusually large orders.
![Order Value Distribution](../charts/06_order_value.png)

## 7. Sales vs Returns
Return/cancellation-flagged activity equals 8.41% of positive sales by absolute line amount. This is an exploratory indicator, not an accounting return rate, because cancellation and negative-quantity records can overlap.
![Sales vs Returns](../charts/07_returns_analysis.png)

## 8. Customer Revenue
Customer 14646 has the highest revenue (280,206.02). Order frequency and revenue correlation is 0.55. Use this chart to identify valuable customers; correlation does not prove causation.
![Customer Revenue](../charts/08_customer_revenue.png)

## Methodology and limitations
- Revenue charts use positive quantities, positive unit prices, and invoices not marked as cancellations.
- Negative quantities and cancellation invoices are analyzed separately.
- Rows without CustomerID are excluded from customer-level charts, but remain in overall sales analysis.
- Return/cancellation activity is exploratory and is not an accounting reconciliation.
- Findings describe the supplied dataset; they do not prove the cause of observed patterns.