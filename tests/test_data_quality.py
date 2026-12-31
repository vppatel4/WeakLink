from run_quality_checks import DECISIONS, run_checks


def issues_by_id(conn):
    return {c["id"]: c["issues"] for c in run_checks(conn)}


def test_no_critical_issues(conn):
    failed = [c for c in run_checks(conn) if c["level"] == "critical" and c["issues"] > 0]
    assert failed == []


def test_every_warning_has_a_decision(conn):
    warning_ids = {c["id"] for c in run_checks(conn) if c["level"] == "warning"}
    assert warning_ids == set(DECISIONS)


def test_checks_notice_bad_rows(conn):
    """Break the data on purpose and confirm the checks see it. The fixture undoes it."""
    before = issues_by_id(conn)
    conn.exec_driver_sql("INSERT INTO raw.orders SELECT * FROM raw.orders LIMIT 1")
    conn.exec_driver_sql(
        "UPDATE raw.order_items SET price = '-5' WHERE ctid = (SELECT MIN(ctid) FROM raw.order_items)"
    )
    conn.exec_driver_sql(
        "UPDATE raw.order_reviews SET review_score = '9' WHERE ctid = (SELECT MIN(ctid) FROM raw.order_reviews)"
    )
    conn.exec_driver_sql(
        "UPDATE raw.sellers SET seller_state = 'XX' WHERE ctid = (SELECT MIN(ctid) FROM raw.sellers)"
    )
    after = issues_by_id(conn)
    for check_id in (1, 15, 16, 17):
        assert after[check_id] == before[check_id] + 1
