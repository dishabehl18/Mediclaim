import streamlit as st
from config import settings as S
from src import data, analytics, db, security

@st.cache_data
def run():
    df = data.load()
    res = analytics.analyse(df)
    db.build(res, S.DB_PATH).close()
    return res, df.attrs["unavailable"]

def page(title):
    st.set_page_config(page_title=f"MediClaim: {title}", layout="wide")
    st.title(title)
    try: res, unavailable = run()
    except (OSError, ValueError) as e:
        st.error(f"Could not load claims. Check MEDICLAIM_DATA. {e}"); st.stop()
    if not S.DATA_PATH: st.caption("Synthetic demonstration data. Flags are for analyst review, not findings of fraud.")
    f = res
    dates = res.service_date.dropna()
    if len(dates):
        lo, hi = dates.min().date(), dates.max().date()
        pick = st.sidebar.date_input("Service dates", (lo, hi), lo, hi)
        if len(pick) == 2 and pick != (lo, hi):
            f = f[f.service_date.dt.date.between(*pick)]
    who = st.sidebar.multiselect("Providers", sorted(res.provider_id.dropna().unique()))
    if who: f = f[f.provider_id.isin(who)]
    if f.empty: st.info("No claims match. Widen the filters."); st.stop()
    return f, unavailable

def table(df, name):
    st.dataframe(df, hide_index=True, width="stretch")
    st.download_button("Download CSV", security.safe_csv(df), f"{name}.csv", "text/csv", key=name)
