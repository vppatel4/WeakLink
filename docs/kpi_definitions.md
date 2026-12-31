# KPI Definitions

These definitions were written before the analysis. After the data checks I added the supporting measures at the end, and no KPI formula changed.

## Shared rules

- **Delivered order:** status is `delivered` and the customer delivery date is filled in. Canceled and undelivered orders are left out of delivery KPIs because they have no arrival date to compare with the promise.
- **Calendar dates:** delivery KPIs compare dates and ignore the time of day. The promise is a day, so an order that arrives any time on the promised day is on time.
- **Month:** the month the order was purchased. The newest months can look incomplete if some orders had not arrived when the data was collected.
- **Review score:** if an order has more than one review, the most recent one is used, so each order counts once.
- **Sales order:** any order that is not `canceled` or `unavailable`. Used for money and repeat-customer KPIs.
- **Rates:** always total ÷ total. Monthly or state percentages are never averaged together, because small groups would count as much as large ones.

## Delivery KPIs

| KPI | Plain definition | Formula | SQL view | Edge cases |
|---|---|---|---|---|
| On-time delivery rate | Share of delivered orders that arrived by the promised date | delivered orders with delivered date ≤ estimated date ÷ delivered orders | `mart.kpi_on_time_rate` | Arriving on the promised day is on time. Canceled and undelivered orders are excluded. |
| Late rate | Share of delivered orders that arrived after the promised date | delivered orders with delivered date > estimated date ÷ delivered orders | `mart.kpi_late_rate` | Always equals 1 − on-time rate. Orders that never arrived are not counted, so this can understate the full problem. |
| Average delivery days | How long customers wait | average of (delivered date − purchase date) | `mart.kpi_avg_delivery_days` | Delivered orders only. Calendar days, including weekends. Long delays pull the average up. |
| Average days late | How late the late orders are | average of (delivered date − estimated date), late orders only | `mart.kpi_avg_days_late` | On-time orders are excluded. Including them would hide how bad the delays are. |
| Estimate gap | How far the promise was from reality | estimated date − delivered date, in days | `mart.kpi_estimate_gap` | Positive = early, 0 = on the promised day, negative = late. Delivered orders only. |

## Customer KPIs

| KPI | Plain definition | Formula | SQL view | Edge cases |
|---|---|---|---|---|
| Average review score | Average stars (1 to 5), split by on-time and late | sum of scores ÷ reviewed orders, per group | `mart.kpi_avg_review_score` | Delivered orders with a review only. A missing review is not a zero. |
| % of 1–2 star reviews | Share of unhappy reviews, split by on-time and late | orders scored 1 or 2 ÷ reviewed orders, per group | `mart.kpi_low_review_rate` | Same orders as average review score. |
| Repeat-customer rate | Share of customers who ordered more than once | customers with 2 or more sales orders ÷ customers with at least 1 sales order | `mart.kpi_repeat_customer_rate` | Uses `customer_unique_id`. The dataset's `customer_id` is different for each order, so it cannot find repeat customers. |

## Sales KPIs

| KPI | Plain definition | Formula | SQL view | Edge cases |
|---|---|---|---|---|
| Revenue (GMV) | Total value of items sold | sum of item price | `mart.kpi_gmv` | Sales orders only. Freight is not included. This is the marketplace's sales value, not its profit. |
| Freight share | Part of what the customer pays that is shipping | sum of freight ÷ (sum of price + sum of freight) | `mart.kpi_freight_share` | Sales orders only. Calculated from totals, not as an average of each order's share. |
| Orders per month | Number of orders placed each month | count of orders by purchase month | `mart.kpi_orders_per_month` | Counts every status, because it measures demand. Months outside January 2017 to August 2018 are flagged because they have very few orders. |

`mart.kpi_summary` shows every overall KPI in one row.

## Supporting measures

These are not KPIs. They help explain where a delay happens.

| Measure | Formula | Notes |
|---|---|---|
| Seller days | carrier handoff date − purchase date | Empty when the handoff time is missing or impossible |
| Transit days | delivered date − carrier handoff date | Same rule. Seller days + transit days = delivery days. |
| Seller missed deadline | carrier handoff date > seller's shipping deadline | Uses the latest deadline if the order has several items |
| Peak month | a month from January 2017 to August 2018 with a late rate above 10% | Chosen after seeing the monthly rates, so it describes this data and is not a target |

Seller and route analysis uses orders with exactly one seller, so a late order is never blamed on the wrong seller.
