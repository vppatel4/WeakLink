-- Queries that answer the business questions in docs/requirements.md.
-- Each block starts with "-- name:" so Python can run it and save the result.

-- name: monthly_late_rate
-- Question 1: how often are orders late, and is it getting better or worse?
-- LAG gives the month before. SUM OVER builds a running total within each year.
WITH monthly AS (
    SELECT month, delivered_orders, late_orders, late_rate
    FROM mart.kpi_late_rate
    WHERE month BETWEEN '2017-01-01' AND '2018-08-01'
)
SELECT
    month,
    delivered_orders,
    late_orders,
    ROUND(100 * late_rate, 1) AS late_pct,
    ROUND(100 * (late_rate - LAG(late_rate) OVER (ORDER BY month)), 1) AS change_in_points,
    (SUM(late_orders) OVER (
        PARTITION BY EXTRACT(YEAR FROM month) ORDER BY month
    ))::int AS late_orders_year_to_date
FROM monthly
ORDER BY month;

-- name: peak_months
-- Question 1: how much of the problem comes from a few bad months?
-- A peak month is one where more than 10% of deliveries were late. I picked that
-- line after seeing the monthly rates, so it describes this data only.
WITH monthly AS (
    SELECT
        delivered_orders,
        late_orders,
        CASE WHEN late_rate > 0.10 THEN 'Peak months' ELSE 'Other months' END AS month_type
    FROM mart.kpi_late_rate
    WHERE month BETWEEN '2017-01-01' AND '2018-08-01'
)
SELECT
    month_type,
    COUNT(*) AS months,
    SUM(delivered_orders)::int AS delivered_orders,
    SUM(late_orders)::int AS late_orders,
    ROUND(100.0 * SUM(late_orders) / SUM(delivered_orders), 1) AS late_pct,
    ROUND(100.0 * SUM(delivered_orders) / SUM(SUM(delivered_orders)) OVER (), 1) AS pct_of_deliveries,
    ROUND(100.0 * SUM(late_orders) / SUM(SUM(late_orders)) OVER (), 1) AS pct_of_late_orders
FROM monthly
GROUP BY month_type
ORDER BY late_pct DESC;

-- name: review_by_lateness
-- Question 2: do review scores drop as orders get later?
WITH buckets AS (
    SELECT
        review_score,
        CASE
            WHEN estimate_gap_days >= 8 THEN '1. Early by 8+ days'
            WHEN estimate_gap_days >= 1 THEN '2. Early by 1-7 days'
            WHEN estimate_gap_days = 0 THEN '3. On the promised day'
            WHEN estimate_gap_days >= -3 THEN '4. Late by 1-3 days'
            WHEN estimate_gap_days >= -7 THEN '5. Late by 4-7 days'
            ELSE '6. Late by 8+ days'
        END AS arrival
    FROM mart.fact_orders
    WHERE is_delivered AND review_score IS NOT NULL
)
SELECT
    arrival,
    COUNT(*) AS reviewed_orders,
    ROUND(AVG(review_score), 2) AS avg_review_score,
    ROUND(100.0 * COUNT(*) FILTER (WHERE review_score <= 2) / COUNT(*), 1) AS low_review_pct
FROM buckets
GROUP BY arrival
ORDER BY arrival;

-- name: customer_states
-- Question 3: which customer states have the highest late rate?
-- Shares are calculated before small states are hidden, so they use every late order.
WITH states AS (
    SELECT
        c.customer_state,
        c.customer_region,
        COUNT(*) AS delivered_orders,
        COUNT(*) FILTER (WHERE f.is_late) AS late_orders
    FROM mart.fact_orders f
    JOIN mart.dim_customer c ON c.customer_id = f.customer_id
    WHERE f.is_delivered
    GROUP BY c.customer_state, c.customer_region
),
shares AS (
    SELECT *,
           ROUND(100.0 * late_orders / delivered_orders, 1) AS late_pct,
           ROUND(100.0 * delivered_orders / SUM(delivered_orders) OVER (), 1) AS pct_of_deliveries,
           ROUND(100.0 * late_orders / SUM(late_orders) OVER (), 1) AS pct_of_late_orders
    FROM states
)
SELECT DENSE_RANK() OVER (ORDER BY late_pct DESC) AS late_rank, *
FROM shares
WHERE delivered_orders >= 100
ORDER BY late_rank, customer_state;

-- name: seller_states
-- Question 3: which seller states have the highest late rate?
SELECT
    DENSE_RANK() OVER (ORDER BY AVG(f.is_late::int) DESC) AS late_rank,
    s.seller_state,
    COUNT(*) AS delivered_orders,
    COUNT(*) FILTER (WHERE f.is_late) AS late_orders,
    ROUND(100 * AVG(f.is_late::int), 1) AS late_pct
FROM mart.fact_orders f
JOIN mart.dim_seller s ON s.seller_id = f.seller_id
WHERE f.is_delivered
GROUP BY s.seller_state
HAVING COUNT(*) >= 100
ORDER BY late_rank;

-- name: categories
-- Question 3: does the product category matter?
-- An order with two categories counts once in each.
WITH order_categories AS (
    SELECT DISTINCT i.order_id, i.is_late, p.category
    FROM mart.fact_order_items i
    JOIN mart.dim_product p ON p.product_id = i.product_id
    WHERE i.is_delivered
)
SELECT
    RANK() OVER (ORDER BY AVG(is_late::int) DESC) AS late_rank,
    category,
    COUNT(*) AS delivered_orders,
    COUNT(*) FILTER (WHERE is_late) AS late_orders,
    ROUND(100 * AVG(is_late::int), 1) AS late_pct
FROM order_categories
GROUP BY category
HAVING COUNT(*) >= 500
ORDER BY late_rank;

-- name: routes
-- Question 3: which routes (seller state to customer state) produce the late orders?
-- Shares are calculated before small routes are hidden, so they use every late order.
WITH routes AS (
    SELECT
        s.seller_state,
        c.customer_state,
        COUNT(*) AS delivered_orders,
        COUNT(*) FILTER (WHERE f.is_late) AS late_orders
    FROM mart.fact_orders f
    JOIN mart.dim_seller s ON s.seller_id = f.seller_id
    JOIN mart.dim_customer c ON c.customer_id = f.customer_id
    WHERE f.is_delivered
    GROUP BY s.seller_state, c.customer_state
),
shares AS (
    SELECT *,
           ROUND(100.0 * late_orders / delivered_orders, 1) AS late_pct,
           ROUND(100.0 * late_orders / SUM(late_orders) OVER (), 1) AS pct_of_late_orders,
           ROUND(100.0 * SUM(late_orders) OVER (
                   ORDER BY late_orders DESC, seller_state, customer_state)
               / SUM(late_orders) OVER (), 1) AS running_pct_of_late_orders
    FROM routes
)
SELECT *
FROM shares
WHERE delivered_orders >= 100
ORDER BY late_orders DESC, seller_state, customer_state;

-- name: same_state
-- Question 3: is a different state (a simple stand-in for distance) worse?
SELECT
    CASE WHEN s.seller_state = c.customer_state THEN 'Same state' ELSE 'Different state' END AS trip,
    COUNT(*) AS delivered_orders,
    COUNT(*) FILTER (WHERE f.is_late) AS late_orders,
    ROUND(100 * AVG(f.is_late::int), 1) AS late_pct,
    ROUND(AVG(f.transit_days), 1) AS avg_transit_days
FROM mart.fact_orders f
JOIN mart.dim_seller s ON s.seller_id = f.seller_id
JOIN mart.dim_customer c ON c.customer_id = f.customer_id
WHERE f.is_delivered
GROUP BY trip
ORDER BY late_pct DESC;

-- name: seller_groups
-- Question 3: do a few sellers cause most late orders?
-- NTILE splits sellers into 10 equal groups, most late orders first. The share of
-- all orders is shown beside it, because big sellers have more of everything.
WITH sellers AS (
    SELECT seller_id, COUNT(*) AS delivered_orders,
           COUNT(*) FILTER (WHERE is_late) AS late_orders
    FROM mart.fact_orders
    WHERE is_delivered AND seller_id IS NOT NULL
    GROUP BY seller_id
),
grouped AS (
    SELECT *, NTILE(10) OVER (ORDER BY late_orders DESC, delivered_orders DESC, seller_id) AS seller_group
    FROM sellers
)
SELECT
    seller_group,
    COUNT(*) AS sellers,
    SUM(delivered_orders)::int AS delivered_orders,
    SUM(late_orders)::int AS late_orders,
    ROUND(100.0 * SUM(late_orders) / SUM(delivered_orders), 1) AS late_pct,
    ROUND(100.0 * SUM(SUM(late_orders)) OVER (ORDER BY seller_group)
        / SUM(SUM(late_orders)) OVER (), 1) AS running_pct_of_late_orders,
    ROUND(100.0 * SUM(SUM(delivered_orders)) OVER (ORDER BY seller_group)
        / SUM(SUM(delivered_orders)) OVER (), 1) AS running_pct_of_orders
FROM grouped
GROUP BY seller_group
ORDER BY seller_group;

-- name: delivery_stages
-- Question 3: which stage takes longer on late orders, the seller or the carrier?
SELECT
    CASE WHEN is_late THEN 'Late' ELSE 'On time' END AS delivery_result,
    COUNT(*) AS orders,
    ROUND(AVG(seller_days), 1) AS avg_seller_days,
    ROUND(AVG(transit_days), 1) AS avg_transit_days,
    ROUND(AVG(estimated_date - purchase_date), 1) AS avg_promised_days
FROM mart.fact_orders
WHERE is_delivered AND transit_days IS NOT NULL
GROUP BY is_late
ORDER BY is_late;

-- name: seller_deadline
-- Question 3: how many late orders began with a seller missing the shipping deadline?
SELECT
    CASE WHEN seller_missed_deadline THEN 'Seller missed deadline' ELSE 'Seller met deadline' END AS seller_result,
    COUNT(*) AS delivered_orders,
    COUNT(*) FILTER (WHERE is_late) AS late_orders,
    ROUND(100 * AVG(is_late::int), 1) AS late_pct,
    ROUND(100.0 * COUNT(*) FILTER (WHERE is_late)
        / SUM(COUNT(*) FILTER (WHERE is_late)) OVER (), 1) AS pct_of_late_orders
FROM mart.fact_orders
WHERE is_delivered AND seller_missed_deadline IS NOT NULL
GROUP BY seller_missed_deadline
ORDER BY late_pct DESC;

-- name: rio_vs_rest
-- Question 3: is Rio de Janeiro (RJ) always worse, or only in the peak months?
WITH monthly AS (
    SELECT month,
           CASE WHEN late_rate > 0.10 THEN 'Peak months' ELSE 'Other months' END AS month_type
    FROM mart.kpi_late_rate
    WHERE month BETWEEN '2017-01-01' AND '2018-08-01'
)
SELECT
    CASE WHEN c.customer_state = 'RJ' THEN 'Rio de Janeiro' ELSE 'All other states' END AS destination,
    m.month_type,
    COUNT(*) AS delivered_orders,
    COUNT(*) FILTER (WHERE f.is_late) AS late_orders,
    ROUND(100 * AVG(f.is_late::int), 1) AS late_pct,
    ROUND(AVG(f.transit_days), 1) AS avg_transit_days,
    ROUND(AVG(f.estimated_date - f.purchase_date), 1) AS avg_promised_days
FROM mart.fact_orders f
JOIN mart.dim_customer c ON c.customer_id = f.customer_id
JOIN mart.dim_date d ON d.date = f.purchase_date
JOIN monthly m ON m.month = d.month_start
WHERE f.is_delivered
GROUP BY destination, m.month_type
ORDER BY late_pct DESC;

-- name: estimate_gap
-- Question 4: are the promised dates too optimistic, too padded, or about right?
SELECT
    CASE
        WHEN estimate_gap_days >= 15 THEN '1. Early by 15+ days'
        WHEN estimate_gap_days >= 8 THEN '2. Early by 8-14 days'
        WHEN estimate_gap_days >= 1 THEN '3. Early by 1-7 days'
        WHEN estimate_gap_days = 0 THEN '4. On the promised day'
        WHEN estimate_gap_days >= -7 THEN '5. Late by 1-7 days'
        ELSE '6. Late by 8+ days'
    END AS arrival,
    COUNT(*) AS delivered_orders,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_of_deliveries
FROM mart.fact_orders
WHERE is_delivered
GROUP BY arrival
ORDER BY arrival;

-- name: rio_extra_days
-- Question 5: what if the promise to Rio had been longer in the peak months?
-- Counts orders that really arrived within the extra days. Nothing is predicted.
WITH monthly AS (
    SELECT month
    FROM mart.kpi_late_rate
    WHERE late_rate > 0.10 AND month BETWEEN '2017-01-01' AND '2018-08-01'
),
rio AS (
    SELECT f.estimate_gap_days, f.is_late
    FROM mart.fact_orders f
    JOIN mart.dim_customer c ON c.customer_id = f.customer_id
    JOIN mart.dim_date d ON d.date = f.purchase_date
    JOIN monthly m ON m.month = d.month_start
    WHERE f.is_delivered AND c.customer_state = 'RJ'
)
SELECT
    extra_days,
    COUNT(*) AS delivered_orders,
    COUNT(*) FILTER (WHERE is_late) AS late_orders,
    COUNT(*) FILTER (WHERE is_late AND estimate_gap_days + extra_days >= 0) AS would_be_on_time,
    ROUND(100.0 * COUNT(*) FILTER (WHERE estimate_gap_days + extra_days < 0) / COUNT(*), 1) AS new_late_pct
FROM rio
CROSS JOIN (VALUES (0), (3), (7), (10), (14)) AS options (extra_days)
GROUP BY extra_days
ORDER BY extra_days;
