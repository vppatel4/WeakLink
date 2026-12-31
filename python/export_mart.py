"""Export the mart tables to exports/*.csv for Power BI. The folder is gitignored."""
import pandas as pd

from db import ROOT, get_engine

TABLES = ["fact_orders", "fact_order_items", "dim_customer", "dim_seller", "dim_product", "dim_date"]


def main():
    out = ROOT / "exports"
    out.mkdir(exist_ok=True)
    engine = get_engine()
    for table in TABLES:
        df = pd.read_sql_query(f"SELECT * FROM mart.{table}", engine)
        df.to_csv(out / f"{table}.csv", index=False, encoding="utf-8")
        print(f"{table}: {len(df):,} rows")


if __name__ == "__main__":
    main()
