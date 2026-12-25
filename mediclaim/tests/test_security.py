import pandas as pd
import pytest
from src import security

def test_formulas_are_escaped_but_numbers_are_not():
    df = pd.DataFrame({"provider_id": ["=1+1", "@SUM(A1)", "PRV001"], "paid_amount": [-5.0, 1.0, 2.0]})
    text = security.safe_csv(df)
    assert "'=1+1" in text and "'@SUM(A1)" in text
    assert "-5.0" in text and "'-5.0" not in text

def test_valid_csv_loads(tmp_path):
    f = tmp_path / "ok.csv"
    f.write_text("claim_id,procedure_code\nC1,00100\n")
    assert security.read_claims_csv(f).procedure_code[0] == "00100"

def test_non_csv_is_rejected(tmp_path):
    f = tmp_path / "claims.exe"
    f.write_text("x")
    with pytest.raises(ValueError):
        security.read_claims_csv(f)

@pytest.mark.parametrize("limit", ["MAX_BYTES", "MAX_ROWS", "MAX_COLUMNS"])
def test_limits_are_enforced(tmp_path, monkeypatch, limit):
    f = tmp_path / "big.csv"
    f.write_text("claim_id,patient_id\nC1,P1\nC2,P2\n")
    monkeypatch.setattr(security, limit, 1)
    with pytest.raises(ValueError):
        security.read_claims_csv(f)
