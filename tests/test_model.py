"""Checks on the cleaned tables: nothing lost, nothing doubled, definitions hold."""
import pytest

from run_analysis_queries import read_queries


def value(conn, sql):
    return conn.exec_driver_sql(sql).scalar()


@pytest.mark.parametrize(
    "raw_table, mart_table",
    [
        ("orders", "fact_orders"),
        ("order_items", "fact_order_items"),
        ("customers", "dim_customer"),
        ("sellers", "dim_seller"),
        ("products", "dim_product"),
    ],
)
def test_no_rows_lost_or_doubled(conn, raw_table, mart_table):
    assert value(conn, f"SELECT COUNT(*) FROM raw.{raw_table}") == value(
        conn, f"SELECT COUNT(*) FROM mart.{mart_table}"
    )


def test_money_matches_raw_data(conn):
    raw = value(conn, "SELECT SUM(price::numeric) FROM raw.order_items")
    assert raw == value(conn, "SELECT SUM(total_price) FROM mart.fact_orders")
    assert raw == value(conn, "SELECT SUM(price) FROM mart.fact_order_items")


@pytest.mark.parametrize(
    "rule",
    [
        "SELECT COUNT(*) FROM mart.fact_orders WHERE is_delivered AND is_late IS NULL",
        "SELECT COUNT(*) FROM mart.fact_orders WHERE NOT is_delivered AND is_late IS NOT NULL",
        "SELECT COUNT(*) FROM mart.fact_orders WHERE is_late AND estimate_gap_days >= 0",
        "SELECT COUNT(*) FROM mart.fact_orders WHERE delivery_days < 0",
        "SELECT COUNT(*) FROM mart.fact_orders WHERE seller_days + transit_days <> delivery_days",
        "SELECT COUNT(*) FROM mart.fact_orders WHERE review_score NOT BETWEEN 1 AND 5",
        "SELECT COUNT(*) FROM mart.dim_product WHERE category IS NULL",
        "SELECT COUNT(*) FROM mart.dim_customer WHERE customer_region IS NULL",
    ],
)
def test_no_broken_rows(conn, rule):
    assert value(conn, rule) == 0


def test_monthly_views_add_up_to_the_summary(conn):
    summary = conn.exec_driver_sql("SELECT * FROM mart.kpi_summary").mappings().one()
    assert value(conn, "SELECT SUM(late_orders) FROM mart.kpi_late_rate") == summary["late_orders"]
    assert value(conn, "SELECT SUM(on_time_orders) FROM mart.kpi_on_time_rate") == (
        summary["delivered_orders"] - summary["late_orders"]
    )
    assert value(conn, "SELECT SUM(gmv) FROM mart.kpi_gmv") == summary["gmv"]
    assert summary["on_time_rate"] + summary["late_rate"] == 1


@pytest.mark.parametrize("name", ["customer_states", "routes"])
def test_shares_use_every_late_order(conn, name):
    """Hiding small groups must not change the shares of the groups still shown."""
    rows = conn.exec_driver_sql(read_queries()[name].replace("%", "%%"), {}).mappings().all()
    seller_filter = "AND seller_id IS NOT NULL" if name == "routes" else ""
    all_late = value(conn, f"SELECT COUNT(*) FROM mart.fact_orders WHERE is_late {seller_filter}")
    for row in rows:
        assert float(row["pct_of_late_orders"]) == pytest.approx(100 * row["late_orders"] / all_late, abs=0.06)
