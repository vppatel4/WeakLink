# Statistical Test Results

Created by `python/stats_tests.py`. Only delivered orders are used.

**These tests show association. They do not prove that lateness caused the low scores.**

## 1. Review score: on-time vs late orders

| | On time | Late |
|---|---:|---:|
| Reviewed orders | 89,443 | 6,381 |
| Average score | 4.29 | 2.27 |
| 95% confidence interval | 4.28 to 4.30 | 2.23 to 2.31 |
| Median score | 5 | 1 |

**Late orders average 2.02 fewer stars.** The 95% confidence interval for that gap is 1.98 to 2.06.

- **Welch's t-test:** t = 100.8, p-value less than 0.001. If there were no real gap, a difference this large would almost never appear by chance.
- **Mann-Whitney U test:** p-value less than 0.001. Scores only run from 1 to 5 and are not bell-shaped, so this second test compares their order. A random on-time order beats a random late order 82% of the time (ties count as half).

### Does the gap hold inside smaller groups?

| Group | Late orders with a review | Gap in stars | 95% confidence interval |
|---|---:|---:|---|
| Other months | 3,286 | 1.84 | 1.78 to 1.89 |
| Peak months | 3,095 | 2.16 | 2.10 to 2.21 |
| Central-West | 361 | 2.08 | 1.92 to 2.24 |
| North | 148 | 2.06 | 1.81 to 2.31 |
| Northeast | 1,121 | 2.04 | 1.95 to 2.14 |
| South | 799 | 1.93 | 1.82 to 2.04 |
| Southeast | 3,952 | 2.01 | 1.96 to 2.06 |

A clear gap in every group means the overall result does not come only from mixing different regions or months. Other causes, such as product problems, are still possible.

## 2. Late rate across customer regions

| Region | On time | Late | Late rate |
|---|---:|---:|---:|
| Northeast | 7,894 | 1,150 | 12.7% |
| North | 1,642 | 154 | 8.6% |
| Central-West | 5,257 | 367 | 6.5% |
| Southeast | 62,145 | 4,048 | 6.1% |
| South | 12,998 | 815 | 5.9% |

- **Chi-square test:** chi-square = 577.6, degrees of freedom = 4, p-value less than 0.001. The late rate is not the same in every region.
- **Size of the difference:** Northeast is at 12.7% and South is at 5.9%. Cramér's V is 0.08 on a scale from 0 to 1, so region alone explains little about whether one order is late.

## Limits

- With this many orders, even tiny differences get a small p-value. The size of the gap matters more.
- The tests treat orders as independent. Orders from the same seller or week can share the same delay, so the true uncertainty is somewhat wider than these intervals.
