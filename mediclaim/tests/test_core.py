import pytest, pandas as pd
from src import data, rules, analytics, anomaly, db

@pytest.fixture(scope="module")
def res(): return analytics.analyse(data.clean(data.generate()))

def test_clean_rejects_empty_and_marks_unavailable():
    with pytest.raises(ValueError): data.clean(pd.DataFrame())
    assert "paid_amount" in data.clean(pd.DataFrame({"claim_id":["a"]})).attrs["unavailable"]

def test_duplicates(res):
    injected = res.injected.isin(["exact_duplicate","resubmission"])
    assert res[injected].duplicate_reason.ne("").all()

def test_financial_validation(res):
    assert res[res.injected=="overpayment"].rule_reason.str.contains("Paid exceeds allowed").all()
    assert (res.exposure >= 0).all()

def test_anomaly(res):
    assert res.iso_flag.any() and "Isolation Forest" in anomaly.evaluate(res)

def test_sql(res, tmp_path):
    con = db.build(res, tmp_path/"t.db")
    for q in ["duplicates","providers","monthly","rejected","overpayments"]:
        assert len(db.query(con, q))

def test_report(res):
    assert (analytics.report(res).priority != "Low").all()

def test_minimal_source():
    assert len(analytics.analyse(data.clean(pd.DataFrame({"claim_id":["a","b"]})))) == 2
