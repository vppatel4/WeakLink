"""Estimate the impact of two changes with simple arithmetic.

Writes reports/impact_estimate.md. Nothing here is a forecast: each number asks
"what would the past have looked like?"
"""
import pandas as pd

from db import ROOT, get_engine
from run_analysis_queries import run_all

REPORT_FILE = ROOT / "reports" / "impact_estimate.md"
EXTRA_DAYS = 10


def fewer_late_orders(orders, late_rate_now, late_rate_after):
    return orders * (late_rate_now - late_rate_after)


def fewer_low_reviews(late_orders_avoided, low_rate_late, low_rate_on_time):
    return late_orders_avoided * (low_rate_late - low_rate_on_time)


def calculate(engine):
    queries = run_all(engine)
    low = pd.read_sql_query("SELECT * FROM mart.kpi_low_review_rate", engine).set_index("delivery_result")
    low_late = low.loc["Late", "low_reviews"] / low.loc["Late", "reviewed_orders"]
    low_on_time = low.loc["On time", "low_reviews"] / low.loc["On time", "reviewed_orders"]

    rio = queries["rio_extra_days"].set_index("extra_days").loc[EXTRA_DAYS]
    peak_months = int(queries["peak_months"].set_index("month_type").loc["Peak months", "months"])
    stages = queries["rio_vs_rest"]
    stages = stages[stages["destination"] == "Rio de Janeiro"].set_index("month_type")

    deadline = pd.read_sql_query(
        """
        SELECT seller_missed_deadline, COUNT(*) AS orders, COUNT(*) FILTER (WHERE is_late) AS late
        FROM mart.fact_orders
        WHERE is_delivered AND seller_missed_deadline IS NOT NULL
          AND purchase_date BETWEEN '2017-01-01' AND '2018-08-31'
        GROUP BY seller_missed_deadline
        """,
        engine,
    ).set_index("seller_missed_deadline")
    missed, met = deadline.loc[True], deadline.loc[False]
    missed_rate, met_rate = missed["late"] / missed["orders"], met["late"] / met["orders"]
    seller_avoided = fewer_late_orders(missed["orders"], missed_rate, met_rate)

    return {
        "low_rate_late": float(low_late),
        "low_rate_on_time": float(low_on_time),
        "rio": {
            "extra_days": EXTRA_DAYS,
            "peak_months": peak_months,
            "orders": int(rio["delivered_orders"]),
            "late_before": int(rio["late_orders"]),
            "late_avoided": int(rio["would_be_on_time"]),
            "late_rate_before": float(rio["late_orders"] / rio["delivered_orders"]),
            "late_rate_after": float((rio["late_orders"] - rio["would_be_on_time"]) / rio["delivered_orders"]),
            "low_reviews_avoided": float(fewer_low_reviews(rio["would_be_on_time"], low_late, low_on_time)),
            "transit_normal": float(stages.loc["Other months", "avg_transit_days"]),
            "transit_peak": float(stages.loc["Peak months", "avg_transit_days"]),
            "promise_normal": float(stages.loc["Other months", "avg_promised_days"]),
            "promise_peak": float(stages.loc["Peak months", "avg_promised_days"]),
        },
        "sellers": {
            "months": 20,
            "orders": int(missed["orders"]),
            "late_rate_missed": float(missed_rate),
            "late_rate_met": float(met_rate),
            "late_avoided": float(seller_avoided),
            "low_reviews_avoided": float(fewer_low_reviews(seller_avoided, low_late, low_on_time)),
        },
    }


def write_report(r):
    rio, s = r["rio"], r["sellers"]
    gap = r["low_rate_late"] - r["low_rate_on_time"]
    text = f"""# Impact Estimate

Created by `python/impact_estimate.py`. This is arithmetic on past orders, not a forecast.

**Shared step.** {r['low_rate_late']:.1%} of late orders got a 1–2 star review, compared with {r['low_rate_on_time']:.1%} of on-time orders. The gap is {100 * gap:.1f} percentage points.

`fewer low reviews = fewer late orders × {gap:.3f}`

## 1. Promise more time to Rio de Janeiro in peak months

**Why {rio['extra_days']} days.** In peak months, average transit to Rio rose from {rio['transit_normal']:.1f} to {rio['transit_peak']:.1f} days, while the average promise fell from {rio['promise_normal']:.1f} to {rio['promise_peak']:.1f} days. Together that is a loss of about {rio['transit_peak'] - rio['transit_normal'] + rio['promise_normal'] - rio['promise_peak']:.0f} days.

| Step | Number |
|---|---:|
| Delivered orders to Rio in the {rio['peak_months']} peak months | {rio['orders']:,} |
| Late orders | {rio['late_before']:,} ({rio['late_rate_before']:.1%}) |
| Late orders that arrived within {rio['extra_days']} days of the promise | {rio['late_avoided']:,} |
| Late rate with {rio['extra_days']} extra days | {rio['late_rate_after']:.1%} |
| Late orders avoided per peak month | {rio['late_avoided'] / rio['peak_months']:.0f} |
| 1–2 star reviews avoided per peak month | {rio['low_reviews_avoided'] / rio['peak_months']:.0f} |

`{rio['late_avoided']:,} ÷ {rio['peak_months']} = {rio['late_avoided'] / rio['peak_months']:.0f}` and `{rio['late_avoided']:,} × {gap:.3f} ÷ {rio['peak_months']} = {rio['low_reviews_avoided'] / rio['peak_months']:.0f}`

## 2. Get sellers to meet their shipping deadline

| Step | Number |
|---|---:|
| Delivered orders where the seller missed the deadline, January 2017 to August 2018 | {s['orders']:,} |
| Late rate when the deadline was missed | {s['late_rate_missed']:.1%} |
| Late rate when the deadline was met | {s['late_rate_met']:.1%} |
| Late orders avoided per month, if every missed deadline had been met | {s['late_avoided'] / s['months']:.0f} |
| 1–2 star reviews avoided per month | {s['low_reviews_avoided'] / s['months']:.0f} |

`{s['orders']:,} × ({s['late_rate_missed']:.4f} − {s['late_rate_met']:.4f}) ÷ {s['months']} = {s['late_avoided'] / s['months']:.0f}`

## Assumptions

- **These are best cases.** They assume customers whose order arrives within the promise rate it like any other on-time order.
- **Longer promises do not make packages faster.** They only make the promise honest. A longer date could also put off some buyers, and this data cannot show that.
- **The peak months were found afterwards.** In real life, operations must notice that transit is slowing down while it happens.
- **Not every seller will meet every deadline.** If half of the missed deadlines were fixed, the second estimate would be half as large.
- **Do not add the two estimates together.** Some orders are in both.
"""
    REPORT_FILE.write_text(text, encoding="utf-8")


def main():
    write_report(calculate(get_engine()))
    print(f"Wrote {REPORT_FILE}")


if __name__ == "__main__":
    main()
