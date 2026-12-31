# Data Dictionary

These are the tables in the `mart` schema, built by `sql/03_star_schema.sql`. "Grain" means what one row stands for.

```
             dim_date      dim_customer      dim_seller      dim_product
                 \          /        \        /     \          /
                  fact_orders         \      /    fact_order_items
                  (one per order)      (shared)   (one per item)
```

`dim_date`, `dim_customer` and `dim_seller` filter both fact tables. `dim_product` filters only `fact_order_items`, because an order can contain several products.

## fact_orders (grain: one order)

| Column | Meaning |
|---|---|
| order_id | Order key |
| customer_id | Link to `dim_customer` |
| seller_id | Link to `dim_seller`. Empty when the order has no items or items from more than one seller. |
| order_status | Final status in the source data |
| purchase_date | Link to `dim_date` |
| delivered_date | Date the customer received it |
| estimated_date | Date promised to the customer |
| is_delivered | Status is `delivered` and a delivery date exists |
| is_sales_order | Status is not `canceled` or `unavailable` |
| is_late | Delivered after the promised date. Empty if not delivered. |
| delivery_days | Delivered date − purchase date |
| estimate_gap_days | Promised date − delivered date. Positive = early. |
| seller_days | Carrier handoff date − purchase date |
| transit_days | Delivered date − carrier handoff date |
| seller_missed_deadline | Carrier handoff was after the seller's shipping deadline |
| item_count | Number of items |
| total_price | Sum of item prices, in Brazilian reais (R$) |
| total_freight | Sum of item freight, in R$ |
| review_score | Latest review, 1 to 5. Empty if there is no review. |

`seller_days` and `transit_days` are empty when the handoff time is missing or impossible.

## fact_order_items (grain: one item in an order)

| Column | Meaning |
|---|---|
| order_id, item_number | Item key |
| product_id | Link to `dim_product` |
| seller_id | Link to `dim_seller` |
| customer_id | Link to `dim_customer`, copied from the order |
| purchase_date | Link to `dim_date`, copied from the order |
| is_sales_order, is_delivered, is_late | Copied from the order |
| price | Item price in R$ |
| freight | Item freight in R$ |

To count orders in this table, count distinct `order_id`. Counting rows would count an order once per item.

## dim_customer (grain: one customer record, which the source creates per order)

| Column | Meaning |
|---|---|
| customer_id | Customer record key |
| customer_unique_id | The actual person. Use this to find repeat customers. |
| customer_city, customer_state | Location |
| customer_region | One of Brazil's five official regions, based on the state |

## dim_seller (grain: one seller)

| Column | Meaning |
|---|---|
| seller_id | Seller key |
| seller_city, seller_state | Location |
| seller_group | 1 to 10. Group 1 is the 10% of sellers with the most late orders. Empty if the seller has no delivered single-seller order. |

## dim_product (grain: one product)

| Column | Meaning |
|---|---|
| product_id | Product key |
| category | English category name, or `unknown` |
| weight_g | Weight in grams |
| volume_cm3 | Length × width × height |

## dim_date (grain: one day, 2016-01-01 to 2018-12-31)

| Column | Meaning |
|---|---|
| date | Day key |
| year, month_number, month_name | Calendar parts |
| month_start | First day of the month, used to group by month |
| weekday_number, weekday_name | Monday = 1 |
