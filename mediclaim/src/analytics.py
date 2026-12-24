import numpy as np, pandas as pd
from src import rules, anomaly

def analyse(df):
    res = df.join(anomaly.detect(df))
    res["duplicate_reason"] = rules.duplicates(df)
    res["rule_reason"] = rules.validate(df)
    dup = res.duplicate_reason.ne("")
    paid = res.paid_amount.fillna(0).clip(lower=0)
    excess = (res.paid_amount - res.allowed_amount).clip(lower=0).fillna(0)
    res["exposure"] = np.where(dup, paid, excess).round(2)  # one amount per row, no double count
    signals = res[["iqr_flag","z_flag","iso_flag"]].sum(axis=1)
    res["priority"] = np.select([(res.exposure > 0) | dup | (signals >= 2), (signals == 1) | res.rule_reason.ne("")],
                                ["High","Medium"], "Low")
    stat = np.where(res.iqr_flag | res.z_flag, "Billed amount is a statistical outlier for this procedure", "")
    res["explanation"] = ["; ".join(x for x in row if x) for row in
                          zip(res.duplicate_reason, res.rule_reason, stat, res.ml_reason)]
    return res

def kpis(r):
    return {"Claims": len(r), "Billed": r.billed_amount.sum(), "Paid": r.paid_amount.sum(),
            "Average billed": r.billed_amount.mean(), "Approved": int(r.claim_status.eq("Approved").sum()),
            "Rejected": int(r.claim_status.eq("Rejected").sum())}

def monthly(r):
    d = r.dropna(subset=["service_date"])
    return d.groupby(d.service_date.dt.strftime("%Y-%m").rename("month"))[["billed_amount","paid_amount"]].sum().reset_index()

def providers(r):
    """Compare each provider with the median of its specialty peers."""
    d = r.assign(spec=r.provider_specialty.fillna("Unknown"), rejected=r.claim_status.eq("Rejected").fillna(False).astype(float),
                 flagged=r.priority.eq("High").astype(float))
    p = d.groupby(["provider_id","spec"]).agg(claims=("claim_id","size"), avg_billed=("billed_amount","mean"),
        paid=("paid_amount","sum"), rejection_rate=("rejected","mean"), high_priority_rate=("flagged","mean"),
        exposure=("exposure","sum")).reset_index()
    p["avg_vs_peers"] = p.avg_billed / p.groupby("spec").avg_billed.transform("median")
    return p.sort_values("exposure", ascending=False)

def report(r):
    cols = ["claim_id","patient_id","provider_id","service_date","billed_amount","paid_amount","priority","exposure","explanation"]
    return r[r.priority != "Low"].sort_values(["exposure","iso_score"], ascending=False)[cols]
