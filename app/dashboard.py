import pandas as pd
import streamlit as st
from sqlalchemy import text
from db import engine

st.set_page_config(page_title="Müşteri Kayıp Riski", layout="wide")
st.title("Müşteri Kayıp (Churn) Risk Paneli")
st.caption("Tüm veriler PostgreSQL'den okunur; tahminler predictions tablosunda saklanır.")

runs = pd.read_sql("""SELECT model_name AS "Model", accuracy AS "Accuracy",
    precision_score AS "Precision", recall_score AS "Recall", f1_score AS "F1",
    is_best AS "Seçilen" FROM model_runs ORDER BY run_id""", engine)
st.subheader("Model performansı (test seti)")
st.dataframe(runs, hide_index=True, width="stretch")

st.subheader("Hâlâ abone olan müşterilerin risk dağılımı")
dist = pd.read_sql("""SELECT p.risk_level AS "Risk", COUNT(*) AS "Müşteri"
    FROM predictions p JOIN contracts k USING (customer_id)
    WHERE k.churn = 'No' GROUP BY p.risk_level""", engine)
st.bar_chart(dist, x="Risk", y="Müşteri")

st.subheader("En riskli müşteriler")
level = st.selectbox("Risk seviyesi", ["Yüksek", "Orta", "Düşük"])
limit = st.slider("Gösterilecek kayıt", 10, 100, 20)
top = pd.read_sql(text("""
    SELECT p.customer_id AS "Müşteri", ROUND((p.churn_probability * 100)::numeric, 1) AS "Risk %",
           c.tenure AS "Abonelik (ay)", k.contract_type AS "Sözleşme",
           k.monthly_charges AS "Aylık ücret"
    FROM predictions p
    JOIN customers c USING (customer_id)
    JOIN contracts k USING (customer_id)
    WHERE k.churn = 'No' AND p.risk_level = :level
    ORDER BY p.churn_probability DESC LIMIT :limit"""),
    engine, params={"level": level, "limit": limit})
st.dataframe(top, hide_index=True, width="stretch")
