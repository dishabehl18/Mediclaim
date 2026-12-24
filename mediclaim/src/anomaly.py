import numpy as np, pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.metrics import precision_recall_fscore_support, confusion_matrix
from sklearn.preprocessing import RobustScaler
from config import settings as S

def features(df):
    billed = df.billed_amount.clip(lower=0)
    base = billed.replace(0, np.nan)
    group = df.procedure_code.fillna("unknown")
    log_b = np.log1p(billed)
    return pd.DataFrame({"billed_vs_peers": log_b - log_b.groupby(group).transform("median"),
        "allowed_ratio": df.allowed_amount / base, "paid_ratio": df.paid_amount / base})

def detect(df):
    group = df.procedure_code.fillna("unknown")
    g = df.billed_amount.groupby(group)
    q1, q3 = g.transform("quantile", .25), g.transform("quantile", .75)
    out = pd.DataFrame(index=df.index)
    out["iqr_flag"] = df.billed_amount > q3 + S.IQR_K*(q3-q1)
    out["z_flag"] = (df.billed_amount - g.transform("mean")) / g.transform("std") > S.Z_LIMIT
    f = features(df)
    X = RobustScaler().fit_transform(f.fillna(f.median()).fillna(0))
    model = IsolationForest(contamination=S.CONTAMINATION, random_state=42).fit(X)
    out["iso_score"] = -model.score_samples(X)
    out["iso_flag"] = model.predict(X) == -1
    spread = (f.quantile(.75) - f.quantile(.25)).replace(0, np.nan)
    dev = ((f - f.median()) / spread).abs()
    text = {"billed_vs_peers":"billed differs from procedure peers","allowed_ratio":"unusual allowed/billed ratio",
            "paid_ratio":"unusual paid/billed ratio"}
    out["ml_reason"] = [", ".join(text[c] for c in f.columns if row[c] > 1.5) if flag else ""
                        for flag, (_, row) in zip(out.iso_flag, dev.iterrows())]
    return out

def evaluate(res):
    """Score amount anomalies against injected labels. None if there are no labels."""
    r = res[res.injected.notna()]
    r = r[~r.injected.isin(["exact_duplicate","resubmission"])]
    y = r.injected.isin(["inflated_bill","overpayment"])
    if not y.any(): return None
    out = {}
    for name, col in [("IQR","iqr_flag"),("Z-score","z_flag"),("Isolation Forest","iso_flag")]:
        p, rc, f1, _ = precision_recall_fscore_support(y, r[col], average="binary", zero_division=0)
        out[name] = dict(precision=p, recall=rc, f1=f1, confusion=confusion_matrix(y, r[col], labels=[False,True]))
    return out
