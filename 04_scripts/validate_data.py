"""Checks keys, relationships, timestamps and business rules on the generated CSVs."""
from pathlib import Path
import pandas as pd
root = Path(__file__).resolve().parents[1]/"01_data_csv"
t = {p.stem: pd.read_csv(p) for p in sorted(root.glob("*/*.csv"))}
results = []
def check(name, ok):
    results.append(ok); print("PASS" if ok else "FAIL", name)

check("14 tables present", len(t) == 14)
pk = dict(dim_users="user_id", dim_merchants="merchant_id", dim_date="date_key", dim_city="city_id",
    dim_payment_method="payment_method_id", dim_bank="bank_id", dim_offer="offer_id", dim_device="device_id",
    dim_subscription_plan="plan_id", fact_transactions="transaction_id", fact_sessions="session_id",
    fact_app_events="event_id", fact_cashback_redemptions="redemption_id", fact_merchant_subscriptions="subscription_id")
for n, k in pk.items(): check(f"PK unique: {n}.{k}", t[n][k].notna().all() and t[n][k].is_unique)

def fk(a, c, b, k): check(f"FK {a}.{c} -> {b}.{k}", t[a][c].dropna().isin(t[b][k]).all())
for a, c, b, k in [("dim_users","city_id","dim_city","city_id"),("dim_users","primary_bank_id","dim_bank","bank_id"),
 ("dim_users","primary_device_id","dim_device","device_id"),("dim_merchants","city_id","dim_city","city_id"),
 ("dim_merchants","bank_id","dim_bank","bank_id")]: fk(a,c,b,k)
for c, b, k in [("sender_user_id","dim_users","user_id"),("receiver_user_id","dim_users","user_id"),("merchant_id","dim_merchants","merchant_id"),
 ("payment_method_id","dim_payment_method","payment_method_id"),("sender_bank_id","dim_bank","bank_id"),("receiver_bank_id","dim_bank","bank_id"),
 ("device_id","dim_device","device_id"),("city_id","dim_city","city_id"),("session_id","fact_sessions","session_id"),("date_key","dim_date","date_key")]:
    fk("fact_transactions",c,b,k)
for a, c, b, k in [("fact_sessions","user_id","dim_users","user_id"),("fact_sessions","device_id","dim_device","device_id"),
 ("fact_sessions","date_key","dim_date","date_key"),("fact_app_events","session_id","fact_sessions","session_id"),
 ("fact_app_events","user_id","dim_users","user_id"),("fact_app_events","date_key","dim_date","date_key"),
 ("fact_app_events","transaction_id","fact_transactions","transaction_id"),
 ("fact_cashback_redemptions","transaction_id","fact_transactions","transaction_id"),("fact_cashback_redemptions","offer_id","dim_offer","offer_id"),
 ("fact_cashback_redemptions","user_id","dim_users","user_id"),("fact_cashback_redemptions","merchant_id","dim_merchants","merchant_id"),
 ("fact_cashback_redemptions","date_key","dim_date","date_key"),("fact_merchant_subscriptions","merchant_id","dim_merchants","merchant_id"),
 ("fact_merchant_subscriptions","plan_id","dim_subscription_plan","plan_id")]: fk(a,c,b,k)

x = t["fact_transactions"]; m = x.transaction_type == "P2M"
check("P2M has merchant, no recipient", x[m].merchant_id.notna().all() and x[m].receiver_user_id.isna().all())
check("P2P has recipient, no merchant", x[~m].receiver_user_id.notna().all() and x[~m].merchant_id.isna().all())
check("no self-transfers", (x.sender_user_id != x.receiver_user_id).all())
check("cards only for P2M", x[~m].payment_method_id.isin(["PM01","PM02"]).all())
check("failure reason only on failed", ((x.status=="Failed") == x.failure_reason.notna()).all())
check("amounts positive", (x.amount_inr > 0).all())
signup = x.sender_user_id.map(t["dim_users"].set_index("user_id").signup_date)
check("sender signed up before paying", (signup <= x.transaction_ts.str[:10]).all())
rs = x.receiver_user_id.map(t["dim_users"].set_index("user_id").signup_date)
check("recipient signed up before receiving", (rs[~m] <= x.transaction_ts[~m].str[:10]).all())
ob = x.merchant_id.map(t["dim_merchants"].set_index("merchant_id").onboarding_date)
check("merchant onboarded before payment", (ob[m] <= x.transaction_ts[m].str[:10]).all())

s = t["fact_sessions"].set_index("session_id"); e = t["fact_app_events"]
check("session end after start", (s.session_end_ts > s.session_start_ts).all())
check("events inside their session", ((e.event_ts >= e.session_id.map(s.session_start_ts)) & (e.event_ts <= e.session_id.map(s.session_end_ts))).all())
check("event user matches session user", (e.user_id == e.session_id.map(s.user_id)).all())
pi = e[e.event_name=="payment_initiated"].merge(x, on="transaction_id", suffixes=("","_t"))
check("payment events match transactions", (pi.event_ts==pi.transaction_ts).all() and (pi.user_id==pi.sender_user_id).all() and (pi.session_id==pi.session_id_t).all())
c = t["fact_cashback_redemptions"].merge(x, on="transaction_id").merge(t["dim_offer"], on="offer_id")
check("one redemption per transaction", t["fact_cashback_redemptions"].transaction_id.is_unique)
check("cashback only on successful P2M", ((c.status=="Success") & (c.transaction_type=="P2M")).all())
check("cashback within offer dates and rules", ((c.transaction_ts.str[:10]>=c.start_date) & (c.transaction_ts.str[:10]<=c.end_date)
      & (c.amount_inr>=c.min_txn_amount_inr) & (c.cashback_amount_inr<=c.max_cashback_inr)).all())
q = t["fact_merchant_subscriptions"].sort_values(["merchant_id","start_date"])
prev = q.groupby("merchant_id").end_date.shift()
check("no overlapping subscriptions", (prev.isna() | (q.start_date > prev)).all())

print(f"\n{sum(results)}/{len(results)} checks passed")
for n, df in t.items(): print(n, len(df))
assert all(results)
