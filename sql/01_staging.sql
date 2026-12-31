-- Staging: the raw tables with proper types, clear names and the data-quality
-- decisions applied. Still one staging table per source table.

DROP SCHEMA IF EXISTS staging CASCADE;
CREATE SCHEMA staging;

CREATE TABLE staging.orders AS
SELECT
    order_id,
    customer_id,
    order_status,
    order_purchase_timestamp::timestamp      AS purchased_at,
    order_delivered_carrier_date::timestamp  AS handed_to_carrier_at,
    order_delivered_customer_date::timestamp AS delivered_at,
    order_estimated_delivery_date::date      AS estimated_date
FROM raw.orders;

CREATE TABLE staging.order_items AS
SELECT
    order_id,
    order_item_id::int            AS item_number,
    product_id,
    seller_id,
    shipping_limit_date::date     AS seller_deadline,
    price::numeric(10, 2)         AS price,
    freight_value::numeric(10, 2) AS freight
FROM raw.order_items;

CREATE TABLE staging.customers AS
SELECT
    customer_id,
    customer_unique_id,
    INITCAP(TRIM(customer_city)) AS customer_city,
    customer_state
FROM raw.customers;

CREATE TABLE staging.sellers AS
SELECT
    seller_id,
    INITCAP(TRIM(seller_city)) AS seller_city,
    seller_state
FROM raw.sellers;

-- Two categories have no English name in the source file, so they are added here.
-- Products with no category at all are labeled 'unknown'.
CREATE TABLE staging.products AS
SELECT
    p.product_id,
    CASE
        WHEN p.product_category_name IS NULL THEN 'unknown'
        WHEN p.product_category_name = 'pc_gamer' THEN 'pc_gamer'
        WHEN p.product_category_name = 'portateis_cozinha_e_preparadores_de_alimentos'
            THEN 'portable_kitchen_and_food_preparers'
        ELSE t.product_category_name_english
    END                                    AS category,
    p.product_weight_g::numeric            AS weight_g,
    p.product_length_cm::numeric
        * p.product_width_cm::numeric
        * p.product_height_cm::numeric     AS volume_cm3
FROM raw.products p
LEFT JOIN raw.category_translation t
    ON t.product_category_name = p.product_category_name;

-- Keep one review per order: the one answered most recently.
CREATE TABLE staging.reviews AS
WITH ranked AS (
    SELECT
        order_id,
        review_score::int AS review_score,
        ROW_NUMBER() OVER (
            PARTITION BY order_id
            ORDER BY review_answer_timestamp::timestamp DESC, review_id
        ) AS newest_first
    FROM raw.order_reviews
)
SELECT order_id, review_score
FROM ranked
WHERE newest_first = 1;
