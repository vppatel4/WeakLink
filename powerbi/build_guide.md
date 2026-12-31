# Power BI Build Guide

The finished report is in this folder in two forms:

- `WeakLink.pbix`: the full report with its data. Open it in Power BI Desktop.
- `WeakLink.pbip`: the same report as a Power BI Project. Its model and pages are text files, so changes show up in Git.

This guide shows how to build it from an empty file.

## 1. Get the data ready

Run these from the project folder:

```
python python/run_sql.py sql/01_staging.sql sql/03_star_schema.sql sql/04_kpi_views.sql
python python/export_mart.py
```

The second command writes six CSV files to `exports/`.

## 2. Load the data with Power Query

**From the CSV files (used in the finished report):**

1. Select **Get data > Text/CSV** and choose `exports/fact_orders.csv`. Select **Transform Data**, not Load.
2. Repeat for `fact_order_items`, `dim_customer`, `dim_seller`, `dim_product` and `dim_date`.

**From Postgres instead:** select **Get data > PostgreSQL database**. The server is `localhost:5433` and the database is `weaklink`. Pick the six tables in the `mart` schema and use the user and password from `.env`.

**Steps to apply to each CSV query:**

1. **Use First Row as Headers.**
2. **Replace Values:** select all columns and replace an empty value with `null`. Undelivered orders then have no delivery days instead of an error.
3. **Change Type:** ids and names are Text, dates are Date, flags are True/False, counts and days are Whole Number, and money is Decimal Number.
4. Optional: **Manage Parameters > New** and create a text parameter `DataFolder` with the path of the `exports` folder. Use it in each Source step, so the folder is changed in one place.

Select **Close & Apply**.

## 3. Turn off automatic date tables

Go to **File > Options and settings > Options > Current File > Data Load** and clear **Auto date/time**. This model has its own date table.

## 4. Create the relationships

Open **Model view** and drag each field onto its match. Every relationship is one-to-many, and its filter direction is **Single**.

| One side | Many side |
|---|---|
| dim_date[date] | fact_orders[purchase_date] |
| dim_customer[customer_id] | fact_orders[customer_id] |
| dim_seller[seller_id] | fact_orders[seller_id] |
| dim_date[date] | fact_order_items[purchase_date] |
| dim_customer[customer_id] | fact_order_items[customer_id] |
| dim_seller[seller_id] | fact_order_items[seller_id] |
| dim_product[product_id] | fact_order_items[product_id] |

Do not connect the two fact tables to each other. Single direction means a dimension filters a fact, and never the other way around. That keeps every number predictable.

## 5. Mark the date table

Select `dim_date`, then **Table tools > Mark as date table**, and choose `date`. Functions such as `DATEADD` and `TOTALYTD` need one row for every day with no gaps.

In `dim_date`, select `month_name` and set **Sort by column** to `month_number`. Set the format of `month_start` to `mmm yyyy`.

## 6. Add the measures

1. Select **Enter data**, name the table `_Measures`, and load it. ("Measures" is a reserved name, so the underscore is needed.)
2. Select `_Measures`, choose **New measure**, and paste each measure from `measures.dax`.
3. Set each format: rates as percentage with 1 decimal, days with 1 decimal, scores with 2 decimals, and counts as whole numbers.
4. Add the calculated columns at the end of `measures.dax` with **New column** on the table named in front of each one.
5. Select the `Arrival` column and set **Sort by column** to `Arrival Order`.

A **measure** is calculated when a visual asks for it, using that visual's filters. A **calculated column** is worked out once per row when data loads. I use a column only when I need to group or filter by the result.

**Filter context** is the set of filters that apply to one number. In the state chart, the bar for RJ runs `[Late Rate]` with only RJ orders. `CALCULATE` changes that set of filters.

## 7. Apply the theme and backgrounds

1. Select **View > Themes > Browse for themes** and choose `weaklink_theme.json`.
2. On each page, open **Format page > Canvas settings** and check the size is 1280 × 720.
3. In **Canvas background**, add the page's PNG from `backgrounds/`, set **Image fit** to Fit and **Transparency** to 0%.
4. In **Wallpaper**, set the color to `#1E1916`.

The frosted panels are part of the picture. The theme turns off visual backgrounds, so each visual appears to sit on glass.

## 8. Build the pages

Place each visual with **Format > General > Properties**, using the sizes below.

### Overview

Background: `1_overview.png`

| Visual | Title | Fields | Visual filter | X, Y, width, height |
|---|---|---|---|---|
| Text box | Page title |  |  | 28, 14, 760, 64 |
| Slicer |  | Values: dim_date.year |  | 884, 14, 180, 64 |
| Slicer |  | Values: dim_customer.customer_region |  | 1068, 14, 180, 64 |
| Card | On-time rate | Values: On-Time Rate |  | 38, 96, 220, 88 |
| Card | Avg delivery days | Values: Avg Delivery Days |  | 284, 96, 220, 88 |
| Card | Avg review (1 to 5) | Values: Avg Review Score |  | 530, 96, 220, 88 |
| Card | GMV | Values: GMV |  | 776, 96, 220, 88 |
| Card | Orders placed | Values: Orders |  | 1022, 96, 220, 88 |
| Clustered column chart | Orders placed per month | Category: dim_date.month_start; Y: Orders | dim_date.month_start from Jan 2017 to Aug 2018 | 44, 216, 800, 392 |
| Text box | findings |  |  | 884, 216, 352, 272 |
| Card | Repeat customers | Values: Repeat Customer Rate |  | 882, 504, 172, 96 |
| Card | Freight share | Values: Freight Share |  | 1066, 504, 172, 96 |
| Text box | So what? line |  |  | 44, 638, 1192, 44 |

### Delivery Performance

Background: `2_delivery_performance.png`

| Visual | Title | Fields | Visual filter | X, Y, width, height |
|---|---|---|---|---|
| Text box | Page title |  |  | 28, 14, 760, 64 |
| Slicer |  | Values: dim_date.year |  | 884, 14, 180, 64 |
| Slicer |  | Values: dim_customer.customer_region |  | 1068, 14, 180, 64 |
| Clustered column chart | Late rate by purchase month | Category: dim_date.month_start; Y: Late Rate | dim_date.month_start from Jan 2017 to Aug 2018 | 44, 94, 720, 244 |
| Clustered column chart | Promised date minus actual date | Category: fact_orders.Gap Days Capped; Y: Delivered Orders | fact_orders.Gap Days Capped is not blank | 44, 366, 720, 244 |
| Clustered bar chart | Late rate by customer state | Category: dim_customer.customer_state; Y: Late Rate | Delivered Orders is at least 500 | 804, 94, 432, 300 |
| Table | All states with 100+ deliveries | Values: State Late Rank, dim_customer.customer_state, Delivered Orders, Late Rate, Late Rate Status | Delivered Orders is at least 100 | 804, 400, 432, 208 |
| Text box | So what? line |  |  | 44, 638, 1192, 44 |

### Root Cause

Background: `3_root_cause.png`

| Visual | Title | Fields | Visual filter | X, Y, width, height |
|---|---|---|---|---|
| Text box | Page title |  |  | 28, 14, 760, 64 |
| Slicer |  | Values: dim_date.year |  | 884, 14, 180, 64 |
| Slicer |  | Values: dim_customer.customer_region |  | 1068, 14, 180, 64 |
| Matrix | Late rate by route: seller state (rows) to customer state (columns) | Rows: dim_seller.seller_state; Columns: dim_customer.customer_state; Values: Late Rate | dim_seller.seller_state is SP, MG, PR, RJ, SC; dim_customer.customer_state is SP, RJ, MG, RS, PR, SC, BA, DF; Delivered Orders is at least 100 | 44, 94, 616, 290 |
| Stacked bar chart | Average days in each stage | Category: fact_orders.Delivery Result; Y: Avg Seller Days, Avg Transit Days | fact_orders.Delivery Result is not blank | 40, 414, 296, 196 |
| Table | Sellers (right-click to drill through) | Values: dim_seller.Seller, Late Orders, Late Rate | Late Orders is at least 1; dim_seller.Seller is not blank | 368, 414, 296, 196 |
| Clustered bar chart | Late rate by product category | Category: dim_product.category; Y: Category Late Rate | Category Delivered Orders is at least 2500 | 700, 94, 536, 244 |
| Line chart | Pareto of sellers: running share of orders | Category: dim_seller.seller_group; Y: Running Late Share, Running Order Share | dim_seller.seller_group is at least 1 | 700, 366, 536, 244 |
| Text box | So what? line |  |  | 44, 638, 1192, 44 |

### Customer Impact

Background: `4_customer_impact.png`

| Visual | Title | Fields | Visual filter | X, Y, width, height |
|---|---|---|---|---|
| Text box | Page title |  |  | 28, 14, 760, 64 |
| Slicer |  | Values: dim_date.year |  | 884, 14, 180, 64 |
| Slicer |  | Values: dim_customer.customer_region |  | 1068, 14, 180, 64 |
| Clustered column chart | Average review score by arrival | Category: fact_orders.Arrival; Y: Avg Review Score | fact_orders.Arrival is not blank | 44, 96, 720, 512 |
| Card | Avg stars, on time | Values: Avg Review On Time |  | 798, 96, 208, 88 |
| Card | Avg stars, late | Values: Avg Review Late |  | 1034, 96, 208, 88 |
| Clustered bar chart | Share of 1-2 star reviews | Category: fact_orders.Delivery Result; Y: Low Review Rate | fact_orders.Delivery Result is not blank | 804, 214, 432, 180 |
| Text box | test result |  |  | 804, 422, 432, 188 |
| Text box | So what? line |  |  | 44, 638, 1192, 44 |

### Recommendation

Background: `5_recommendation.png`

| Visual | Title | Fields | Visual filter | X, Y, width, height |
|---|---|---|---|---|
| Text box | Page title |  |  | 28, 14, 760, 64 |
| Text box | rec 1 |  |  | 48, 96, 608, 322 |
| Clustered column chart | Average transit days to Rio de Janeiro, by purchase month | Category: dim_date.month_start; Y: Avg Transit Days | dim_date.month_start from Jan 2017 to Aug 2018; dim_customer.customer_state is RJ | 44, 422, 616, 188 |
| Text box | rec 2 |  |  | 704, 100, 528, 232 |
| Text box | caveats |  |  | 704, 372, 528, 232 |
| Text box | So what? line |  |  | 44, 638, 1192, 44 |

### Seller Detail

Background: `6_seller_detail.png`

| Visual | Title | Fields | Visual filter | X, Y, width, height |
|---|---|---|---|---|
| Text box | Page title |  |  | 28, 14, 700, 64 |
| Card | Seller | Values: Selected Seller |  | 1020, 92, 228, 96 |
| Card | Delivered orders | Values: Delivered Orders |  | 38, 96, 220, 88 |
| Card | Late rate | Values: Late Rate |  | 284, 96, 220, 88 |
| Card | Avg days to ship | Values: Avg Seller Days |  | 530, 96, 220, 88 |
| Card | Avg review | Values: Avg Review Score |  | 776, 96, 220, 88 |
| Clustered column chart | Delivered and late orders by month | Category: dim_date.month_start; Y: Delivered Orders, Late Orders | dim_date.month_start from Jan 2017 to Aug 2018 | 44, 216, 720, 392 |
| Table | Sales by month | Values: dim_date.month_start, GMV, GMV MoM %, GMV YTD | dim_date.month_start from Jan 2017 to Aug 2018; Orders is at least 1 | 804, 216, 432, 392 |
| Text box | So what? line |  |  | 44, 638, 1192, 44 |
## 9. Color the high values

For `Late rate by purchase month` and `Late rate by customer state`:

1. Open **Format > Columns** (or **Bars**) **> Color** and select **fx**.
2. Set **Format style** to Field value and choose `Late Rate Color`.

For the route matrix, use **Cell elements > Background color > fx** with the same measure.

## 10. Set up the drill-through

1. On the Seller Detail page, open the **Visualizations** pane and drag `dim_seller[Seller]` to **Add drill-through fields here**.
2. Right-click the page tab and select **Hide**.
3. To test it, go to Root Cause, right-click a seller in the table, and choose **Drill through > Seller Detail**.

## 11. Check the numbers

Compare the Overview cards with SQL:

```sql
SELECT * FROM mart.kpi_summary;
```

| Card | Expected |
|---|---|
| On-time rate | 93.2% |
| Avg delivery days | 12.5 |
| Avg review | 4.16 |
| GMV | R$ 13.5M |
| Orders placed | 99,441 |

## 12. Export screenshots

Collapse the side panes, open each page, and use the Windows Snipping Tool. Save the pictures in `screenshots/`.
