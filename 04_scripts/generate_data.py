"""Generates a SYNTHETIC Paytm-inspired fintech dataset. Run from anywhere; seed is fixed."""
from pathlib import Path
import numpy as np, pandas as pd

rng = np.random.default_rng(20261217)
ROOT = Path(__file__).resolve().parents[1]
DIM, FACT = ROOT/"01_data_csv"/"dim_tables", ROOT/"01_data_csv"/"fact_tables"
DIM.mkdir(parents=True, exist_ok=True); FACT.mkdir(parents=True, exist_ok=True)
START, ASOF = pd.Timestamp("2024-01-01"), pd.Timestamp("2026-11-30")
NU, NM, NT, NS, NC, NSUB = 50000, 5000, 250000, 100000, 20000, 6000
DAY = 86400

def pick(vals, p, n):
    p = np.array(p, float)
    return rng.choice(vals, n, p=p/p.sum())
def ids(prefix, n, w=6):
    return np.array([f"{prefix}{i:0{w}d}" for i in range(1, n+1)])
def dkey(ts):
    ts = pd.DatetimeIndex(ts)
    return ts.year*10000 + ts.month*100 + ts.day

# ---------- dimensions ----------
d = pd.date_range(START, "2026-12-31")
dim_date = pd.DataFrame({"date_key": dkey(d), "full_date": d.date, "year": d.year, "quarter": d.quarter,
    "month": d.month, "month_name": d.month_name(), "iso_week": d.isocalendar().week.values,
    "day_name": d.day_name(), "is_weekend": (d.dayofweek >= 5).astype(int),
    "is_festive_season": d.month.isin([10, 11]).astype(int)})

cities = [("Mumbai","Maharashtra","West",1,12),("Delhi","Delhi","North",1,12),("Bengaluru","Karnataka","South",1,11),
 ("Hyderabad","Telangana","South",1,8),("Chennai","Tamil Nadu","South",1,7),("Kolkata","West Bengal","East",1,7),
 ("Pune","Maharashtra","West",1,6),("Ahmedabad","Gujarat","West",1,5),("Jaipur","Rajasthan","North",2,5),
 ("Lucknow","Uttar Pradesh","North",2,5),("Patna","Bihar","East",2,4),("Indore","Madhya Pradesh","Central",2,4),
 ("Bhopal","Madhya Pradesh","Central",2,3),("Kochi","Kerala","South",2,3),("Chandigarh","Chandigarh","North",2,2),
 ("Nagpur","Maharashtra","West",2,3),("Surat","Gujarat","West",2,3),("Guwahati","Assam","East",3,2),
 ("Ranchi","Jharkhand","East",3,2),("Muzaffarpur","Bihar","East",3,1)]
cw = [c[4] for c in cities]
dim_city = pd.DataFrame([c[:4] for c in cities], columns=["city_name","state","region","city_tier"])
dim_city.insert(0, "city_id", ids("CT", len(cities), 3))

methods = [("PM01","UPI","UPI"),("PM02","Wallet","Wallet"),("PM03","Debit Card","Card"),("PM04","Credit Card","Card")]
dim_pm = pd.DataFrame(methods, columns=["payment_method_id","method_name","method_group"])

banks = ["Aravali","Ganga","Deccan","Konkan","Himadri","Narmada","Sahyadri","Coromandel","Vindhya","Kaveri"]
dim_bank = pd.DataFrame({"bank_id": ids("BK", 10, 3), "bank_name": [b+" Bank (fictional)" for b in banks],
    "bank_type": ["Public","Public","Private","Private","Private","Public","Private","Public","Small Finance","Payments Bank"]})
bank_w = [18,14,16,13,10,9,8,6,3,3]
bank_extra = np.array([.012,.015,0,-.004,.002,.020,.001,.010,.025,.006])

devs = [("Android","Mobile",v) for v in ["11","12","13","14","15"]] + [("iOS","Mobile",v) for v in ["16","17","18"]] + [("Android","Tablet","14"),("Web","Desktop","Browser")]
dim_dev = pd.DataFrame(devs, columns=["os_name","device_type","os_version"])
dim_dev.insert(0, "device_id", ids("DV", len(devs), 3))
dev_w = [7,11,18,27,13,4,7,8,2,3]

dim_plan = pd.DataFrame([("SP01","Starter",99,"Payment alerts"),("SP02","Growth",299,"Alerts and analytics"),
    ("SP03","Pro",699,"Analytics and faster settlement"),("SP04","Enterprise",1499,"Multi-store tools")],
    columns=["plan_id","plan_name","monthly_fee_inr","plan_features"])

cats = ["Grocery","Food","Shopping","Fuel","Utilities","Transport","Entertainment","Healthcare","Education"]
cat_w = [22,20,15,9,10,11,5,5,3]
cat_med = dict(zip(cats, [450,320,1200,900,1100,160,500,700,2500]))

offers = []
for i in range(1, 73):
    s = START + pd.DateOffset(months=(i-1)//2)
    e = s + pd.DateOffset(months=1) - pd.Timedelta(days=1)
    offers.append((f"OF{i:03d}", f"Cashback campaign {i}", rng.choice(cats), rng.choice(["PM01","PM02","PM04","ANY"], p=[.3,.25,.15,.3]),
        int(rng.choice([2,5,10])), int(rng.choice([25,50,100])), int(rng.choice([99,199,299])), s.date(), e.date()))
# one broad always-on offer per quarter so every period has eligible payments
for q, s in enumerate(pd.date_range(START, "2026-10-01", freq="QS"), 1):
    offers.append((f"OF{72+q:03d}", f"Quarterly saver {q}", "ANY", "ANY", 2, 30, 199, s.date(), (s+pd.DateOffset(months=3)-pd.Timedelta(days=1)).date()))
dim_offer = pd.DataFrame(offers, columns=["offer_id","offer_name","eligible_category","eligible_payment_method_id",
    "cashback_pct","max_cashback_inr","min_txn_amount_inr","start_date","end_date"])

# users, ordered by signup so "signed up before X" is a simple prefix
early = rng.random(NU) < .20
off = np.where(early, -rng.integers(1, 731, NU), (rng.random(NU)**.75 * (ASOF-START).days).astype(int))
off.sort()
signup = START + pd.to_timedelta(off, unit="D")
uid = ids("U", NU)
u_city = pick(dim_city.city_id, cw, NU); u_bank = pick(dim_bank.bank_id, bank_w, NU); u_dev = pick(dim_dev.device_id, dev_w, NU)
dim_users = pd.DataFrame({"user_id": uid, "signup_date": signup.date,
    "age_group": pick(["18-25","26-35","36-45","46-55","56+"], [30,35,19,10,6], NU),
    "gender": pick(["Male","Female","Other"], [60,39,1], NU), "city_id": u_city, "primary_bank_id": u_bank,
    "primary_device_id": u_dev, "acquisition_channel": pick(["Organic","Referral","Paid Ads","Merchant QR","Partnership"], [38,24,20,13,5], NU),
    "kyc_status": pick(["Full","Minimum","Pending"], [74,20,6], NU)})

onb = np.sort(np.where(rng.random(NM) < .5, -rng.integers(1, 731, NM), rng.integers(0, (ASOF-START).days, NM)))
m_on = START + pd.to_timedelta(onb, unit="D")
mid = ids("M", NM, 5)
m_cat = pick(cats, cat_w, NM); m_city = pick(dim_city.city_id, cw, NM); m_bank = pick(dim_bank.bank_id, bank_w, NM)
dim_merch = pd.DataFrame({"merchant_id": mid, "merchant_name": [f"{c} Merchant {i:05d}" for i, c in enumerate(m_cat, 1)],
    "category": m_cat, "city_id": m_city, "bank_id": m_bank, "onboarding_date": m_on.date,
    "merchant_size": pick(["Small","Medium","Large"], [75,20,5], NM)})

# ---------- user activity model (drives retention) ----------
begin = np.maximum(off, 0)
life = rng.exponential(300, NU) + 1
stop = np.minimum(begin + life, (ASOF-START).days + 1)
span = np.maximum(stop - begin, 1)
weight = rng.lognormal(0, .9, NU) * span**.7

hour_w = np.array([1,.6,.4,.3,.3,.6,1.5,3,5,6,6.5,7,7.5,7,6,6,6.5,7.5,8.5,9,8,6,4,2], float)
def activity(n):
    """Sample (user index, timestamp) pairs with festive and weekend uplift."""
    k = int(n*3.5)
    u = rng.choice(NU, k, p=weight/weight.sum())
    day = (begin[u] + rng.random(k)*span[u]).astype(int)
    dt = START + pd.to_timedelta(day, unit="D")
    acc = np.where(dt.month.isin([10,11]), 1.0, .80) * np.where(dt.dayofweek >= 5, 1.0, .90) * (.30 + .70*day/(ASOF-START).days)   # platform growth
    keep = np.flatnonzero(rng.random(k) < acc)[:n]
    assert len(keep) == n
    sec = pick(np.arange(24), hour_w, n)*3600 + rng.integers(0, 3600, n)
    return u[keep], pd.DatetimeIndex(dt[keep] + pd.to_timedelta(sec, unit="s"))

# ---------- transactions ----------
u, ts = activity(NT)
o = np.argsort(ts.values, kind="stable"); u, ts = u[o], ts[o]
dayno = (ts.normalize() - START).days.values
p2m = rng.random(NT) < np.where(ts.year == 2024, .54, np.where(ts.year == 2025, .59, .63))
method = np.where(p2m, pick(["PM01","PM02","PM03","PM04"], [68,14,10,8], NT), pick(["PM01","PM02"], [92,8], NT))

n_u = np.searchsorted(off, dayno, side="right")
rcv = (rng.random(NT)*n_u).astype(int)
rcv = np.where(rcv == u, (rcv+1) % n_u, rcv)
n_m = np.searchsorted(onb, dayno, side="right")
mer = (rng.random(NT)**1.6 * n_m).astype(int)

amt = np.where(p2m, 0, rng.lognormal(np.log(700), 1.2, NT))
med = np.array([cat_med[c] for c in m_cat[mer]])
amt = np.where(p2m, med*rng.lognormal(0, .8, NT), amt)
amt = np.clip(amt, 10, 100000).round(2)

s_bank = u_bank[u]
r_bank = np.where(p2m, m_bank[mer], u_bank[rcv])
bidx = np.array([int(b[2:])-1 for b in s_bank])
base = pd.Series(method).map({"PM01":.050,"PM02":.022,"PM03":.085,"PM04":.060}).values
pf = base + bank_extra[bidx] - (ts.year.values-2024)*.006 + np.where(ts.hour.isin([19,20,21]), .012, 0) + np.where(amt > 10000, .025, 0)
r = rng.random(NT)
status = np.where(r < pf, "Failed", np.where(r < pf+.008, "Pending", "Success"))
reason = np.full(NT, "", dtype=object)
for m, names, w in [("PM01", ["Bank server unavailable","Incorrect UPI PIN","Insufficient funds","Network timeout","Limit exceeded"], [30,22,25,18,5]),
                    ("PM02", ["Insufficient wallet balance","Network timeout","KYC restriction"], [65,25,10]),
                    ("PM03", ["Incorrect OTP or PIN","Insufficient funds","Bank declined","Network timeout"], [30,30,25,15]),
                    ("PM04", ["Incorrect OTP or PIN","Credit limit exceeded","Bank declined","Network timeout"], [30,20,35,15])]:
    mask = (status == "Failed") & (method == m)
    reason[mask] = pick(names, w, mask.sum())

tid = ids("T", NT, 7)
tx = pd.DataFrame({"transaction_id": tid, "transaction_ts": ts, "date_key": dkey(ts),
    "sender_user_id": uid[u], "receiver_user_id": np.where(p2m, "", uid[rcv]), "merchant_id": np.where(p2m, mid[mer], ""),
    "transaction_type": np.where(p2m, "P2M", "P2P"), "payment_method_id": method,
    "sender_bank_id": s_bank, "receiver_bank_id": r_bank, "device_id": u_dev[u], "city_id": u_city[u],
    "session_id": "", "amount_inr": amt, "status": status, "failure_reason": reason})

# ---------- sessions and events (funnel) ----------
P, B, C = 35000, 40000, 20000     # paid sessions; non-paying sessions reaching payee / amount
linked = np.sort(rng.choice(NT, P, replace=False))
ou, ots = activity(NS-P)
stage = np.zeros(NS-P, int)
perm = rng.permutation(NS-P); stage[perm[:B]] = 1; stage[perm[:C]] = 2
su = np.concatenate([u[linked], ou])
lead = rng.integers(25, 180, P)
sstart = pd.DatetimeIndex(np.concatenate([(ts[linked]-pd.to_timedelta(lead, unit="s")).values, ots.values]))
# a lead time can cross midnight into 2023; keep sessions inside the window
sstart = pd.DatetimeIndex(np.where(sstart < START, START, sstart))
txidx = np.concatenate([linked, np.full(NS-P, -1)])
stg = np.concatenate([np.full(P, 3), stage])
so = np.argsort(sstart.values, kind="stable")
su, sstart, txidx, stg = su[so], sstart[so], txidx[so], stg[so]
sid = ids("S", NS, 7)
has = txidx >= 0
col = tx.columns.get_loc("session_id")
tx.iloc[txidx[has], col] = sid[has]

frames = []
def add(mask, order, name, times):
    frames.append(pd.DataFrame({"s": np.flatnonzero(mask), "o": order, "event_name": name, "event_ts": times}))
every = np.ones(NS, bool)
add(every, 1, "app_open", sstart)
t2 = sstart + pd.to_timedelta(rng.integers(4, 12, NS), unit="s")
add(stg >= 1, 2, "payee_selected", t2[stg >= 1])
t3 = t2 + pd.to_timedelta(rng.integers(4, 12, NS), unit="s")
add(stg >= 2, 3, "amount_entered", t3[stg >= 2])
pts = pd.DatetimeIndex(ts[txidx[has]])
add(has, 4, "payment_initiated", pts)
done = pts + pd.to_timedelta(rng.integers(2, 9, P), unit="s")
st = status[txidx[has]]
add(has, 5, np.where(st == "Success", "payment_success", np.where(st == "Failed", "payment_failed", "payment_pending")), done)
ev = pd.concat(frames).sort_values(["s","o"])
last = ev.groupby("s").event_ts.max()
send = pd.DatetimeIndex(last.values) + pd.to_timedelta(rng.integers(3, 90, NS), unit="s")
send = pd.DatetimeIndex(np.minimum(send.values, (ASOF + pd.Timedelta(seconds=DAY-1)).to_datetime64()))
ses = pd.DataFrame({"session_id": sid, "user_id": uid[su], "device_id": u_dev[su], "date_key": dkey(sstart),
    "session_start_ts": sstart, "session_end_ts": send,
    "duration_seconds": ((send-sstart).total_seconds()).astype(int),
    "traffic_source": pick(["Direct","Push Notification","Deep Link","QR Scan"], [55,22,8,15], NS)})
s_i = ev.s.values
events = pd.DataFrame({"event_id": ids("E", len(ev), 7), "session_id": sid[s_i], "user_id": uid[su][s_i],
    "event_name": ev.event_name.values, "event_ts": ev.event_ts.values, "date_key": dkey(ev.event_ts),
    "transaction_id": np.where((ev.o.values >= 4), tid[np.maximum(txidx[s_i], 0)], "")})

# ---------- cashback ----------
ok = tx[(tx.status == "Success") & (tx.transaction_type == "P2M")].copy()
ok["category"] = m_cat[mer[ok.index]]
ok["day"] = ok.transaction_ts.dt.normalize()
cand = []
for off_ in dim_offer.itertuples():
    m = ok.day.between(pd.Timestamp(off_.start_date), pd.Timestamp(off_.end_date)) & (ok.amount_inr >= off_.min_txn_amount_inr)
    if off_.eligible_category != "ANY": m &= ok.category == off_.eligible_category
    if off_.eligible_payment_method_id != "ANY": m &= ok.payment_method_id == off_.eligible_payment_method_id
    c = ok.loc[m, ["transaction_id","transaction_ts","sender_user_id","merchant_id","amount_inr"]].copy()
    c["offer_id"] = off_.offer_id
    c["cashback_amount_inr"] = np.minimum(c.amount_inr*off_.cashback_pct/100, off_.max_cashback_inr).round(2)
    cand.append(c)
cand = pd.concat(cand).sample(frac=1, random_state=7).drop_duplicates("transaction_id").head(NC).sort_values("transaction_ts")
cb = pd.DataFrame({"redemption_id": ids("CB", len(cand), 6), "transaction_id": cand.transaction_id.values,
    "user_id": cand.sender_user_id.values, "merchant_id": cand.merchant_id.values, "offer_id": cand.offer_id.values,
    "redemption_ts": cand.transaction_ts.values + np.timedelta64(5, "s"), "date_key": dkey(cand.transaction_ts + pd.Timedelta(seconds=5)),
    "cashback_amount_inr": cand.cashback_amount_inr.values})

# ---------- merchant subscriptions (no overlapping periods) ----------
rows = []
end_off = (ASOF-START).days
for i in rng.permutation(NM):
    cur = max(int(onb[i]), 0) + int(rng.integers(0, 90))
    plan = int(rng.choice(4, p=[.5,.3,.15,.05]))
    while cur <= end_off and len(rows) < NSUB:
        length = int(rng.choice([1,3,6,12], p=[.25,.35,.25,.15]))
        s = START + pd.Timedelta(days=cur); e = s + pd.DateOffset(months=length) - pd.Timedelta(days=1)
        again = e < ASOF and rng.random() < .55
        state = "Active" if e >= ASOF else ("Renewed" if again else "Churned")
        rows.append((mid[i], f"SP{plan+1:02d}", s.date(), e.date(), length, int(dim_plan.monthly_fee_inr[plan])*length, state))
        if not again: break
        cur = (e-START).days + 1
        if rng.random() < .15: plan = min(plan+1, 3)
    if len(rows) >= NSUB: break
sub = pd.DataFrame(rows, columns=["merchant_id","plan_id","start_date","end_date","term_months","amount_paid_inr","status"])
sub = sub.sort_values("start_date").reset_index(drop=True)
sub.insert(0, "subscription_id", ids("SUB", len(sub), 6))
# a term not yet followed by its renewal (cap reached) counts as churned
latest = sub.groupby("merchant_id").start_date.transform("max")
sub.loc[(sub.status == "Renewed") & (sub.start_date == latest), "status"] = "Churned"

dims = {"dim_users":(dim_users,"user_id"),"dim_merchants":(dim_merch,"merchant_id"),"dim_date":(dim_date,"date_key"),
 "dim_city":(dim_city,"city_id"),"dim_payment_method":(dim_pm,"payment_method_id"),"dim_bank":(dim_bank,"bank_id"),
 "dim_offer":(dim_offer,"offer_id"),"dim_device":(dim_dev,"device_id"),"dim_subscription_plan":(dim_plan,"plan_id")}
facts = {"fact_transactions":(tx,"transaction_id"),"fact_sessions":(ses,"session_id"),"fact_app_events":(events,"event_id"),
 "fact_cashback_redemptions":(cb,"redemption_id"),"fact_merchant_subscriptions":(sub,"subscription_id")}
for folder, group in [(DIM, dims), (FACT, facts)]:
    for name, (df, _) in group.items():
        df.to_csv(folder/f"{name}.csv", index=False, date_format="%Y-%m-%d %H:%M:%S")
