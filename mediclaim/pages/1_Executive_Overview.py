import streamlit as st, plotly.express as px, ui
from src import analytics
f, _ = ui.page("Executive overview")
for col, (k, v) in zip(st.columns(6), analytics.kpis(f).items()):
    col.metric(k, f"${v:,.0f}" if k in ("Billed","Paid","Average billed") else f"{v:,}")
st.plotly_chart(px.line(analytics.monthly(f), x="month", y=["billed_amount","paid_amount"], title="Monthly amounts"))
a, b = st.columns(2)
a.plotly_chart(px.bar(f.insurance_type.value_counts().reset_index(), x="insurance_type", y="count", title="Claims by insurance type"))
b.plotly_chart(px.bar(f.claim_status.value_counts().reset_index(), x="claim_status", y="count", title="Claims by status"))
