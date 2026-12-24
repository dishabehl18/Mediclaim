import streamlit as st, ui
f, _ = ui.page("Claims explorer")
q = st.text_input("Search claim, patient or provider ID")
if q: f = f[f[["claim_id","patient_id","provider_id"]].apply(lambda c: c.str.contains(q, case=False, regex=False, na=False)).any(axis=1)]
ui.table(f.drop(columns="injected"), "claims")
if len(f):
    i = st.selectbox("Claim detail", f.index, format_func=lambda i: f"{f.claim_id[i]} (row {i})")
    st.write(f.explanation[i] or "No flags on this claim.")
    st.json(f.loc[i].drop("injected").astype(str).to_dict())
