-- Data quality checks on the raw tables.
-- Each check returns one row: its name, its level, rows checked and issues found.
--   critical = the analysis would be wrong, so the count must be 0
--   warning  = a known gap that is handled and documented

WITH checks AS (

    -- Duplicate primary keys
    SELECT 1 AS id, 'duplicate order_id in orders' AS check_name, 'critical' AS level,
           COUNT(*) AS rows_checked, COUNT(*) - COUNT(DISTINCT order_id) AS issues
    FROM raw.orders
    UNION ALL
    SELECT 2, 'duplicate customer_id in customers', 'critical',
           COUNT(*), COUNT(*) - COUNT(DISTINCT customer_id)
    FROM raw.customers
    UNION ALL
    SELECT 3, 'duplicate seller_id in sellers', 'critical',
           COUNT(*), COUNT(*) - COUNT(DISTINCT seller_id)
    FROM raw.sellers
    UNION ALL
    SELECT 4, 'duplicate product_id in products', 'critical',
           COUNT(*), COUNT(*) - COUNT(DISTINCT product_id)
    FROM raw.products
    UNION ALL
    SELECT 5, 'duplicate order_id + order_item_id in order_items', 'critical',
           COUNT(*), COUNT(*) - COUNT(DISTINCT (order_id, order_item_id))
    FROM raw.order_items
    UNION ALL
    SELECT 6, 'extra reviews for the same order', 'warning',
           COUNT(*), COUNT(*) - COUNT(DISTINCT order_id)
    FROM raw.order_reviews

    -- Nulls in key columns
    UNION ALL
    SELECT 7, 'null key, status, purchase date or estimated date in orders', 'critical',
           COUNT(*), COUNT(*) FILTER (WHERE order_id IS NULL
                                         OR customer_id IS NULL
                                         OR order_status IS NULL
                                         OR order_purchase_timestamp IS NULL
                                         OR order_estimated_delivery_date IS NULL)
    FROM raw.orders
    UNION ALL
    SELECT 8, 'null key, price or freight in order_items', 'critical',
           COUNT(*), COUNT(*) FILTER (WHERE order_id IS NULL
                                         OR product_id IS NULL
                                         OR seller_id IS NULL
                                         OR price IS NULL
                                         OR freight_value IS NULL)
    FROM raw.order_items
    UNION ALL
    SELECT 9, 'status is delivered but delivery date is missing', 'warning',
           COUNT(*), COUNT(*) FILTER (WHERE order_delivered_customer_date IS NULL)
    FROM raw.orders
    WHERE order_status = 'delivered'
    UNION ALL
    SELECT 10, 'product without a category', 'warning',
           COUNT(*), COUNT(*) FILTER (WHERE product_category_name IS NULL)
    FROM raw.products
    UNION ALL
    SELECT 11, 'product category without an English translation', 'warning',
           COUNT(*), COUNT(*) FILTER (WHERE t.product_category_name IS NULL)
    FROM raw.products p
    LEFT JOIN raw.category_translation t ON t.product_category_name = p.product_category_name
    WHERE p.product_category_name IS NOT NULL

    -- Dates in an impossible order
    UNION ALL
    SELECT 12, 'delivered before it was purchased', 'critical',
           COUNT(*), COUNT(*) FILTER (WHERE order_delivered_customer_date::timestamp
                                          < order_purchase_timestamp::timestamp)
    FROM raw.orders
    UNION ALL
    SELECT 13, 'handed to carrier before it was purchased', 'warning',
           COUNT(*), COUNT(*) FILTER (WHERE order_delivered_carrier_date::timestamp
                                          < order_purchase_timestamp::timestamp)
    FROM raw.orders
    UNION ALL
    SELECT 14, 'delivered before it was handed to carrier', 'warning',
           COUNT(*), COUNT(*) FILTER (WHERE order_delivered_customer_date::timestamp
                                          < order_delivered_carrier_date::timestamp)
    FROM raw.orders

    -- Values outside the allowed range
    UNION ALL
    SELECT 15, 'negative price or freight', 'critical',
           COUNT(*), COUNT(*) FILTER (WHERE price::numeric < 0 OR freight_value::numeric < 0)
    FROM raw.order_items
    UNION ALL
    SELECT 16, 'review score missing or outside 1 to 5', 'critical',
           COUNT(*), COUNT(*) FILTER (WHERE review_score IS NULL
                                         OR review_score NOT IN ('1', '2', '3', '4', '5'))
    FROM raw.order_reviews
    UNION ALL
    SELECT 17, 'unknown customer or seller state', 'critical',
           COUNT(*), COUNT(*) FILTER (WHERE state IS NULL OR state NOT IN (
               'AC','AL','AM','AP','BA','CE','DF','ES','GO','MA','MG','MS','MT','PA',
               'PB','PE','PI','PR','RJ','RN','RO','RR','RS','SC','SE','SP','TO'))
    FROM (SELECT customer_state AS state FROM raw.customers
          UNION ALL
          SELECT seller_state FROM raw.sellers) AS states

    -- Tables that do not connect
    UNION ALL
    SELECT 18, 'order without a matching customer', 'critical',
           COUNT(*), COUNT(*) FILTER (WHERE c.customer_id IS NULL)
    FROM raw.orders o
    LEFT JOIN raw.customers c ON c.customer_id = o.customer_id
    UNION ALL
    SELECT 19, 'order item without a matching order, product or seller', 'critical',
           COUNT(*), COUNT(*) FILTER (WHERE o.order_id IS NULL
                                         OR p.product_id IS NULL
                                         OR s.seller_id IS NULL)
    FROM raw.order_items i
    LEFT JOIN raw.orders o ON o.order_id = i.order_id
    LEFT JOIN raw.products p ON p.product_id = i.product_id
    LEFT JOIN raw.sellers s ON s.seller_id = i.seller_id
    UNION ALL
    SELECT 20, 'order with no items', 'warning',
           COUNT(*), COUNT(*) FILTER (WHERE i.order_id IS NULL)
    FROM raw.orders o
    LEFT JOIN (SELECT DISTINCT order_id FROM raw.order_items) i ON i.order_id = o.order_id
    UNION ALL
    SELECT 21, 'delivered order with no review', 'warning',
           COUNT(*), COUNT(*) FILTER (WHERE r.order_id IS NULL)
    FROM raw.orders o
    LEFT JOIN (SELECT DISTINCT order_id FROM raw.order_reviews) r ON r.order_id = o.order_id
    WHERE o.order_status = 'delivered'
)
SELECT id, check_name, level, rows_checked, issues
FROM checks
ORDER BY id;
