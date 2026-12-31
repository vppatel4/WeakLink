-- Star schema: two fact tables (events with numbers) and four dimension tables
-- (the things used to group and filter those numbers).

DROP SCHEMA IF EXISTS mart CASCADE;
CREATE SCHEMA mart;

-- Grain: one row per customer record. The source gives each order its own
-- customer_id. customer_unique_id identifies the actual person.
CREATE TABLE mart.dim_customer AS
SELECT
    customer_id,
    customer_unique_id,
    customer_city,
    customer_state,
    CASE
        WHEN customer_state IN ('AC', 'AM', 'AP', 'PA', 'RO', 'RR', 'TO') THEN 'North'
        WHEN customer_state IN ('AL', 'BA', 'CE', 'MA', 'PB', 'PE', 'PI', 'RN', 'SE') THEN 'Northeast'
        WHEN customer_state IN ('DF', 'GO', 'MS', 'MT') THEN 'Central-West'
        WHEN customer_state IN ('ES', 'MG', 'RJ', 'SP') THEN 'Southeast'
        WHEN customer_state IN ('PR', 'RS', 'SC') THEN 'South'
    END AS customer_region
FROM staging.customers;
ALTER TABLE mart.dim_customer ADD PRIMARY KEY (customer_id);

-- Grain: one row per seller.
CREATE TABLE mart.dim_seller AS
SELECT seller_id, seller_city, seller_state
FROM staging.sellers;
ALTER TABLE mart.dim_seller ADD PRIMARY KEY (seller_id);

-- Grain: one row per product.
CREATE TABLE mart.dim_product AS
SELECT product_id, category, weight_g, volume_cm3
FROM staging.products;
ALTER TABLE mart.dim_product ADD PRIMARY KEY (product_id);

-- Grain: one row per calendar day, for every full year in the data.
CREATE TABLE mart.dim_date AS
SELECT
    day::date                        AS date,
    EXTRACT(YEAR FROM day)::int      AS year,
    EXTRACT(MONTH FROM day)::int     AS month_number,
    TO_CHAR(day, 'Mon')              AS month_name,
    DATE_TRUNC('month', day)::date   AS month_start,
    EXTRACT(ISODOW FROM day)::int    AS weekday_number,
    TO_CHAR(day, 'Dy')               AS weekday_name
FROM GENERATE_SERIES('2016-01-01'::date, '2018-12-31'::date, INTERVAL '1 day') AS day;
ALTER TABLE mart.dim_date ADD PRIMARY KEY (date);

-- Grain: one row per order.
-- Delivery measures are NULL when the order has no usable delivery date.
-- seller_id is filled only when the whole order came from one seller, so a late
-- order is never blamed on the wrong seller or route.
CREATE TABLE mart.fact_orders AS
WITH item_totals AS (
    SELECT
        order_id,
        COUNT(*)     AS item_count,
        SUM(price)   AS total_price,
        SUM(freight) AS total_freight,
        MAX(seller_deadline) AS seller_deadline,
        CASE WHEN COUNT(DISTINCT seller_id) = 1 THEN MIN(seller_id) END AS seller_id
    FROM staging.order_items
    GROUP BY order_id
),
order_dates AS (
    SELECT
        *,
        purchased_at::date AS purchase_date,
        handed_to_carrier_at::date AS handoff_date,
        delivered_at::date AS delivered_date,
        (order_status = 'delivered' AND delivered_at IS NOT NULL) AS is_delivered,
        -- FALSE when the handoff time is missing or impossible.
        (handed_to_carrier_at >= purchased_at AND delivered_at >= handed_to_carrier_at) IS TRUE
            AS has_valid_handoff
    FROM staging.orders
)
SELECT
    o.order_id,
    o.customer_id,
    i.seller_id,
    o.order_status,
    o.purchase_date,
    o.delivered_date,
    o.estimated_date,
    o.is_delivered,
    o.order_status NOT IN ('canceled', 'unavailable')               AS is_sales_order,
    CASE WHEN o.is_delivered THEN o.delivered_date > o.estimated_date END AS is_late,
    CASE WHEN o.is_delivered THEN o.delivered_date - o.purchase_date END  AS delivery_days,
    CASE WHEN o.is_delivered THEN o.estimated_date - o.delivered_date END AS estimate_gap_days,
    -- Delivery time split into two stages: seller, then carrier.
    CASE WHEN o.is_delivered AND o.has_valid_handoff
         THEN o.handoff_date - o.purchase_date END                  AS seller_days,
    CASE WHEN o.is_delivered AND o.has_valid_handoff
         THEN o.delivered_date - o.handoff_date END                 AS transit_days,
    CASE WHEN o.is_delivered THEN o.handoff_date > i.seller_deadline END AS seller_missed_deadline,
    COALESCE(i.item_count, 0)    AS item_count,
    COALESCE(i.total_price, 0)   AS total_price,
    COALESCE(i.total_freight, 0) AS total_freight,
    r.review_score
FROM order_dates o
LEFT JOIN item_totals i ON i.order_id = o.order_id
LEFT JOIN staging.reviews r ON r.order_id = o.order_id;
ALTER TABLE mart.fact_orders
    ADD PRIMARY KEY (order_id),
    ADD FOREIGN KEY (customer_id) REFERENCES mart.dim_customer,
    ADD FOREIGN KEY (seller_id) REFERENCES mart.dim_seller,
    ADD FOREIGN KEY (purchase_date) REFERENCES mart.dim_date;

-- Grain: one row per item in an order.
-- The order's customer, date and flags are repeated here so the item table can be
-- filtered directly by every dimension, without joining the two fact tables.
CREATE TABLE mart.fact_order_items AS
SELECT
    i.order_id,
    i.item_number,
    i.product_id,
    i.seller_id,
    o.customer_id,
    o.purchase_date,
    o.is_sales_order,
    o.is_delivered,
    o.is_late,
    i.price,
    i.freight
FROM staging.order_items i
JOIN mart.fact_orders o ON o.order_id = i.order_id;
ALTER TABLE mart.fact_order_items
    ADD PRIMARY KEY (order_id, item_number),
    ADD FOREIGN KEY (order_id) REFERENCES mart.fact_orders,
    ADD FOREIGN KEY (product_id) REFERENCES mart.dim_product,
    ADD FOREIGN KEY (seller_id) REFERENCES mart.dim_seller,
    ADD FOREIGN KEY (customer_id) REFERENCES mart.dim_customer,
    ADD FOREIGN KEY (purchase_date) REFERENCES mart.dim_date;

-- Seller group: sellers split into 10 equal groups by number of late orders
-- (1 = most). Stored here so SQL and Power BI always use the same groups.
-- Sellers with no single-seller delivered order have no group.
ALTER TABLE mart.dim_seller ADD COLUMN seller_group INT;
WITH sellers AS (
    SELECT seller_id, COUNT(*) AS delivered_orders,
           COUNT(*) FILTER (WHERE is_late) AS late_orders
    FROM mart.fact_orders
    WHERE is_delivered AND seller_id IS NOT NULL
    GROUP BY seller_id
),
grouped AS (
    SELECT seller_id,
           NTILE(10) OVER (ORDER BY late_orders DESC, delivered_orders DESC, seller_id) AS seller_group
    FROM sellers
)
UPDATE mart.dim_seller d
SET seller_group = g.seller_group
FROM grouped g
WHERE g.seller_id = d.seller_id;
