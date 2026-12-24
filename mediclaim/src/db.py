import re, sqlite3
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]

def build(res, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.execute("PRAGMA foreign_keys=ON")
    con.executescript((ROOT/"database/schema.sql").read_text())
    d = res.assign(row_id=range(len(res)))
    for c in ["service_date","submission_date"]: d[c] = d[c].dt.strftime("%Y-%m-%d")
    def put(frame, table): frame.to_sql(table, con, if_exists="append", index=False)
    put(d[["patient_id"]].dropna().drop_duplicates(), "patients")
    put(d[["provider_id","provider_specialty"]].dropna(subset=["provider_id"]).drop_duplicates("provider_id"), "providers")
    put(d[["row_id","claim_id","patient_id","provider_id","submission_date","service_date","billed_amount",
           "allowed_amount","paid_amount","claim_status","insurance_type"]], "claims")
    put(d[["row_id","procedure_code","diagnosis_code"]], "claim_procedures")
    put(d[["row_id","iso_score","exposure","priority","explanation"]], "claim_analysis")
    con.commit()
    return con

def query(con, name):
    parts = re.split(r"-- name: (\w+)\n", (ROOT/"database/queries.sql").read_text())
    return pd.read_sql(dict(zip(parts[1::2], parts[2::2]))[name], con)
