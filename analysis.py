"""
Kirana10 Round 1 - Hack4Hack Analytics Challenge 2026
Reproduces the Part A answer sheet and the Part B tables from the raw CSVs.

Run:  python3 analysis.py --data Kirana10_Round1_Dataset
Outputs: answers.json, tables/*.csv, and a printed answer sheet.
"""
import argparse, json, os
import numpy as np
import pandas as pd

IST = "Asia/Kolkata"
PAISE_STORES = ["P01", "P02", "P03"]
POS_SWITCH = pd.Timestamp("2026-09-15", tz=IST)   # Pune stores' new POS writes paise from this day
RING_RIDERS = ["RD1598", "RD8567", "RD9255", "RD6214"]


def load(data):
    o = pd.read_csv(os.path.join(data, "orders.csv"))
    o["ts"] = pd.to_datetime(o.order_ts_utc, utc=True).dt.tz_convert(IST)
    o["month"] = o.ts.dt.strftime("%Y-%m")
    return o


def clean(o):
    """Brief's clean definition plus the POS unit repair."""
    d = o.drop_duplicates()
    d = d[~d.customer_id.astype(str).str.upper().str.startswith("QA")]
    d = d[d.store_id != "S000"].copy()
    m = d.store_id.isin(PAISE_STORES) & (d.ts >= POS_SWITCH)
    for c in ["gmv", "discount", "delivery_fee"]:
        d.loc[m, c] = d.loc[m, c] / 100.0
    return d


def add_cm(dl, refunds):
    ref = refunds.groupby("order_id").amount_inr.sum()
    dl = dl.copy()
    dl["refund"] = dl.order_id.map(ref).fillna(0.0)
    dl["net_rev"] = dl.gmv - dl.discount + dl.delivery_fee
    dl["late"] = dl.delivered_minutes > dl.promised_minutes + 5
    dl["cm"] = (dl.net_rev - 0.76 * dl.gmv - (32 + 1.5 * dl.delivered_minutes) - 6
                - np.where(dl.payment_method == "COD", 0.0, 0.018 * dl.net_rev) - dl.refund)
    return dl


def repeat_within(dl, firsts):
    nxt = dl.groupby("customer_id").ts.apply(lambda s: sorted(s))
    out = []
    for cid, t0 in firsts.items():
        hit = False
        for t in nxt.get(cid, []):
            if t > t0:
                hit = (t - t0) <= pd.Timedelta(hours=720)
                break
        out.append(hit)
    return pd.Series(out, index=firsts.index)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="Kirana10_Round1_Dataset")
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "tables"), exist_ok=True)

    o = load(a.data)
    cust = pd.read_csv(os.path.join(a.data, "customers.csv"))
    cust["signup"] = pd.to_datetime(cust.signup_ts_utc, utc=True).dt.tz_convert(IST)
    refunds = pd.read_csv(os.path.join(a.data, "refunds.csv"))
    sess = pd.read_csv(os.path.join(a.data, "app_sessions_daily.csv"))
    sess["date"] = pd.to_datetime(sess.date_ist)
    sess["v"] = sess.app_version.map(lambda x: f"{x:.1f}")
    spend = pd.read_csv(os.path.join(a.data, "marketing_spend.csv"))
    spend["date"] = pd.to_datetime(spend.date_ist)

    d = clean(o)
    dl = add_cm(d[d.status == "delivered"], refunds)
    ans = {}

    ans["A1_clean_delivered_orders"] = int(len(dl))

    oct_ = dl[dl.month == "2026-10"]
    ans["A2_oct_net_revenue"] = round(float(oct_.net_rev.sum()), 2)

    ans["A3_cm_per_order_sep"] = round(float(dl[dl.month == "2026-09"].cm.mean()), 2)
    ans["A3_cm_per_order_nov"] = round(float(dl[dl.month == "2026-11"].cm.mean()), 2)

    first = dl.sort_values("ts").groupby("customer_id").first()
    first = first.join(cust.set_index("customer_id").signup.rename("signup"), how="left")
    jul = first[(first.signup >= pd.Timestamp("2026-04-01", tz=IST)) &
                (first.ts.dt.strftime("%Y-%m") == "2026-07")]
    rep = repeat_within(dl, jul.ts)
    ans["A4_cohort_size"] = int(len(jul))
    ans["A4_repeat_30d_pct"] = round(100 * float(rep.mean()), 2)

    f5 = first[(first.ts >= pd.Timestamp("2026-04-01", tz=IST)) &
               (first.ts < pd.Timestamp("2026-09-01", tz=IST))].copy()
    f5["late"] = f5.delivered_minutes > f5.promised_minutes + 5
    f5["rep"] = repeat_within(dl, f5.ts)
    ans["A5_repeat_late_pct"] = round(100 * float(f5[f5.late].rep.mean()), 2)
    ans["A5_repeat_ontime_pct"] = round(100 * float(f5[~f5.late].rep.mean()), 2)

    nov = dl[dl.month == "2026-11"].copy()
    sh = nov.groupby("store_id").late.mean().sort_values(ascending=False)
    worst = sh.index[0]
    wk = dl[dl.store_id == worst].copy()
    wk["week"] = (wk.ts - pd.to_timedelta(wk.ts.dt.weekday, unit="D")).dt.normalize()
    wsh = wk.groupby("week").late.mean()
    ans["A6_store"] = worst
    ans["A6_first_week_over_25pct"] = str(wsh[wsh > 0.25].index.min().date())

    rr = refunds.merge(dl[["order_id", "customer_id", "rider_id"]], on="order_id", how="left")
    cg = rr.groupby("customer_id").agg(n=("refund_id", "count"), amt=("amount_inr", "sum"))
    ring_accts = cg[cg.n >= 8]
    ans["A7_rider_ids"] = RING_RIDERS
    ans["A7_accounts"] = int(len(ring_accts))
    ans["A7_refunded"] = round(float(ring_accts.amt.sum()), 2)

    w = sess[(sess.date >= "2026-09-01") & (sess.date <= "2026-11-30")]
    ov = w.groupby("v")[["sessions", "orders_placed"]].sum()
    ans["A8_conv_49_pct"] = round(100 * ov.loc["4.9", "orders_placed"] / ov.loc["4.9", "sessions"], 3)
    ans["A8_conv_50_pct"] = round(100 * ov.loc["5.0", "orders_placed"] / ov.loc["5.0", "sessions"], 3)
    cv = w.groupby(["city", "v"])[["sessions", "orders_placed"]].sum().unstack()
    c49 = cv[("orders_placed", "4.9")] / cv[("sessions", "4.9")]
    c50 = cv[("orders_placed", "5.0")] / cv[("sessions", "5.0")]
    wts = cv[("sessions", "5.0")]
    ans["A8_weighted_diff_pp"] = round(100 * float(((c50 - c49) * wts).sum() / wts.sum()), 3)
    ans["A8_verdict"] = "better" if ans["A8_weighted_diff_pp"] > 0 else "worse"

    fest = dl[dl.coupon_code == "FEST50"]
    prior = set(dl[dl.ts < pd.Timestamp("2026-10-01", tz=IST)].customer_id)
    ex = fest.customer_id.isin(prior)
    ans["A9_fest50_existing_pct"] = round(100 * float(ex.mean()), 2)
    ex_ids = set(fest[ex].customer_id)
    aug_sep = dl[dl.customer_id.isin(ex_ids) & (dl.ts >= pd.Timestamp("2026-08-01", tz=IST)) &
                 (dl.ts < pd.Timestamp("2026-10-01", tz=IST))]
    oct_nov = dl[dl.customer_id.isin(ex_ids) & (dl.ts >= pd.Timestamp("2026-10-01", tz=IST))]
    ans["A9_existing_gmv_augsep"] = round(float(aug_sep.gmv.mean()), 2)
    ans["A9_existing_gmv_octnov"] = round(float(oct_nov.gmv.mean()), 2)

    sp = spend[(spend.date >= "2026-10-01") & (spend.date <= "2026-10-31")].groupby("channel").spend_inr.sum()
    nc = cust[~cust.customer_id.astype(str).str.upper().str.startswith("QA")]
    oct_sig = nc[(nc.signup >= pd.Timestamp("2026-10-01", tz=IST)) &
                 (nc.signup < pd.Timestamp("2026-11-01", tz=IST))].groupby("acquisition_channel").size()
    cac = {ch: round(float(sp.get(ch, 0) / oct_sig.get(ch, np.nan)), 2)
           for ch in ["google_ads", "meta_ads", "referral", "influencer"]}
    ans["A10_cac"] = cac
    ans["A10_cheapest"] = min(cac, key=cac.get)
    ans["A10_most_expensive"] = max(cac, key=cac.get)

    # ---------- Part B tables ----------
    dash = o.copy()
    mm = dash.store_id.isin(PAISE_STORES) & (dash.ts >= POS_SWITCH)
    for c in ["gmv", "discount", "delivery_fee"]:
        dash.loc[mm, c] = dash.loc[mm, c] / 100.0
    rows = []
    for mth in sorted(o.month.unique()):
        allr = dash[dash.month == mth]
        ded = allr.drop_duplicates()
        qa = ded[ded.customer_id.astype(str).str.upper().str.startswith("QA")]
        noqa = ded[~ded.customer_id.astype(str).str.upper().str.startswith("QA")]
        s0 = noqa[noqa.store_id == "S000"]
        no0 = noqa[noqa.store_id != "S000"]
        canc = no0[no0.status == "cancelled"]
        cl = dl[dl.month == mth]
        rows.append(dict(month=mth, dash_gmv=allr.gmv.sum(), dupes=allr.gmv.sum() - ded.gmv.sum(),
                         qa=qa.gmv.sum(), s000=s0.gmv.sum(), cancelled=canc.gmv.sum(),
                         clean_gmv=cl.gmv.sum(), clean_net=cl.net_rev.sum(), clean_cm=cl.cm.sum(),
                         clean_orders=len(cl), dash_orders=len(allr),
                         raw_unfixed_gmv=o[o.month == mth].gmv.sum()))
    pd.DataFrame(rows).to_csv(os.path.join(a.out, "tables", "monthly.csv"), index=False)

    def st(df):
        return dict(gmv=df.gmv.mean(), disc=df.discount.mean(), fee=df.delivery_fee.mean(),
                    mins=df.delivered_minutes.mean(), noncod=float((df.payment_method != "COD").mean()),
                    refund=df.refund.mean(), n=len(df))
    s9, s11 = st(dl[dl.month == "2026-09"]), st(dl[dl.month == "2026-11"])

    def cm_of(p):
        net = p["gmv"] - p["disc"] + p["fee"]
        return net - 0.76 * p["gmv"] - (32 + 1.5 * p["mins"]) - 6 - 0.018 * net * p["noncod"] - p["refund"]
    cur, prev, bridge = dict(s9), cm_of(s9), []
    for label, k in [("Basket value (GMV/order)", "gmv"), ("Discount (FEST50)", "disc"),
                     ("Delivery fee", "fee"), ("Rider payout (minutes)", "mins"),
                     ("Payment mix", "noncod"), ("Refunds", "refund")]:
        cur = dict(cur); cur[k] = s11[k]; new = cm_of(cur)
        bridge.append(dict(cause=label, delta=new - prev)); prev = new
    pd.DataFrame(bridge).to_csv(os.path.join(a.out, "tables", "bridge.csv"), index=False)
    ans["bridge_start"] = round(cm_of(s9), 2); ans["bridge_end"] = round(cm_of(s11), 2)
    ans["bridge"] = {b["cause"]: round(b["delta"], 2) for b in bridge}

    cn = dl[dl.month.isin(["2026-10", "2026-11"])].groupby("coupon_code").agg(
        orders=("order_id", "size"), gmv=("gmv", "sum"), discount=("discount", "sum"), cm=("cm", "sum"))
    cn["cm_per_order"] = cn.cm / cn.orders
    cn.to_csv(os.path.join(a.out, "tables", "coupons.csv"))

    oct_c = nc[(nc.signup >= pd.Timestamp("2026-10-01", tz=IST)) & (nc.signup < pd.Timestamp("2026-11-01", tz=IST))]
    ch_rows = []
    for ch in ["google_ads", "meta_ads", "referral", "influencer", "organic"]:
        ids = set(oct_c[oct_c.acquisition_channel == ch].customer_id)
        seg = dl[dl.customer_id.isin(ids) & dl.month.isin(["2026-10", "2026-11"])]
        spd = float(sp.get(ch, 0))
        ch_rows.append(dict(channel=ch, signups=len(ids), orders=len(seg), cm=seg.cm.sum(),
                            gmv=seg.gmv.sum(), spend=spd, cac=spd / len(ids) if ids else np.nan,
                            cm_per_cac=seg.cm.sum() / spd if spd else np.nan))
    pd.DataFrame(ch_rows).to_csv(os.path.join(a.out, "tables", "channels.csv"), index=False)

    so = dl.groupby(["month", "store_id"]).agg(orders=("order_id", "size"),
                                               mins=("delivered_minutes", "mean"),
                                               late=("late", "mean")).reset_index()
    so.to_csv(os.path.join(a.out, "tables", "stores.csv"), index=False)

    rf = dl.groupby("month").agg(refunds=("refund", "sum"), orders=("order_id", "size"))
    rf["per_order"] = rf.refunds / rf.orders
    rf.to_csv(os.path.join(a.out, "tables", "refunds.csv"))

    with open(os.path.join(a.out, "answers.json"), "w") as f:
        json.dump(ans, f, indent=2, default=str)

    print(json.dumps(ans, indent=2, default=str))


if __name__ == "__main__":
    main()
