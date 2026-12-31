# Analysis Query Results

Created by `python/run_analysis_queries.py` from `sql/05_analysis_queries.sql`.

## monthly_late_rate

Question 1: how often are orders late, and is it getting better or worse? LAG gives the month before. SUM OVER builds a running total within each year.

| month | delivered_orders | late_orders | late_pct | change_in_points | late_orders_year_to_date |
|---|---|---|---|---|---|
| 2017-01-01 | 750 | 22 | 2.9 |  | 22 |
| 2017-02-01 | 1653 | 49 | 3.0 | 0.0 | 71 |
| 2017-03-01 | 2546 | 116 | 4.6 | 1.6 | 187 |
| 2017-04-01 | 2303 | 151 | 6.6 | 2.0 | 338 |
| 2017-05-01 | 3545 | 106 | 3.0 | -3.6 | 444 |
| 2017-06-01 | 3135 | 95 | 3.0 | 0.0 | 539 |
| 2017-07-01 | 3872 | 108 | 2.8 | -0.2 | 647 |
| 2017-08-01 | 4193 | 122 | 2.9 | 0.1 | 769 |
| 2017-09-01 | 4150 | 182 | 4.4 | 1.5 | 951 |
| 2017-10-01 | 4478 | 187 | 4.2 | -0.2 | 1138 |
| 2017-11-01 | 7288 | 904 | 12.4 | 8.2 | 2042 |
| 2017-12-01 | 5513 | 411 | 7.5 | -4.9 | 2453 |
| 2018-01-01 | 7069 | 403 | 5.7 | -1.8 | 403 |
| 2018-02-01 | 6555 | 926 | 14.1 | 8.4 | 1329 |
| 2018-03-01 | 7003 | 1328 | 19.0 | 4.8 | 2657 |
| 2018-04-01 | 6798 | 306 | 4.5 | -14.5 | 2963 |
| 2018-05-01 | 6749 | 443 | 6.6 | 2.1 | 3406 |
| 2018-06-01 | 6096 | 71 | 1.2 | -5.4 | 3477 |
| 2018-07-01 | 6156 | 208 | 3.4 | 2.2 | 3685 |
| 2018-08-01 | 6351 | 393 | 6.2 | 2.8 | 4078 |

## peak_months

Question 1: how much of the problem comes from a few bad months? A peak month is one where more than 10% of deliveries were late. I picked that line after seeing the monthly rates, so it describes this data only.

| month_type | months | delivered_orders | late_orders | late_pct | pct_of_deliveries | pct_of_late_orders |
|---|---|---|---|---|---|---|
| Peak months | 3 | 20846 | 3158 | 15.1 | 21.7 | 48.4 |
| Other months | 17 | 75357 | 3373 | 4.5 | 78.3 | 51.6 |

## review_by_lateness

Question 2: do review scores drop as orders get later?

| arrival | reviewed_orders | avg_review_score | low_review_pct |
|---|---|---|---|
| 1. Early by 8+ days | 70929 | 4.32 | 9.0 |
| 2. Early by 1-7 days | 17234 | 4.2 | 10.2 |
| 3. On the promised day | 1280 | 4.03 | 12.4 |
| 4. Late by 1-3 days | 1852 | 3.29 | 32.1 |
| 5. Late by 4-7 days | 1748 | 2.1 | 67.7 |
| 6. Late by 8+ days | 2781 | 1.7 | 79.3 |

## customer_states

Question 3: which customer states have the highest late rate? Shares are calculated before small states are hidden, so they use every late order.

| late_rank | customer_state | customer_region | delivered_orders | late_orders | late_pct | pct_of_deliveries | pct_of_late_orders |
|---|---|---|---|---|---|---|---|
| 1 | AL | Northeast | 397 | 85 | 21.4 | 0.4 | 1.3 |
| 2 | MA | Northeast | 717 | 125 | 17.4 | 0.7 | 1.9 |
| 3 | SE | Northeast | 335 | 51 | 15.2 | 0.3 | 0.8 |
| 4 | PI | Northeast | 476 | 66 | 13.9 | 0.5 | 1.0 |
| 5 | CE | Northeast | 1279 | 176 | 13.8 | 1.3 | 2.7 |
| 6 | BA | Northeast | 3256 | 396 | 12.2 | 3.4 | 6.1 |
| 7 | RJ | Southeast | 12350 | 1495 | 12.1 | 12.8 | 22.9 |
| 8 | PA | North | 946 | 106 | 11.2 | 1.0 | 1.6 |
| 9 | ES | Southeast | 1995 | 214 | 10.7 | 2.1 | 3.3 |
| 10 | PB | Northeast | 517 | 54 | 10.4 | 0.5 | 0.8 |
| 11 | TO | North | 274 | 27 | 9.9 | 0.3 | 0.4 |
| 12 | MS | Central-West | 701 | 68 | 9.7 | 0.7 | 1.0 |
| 13 | PE | Northeast | 1593 | 153 | 9.6 | 1.7 | 2.3 |
| 14 | RN | Northeast | 474 | 44 | 9.3 | 0.5 | 0.7 |
| 15 | SC | South | 3546 | 291 | 8.2 | 3.7 | 4.5 |
| 16 | GO | Central-West | 1957 | 128 | 6.5 | 2.0 | 2.0 |
| 17 | RS | South | 5344 | 325 | 6.1 | 5.5 | 5.0 |
| 18 | MT | Central-West | 886 | 53 | 6.0 | 0.9 | 0.8 |
| 19 | DF | Central-West | 2080 | 118 | 5.7 | 2.2 | 1.8 |
| 20 | MG | Southeast | 11354 | 519 | 4.6 | 11.8 | 7.9 |
| 21 | SP | Southeast | 40494 | 1820 | 4.5 | 42.0 | 27.9 |
| 22 | PR | South | 4923 | 199 | 4.0 | 5.1 | 3.0 |
| 23 | RO | North | 243 | 7 | 2.9 | 0.3 | 0.1 |
| 24 | AM | North | 145 | 4 | 2.8 | 0.2 | 0.1 |

## seller_states

Question 3: which seller states have the highest late rate?

| late_rank | seller_state | delivered_orders | late_orders | late_pct |
|---|---|---|---|---|
| 1 | MA | 388 | 74 | 19.1 |
| 2 | SP | 67495 | 5003 | 7.4 |
| 3 | RJ | 4134 | 300 | 7.3 |
| 4 | ES | 307 | 19 | 6.2 |
| 5 | PR | 7305 | 402 | 5.5 |
| 6 | DF | 800 | 42 | 5.3 |
| 7 | SC | 3507 | 175 | 5.0 |
| 8 | BA | 545 | 27 | 5.0 |
| 9 | MG | 7556 | 370 | 4.9 |
| 10 | MT | 133 | 5 | 3.8 |
| 11 | PE | 400 | 15 | 3.8 |
| 12 | RS | 1925 | 61 | 3.2 |
| 13 | GO | 448 | 13 | 2.9 |

## categories

Question 3: does the product category matter? An order with two categories counts once in each.

| late_rank | category | delivered_orders | late_orders | late_pct |
|---|---|---|---|---|
| 1 | office_furniture | 1254 | 101 | 8.1 |
| 2 | baby | 2809 | 226 | 8.0 |
| 3 | electronics | 2517 | 192 | 7.6 |
| 4 | musical_instruments | 611 | 46 | 7.5 |
| 5 | health_beauty | 8647 | 649 | 7.5 |
| 6 | bed_bath_table | 9272 | 689 | 7.4 |
| 7 | watches_gifts | 5493 | 406 | 7.4 |
| 8 | construction_tools_construction | 736 | 54 | 7.3 |
| 9 | auto | 3809 | 278 | 7.3 |
| 10 | unknown | 1392 | 101 | 7.3 |
| 11 | furniture_decor | 6307 | 449 | 7.1 |
| 12 | telephony | 4093 | 291 | 7.1 |
| 13 | sports_leisure | 7529 | 495 | 6.6 |
| 14 | perfumery | 3086 | 202 | 6.5 |
| 15 | stationery | 2264 | 148 | 6.5 |
| 16 | garden_tools | 3448 | 225 | 6.5 |
| 17 | toys | 3803 | 243 | 6.4 |
| 18 | computers_accessories | 6529 | 417 | 6.4 |
| 19 | consoles_games | 1018 | 62 | 6.1 |
| 20 | cool_stuff | 3559 | 210 | 5.9 |
| 21 | fashion_bags_accessories | 1820 | 102 | 5.6 |
| 22 | housewares | 5743 | 308 | 5.4 |
| 23 | pet_shop | 1688 | 86 | 5.1 |
| 24 | small_appliances | 609 | 29 | 4.8 |
| 25 | home_appliances | 747 | 33 | 4.4 |
| 26 | luggage_accessories | 1019 | 44 | 4.3 |

## routes

Question 3: which routes (seller state to customer state) produce the late orders? Shares are calculated before small routes are hidden, so they use every late order.

| seller_state | customer_state | delivered_orders | late_orders | late_pct | pct_of_late_orders | running_pct_of_late_orders |
|---|---|---|---|---|---|---|
| SP | SP | 30313 | 1425 | 4.7 | 21.9 | 21.9 |
| SP | RJ | 8048 | 1147 | 14.3 | 17.6 | 39.4 |
| SP | MG | 7326 | 391 | 5.3 | 6.0 | 45.4 |
| SP | BA | 2278 | 297 | 13.0 | 4.6 | 50.0 |
| SP | RS | 3540 | 238 | 6.7 | 3.6 | 53.6 |
| SP | SC | 2306 | 222 | 9.6 | 3.4 | 57.0 |
| SP | ES | 1444 | 180 | 12.5 | 2.8 | 59.8 |
| SP | PR | 3077 | 138 | 4.5 | 2.1 | 61.9 |
| SP | CE | 961 | 133 | 13.8 | 2.0 | 64.0 |
| PR | RJ | 951 | 117 | 12.3 | 1.8 | 65.8 |
| SP | PE | 1126 | 111 | 9.9 | 1.7 | 67.5 |
| SP | GO | 1394 | 106 | 7.6 | 1.6 | 69.1 |
| RJ | SP | 1299 | 103 | 7.9 | 1.6 | 70.7 |
| MG | RJ | 1124 | 94 | 8.4 | 1.4 | 72.1 |
| SP | MA | 486 | 93 | 19.1 | 1.4 | 73.5 |
| MG | SP | 2506 | 91 | 3.6 | 1.4 | 74.9 |
| PR | SP | 2873 | 90 | 3.1 | 1.4 | 76.3 |
| SP | DF | 1365 | 89 | 6.5 | 1.4 | 77.7 |
| SP | PA | 675 | 81 | 12.0 | 1.2 | 78.9 |
| SP | AL | 254 | 61 | 24.0 | 0.9 | 79.8 |
| SP | MS | 471 | 59 | 12.5 | 0.9 | 80.8 |
| SP | PI | 327 | 54 | 16.5 | 0.8 | 81.6 |
| SC | SP | 1288 | 48 | 3.7 | 0.7 | 82.3 |
| RJ | RJ | 943 | 45 | 4.8 | 0.7 | 83.0 |
| SC | RJ | 465 | 43 | 9.2 | 0.7 | 83.7 |
| MG | MG | 1507 | 38 | 2.5 | 0.6 | 84.3 |
| SP | MT | 640 | 38 | 5.9 | 0.6 | 84.8 |
| MG | BA | 362 | 36 | 9.9 | 0.6 | 85.4 |
| SP | PB | 333 | 35 | 10.5 | 0.5 | 85.9 |
| SP | SE | 205 | 34 | 16.6 | 0.5 | 86.4 |
| RJ | MG | 547 | 33 | 6.0 | 0.5 | 86.9 |
| SP | RN | 330 | 33 | 10.0 | 0.5 | 87.5 |
| PR | MG | 803 | 32 | 4.0 | 0.5 | 87.9 |
| MA | SP | 123 | 25 | 20.3 | 0.4 | 88.3 |
| PR | RS | 562 | 24 | 4.3 | 0.4 | 88.7 |
| PR | BA | 143 | 21 | 14.7 | 0.3 | 89.0 |
| PR | SC | 382 | 21 | 5.5 | 0.3 | 89.3 |
| SP | TO | 191 | 21 | 11.0 | 0.3 | 89.7 |
| PR | PR | 703 | 19 | 2.7 | 0.3 | 90.0 |
| RJ | PR | 200 | 17 | 8.5 | 0.3 | 90.2 |
| RJ | RS | 196 | 17 | 8.7 | 0.3 | 90.5 |
| RS | RJ | 240 | 17 | 7.1 | 0.3 | 90.7 |
| MG | SC | 248 | 16 | 6.5 | 0.2 | 91.0 |
| RJ | BA | 135 | 15 | 11.1 | 0.2 | 91.2 |
| SC | MG | 422 | 15 | 3.6 | 0.2 | 91.4 |
| SC | RS | 286 | 14 | 4.9 | 0.2 | 91.7 |
| MG | RS | 273 | 12 | 4.4 | 0.2 | 91.8 |
| RJ | SC | 110 | 11 | 10.0 | 0.2 | 92.3 |
| SC | SC | 253 | 11 | 4.3 | 0.2 | 92.5 |
| PR | ES | 106 | 9 | 8.5 | 0.1 | 93.2 |
| ES | SP | 100 | 8 | 8.0 | 0.1 | 93.7 |
| MG | ES | 169 | 8 | 4.7 | 0.1 | 93.9 |
| MG | PE | 109 | 8 | 7.3 | 0.1 | 94.0 |
| RS | RS | 287 | 8 | 2.8 | 0.1 | 94.2 |
| RS | SP | 658 | 8 | 1.2 | 0.1 | 94.4 |
| DF | SP | 306 | 7 | 2.3 | 0.1 | 94.6 |
| RS | PR | 137 | 7 | 5.1 | 0.1 | 94.8 |
| SC | PR | 282 | 7 | 2.5 | 0.1 | 94.9 |
| MG | DF | 183 | 6 | 3.3 | 0.1 | 95.2 |
| RJ | GO | 107 | 6 | 5.6 | 0.1 | 95.4 |
| BA | SP | 135 | 5 | 3.7 | 0.1 | 95.7 |
| SP | RO | 167 | 5 | 3.0 | 0.1 | 96.1 |
| MG | GO | 149 | 4 | 2.7 | 0.1 | 96.6 |
| MG | PR | 362 | 4 | 1.1 | 0.1 | 96.7 |
| PR | DF | 148 | 4 | 2.7 | 0.1 | 96.8 |
| RS | MG | 185 | 3 | 1.6 | 0.0 | 97.9 |
| GO | SP | 125 | 2 | 1.6 | 0.0 | 98.5 |
| PE | SP | 104 | 2 | 1.9 | 0.0 | 98.7 |
| DF | MG | 102 | 1 | 1.0 | 0.0 | 99.4 |
| RS | SC | 114 | 0 | 0.0 | 0.0 | 100.0 |

## same_state

Question 3: is a different state (a simple stand-in for distance) worse?

| trip | delivered_orders | late_orders | late_pct | avg_transit_days |
|---|---|---|---|---|
| Different state | 60961 | 4961 | 8.1 | 11.9 |
| Same state | 34234 | 1560 | 4.6 | 4.8 |

## seller_groups

Question 3: do a few sellers cause most late orders? NTILE splits sellers into 10 equal groups, most late orders first. The share of all orders is shown beside it, because big sellers have more of everything.

| seller_group | sellers | delivered_orders | late_orders | late_pct | running_pct_of_late_orders | running_pct_of_orders |
|---|---|---|---|---|---|---|
| 1 | 295 | 60288 | 4810 | 8.0 | 73.8 | 63.3 |
| 2 | 295 | 14555 | 891 | 6.1 | 87.4 | 78.6 |
| 3 | 295 | 7666 | 432 | 5.6 | 94.0 | 86.7 |
| 4 | 295 | 2654 | 295 | 11.1 | 98.6 | 89.5 |
| 5 | 295 | 4912 | 93 | 1.9 | 100.0 | 94.6 |
| 6 | 295 | 2424 | 0 | 0.0 | 100.0 | 97.2 |
| 7 | 295 | 1293 | 0 | 0.0 | 100.0 | 98.5 |
| 8 | 295 | 721 | 0 | 0.0 | 100.0 | 99.3 |
| 9 | 294 | 388 | 0 | 0.0 | 100.0 | 99.7 |
| 10 | 294 | 294 | 0 | 0.0 | 100.0 | 100.0 |

## delivery_stages

Question 3: which stage takes longer on late orders, the seller or the carrier?

| delivery_result | orders | avg_seller_days | avg_transit_days | avg_promised_days |
|---|---|---|---|---|
| On time | 89750 | 3.0 | 7.9 | 24.5 |
| Late | 6531 | 6.0 | 27.9 | 23.3 |

## seller_deadline

Question 3: how many late orders began with a seller missing the shipping deadline?

| seller_result | delivered_orders | late_orders | late_pct | pct_of_late_orders |
|---|---|---|---|---|
| Seller missed deadline | 5570 | 1460 | 26.2 | 22.3 |
| Seller met deadline | 90899 | 5073 | 5.6 | 77.7 |

## rio_vs_rest

Question 3: is Rio de Janeiro (RJ) always worse, or only in the peak months?

| destination | month_type | delivered_orders | late_orders | late_pct | avg_transit_days | avg_promised_days |
|---|---|---|---|---|---|---|
| Rio de Janeiro | Peak months | 2755 | 860 | 31.2 | 18.5 | 25.4 |
| All other states | Peak months | 18091 | 2298 | 12.7 | 11.5 | 23.4 |
| Rio de Janeiro | Other months | 9555 | 635 | 6.6 | 10.1 | 27.4 |
| All other states | Other months | 65802 | 2738 | 4.2 | 8.2 | 24.0 |

## estimate_gap

Question 4: are the promised dates too optimistic, too padded, or about right?

| arrival | delivered_orders | pct_of_deliveries |
|---|---|---|
| 1. Early by 15+ days | 34939 | 36.2 |
| 2. Early by 8-14 days | 36364 | 37.7 |
| 3. Early by 1-7 days | 17341 | 18.0 |
| 4. On the promised day | 1292 | 1.3 |
| 5. Late by 1-7 days | 3672 | 3.8 |
| 6. Late by 8+ days | 2862 | 3.0 |

## rio_extra_days

Question 5: what if the promise to Rio had been longer in the peak months? Counts orders that really arrived within the extra days. Nothing is predicted.

| extra_days | delivered_orders | late_orders | would_be_on_time | new_late_pct |
|---|---|---|---|---|
| 0 | 2755 | 860 | 0 | 31.2 |
| 3 | 2755 | 860 | 130 | 26.5 |
| 7 | 2755 | 860 | 303 | 20.2 |
| 10 | 2755 | 860 | 412 | 16.3 |
| 14 | 2755 | 860 | 522 | 12.3 |
