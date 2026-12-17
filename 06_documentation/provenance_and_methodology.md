# Provenance and methodology

**All data is synthetic.** It is not Paytm data, customer data or real-world observation. Bank and merchant names are fictional; city names are real.

## Sources
- Schema/domain reference only: "UPI Transactions 2024 Dataset" (Kaggle, skullagos5246). No rows were copied or sampled from it.
- Generator: `04_scripts/generate_data.py`, seed 20261217. All probabilities are hand-chosen assumptions, not calibrated estimates.

## Window
Facts cover 2024-01-01 to 2026-11-30. `dim_date` runs to 2026-12-31. Compare years on January-November only.

## Main assumptions
- About 20% of users signed up before 2024. User activity is skewed and lifetimes are exponential (mean 300 days), which creates churn.
- Volume grows over time, with uplift in October-November, on weekends and in the evening.
- P2M share rises: 54% (2024), 59% (2025), 63% (2026). P2P uses only UPI or Wallet.
- Failure odds depend on method, bank, year (slow improvement), evening peak and amounts above INR 10,000. About 0.8% are Pending.
- 100,000 sessions, 35,000 of them linked to one payment each. Funnel stages: 100,000 > 75,000 > 55,000 > 35,000 (set by design).
- Cashback is sampled from successful P2M payments that meet an offer's rules.

## Limitations
- Sessions are a sample: most transactions have no session, so define DAU/MAU from transactions and sessions combined, and expect low DAU relative to 50,000 users.
- Offers do not change user behaviour, so cashback lift, ROI or causal retention effects cannot be measured.
- Segments such as age, gender, city and acquisition channel were assigned independently of behaviour; differences between them are mostly noise.
