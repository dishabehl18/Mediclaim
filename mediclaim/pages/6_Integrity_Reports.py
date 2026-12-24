import streamlit as st, plotly.express as px, ui
from src import analytics
f, _ = ui.page("Payment integrity reports")
a, b, c = st.columns(3)
a.metric("Claims flagged", int((f.priority != "Low").sum()))
b.metric("High priority", int((f.priority == "High").sum()))
c.metric("Estimated exposure", f"${f.exposure.sum():,.0f}")
st.warning("Exposure is an estimate (duplicate payments plus paid above allowed), not a confirmed improper payment.")
st.plotly_chart(px.histogram(f, x="priority", title="Review priority"))
ui.table(analytics.report(f), "review_queue")
