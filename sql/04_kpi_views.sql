-- One view per KPI in docs/kpi_definitions.md.
-- Monthly views keep the counts next to each rate, so an overall rate can be
-- calculated as total / total instead of averaging the monthly rates.

CREATE OR REPLACE VIEW mart.kpi_on_time_rate AS
SELECT d.month_start AS month,
       COUNT(*) AS delivered_orders,
       COUNT(*) FILTER (WHERE NOT f.is_late) AS on_time_orders,
       ROUND(COUNT(*) FILTER (WHERE NOT f.is_late)::numeric / COUNT(*), 4) AS on_time_rate
FROM mart.fact_orders f
JOIN mart.dim_date d ON d.date = f.purchase_date
WHERE f.is_delivered
GROUP BY d.month_start;

CREATE OR REPLACE VIEW mart.kpi_late_rate AS
SELECT d.month_start AS month,
       COUNT(*) AS delivered_orders,
       COUNT(*) FILTER (WHERE f.is_late) AS late_orders,
       ROUND(COUNT(*) FILTER (WHERE f.is_late)::numeric / COUNT(*), 4) AS late_rate
FROM mart.fact_orders f
JOIN mart.dim_date d ON d.date = f.purchase_date
WHERE f.is_delivered
GROUP BY d.month_start;

CREATE OR REPLACE VIEW mart.kpi_avg_delivery_days AS
SELECT d.month_start AS month,
       COUNT(*) AS delivered_orders,
       ROUND(AVG(f.delivery_days), 2) AS avg_delivery_days
FROM mart.fact_orders f
JOIN mart.dim_date d ON d.date = f.purchase_date
WHERE f.is_delivered
GROUP BY d.month_start;

CREATE OR REPLACE VIEW mart.kpi_avg_days_late AS
SELECT d.month_start AS month,
       COUNT(*) AS late_orders,
       ROUND(AVG(-f.estimate_gap_days), 2) AS avg_days_late
FROM mart.fact_orders f
JOIN mart.dim_date d ON d.date = f.purchase_date
WHERE f.is_late
GROUP BY d.month_start;

CREATE OR REPLACE VIEW mart.kpi_estimate_gap AS
SELECT d.month_start AS month,
       COUNT(*) AS delivered_orders,
       ROUND(AVG(f.estimate_gap_days), 2) AS avg_estimate_gap_days
FROM mart.fact_orders f
JOIN mart.dim_date d ON d.date = f.purchase_date
WHERE f.is_delivered
GROUP BY d.month_start;

CREATE OR REPLACE VIEW mart.kpi_avg_review_score AS
SELECT CASE WHEN is_late THEN 'Late' ELSE 'On time' END AS delivery_result,
       COUNT(*) AS reviewed_orders,
       ROUND(AVG(review_score), 3) AS avg_review_score
FROM mart.fact_orders
WHERE is_delivered AND review_score IS NOT NULL
GROUP BY is_late;

CREATE OR REPLACE VIEW mart.kpi_low_review_rate AS
SELECT CASE WHEN is_late THEN 'Late' ELSE 'On time' END AS delivery_result,
       COUNT(*) AS reviewed_orders,
       COUNT(*) FILTER (WHERE review_score <= 2) AS low_reviews,
       ROUND(COUNT(*) FILTER (WHERE review_score <= 2)::numeric / COUNT(*), 4) AS low_review_rate
FROM mart.fact_orders
WHERE is_delivered AND review_score IS NOT NULL
GROUP BY is_late;

CREATE OR REPLACE VIEW mart.kpi_gmv AS
SELECT d.month_start AS month,
       SUM(f.total_price) AS gmv
FROM mart.fact_orders f
JOIN mart.dim_date d ON d.date = f.purchase_date
WHERE f.is_sales_order
GROUP BY d.month_start;

CREATE OR REPLACE VIEW mart.kpi_freight_share AS
SELECT d.month_start AS month,
       SUM(f.total_freight) AS freight,
       SUM(f.total_price + f.total_freight) AS price_plus_freight,
       -- NULLIF avoids dividing by zero in a month with no priced orders.
       ROUND(SUM(f.total_freight) / NULLIF(SUM(f.total_price + f.total_freight), 0), 4) AS freight_share
FROM mart.fact_orders f
JOIN mart.dim_date d ON d.date = f.purchase_date
WHERE f.is_sales_order
GROUP BY d.month_start;

-- Months outside January 2017 to August 2018 have very few orders, so they are flagged.
CREATE OR REPLACE VIEW mart.kpi_orders_per_month AS
SELECT d.month_start AS month,
       COUNT(*) AS orders,
       d.month_start NOT BETWEEN '2017-01-01' AND '2018-08-01' AS is_partial_period
FROM mart.fact_orders f
JOIN mart.dim_date d ON d.date = f.purchase_date
GROUP BY d.month_start;

CREATE OR REPLACE VIEW mart.kpi_repeat_customer_rate AS
WITH customer_orders AS (
    SELECT c.customer_unique_id, COUNT(*) AS orders
    FROM mart.fact_orders f
    JOIN mart.dim_customer c ON c.customer_id = f.customer_id
    WHERE f.is_sales_order
    GROUP BY c.customer_unique_id
)
SELECT COUNT(*) AS customers,
       COUNT(*) FILTER (WHERE orders >= 2) AS repeat_customers,
       ROUND(COUNT(*) FILTER (WHERE orders >= 2)::numeric / COUNT(*), 4) AS repeat_customer_rate
FROM customer_orders;

-- One row with every headline number, for the reports.
CREATE OR REPLACE VIEW mart.kpi_summary AS
SELECT
    COUNT(*)                                                          AS orders,
    COUNT(*) FILTER (WHERE is_delivered)                              AS delivered_orders,
    COUNT(*) FILTER (WHERE is_late)                                   AS late_orders,
    ROUND(AVG(CASE WHEN is_late THEN 0 ELSE 1 END) FILTER (WHERE is_delivered), 4) AS on_time_rate,
    ROUND(AVG(CASE WHEN is_late THEN 1 ELSE 0 END) FILTER (WHERE is_delivered), 4) AS late_rate,
    ROUND(AVG(delivery_days), 2)                                      AS avg_delivery_days,
    ROUND(AVG(-estimate_gap_days) FILTER (WHERE is_late), 2)          AS avg_days_late,
    ROUND(AVG(estimate_gap_days), 2)                                  AS avg_estimate_gap_days,
    ROUND(AVG(review_score) FILTER (WHERE is_delivered), 3)           AS avg_review_score,
    SUM(total_price) FILTER (WHERE is_sales_order)                    AS gmv,
    ROUND(SUM(total_freight) FILTER (WHERE is_sales_order)
        / SUM(total_price + total_freight) FILTER (WHERE is_sales_order), 4) AS freight_share,
    (SELECT repeat_customer_rate FROM mart.kpi_repeat_customer_rate)  AS repeat_customer_rate
FROM mart.fact_orders;
