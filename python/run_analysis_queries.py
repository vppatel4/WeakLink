"""Run each named query in sql/05_analysis_queries.sql and save the results."""
import pandas as pd

from db import ROOT, get_engine

QUERIES_FILE = ROOT / "sql" / "05_analysis_queries.sql"
REPORT_FILE = ROOT / "reports" / "analysis_results.md"


def read_queries():
    """Return {name: sql}, using the '-- name:' lines as separators."""
    blocks = QUERIES_FILE.read_text(encoding="utf-8").split("-- name: ")[1:]
    return {name.strip(): sql.strip() for name, sql in (b.split("\n", 1) for b in blocks)}


def run_all(engine):
    """Return {name: DataFrame}."""
    with engine.connect() as conn:
        return {name: pd.read_sql_query(sql.replace("%", "%%"), conn) for name, sql in read_queries().items()}


def to_markdown(df):
    lines = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
    for row in df.itertuples(index=False):
        lines.append("| " + " | ".join("" if pd.isna(v) else str(v) for v in row) + " |")
    return "\n".join(lines)


def main():
    queries = read_queries()
    results = run_all(get_engine())
    parts = [
        "# Analysis Query Results",
        "Created by `python/run_analysis_queries.py` from `sql/05_analysis_queries.sql`.",
    ]
    for name, df in results.items():
        comments = []
        for line in queries[name].splitlines():
            if not line.startswith("--"):
                break
            comments.append(line.removeprefix("--").strip())
        parts += [f"## {name}", " ".join(comments), to_markdown(df)]
    REPORT_FILE.write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    print(f"Wrote {len(results)} query results to {REPORT_FILE}")


if __name__ == "__main__":
    main()
