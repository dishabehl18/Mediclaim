import pandas as pd
from config import settings as S
MATCH = ["patient_id","provider_id","procedure_code","service_date"]

def duplicates(df):
    """First occurrence is treated as the original; later ones are flagged."""
    exact = df.duplicated(S.COLUMNS)
    repeat = df.claim_id.duplicated() & df.claim_id.notna() & ~exact
    similar = df.duplicated(MATCH) & df[MATCH].notna().all(axis=1) & ~exact & ~repeat
    out = pd.Series("", index=df.index)
    out[exact] = "Exact copy of an earlier record"
    out[repeat] = "Claim ID submitted again with changes"
    out[similar] = "Same patient, provider, procedure and service date as an earlier claim"
    return out

def validate(df):
    checks = {f"Missing {c}": df[c].isna() for c in S.REQUIRED}
    checks["Procedure code format invalid"] = df.procedure_code.notna() & ~df.procedure_code.str.match(S.CODE_PATTERN, na=False)
    checks["Negative amount"] = (df[["billed_amount","allowed_amount","paid_amount"]] < 0).any(axis=1)
    checks["Allowed exceeds billed"] = df.allowed_amount > df.billed_amount + .01
    checks["Paid exceeds allowed"] = df.paid_amount > df.allowed_amount + .01
    checks["Rejected claim has payment"] = df.claim_status.eq("Rejected").fillna(False) & (df.paid_amount > 0)
    checks["Submitted before service"] = df.submission_date < df.service_date
    out = pd.Series("", index=df.index)
    for name, mask in checks.items():
        out[mask.fillna(False).astype(bool)] += name + "; "
    return out.str.rstrip("; ")
