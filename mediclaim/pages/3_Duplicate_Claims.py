import streamlit as st, ui
f, _ = ui.page("Duplicate claims")
d = f[f.duplicate_reason != ""]
st.metric("Paid on flagged duplicates (potential exposure)", f"${d.paid_amount.sum():,.0f}")
ui.table(d[["claim_id","patient_id","provider_id","procedure_code","service_date","paid_amount","duplicate_reason"]], "duplicates")
