"""Create excel/weaklink_kpi_summary.xlsx from the mart tables.

Rates are Excel formulas, so anyone can click a cell and see how it was calculated.
"""
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

from db import ROOT, get_engine

OUT = ROOT / "excel" / "weaklink_kpi_summary.xlsx"

MONTHLY = """
    SELECT o.month, o.orders, l.delivered_orders, l.late_orders, d.avg_delivery_days,
           g.gmv, f.freight
    FROM mart.kpi_orders_per_month o
    JOIN mart.kpi_late_rate l USING (month)
    JOIN mart.kpi_avg_delivery_days d USING (month)
    JOIN mart.kpi_gmv g USING (month)
    JOIN mart.kpi_freight_share f USING (month)
    WHERE NOT o.is_partial_period
    ORDER BY month
"""
STATES = """
    SELECT c.customer_state, c.customer_region, COUNT(*) AS delivered_orders,
           COUNT(*) FILTER (WHERE f.is_late) AS late_orders,
           ROUND(AVG(f.delivery_days), 2) AS avg_delivery_days,
           ROUND(AVG(f.review_score), 2) AS avg_review_score
    FROM mart.fact_orders f
    JOIN mart.dim_customer c ON c.customer_id = f.customer_id
    WHERE f.is_delivered
    GROUP BY c.customer_state, c.customer_region
    ORDER BY delivered_orders DESC
"""
PIVOT_DATA = """
    SELECT d.year, d.month_start AS month, c.customer_region AS region, c.customer_state AS state,
           COUNT(*) AS delivered, COUNT(*) FILTER (WHERE f.is_late) AS late
    FROM mart.fact_orders f
    JOIN mart.dim_customer c ON c.customer_id = f.customer_id
    JOIN mart.dim_date d ON d.date = f.purchase_date
    WHERE f.is_delivered AND d.date BETWEEN '2017-01-01' AND '2018-08-31'
    GROUP BY d.year, d.month_start, c.customer_region, c.customer_state
    ORDER BY month, region, state
"""


def add_sheet(book, title, note, df, headers, formats, formulas=None):
    """Write a titled Excel table. formulas maps a header to a formula with {r} for the row."""
    sheet = book.create_sheet(title)
    sheet["A1"], sheet["A2"] = title, note
    sheet["A1"].font = Font(name="Segoe UI", size=16, bold=True, color="1E1916")
    sheet["A2"].font = Font(name="Segoe UI", size=10, color="6B5548")
    names = headers + list(formulas or {})
    for c, name in enumerate(names, 1):
        cell = sheet.cell(4, c, name)
        cell.font = Font(name="Segoe UI", bold=True, color="F5EDE3")
        cell.fill = PatternFill("solid", fgColor="1E1916")
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        sheet.column_dimensions[get_column_letter(c)].width = 16
    for r, row in enumerate(df.itertuples(index=False), 5):
        values = list(row) + [f.format(r=r) for f in (formulas or {}).values()]
        for c, value in enumerate(values, 1):
            cell = sheet.cell(r, c, value)
            cell.font = Font(name="Segoe UI")
            if names[c - 1] in formats:
                cell.number_format = formats[names[c - 1]]
    table = Table(displayName=title.replace(" ", ""), ref=f"A4:{get_column_letter(len(names))}{4 + len(df)}")
    table.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=True)
    sheet.add_table(table)
    sheet.freeze_panes = "B5"


def main():
    engine = get_engine()
    book = Workbook()
    book.remove(book.active)
    source = "Source: Olist Brazilian E-Commerce Public Dataset (CC BY-NC-SA 4.0)."
    add_sheet(
        book, "Monthly KPIs", f"January 2017 to August 2018, by purchase month. {source}",
        pd.read_sql_query(MONTHLY, engine),
        ["Month", "Orders", "Delivered", "Late", "Avg delivery days", "GMV (R$)", "Freight (R$)"],
        {"Month": "mmm yyyy", "Orders": "#,##0", "Delivered": "#,##0", "Late": "#,##0", "Avg delivery days": "0.0",
         "GMV (R$)": "#,##0", "Freight (R$)": "#,##0", "Late rate": "0.0%", "On-time rate": "0.0%", "Freight share": "0.0%"},
        {"Late rate": "=D{r}/C{r}", "On-time rate": "=1-H{r}", "Freight share": "=G{r}/(F{r}+G{r})"},
    )
    add_sheet(
        book, "State KPIs", f"All delivered orders, by customer state. Rates for states with few orders are less reliable. {source}",
        pd.read_sql_query(STATES, engine),
        ["State", "Region", "Delivered", "Late", "Avg delivery days", "Avg review score"],
        {"Delivered": "#,##0", "Late": "#,##0", "Avg delivery days": "0.0", "Avg review score": "0.00", "Late rate": "0.0%"},
        {"Late rate": "=D{r}/C{r}"},
    )
    add_sheet(
        book, "Pivot Data", "One row per month and customer state. Used as the source for a PivotTable.",
        pd.read_sql_query(PIVOT_DATA, engine),
        ["Year", "Month", "Region", "State", "Delivered", "Late"],
        {"Month": "mmm yyyy", "Delivered": "#,##0", "Late": "#,##0"},
    )
    book.save(OUT)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
