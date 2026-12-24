import streamlit as st, ui
from src import data
f, unavailable = ui.page("Data quality")
st.write("Fields not in the source:", ", ".join(unavailable) or "none")
st.dataframe(data.quality(f))
issues = f.rule_reason[f.rule_reason != ""].str.split("; ").explode().value_counts().reset_index()
ui.table(issues, "rule_violations")
