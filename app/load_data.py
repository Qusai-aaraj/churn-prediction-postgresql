"""CSV dosyasını BİR KEZ veritabanına aktarır. Model CSV'yi hiç okumaz."""
import pandas as pd
from sqlalchemy import text
from db import ROOT, engine, sql

CUSTOMERS = {"customerID": "customer_id", "gender": "gender", "SeniorCitizen": "senior_citizen",
             "Partner": "partner", "Dependents": "dependents", "tenure": "tenure"}
SERVICES = {"customerID": "customer_id", "PhoneService": "phone_service",
            "MultipleLines": "multiple_lines", "InternetService": "internet_service",
            "OnlineSecurity": "online_security", "OnlineBackup": "online_backup",
            "DeviceProtection": "device_protection", "TechSupport": "tech_support",
            "StreamingTV": "streaming_tv", "StreamingMovies": "streaming_movies"}
CONTRACTS = {"customerID": "customer_id", "Contract": "contract_type",
             "PaperlessBilling": "paperless_billing", "PaymentMethod": "payment_method",
             "MonthlyCharges": "monthly_charges", "TotalCharges": "total_charges",
             "Churn": "churn"}

df = pd.read_csv(ROOT / "data" / "telco.csv")
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")

with engine.begin() as conn:
    conn.exec_driver_sql(sql("schema.sql"))
    for table, cols in [("customers", CUSTOMERS), ("services", SERVICES), ("contracts", CONTRACTS)]:
        df[list(cols)].rename(columns=cols).to_sql(table, conn, if_exists="append", index=False)
    conn.execute(text("""
        INSERT INTO customers_json (customer_id, doc)
        SELECT c.customer_id, to_jsonb(c) || to_jsonb(s) || to_jsonb(k)
        FROM customers c JOIN services s USING (customer_id) JOIN contracts k USING (customer_id)
    """))

print(f"{len(df)} müşteri veritabanına aktarıldı.")
