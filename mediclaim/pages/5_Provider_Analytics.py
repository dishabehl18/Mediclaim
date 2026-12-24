import streamlit as st, plotly.express as px, ui
from src import analytics
f, _ = ui.page("Provider analytics")
p = analytics.providers(f)
st.plotly_chart(px.scatter(p, x="avg_vs_peers", y="rejection_rate", size="claims", color="spec", hover_name="provider_id"))
st.caption("avg_vs_peers: provider average billed ÷ specialty median. Not adjusted for case mix.")
ui.table(p, "providers")
