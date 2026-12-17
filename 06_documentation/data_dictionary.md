# Data dictionary

All data is synthetic. Blank cells mean not applicable.

## dim_bank (10 rows)

| Column | Type | Meaning |
|---|---|---|
| bank_id | text | Bank id |
| bank_name | text | Bank name |
| bank_type | text | Bank type |

## dim_city (20 rows)

| Column | Type | Meaning |
|---|---|---|
| city_id | text | City (user's home city on transactions) |
| city_name | text | City name |
| state | text | State |
| region | text | Region |
| city_tier | integer | City tier |

## dim_date (1,096 rows)

| Column | Type | Meaning |
|---|---|---|
| date_key | integer | YYYYMMDD, joins dim_date |
| full_date | date | Full date |
| year | integer | Year |
| quarter | integer | Quarter |
| month | integer | Month |
| month_name | text | Month name |
| iso_week | integer | Iso week |
| day_name | text | Day name |
| is_weekend | integer | Is weekend |
| is_festive_season | integer | Is festive season |

## dim_device (10 rows)

| Column | Type | Meaning |
|---|---|---|
| device_id | text | Device profile (not a physical device) |
| os_name | text | Os name |
| device_type | text | Device type |
| os_version | text | Os version |

## dim_merchants (5,000 rows)

| Column | Type | Meaning |
|---|---|---|
| merchant_id | text | Merchant (P2M in transactions) |
| merchant_name | text | Merchant name |
| category | text | Category |
| city_id | text | City (user's home city on transactions) |
| bank_id | text | Bank id |
| onboarding_date | date | Merchant joining date |
| merchant_size | text | Merchant size |

## dim_offer (84 rows)

| Column | Type | Meaning |
|---|---|---|
| offer_id | text | Offer id |
| offer_name | text | Offer name |
| eligible_category | text | Merchant category or ANY |
| eligible_payment_method_id | text | Payment method or ANY |
| cashback_pct | integer | Cashback pct |
| max_cashback_inr | integer | Max cashback inr |
| min_txn_amount_inr | integer | Min txn amount inr |
| start_date | date | Start date |
| end_date | date | End date |

## dim_payment_method (4 rows)

| Column | Type | Meaning |
|---|---|---|
| payment_method_id | text | Payment method id |
| method_name | text | Method name |
| method_group | text | Method group |

## dim_subscription_plan (4 rows)

| Column | Type | Meaning |
|---|---|---|
| plan_id | text | Plan id |
| plan_name | text | Plan name |
| monthly_fee_inr | integer | Monthly fee inr |
| plan_features | text | Plan features |

## dim_users (50,000 rows)

| Column | Type | Meaning |
|---|---|---|
| user_id | text | User id |
| signup_date | date | Registration date |
| age_group | text | Age group |
| gender | text | Gender |
| city_id | text | City (user's home city on transactions) |
| primary_bank_id | text | Primary bank id |
| primary_device_id | text | Primary device id |
| acquisition_channel | text | Acquisition channel |
| kyc_status | text | Kyc status |

## fact_app_events (300,000 rows)

| Column | Type | Meaning |
|---|---|---|
| event_id | text | Event id |
| session_id | text | App session; blank on transactions with no tracked session |
| user_id | text | User id |
| event_name | text | app_open > payee_selected > amount_entered > payment_initiated > success/failed/pending |
| event_ts | timestamp | Event ts |
| date_key | integer | YYYYMMDD, joins dim_date |
| transaction_id | text | Payment attempt; in events, set on payment events only |

## fact_cashback_redemptions (20,000 rows)

| Column | Type | Meaning |
|---|---|---|
| redemption_id | text | Redemption id |
| transaction_id | text | Payment attempt; in events, set on payment events only |
| user_id | text | User id |
| merchant_id | text | Merchant (P2M in transactions) |
| offer_id | text | Offer id |
| redemption_ts | timestamp | Redemption ts |
| date_key | integer | YYYYMMDD, joins dim_date |
| cashback_amount_inr | decimal | min(amount x cashback_pct, cap), INR |

## fact_merchant_subscriptions (6,000 rows)

| Column | Type | Meaning |
|---|---|---|
| subscription_id | text | Subscription id |
| merchant_id | text | Merchant (P2M in transactions) |
| plan_id | text | Plan id |
| start_date | date | Start date |
| end_date | date | End date |
| term_months | integer | Subscription term |
| amount_paid_inr | integer | monthly fee x term_months |
| status | text | Outcome or lifecycle state |

## fact_sessions (100,000 rows)

| Column | Type | Meaning |
|---|---|---|
| session_id | text | App session; blank on transactions with no tracked session |
| user_id | text | User id |
| device_id | text | Device profile (not a physical device) |
| date_key | integer | YYYYMMDD, joins dim_date |
| session_start_ts | timestamp | Session start ts |
| session_end_ts | timestamp | Session end ts |
| duration_seconds | integer | Duration seconds |
| traffic_source | text | Traffic source |

## fact_transactions (250,000 rows)

| Column | Type | Meaning |
|---|---|---|
| transaction_id | text | Payment attempt; in events, set on payment events only |
| transaction_ts | timestamp | Transaction ts |
| date_key | integer | YYYYMMDD, joins dim_date |
| sender_user_id | text | Sender user id |
| receiver_user_id | text | Recipient (P2P only) |
| merchant_id | text | Merchant (P2M in transactions) |
| transaction_type | text | Transaction type |
| payment_method_id | text | Payment method id |
| sender_bank_id | text | Payer's bank |
| receiver_bank_id | text | Recipient's or merchant's bank |
| device_id | text | Device profile (not a physical device) |
| city_id | text | City (user's home city on transactions) |
| session_id | text | App session; blank on transactions with no tracked session |
| amount_inr | decimal | Payment amount, INR |
| status | text | Outcome or lifecycle state |
| failure_reason | text | Filled only when a payment failed |
