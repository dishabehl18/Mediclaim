import streamlit as st, pandas as pd, plotly.express as px, ui
from src import anomaly
f, _ = ui.page("Payment anomalies")
st.dataframe(pd.DataFrame({"claims flagged": f[["iqr_flag","z_flag","iso_flag"]].sum()}))
st.plotly_chart(px.scatter(f, x="billed_amount", y="paid_amount", color="iso_flag", hover_name="claim_id", log_x=True))
ui.table(f[f.iqr_flag | f.z_flag | f.iso_flag][["claim_id","billed_amount","allowed_amount","paid_amount","iqr_flag","z_flag","iso_flag","iso_score","explanation"]], "anomalies")
ev = anomaly.evaluate(f)
if ev:
    st.subheader("Evaluation on injected synthetic anomalies")
    st.dataframe(pd.DataFrame({k: {m: v[m] for m in ("precision","recall","f1")} for k, v in ev.items()}).T)
    for col, (k, v) in zip(st.columns(3), ev.items()):
        col.write(k); col.dataframe(pd.DataFrame(v["confusion"], ["actual normal","actual anomaly"], ["pred normal","pred anomaly"]))
