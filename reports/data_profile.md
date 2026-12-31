# Data Profile

Created by `python/profile_data.py` from the raw tables, before any cleaning.

Source: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), CC BY-NC-SA 4.0.

## Rows and duplicate keys

| Table | Rows | Key | Duplicate keys |
|---|---|---|---|
| orders | 99,441 | order_id | 0 |
| order_items | 112,650 | order_id + order_item_id | 0 |
| customers | 99,441 | customer_id | 0 |
| sellers | 3,095 | seller_id | 0 |
| products | 32,951 | product_id | 0 |
| order_payments | 103,886 | order_id + payment_sequential | 0 |
| order_reviews | 99,224 | review_id + order_id | 0 |
| category_translation | 71 | product_category_name | 0 |

The geolocation file is not loaded because this project works at state level.

## Date range

Orders were purchased from 2016-09-04 21:15:19 to 2018-10-17 17:30:18.

| Purchase month | Orders | Delivered |
|---|---|---|
| 2016-09 | 4 | 1 |
| 2016-10 | 324 | 265 |
| 2016-12 | 1 | 1 |
| 2017-01 | 800 | 750 |
| 2017-02 | 1,780 | 1,653 |
| 2017-03 | 2,682 | 2,546 |
| 2017-04 | 2,404 | 2,303 |
| 2017-05 | 3,700 | 3,546 |
| 2017-06 | 3,245 | 3,135 |
| 2017-07 | 4,026 | 3,872 |
| 2017-08 | 4,331 | 4,193 |
| 2017-09 | 4,285 | 4,150 |
| 2017-10 | 4,631 | 4,478 |
| 2017-11 | 7,544 | 7,289 |
| 2017-12 | 5,673 | 5,513 |
| 2018-01 | 7,269 | 7,069 |
| 2018-02 | 6,728 | 6,555 |
| 2018-03 | 7,211 | 7,003 |
| 2018-04 | 6,939 | 6,798 |
| 2018-05 | 6,873 | 6,749 |
| 2018-06 | 6,167 | 6,099 |
| 2018-07 | 6,292 | 6,159 |
| 2018-08 | 6,512 | 6,351 |
| 2018-09 | 16 | 0 |
| 2018-10 | 4 | 0 |

## Order status

| Status | Orders | Share |
|---|---|---|
| delivered | 96,478 | 97.02% |
| shipped | 1,107 | 1.11% |
| canceled | 625 | 0.63% |
| unavailable | 609 | 0.61% |
| invoiced | 314 | 0.32% |
| processing | 301 | 0.30% |
| created | 5 | 0.01% |
| approved | 2 | 0.00% |

## Missing values in important columns

| Table | Column | Missing | Share |
|---|---|---|---|
| orders | order_status | 0 | 0.00% |
| orders | order_purchase_timestamp | 0 | 0.00% |
| orders | order_approved_at | 160 | 0.16% |
| orders | order_delivered_carrier_date | 1,783 | 1.79% |
| orders | order_delivered_customer_date | 2,965 | 2.98% |
| orders | order_estimated_delivery_date | 0 | 0.00% |
| order_items | product_id | 0 | 0.00% |
| order_items | seller_id | 0 | 0.00% |
| order_items | price | 0 | 0.00% |
| order_items | freight_value | 0 | 0.00% |
| customers | customer_unique_id | 0 | 0.00% |
| customers | customer_city | 0 | 0.00% |
| customers | customer_state | 0 | 0.00% |
| sellers | seller_city | 0 | 0.00% |
| sellers | seller_state | 0 | 0.00% |
| products | product_category_name | 610 | 1.85% |
| products | product_weight_g | 2 | 0.01% |
| products | product_length_cm | 2 | 0.01% |
| order_reviews | review_score | 0 | 0.00% |
| order_reviews | review_comment_message | 58,247 | 58.70% |

## Example rows

Long ids are shortened here to fit.

`raw.orders`

| order_id | customer_id | order_status | order_purchase_timestamp | order_approved_at | order_delivered_carrier_date | order_delivered_customer_date | order_estimated_delivery_date |
|---|---|---|---|---|---|---|---|
| e481f51c... | 9ef432eb... | delivered | 2017-10-02 10:56:33 | 2017-10-02 11:07:15 | 2017-10-04 19:55:00 | 2017-10-10 21:25:13 | 2017-10-18 00:00:00 |
| 53cdb2fc... | b0830fb4... | delivered | 2018-07-24 20:41:37 | 2018-07-26 03:24:27 | 2018-07-26 14:31:00 | 2018-08-07 15:27:45 | 2018-08-13 00:00:00 |
| 47770eb9... | 41ce2a54... | delivered | 2018-08-08 08:38:49 | 2018-08-08 08:55:23 | 2018-08-08 13:50:00 | 2018-08-17 18:06:29 | 2018-09-04 00:00:00 |

`raw.order_items`

| order_id | order_item_id | product_id | seller_id | shipping_limit_date | price | freight_value |
|---|---|---|---|---|---|---|
| 00010242... | 1 | 4244733e... | 48436dad... | 2017-09-19 09:45:35 | 58.90 | 13.29 |
| 00018f77... | 1 | e5f2d52b... | dd7ddc04... | 2017-05-03 11:05:13 | 239.90 | 19.93 |
| 000229ec... | 1 | c777355d... | 5b51032e... | 2018-01-18 14:48:30 | 199.00 | 17.87 |
