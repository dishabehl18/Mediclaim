import logging
import numpy as np, pandas as pd
from config import settings as S
from src import security
log = logging.getLogger("mediclaim")

def generate(n=3000, seed=42):
    """Synthetic claims with labelled injected anomalies (column `injected`)."""
    r = np.random.default_rng(seed)
    price = {"99213":130,"99214":190,"93000":60,"80053":45,"71046":110,"45378":900,"27447":14000}
    specs = ["Primary Care","Cardiology","Radiology","Orthopedics","Gastroenterology"]
    prov = r.integers(0, 40, n)
    code = r.choice(list(price), n)
    billed = np.array([price[c] for c in code]) * r.lognormal(0, .2, n)
    allowed = billed * r.uniform(.65, .85, n)
    status = r.choice(["Approved","Rejected","Pending"], n, p=[.86,.09,.05])
    service = pd.Timestamp("2025-01-01") + pd.to_timedelta(r.integers(0, 365, n), "D")
    df = pd.DataFrame(dict(claim_id=[f"C{i:06d}" for i in range(n)],
        patient_id=[f"SYN-P{i:04d}" for i in r.integers(0, 800, n)],
        provider_id=[f"PRV{i:03d}" for i in prov], submission_date=service + pd.to_timedelta(r.integers(1, 30, n), "D"),
        service_date=service, procedure_code=code, diagnosis_code=r.choice(["I10","E11.9","M17.11","R07.9","Z00.00"], n),
        billed_amount=billed, allowed_amount=allowed, paid_amount=np.where(status=="Approved", allowed*.9, 0),
        claim_status=status, insurance_type=r.choice(["Medicare","Medicaid","Commercial"], n),
        provider_specialty=[specs[i % 5] for i in prov], injected="none"))
    idx = r.choice(n, 150, replace=False)
    hi, over, miss = idx[:60], idx[60:120], idx[120:]
    df.loc[hi, "billed_amount"] *= r.uniform(2, 5, 60); df.loc[hi, "injected"] = "inflated_bill"
    df.loc[over, "claim_status"] = "Approved"
    df.loc[over, "paid_amount"] = df.loc[over, "allowed_amount"] * r.uniform(1.3, 2, 60)
    df.loc[over, "injected"] = "overpayment"
    df.loc[miss, "procedure_code"] = None; df.loc[miss, "injected"] = "missing_code"
    pool = df[(df.injected=="none") & (df.claim_status=="Approved")]
    exact = pool.sample(30, random_state=seed).assign(injected="exact_duplicate")
    resub = pool.drop(exact.index).sample(30, random_state=seed).assign(injected="resubmission")
    resub["claim_id"] = [f"R{i:06d}" for i in range(30)]
    return pd.concat([df, exact, resub], ignore_index=True).round(2)

def clean(raw):
    """Map and type columns. Unavailable fields stay empty; money is never imputed."""
    df = raw.rename(columns=S.COLUMN_MAP).copy()
    if df.empty or "claim_id" not in df:
        raise ValueError("Dataset is empty or has no claim_id column (see COLUMN_MAP).")
    missing = [c for c in S.COLUMNS if c not in df]
    for c in missing: df[c] = None
    if "injected" not in df: df["injected"] = None
    for c in S.COLUMNS:
        if c.endswith("_amount"): df[c] = pd.to_numeric(df[c], errors="coerce")
        elif c.endswith("_date"): df[c] = pd.to_datetime(df[c], errors="coerce")
        else: df[c] = df[c].astype("string").str.strip().replace("", pd.NA)
    df.attrs["unavailable"] = missing
    log.info("Cleaned %d rows; unavailable: %s", len(df), missing)
    return df.reset_index(drop=True)

def load():
    if S.DATA_PATH:
        return clean(security.read_claims_csv(S.DATA_PATH))
    return clean(generate())

def quality(df):
    return pd.DataFrame({"missing": df[S.COLUMNS].isna().sum(),
                         "missing_pct": (df[S.COLUMNS].isna().mean()*100).round(2)})
