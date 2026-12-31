# WeakLink: Root-Cause Analytics for E-Commerce Deliveries

An online marketplace wants to know: are late deliveries hurting customers, where do they happen, and what should operations change? I answered that with 99,441 real orders from Brazil.

- 6.8% of delivered orders arrived late, by 10.6 days on average.
- Late orders average 2.27 stars. On-time orders average 4.29.
- The weak link is transit. In 77.7% of late orders, the seller had shipped on time.
- Rio de Janeiro gets 12.8% of deliveries but 22.9% of late orders, mostly in three peak months.

The [one-page decision memo](docs/decision_memo.md) has the full recommendation.

## The Power BI report

![Overview page with KPI cards and orders per month](powerbi/screenshots/1_overview.png)

![Root Cause page with the route matrix, delivery stages, categories and seller Pareto](powerbi/screenshots/3_root_cause.png)

![Customer Impact page with review scores by arrival](powerbi/screenshots/4_customer_impact.png)

The report file is [`powerbi/WeakLink.pbix`](powerbi/WeakLink.pbix). The [build guide](powerbi/build_guide.md) explains each step, and the measures are in [`measures.dax`](powerbi/measures.dax).

## How it works

```mermaid
flowchart LR
    A[Olist CSV files] --> B[(PostgreSQL<br/>raw tables)]
    B --> C[Quality checks]
    C --> D[Star schema]
    D --> E[KPI views]
    E --> F[Analysis and<br/>statistical tests]
    F --> G[Decision memo]
    D --> H[Power BI]
    E --> I[Excel]
    F --> J[Case-study site]
```

## Data

I used the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). It has real, anonymized orders from September 2016 to October 2018. Its license is [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The raw files are not in this repository. The data in the `.pbix`, Excel and site files comes from the same dataset, so the same license applies to it.

## Data quality

I wrote 21 checks in SQL. All 13 critical checks passed. The other 8 found smaller gaps, and these are the main ones:

| What I found | Rows | What I did |
|---|---:|---|
| Extra reviews for the same order | 551 | Kept the latest review, so each order counts once |
| Marked delivered, but no delivery date | 8 | Left out of delivery KPIs |
| Products without a category | 610 | Labeled as `unknown` |
| Impossible carrier handoff times | 189 | Left out of the stage analysis only |

The [data quality report](reports/data_quality.md) has every check and decision.

## Data model

```mermaid
erDiagram
    dim_date ||--o{ fact_orders : "purchase_date"
    dim_customer ||--o{ fact_orders : "customer_id"
    dim_seller |o--o{ fact_orders : "seller_id"
    dim_date ||--o{ fact_order_items : "purchase_date"
    dim_customer ||--o{ fact_order_items : "customer_id"
    dim_seller ||--o{ fact_order_items : "seller_id"
    dim_product ||--o{ fact_order_items : "product_id"
```

`fact_orders` has one row per order, and `fact_order_items` has one row per item. I wrote the [KPI definitions](docs/kpi_definitions.md) before the analysis. The [data dictionary](docs/data_dictionary.md) explains every column.

## What I found

- **Where the time goes.** Late orders spent 27.9 days with the carrier, compared with 7.9 days for on-time orders. Sellers took 6.0 days, compared with 3.0.
- **When it happens.** November 2017, February 2018 and March 2018 had 21.7% of deliveries but 48.4% of late orders.
- **Which route.** São Paulo to Rio de Janeiro has 17.6% of all late orders, with a 14.3% late rate. Only deliveries inside São Paulo have more late orders, and that is because of their volume: their late rate is 4.7%.
- **What matters less.** Late rates by product category only range from 4.3% to 8.1%. The top 10% of sellers have 73.8% of late orders, but they also ship 63.3% of all orders.

**Is the review gap real?** Late orders score 2.02 stars lower, with a 95% confidence interval of 1.98 to 2.06. Welch's t-test and the Mann-Whitney U test both give a p-value below 0.001, so a gap this large is very unlikely to be chance. It also appears in every region. This shows that lateness and low scores go together. It does not prove that lateness is the only cause. See the [full test results](reports/stats_results.md).

## What I recommend

1. Check transit time by destination every week, and promise more days when a route slows down. Ten more days for Rio in the peak months would have covered up to 137 late orders per month.
2. Remind sellers before their shipping deadline and follow up with those who miss it. If every seller had met it, there would have been up to 58 fewer late orders per month.

Both numbers are best cases. The [memo](docs/decision_memo.md) shows the arithmetic.

## Limitations

- The data shows association, not cause.
- It does not name the carrier, so I cannot say who was slow.
- It covers one marketplace in Brazil from 2016 to 2018.
- Orders that never arrived have no delivery date, so the late rate can understate the problem.
- I found the peak months after looking at the data. The impact numbers describe the past and are not a forecast.

## How to run it

You need Docker, Python 3.11, GNU Make and Node.js 24 (only for the site).

1. Download the dataset from Kaggle and put the CSV files in `data/raw/`.
2. Copy `.env.example` to `.env` and choose a password.
3. Run these commands:

```bash
make install   # Python packages
make up        # start Postgres
make load      # load the CSV files
make quality   # check the data
make model     # build the star schema and KPI views
make analyze   # run the queries, tests and notebook
make test      # run the tests
make export    # write CSV files for Power BI
make site      # build the case-study site
```

To open the site on your computer, run `npm run dev` in the `site` folder and open the address it prints. The site's data is already in the repository, so on a fresh copy you only need `npm ci` first, without the database.

GitHub Actions runs all the tests after each push. It downloads the dataset from Kaggle and loads it into a temporary database, so the raw files stay out of the repository.

On Windows, run the commands from Git Bash. `make excel` creates the workbook again, but without its PivotTable sheet.

To refresh the Power BI report on another computer, change its `DataFolder` parameter to the path of your `exports` folder.

## Tech stack

| Part | Tools |
|---|---|
| Database | PostgreSQL 16 in Docker |
| Loading and scripts | Python 3.11, pandas, SQLAlchemy, psycopg |
| Analysis | SQL, SciPy, matplotlib, Jupyter |
| Dashboard | Power BI (Power Query, DAX) |
| Spreadsheet | Excel, openpyxl |
| Site | React, TypeScript, Vite, Recharts |
| Checks | pytest, GitHub Actions |
