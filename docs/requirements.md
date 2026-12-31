# Business Requirements: WeakLink

## Background

An online marketplace promises every customer an estimated delivery date. Some orders arrive after that date. The operations team needs to know how often this happens, where it happens, whether it affects customers, and what to change first.

## Stakeholders

| Stakeholder | What they need from this work |
|---|---|
| Operations lead | Where late deliveries are concentrated and what to change first |
| Customer experience lead | Whether late deliveries go with lower review scores, and by how much |
| Seller-relations team | Which seller groups need a closer look |

## Business questions

1. How often are orders delivered late compared with the promised date, and is it getting better or worse?
2. Do late deliveries lower customer review scores? By how much?
3. Where are late deliveries concentrated: which customer states, seller states, product categories and sellers?
4. Are the estimated delivery dates too optimistic, too padded, or about right?
5. What one or two operational changes would help most, and what is the expected impact?

## Scope

**In scope:** orders, delivery dates, customer and seller locations, product categories and review scores in the Olist public dataset (2016 to 2018, Brazil).

**Out of scope:**
- Pricing and marketing analysis.
- Forecasting future orders or delays.
- Carrier comparisons and returns, because the dataset has no carrier or returns tables.

## Deliverables

- A checked and modeled database with KPI views.
- A Power BI report and a small Excel KPI summary.
- A one-page decision memo with recommendations, impact estimates and caveats.

## Success criteria

- Each business question is answered with a number, a chart and a recommendation.
- Every number can be traced to a SQL view or script in this repo.
- Data problems are written down, along with what was done about each one.
- Question 2 is answered as an association. This data cannot prove that lateness causes low scores.
