"""Basic protections for untrusted claim files and CSV downloads."""
import os
import pandas as pd

MAX_BYTES, MAX_ROWS, MAX_COLUMNS = 50 * 1024 * 1024, 200_000, 100
FORMULA_STARTS = ("=", "+", "-", "@", "\t", "\r")

def read_claims_csv(path):
    """Read a CSV, rejecting files that are not .csv or are too large."""
    if not str(path).lower().endswith(".csv"):
        raise ValueError("Claims file must be a .csv file.")
    if os.path.getsize(path) > MAX_BYTES:
        raise ValueError("Claims file is larger than 50 MB.")
    df = pd.read_csv(path, dtype={"procedure_code": str}, nrows=MAX_ROWS + 1)
    if len(df) > MAX_ROWS:
        raise ValueError(f"Claims file has more than {MAX_ROWS:,} rows.")
    if len(df.columns) > MAX_COLUMNS:
        raise ValueError(f"Claims file has more than {MAX_COLUMNS} columns.")
    return df

def _escape(value):
    if isinstance(value, str) and value.startswith(FORMULA_STARTS):
        return "'" + value
    return value

def safe_csv(df):
    """CSV text in which spreadsheet formulas are neutralised. Numbers are unchanged."""
    out = df.copy()
    for col in out.select_dtypes(include=["object", "string", "category"]).columns:
        out[col] = out[col].astype(object).map(_escape)
    out.columns = [_escape(c) for c in out.columns]
    return out.to_csv(index=False)
