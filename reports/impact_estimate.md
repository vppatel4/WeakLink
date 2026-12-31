# Impact Estimate

Created by `python/impact_estimate.py`. This is arithmetic on past orders, not a forecast.

**Shared step.** 62.4% of late orders got a 1–2 star review, compared with 9.3% of on-time orders. The gap is 53.2 percentage points.

`fewer low reviews = fewer late orders × 0.532`

## 1. Promise more time to Rio de Janeiro in peak months

**Why 10 days.** In peak months, average transit to Rio rose from 10.1 to 18.5 days, while the average promise fell from 27.4 to 25.4 days. Together that is a loss of about 10 days.

| Step | Number |
|---|---:|
| Delivered orders to Rio in the 3 peak months | 2,755 |
| Late orders | 860 (31.2%) |
| Late orders that arrived within 10 days of the promise | 412 |
| Late rate with 10 extra days | 16.3% |
| Late orders avoided per peak month | 137 |
| 1–2 star reviews avoided per peak month | 73 |

`412 ÷ 3 = 137` and `412 × 0.532 ÷ 3 = 73`

## 2. Get sellers to meet their shipping deadline

| Step | Number |
|---|---:|
| Delivered orders where the seller missed the deadline, January 2017 to August 2018 | 5,443 |
| Late rate when the deadline was missed | 26.8% |
| Late rate when the deadline was met | 5.6% |
| Late orders avoided per month, if every missed deadline had been met | 58 |
| 1–2 star reviews avoided per month | 31 |

`5,443 × (0.2677 − 0.0559) ÷ 20 = 58`

## Assumptions

- **These are best cases.** They assume customers whose order arrives within the promise rate it like any other on-time order.
- **Longer promises do not make packages faster.** They only make the promise honest. A longer date could also put off some buyers, and this data cannot show that.
- **The peak months were found afterwards.** In real life, operations must notice that transit is slowing down while it happens.
- **Not every seller will meet every deadline.** If half of the missed deadlines were fixed, the second estimate would be half as large.
- **Do not add the two estimates together.** Some orders are in both.
