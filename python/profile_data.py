"""Write reports/data_profile.md: a first look at the raw tables."""
import pandas as pd

from db import ROOT, get_engine
from load_raw import FILES

REPORT_FILE = ROOT / "reports" / "data_profile.md"

KEYS = {
    "orders": ["order_id"],
    "order_items": ["order_id", "order_item_id"],
    "customers": ["customer_id"],
    "sellers": ["seller_id"],
    "products": ["product_id"],
    "order_payments": ["order_id", "payment_sequential"],
    "order_reviews": ["review_id", "order_id"],
    "category_translation": ["product_category_name"],
}

IMPORTANT_COLUMNS = {
    "orders": [
        "order_status", "order_purchase_timestamp", "order_approved_at",
        "order_delivered_carrier_date", "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ],
    "order_items": ["product_id", "seller_id", "price", "freight_value"],
    "customers": ["customer_unique_id", "customer_city", "customer_state"],
    "sellers": ["seller_city", "seller_state"],
    "products": ["product_category_name", "product_weight_g", "product_length_cm"],
    "order_reviews": ["review_score", "review_comment_message"],
}


def table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(str(v) for v in row) + " |" for row in rows]
    return lines + [""]


def main():
    engine = get_engine()
    data = {name: pd.read_sql_table(name, engine, schema="raw") for name in FILES}
    orders = data["orders"]
    purchased = orders["order_purchase_timestamp"]

    lines = [
        "# Data Profile",
        "",
        "Created by `python/profile_data.py` from the raw tables, before any cleaning.",
        "",
        "Source: [Brazilian E-Commerce Public Dataset by Olist]"
        "(https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), CC BY-NC-SA 4.0.",
        "",
        "## Rows and duplicate keys",
        "",
    ]
    lines += table(
        ["Table", "Rows", "Key", "Duplicate keys"],
        [
            (name, f"{len(df):,}", " + ".join(KEYS[name]), int(df.duplicated(KEYS[name]).sum()))
            for name, df in data.items()
        ],
    )
    lines += [
        "The geolocation file is not loaded because this project works at state level.",
        "",
        "## Date range",
        "",
        f"Orders were purchased from {purchased.min()} to {purchased.max()}.",
        "",
    ]
    months = pd.DataFrame({
        "month": purchased.str[:7],
        "delivered": orders["order_status"].eq("delivered"),
    }).groupby("month")["delivered"].agg(["size", "sum"])
    lines += table(
        ["Purchase month", "Orders", "Delivered"],
        [(m, f"{r['size']:,}", f"{r['sum']:,}") for m, r in months.iterrows()],
    )

    lines += ["## Order status", ""]
    lines += table(
        ["Status", "Orders", "Share"],
        [(s, f"{n:,}", f"{n / len(orders):.2%}") for s, n in orders["order_status"].value_counts().items()],
    )

    lines += ["## Missing values in important columns", ""]
    lines += table(
        ["Table", "Column", "Missing", "Share"],
        [
            (name, col, f"{data[name][col].isna().sum():,}", f"{data[name][col].isna().mean():.2%}")
            for name, cols in IMPORTANT_COLUMNS.items()
            for col in cols
        ],
    )

    lines += ["## Example rows", "", "Long ids are shortened here to fit.", ""]
    for name in ["orders", "order_items"]:
        sample = data[name].head(3).copy()
        for col in sample.columns:
            if col.endswith("_id") and col != "order_item_id":
                sample[col] = sample[col].str[:8] + "..."
        lines += [f"`raw.{name}`", ""]
        lines += table(sample.columns, sample.itertuples(index=False))

    REPORT_FILE.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"Wrote {REPORT_FILE}")


if __name__ == "__main__":
    main()
