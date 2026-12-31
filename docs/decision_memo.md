# Decision Memo: Reducing Late Deliveries

**To:** Operations Manager
**From:** Vidhi Patel
**Data:** 99,441 Olist marketplace orders, Brazil, September 2016 to October 2018

## Situation

6,534 of 96,470 delivered orders (6.8%) arrived after the promised date, by 10.6 days on average. Late orders have much lower review scores, so I looked for where the delay starts and what operations can change.

## Key findings

1. **Late orders score 2 stars lower.** They average 2.27 stars, compared with 4.29 for on-time orders (gap 2.02, 95% confidence interval 1.98 to 2.06). 62.4% of late orders get 1–2 stars, compared with 9.3% of on-time orders.
2. **Most of the delay is in transit.** Late orders spent 27.9 days with the carrier, compared with 7.9 days for on-time orders. In 77.7% of late orders, the seller had met the shipping deadline.
3. **Lateness comes in bursts.** November 2017, February 2018 and March 2018 had 21.7% of deliveries but 48.4% of late orders.
4. **Rio de Janeiro stands out.** It gets 12.8% of deliveries but 22.9% of late orders. In the peak months, 31.2% of its orders were late, compared with 6.6% in other months.
5. **The promises are not too short overall.** 73.9% of orders arrive at least 8 days early. But when transit to Rio slowed from 10.1 to 18.5 days, the average promise got shorter, from 27.4 to 25.4 days.

## Recommendation

1. **Check average transit days by destination every week, and lengthen new promises when a route slows down.** Start with São Paulo to Rio de Janeiro. It has 1,147 late orders (17.6% of the total) and a 14.3% late rate.
2. **Remind sellers before their shipping deadline, and follow up with those who often miss it.** 26.8% of orders were late when the deadline was missed, compared with 5.6% when it was met.

## Expected impact

These are best cases, calculated from past orders. Late orders are 53.2 percentage points more likely to get 1–2 stars (62.4% − 9.3%, before rounding).

| Action | Late orders avoided | 1–2 star reviews avoided |
|---|---|---|
| 10 more days for Rio in peak months | 412 ÷ 3 months = **137 per peak month** | 412 × 0.532 ÷ 3 = **73 per peak month** |
| Every seller meets the deadline | 5,443 × (26.77% − 5.59%) ÷ 20 months = **58 per month** | 58 × 0.532 = **31 per month** |

With 10 more days, Rio's peak-month late rate would have been 16.3% instead of 31.2%. Do not add the two rows together, because some orders are in both.

## Caveats

- **This is association, not proof of cause.** Late orders may have had other problems too.
- **A longer promise makes the date honest. It does not make delivery faster,** and it could put off some buyers.
- **I found the peak months afterwards.** Operations would have to notice a slowdown while it is happening.
- **The data covers Brazil only, from 2016 to 2018, and does not name the carrier.** I cannot say which carrier was slow.

## What I would do next

- Test longer promises on part of the São Paulo to Rio orders, and compare sales and reviews with the rest.
- Get carrier names and tracking scans to see where packages wait.
- Agree on a transit-time level that triggers a longer promise.
