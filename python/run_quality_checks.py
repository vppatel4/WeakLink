"""Run the quality checks and write reports/data_quality.md.

The script stops with an error if any critical check finds a problem.
"""
from db import ROOT, get_engine

CHECKS_FILE = ROOT / "sql" / "02_quality_checks.sql"
REPORT_FILE = ROOT / "reports" / "data_quality.md"

# What is done about each warning, by check id.
DECISIONS = {
    6: ("Drop extras", "Keep the most recently answered review per order, so each order counts once."),
    9: ("Flag", "Keep the order, but leave it out of delivery KPIs because lateness cannot be measured."),
    10: ("Keep", "Label the category `unknown`. The sale and delivery are still valid."),
    11: ("Keep", "Add the missing English names by hand in staging."),
    13: ("Flag", "Keep the order. Its seller and transit days are left empty because the handoff time is wrong."),
    14: ("Flag", "Same treatment. Lateness still works because it does not use the handoff time."),
    20: ("Keep", "Most were canceled or unavailable. They count as orders placed but add no revenue."),
    21: ("Keep", "Left out of review KPIs only. A missing review is not a zero."),
}


def run_checks(conn):
    """Return one dictionary per check."""
    result = conn.exec_driver_sql(CHECKS_FILE.read_text(encoding="utf-8"))
    return [dict(row) for row in result.mappings()]


def write_report(checks):
    critical = [c for c in checks if c["level"] == "critical"]
    warnings = [c for c in checks if c["level"] == "warning"]
    failed = [c for c in critical if c["issues"] > 0]

    lines = [
        "# Data Quality Report",
        "",
        "Created by `python/run_quality_checks.py` from `sql/02_quality_checks.sql`.",
        "",
        f"**Critical checks passed: {len(critical) - len(failed)} of {len(critical)}.** "
        "A critical problem would make the analysis wrong, so each count must be 0.",
        "",
        "## Critical checks",
        "",
        "| Check | Rows checked | Issues | Result |",
        "|---|---:|---:|---|",
    ]
    for c in critical:
        result = "Fail" if c["issues"] else "Pass"
        lines.append(f"| {c['check_name']} | {c['rows_checked']:,} | {c['issues']:,} | {result} |")

    lines += [
        "",
        "## Warnings and what I do about them",
        "",
        "The raw tables are never edited. These decisions are applied in the staging and mart tables.",
        "",
        "| Check | Rows checked | Issues | Share | Decision | Reason |",
        "|---|---:|---:|---:|---|---|",
    ]
    for c in warnings:
        action, reason = DECISIONS[c["id"]]
        share = c["issues"] / c["rows_checked"] if c["rows_checked"] else 0
        lines.append(
            f"| {c['check_name']} | {c['rows_checked']:,} | {c['issues']:,} "
            f"| {share:.2%} | {action} | {reason} |"
        )
    REPORT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return failed


def main():
    with get_engine().connect() as conn:
        checks = run_checks(conn)
    failed = write_report(checks)
    for c in checks:
        print(f"{c['level']:<8} {c['issues']:>6,}  {c['check_name']}")
    if failed:
        raise SystemExit(f"{len(failed)} critical check(s) failed. See {REPORT_FILE}")
    print("All critical checks passed.")


if __name__ == "__main__":
    main()
