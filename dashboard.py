"""Small public dashboard (run: streamlit run app/dashboard.py)."""
import os
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine
load_dotenv()
@st.cache_data(ttl=600) # re-query at most every 10 min
def load():
    engine = create_engine(os.environ["DATABASE_URL"])
    return pd.read_sql("SELECT * FROM v_reconciliation", engine)
st.title("Payout reconciliation (synthetic data)")
df = load()
choice = st.multiselect("Result", sorted(df["result"].unique()),
                        default=sorted(set(df["result"]) - {"MATCHED"}))
view = df[df["result"].isin(choice)]
left, right = st.columns(2)
left.metric("Cases", len(view))
right.metric("Net difference (Rs)", f"{view['diff_paise'].sum() / 100:,.2f}")
st.bar_chart(df["result"].value_counts())
st.dataframe(view)
