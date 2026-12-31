# Data Quality Report

Created by `python/run_quality_checks.py` from `sql/02_quality_checks.sql`.

**Critical checks passed: 13 of 13.** A critical problem would make the analysis wrong, so each count must be 0.

## Critical checks

| Check | Rows checked | Issues | Result |
|---|---:|---:|---|
| duplicate order_id in orders | 99,441 | 0 | Pass |
| duplicate customer_id in customers | 99,441 | 0 | Pass |
| duplicate seller_id in sellers | 3,095 | 0 | Pass |
| duplicate product_id in products | 32,951 | 0 | Pass |
| duplicate order_id + order_item_id in order_items | 112,650 | 0 | Pass |
| null key, status, purchase date or estimated date in orders | 99,441 | 0 | Pass |
| null key, price or freight in order_items | 112,650 | 0 | Pass |
| delivered before it was purchased | 99,441 | 0 | Pass |
| negative price or freight | 112,650 | 0 | Pass |
| review score missing or outside 1 to 5 | 99,224 | 0 | Pass |
| unknown customer or seller state | 102,536 | 0 | Pass |
| order without a matching customer | 99,441 | 0 | Pass |
| order item without a matching order, product or seller | 112,650 | 0 | Pass |

## Warnings and what I do about them

The raw tables are never edited. These decisions are applied in the staging and mart tables.

| Check | Rows checked | Issues | Share | Decision | Reason |
|---|---:|---:|---:|---|---|
| extra reviews for the same order | 99,224 | 551 | 0.56% | Drop extras | Keep the most recently answered review per order, so each order counts once. |
| status is delivered but delivery date is missing | 96,478 | 8 | 0.01% | Flag | Keep the order, but leave it out of delivery KPIs because lateness cannot be measured. |
| product without a category | 32,951 | 610 | 1.85% | Keep | Label the category `unknown`. The sale and delivery are still valid. |
| product category without an English translation | 32,341 | 13 | 0.04% | Keep | Add the missing English names by hand in staging. |
| handed to carrier before it was purchased | 99,441 | 166 | 0.17% | Flag | Keep the order. Its seller and transit days are left empty because the handoff time is wrong. |
| delivered before it was handed to carrier | 99,441 | 23 | 0.02% | Flag | Same treatment. Lateness still works because it does not use the handoff time. |
| order with no items | 99,441 | 775 | 0.78% | Keep | Most were canceled or unavailable. They count as orders placed but add no revenue. |
| delivered order with no review | 96,478 | 646 | 0.67% | Keep | Left out of review KPIs only. A missing review is not a zero. |
