"""Load the Olist CSV files into the raw schema, exactly as they are.

Every column is loaded as text. Types are fixed later in staging, so the raw
tables always match the files and zip codes keep their leading zeros.
"""
import pandas as pd
from sqlalchemy import text

from db import ROOT, get_engine

RAW_DIR = ROOT / "data" / "raw"

# The geolocation file is left out: this project works at state level and
# customers and sellers already have a state.
FILES = {
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}


def main():
    missing = [name for name in FILES.values() if not (RAW_DIR / name).exists()]
    if missing:
        raise SystemExit(f"Missing from data/raw: {', '.join(missing)}")

    with get_engine().begin() as conn:
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS raw"))
        for table, file_name in FILES.items():
            # utf-8-sig removes the hidden marker at the start of one file.
            # Only an empty cell counts as missing, so text like "NA" is kept.
            df = pd.read_csv(
                RAW_DIR / file_name,
                dtype=str,
                encoding="utf-8-sig",
                keep_default_na=False,
                na_values=[""],
            )
            df.to_sql(table, conn, schema="raw", if_exists="replace", index=False, chunksize=5000)
            loaded = conn.execute(text(f"SELECT COUNT(*) FROM raw.{table}")).scalar()
            if loaded != len(df):
                raise SystemExit(f"{table}: file has {len(df)} rows but {loaded} were loaded")
            print(f"raw.{table}: {loaded:,} rows")


if __name__ == "__main__":
    main()
