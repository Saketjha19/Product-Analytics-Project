import pandas as pd, pathlib
desc = {"session_id":"App session; blank on transactions with no tracked session","receiver_user_id":"Recipient (P2P only)",
"merchant_id":"Merchant (P2M in transactions)","sender_bank_id":"Payer's bank","receiver_bank_id":"Recipient's or merchant's bank",
"amount_inr":"Payment amount, INR","status":"Outcome or lifecycle state","failure_reason":"Filled only when a payment failed",
"transaction_id":"Payment attempt; in events, set on payment events only","cashback_amount_inr":"min(amount x cashback_pct, cap), INR",
"date_key":"YYYYMMDD, joins dim_date","city_id":"City (user's home city on transactions)","device_id":"Device profile (not a physical device)",
"signup_date":"Registration date","onboarding_date":"Merchant joining date","eligible_category":"Merchant category or ANY",
"eligible_payment_method_id":"Payment method or ANY","amount_paid_inr":"monthly fee x term_months","term_months":"Subscription term",
"event_name":"app_open > payee_selected > amount_entered > payment_initiated > success/failed/pending"}
out = ["# Data dictionary", "", "All data is synthetic. Blank cells mean not applicable."]
for f in sorted(pathlib.Path("01_data_csv").glob("*/*.csv")):
    df = pd.read_csv(f)
    out += ["", f"## {f.stem} ({len(df):,} rows)", "", "| Column | Type | Meaning |", "|---|---|---|"]
    for c in df.columns:
        kind = "decimal" if df[c].dtype.kind=="f" else "integer" if df[c].dtype.kind=="i" else "timestamp" if c.endswith("_ts") else "date" if c.endswith("date") else "text"
        out.append(f"| {c} | {kind} | {desc.get(c, c.replace('_',' ').capitalize())} |")
pathlib.Path("06_documentation/data_dictionary.md").write_text("\n".join(out)+"\n")
