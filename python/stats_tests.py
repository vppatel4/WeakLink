"""Statistical tests for the two main questions. Writes reports/stats_results.md.

1. Do late orders get different review scores? Welch's t-test and Mann-Whitney U.
2. Does the late rate differ between customer regions? Chi-square test.
"""
import pandas as pd
from scipy import stats

from db import ROOT, get_engine

REPORT_FILE = ROOT / "reports" / "stats_results.md"


def compare_means(a, b):
    """Welch's t-test for mean(a) - mean(b), with a 95% confidence interval.

    Welch's version does not assume that both groups vary by the same amount.
    """
    result = stats.ttest_ind(a, b, equal_var=False)
    interval = result.confidence_interval(0.95)
    return {
        "mean_a": float(a.mean()),
        "mean_b": float(b.mean()),
        "difference": float(a.mean() - b.mean()),
        "ci_low": float(interval.low),
        "ci_high": float(interval.high),
        "t": float(result.statistic),
        "p_value": float(result.pvalue),
    }


def compare_ranks(a, b):
    """Mann-Whitney U test. It uses the order of the scores and not their distance.

    chance_a_higher is the chance that a random value from a beats a random value
    from b, where a tie counts as half. 0.5 means no difference.
    """
    result = stats.mannwhitneyu(a, b, alternative="two-sided")
    return {
        "u": float(result.statistic),
        "p_value": float(result.pvalue),
        "chance_a_higher": float(result.statistic / (len(a) * len(b))),
    }


def compare_rates(counts):
    """Chi-square test of independence on a table of counts (groups x outcomes).

    cramers_v is the strength of the link, from 0 (none) to 1 (perfect).
    """
    result = stats.chi2_contingency(counts, correction=False)
    total = counts.to_numpy().sum()
    smaller_side = min(counts.shape) - 1
    return {
        "chi2": float(result.statistic),
        "degrees_of_freedom": int(result.dof),
        "p_value": float(result.pvalue),
        "smallest_expected_count": float(result.expected_freq.min()),
        "cramers_v": float((result.statistic / (total * smaller_side)) ** 0.5),
    }


def format_p(p):
    return "less than 0.001" if p < 0.001 else f"{p:.3f}"


def load_orders(engine):
    return pd.read_sql_query(
        """
        SELECT f.is_late, f.review_score, c.customer_region,
               k.late_rate > 0.10 AND k.month BETWEEN '2017-01-01' AND '2018-08-01' AS peak_month
        FROM mart.fact_orders f
        JOIN mart.dim_customer c ON c.customer_id = f.customer_id
        JOIN mart.dim_date d ON d.date = f.purchase_date
        JOIN mart.kpi_late_rate k ON k.month = d.month_start
        WHERE f.is_delivered
        """,
        engine,
    )


def run_all(engine):
    orders = load_orders(engine)
    reviewed = orders.dropna(subset=["review_score"])
    on_time = reviewed.loc[~reviewed["is_late"], "review_score"]
    late = reviewed.loc[reviewed["is_late"], "review_score"]

    # Is the gap still there inside each region, and inside peak and normal months?
    # If it only appeared in the total, a mix of regions or months could explain it.
    subgroups = []
    for column in ["peak_month", "customer_region"]:
        for value, group in reviewed.groupby(column):
            name = value if column == "customer_region" else ("Peak months" if value else "Other months")
            subgroups.append({
                "group": name,
                "late_reviewed": int(group["is_late"].sum()),
                **compare_means(
                    group.loc[~group["is_late"], "review_score"],
                    group.loc[group["is_late"], "review_score"],
                ),
            })

    regions = pd.crosstab(orders["customer_region"], orders["is_late"])
    return {
        "n_on_time": len(on_time),
        "n_late": len(late),
        "median_on_time": float(on_time.median()),
        "median_late": float(late.median()),
        "means": compare_means(on_time, late),
        "on_time_ci": [float(v) for v in stats.t.interval(0.95, len(on_time) - 1, on_time.mean(), stats.sem(on_time))],
        "late_ci": [float(v) for v in stats.t.interval(0.95, len(late) - 1, late.mean(), stats.sem(late))],
        "ranks": compare_ranks(on_time, late),
        "subgroups": subgroups,
        "region_test": compare_rates(regions),
        "regions": [
            {"region": r, "on_time": int(row[False]), "late": int(row[True]), "late_rate": float(row[True] / row.sum())}
            for r, row in regions.iterrows()
        ],
    }


def write_report(r):
    m, k, c = r["means"], r["ranks"], r["region_test"]
    regions = sorted(r["regions"], key=lambda x: -x["late_rate"])
    lines = [
        "# Statistical Test Results",
        "",
        "Created by `python/stats_tests.py`. Only delivered orders are used.",
        "",
        "**These tests show association. They do not prove that lateness caused the low scores.**",
        "",
        "## 1. Review score: on-time vs late orders",
        "",
        "| | On time | Late |",
        "|---|---:|---:|",
        f"| Reviewed orders | {r['n_on_time']:,} | {r['n_late']:,} |",
        f"| Average score | {m['mean_a']:.2f} | {m['mean_b']:.2f} |",
        f"| 95% confidence interval | {r['on_time_ci'][0]:.2f} to {r['on_time_ci'][1]:.2f} "
        f"| {r['late_ci'][0]:.2f} to {r['late_ci'][1]:.2f} |",
        f"| Median score | {r['median_on_time']:.0f} | {r['median_late']:.0f} |",
        "",
        f"**Late orders average {m['difference']:.2f} fewer stars.** "
        f"The 95% confidence interval for that gap is {m['ci_low']:.2f} to {m['ci_high']:.2f}.",
        "",
        f"- **Welch's t-test:** t = {m['t']:.1f}, p-value {format_p(m['p_value'])}. If there were no real "
        "gap, a difference this large would almost never appear by chance.",
        f"- **Mann-Whitney U test:** p-value {format_p(k['p_value'])}. Scores only run from 1 to 5 and are not "
        "bell-shaped, so this second test compares their order. A random on-time order beats a random late "
        f"order {k['chance_a_higher']:.0%} of the time (ties count as half).",
        "",
        "### Does the gap hold inside smaller groups?",
        "",
        "| Group | Late orders with a review | Gap in stars | 95% confidence interval |",
        "|---|---:|---:|---|",
    ]
    lines += [
        f"| {s['group']} | {s['late_reviewed']:,} | {s['difference']:.2f} | {s['ci_low']:.2f} to {s['ci_high']:.2f} |"
        for s in r["subgroups"]
    ]
    lines += [
        "",
        "A clear gap in every group means the overall result does not come only from mixing "
        "different regions or months. Other causes, such as product problems, are still possible.",
        "",
        "## 2. Late rate across customer regions",
        "",
        "| Region | On time | Late | Late rate |",
        "|---|---:|---:|---:|",
    ]
    lines += [f"| {x['region']} | {x['on_time']:,} | {x['late']:,} | {x['late_rate']:.1%} |" for x in regions]
    lines += [
        "",
        f"- **Chi-square test:** chi-square = {c['chi2']:.1f}, degrees of freedom = {c['degrees_of_freedom']}, "
        f"p-value {format_p(c['p_value'])}. The late rate is not the same in every region.",
        f"- **Size of the difference:** {regions[0]['region']} is at {regions[0]['late_rate']:.1%} and "
        f"{regions[-1]['region']} is at {regions[-1]['late_rate']:.1%}. Cramér's V is {c['cramers_v']:.2f} on a "
        "scale from 0 to 1, so region alone explains little about whether one order is late.",
        "",
        "## Limits",
        "",
        "- With this many orders, even tiny differences get a small p-value. The size of the gap matters more.",
        "- The tests treat orders as independent. Orders from the same seller or week can share the same delay, "
        "so the true uncertainty is somewhat wider than these intervals.",
    ]
    REPORT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    results = run_all(get_engine())
    write_report(results)
    print(f"Wrote {REPORT_FILE}")


if __name__ == "__main__":
    main()
