"""Export the results the website needs to small JSON files in site/public/data/."""
import json
from decimal import Decimal

import pandas as pd

from db import ROOT, get_engine
from impact_estimate import calculate
from run_analysis_queries import run_all
from run_quality_checks import DECISIONS, run_checks
from stats_tests import run_all as run_stats

OUT = ROOT / "site" / "public" / "data"
SELLER_STATES = ["SP", "MG", "PR", "RJ", "SC"]
CUSTOMER_STATES = ["SP", "RJ", "MG", "RS", "PR", "SC", "BA", "DF"]


def rows(df):
    """DataFrame to a list of plain dictionaries. Decimals become numbers and dates become text."""
    def plain(value):
        if isinstance(value, Decimal):
            return float(value)
        if hasattr(value, "isoformat"):
            return value.isoformat()
        if hasattr(value, "item"):
            return value.item()
        return None if pd.isna(value) else value

    return [{k: plain(v) for k, v in row.items()} for row in df.to_dict("records")]


def write(name, data):
    (OUT / f"{name}.json").write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {name}.json")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    engine = get_engine()
    q = {name: rows(df) for name, df in run_all(engine).items()}
    summary = rows(pd.read_sql_query("SELECT * FROM mart.kpi_summary", engine))[0]
    low_reviews = rows(pd.read_sql_query("SELECT * FROM mart.kpi_low_review_rate", engine))
    with engine.connect() as conn:
        checks = run_checks(conn)

    write("overview", {"summary": summary, "monthly": q["monthly_late_rate"], "peak": q["peak_months"]})
    write("breaks", {
        "stages": q["delivery_stages"],
        "deadline": q["seller_deadline"],
        "rio": q["rio_vs_rest"],
        "states": q["customer_states"],
        "categories": q["categories"],
        "sellerGroups": q["seller_groups"],
        "sellerStates": SELLER_STATES,
        "customerStates": CUSTOMER_STATES,
        "routes": [r for r in q["routes"]
                   if r["seller_state"] in SELLER_STATES and r["customer_state"] in CUSTOMER_STATES],
    })
    write("customers", {"stats": run_stats(engine), "byArrival": q["review_by_lateness"], "lowReviews": low_reviews})
    write("recommendation", {
        "impact": calculate(engine), "estimateGap": q["estimate_gap"], "extraDays": q["rio_extra_days"]})
    write("method", {
        "critical": sum(c["level"] == "critical" for c in checks),
        "criticalFailed": sum(c["level"] == "critical" and c["issues"] > 0 for c in checks),
        "warnings": [
            {"check": c["check_name"], "issues": c["issues"], "action": DECISIONS[c["id"]][0], "reason": DECISIONS[c["id"]][1]}
            for c in checks if c["level"] == "warning"],
    })


if __name__ == "__main__":
    main()
