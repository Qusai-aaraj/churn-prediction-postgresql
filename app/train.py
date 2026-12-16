"""Veriyi SQL ile çeker, üç model eğitir ve sonuçları veritabanına geri yazar."""
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score)
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sqlalchemy import text
from db import engine, sql

# 1) Veri doğrudan veritabanından
df = pd.read_sql(sql("features.sql"), engine)
X = df.drop(columns=["customer_id", "churn"])
y = (df["churn"] == "Yes").astype(int)

# 2) Ön işleme: eksik değer doldurma, normalizasyon, one-hot kodlama
numeric = ["senior_citizen", "tenure", "monthly_charges", "total_charges"]
categorical = [c for c in X.columns if c not in numeric]
prep = ColumnTransformer([
    ("num", Pipeline([("impute", SimpleImputer(strategy="median")),
                      ("scale", StandardScaler())]), numeric),
    ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
])

# 3) %80 eğitim, %20 test
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)

models = {
    "Logistic Regression": LogisticRegression(max_iter=1000, class_weight="balanced"),
    "Random Forest": RandomForestClassifier(n_estimators=300, min_samples_leaf=5,
                                            class_weight="balanced", random_state=42),
    "kNN (k=25)": KNeighborsClassifier(n_neighbors=25),
}

results = {}
for name, model in models.items():
    pipe = Pipeline([("prep", prep), ("model", model)])
    cv_f1 = cross_val_score(pipe, X_train, y_train, cv=5, scoring="f1").mean()
    pipe.fit(X_train, y_train)
    pred = pipe.predict(X_test)
    results[name] = (pipe, {
        "cv_f1": float(cv_f1),
        "accuracy": float(accuracy_score(y_test, pred)),
        "precision_score": float(precision_score(y_test, pred)),
        "recall_score": float(recall_score(y_test, pred)),
        "f1_score": float(f1_score(y_test, pred)),
    })
    print(name, {k: round(v, 3) for k, v in results[name][1].items()})
    print("  confusion matrix:", confusion_matrix(y_test, pred).tolist())

# Model seçimi test setine göre değil, çapraz doğrulamaya göre yapılır
best = max(results, key=lambda n: results[n][1]["cv_f1"])
proba = results[best][0].predict_proba(X)[:, 1]

# 4) Sonuçları veritabanına geri yaz
with engine.begin() as conn:
    conn.execute(text("TRUNCATE predictions, model_runs RESTART IDENTITY"))
    for name, (_, m) in results.items():
        run_id = conn.execute(text("""
            INSERT INTO model_runs (model_name, cv_f1, accuracy, precision_score,
                                    recall_score, f1_score, is_best)
            VALUES (:model_name, :cv_f1, :accuracy, :precision_score,
                    :recall_score, :f1_score, :is_best)
            RETURNING run_id"""), {"model_name": name, "is_best": name == best, **m}).scalar()
        if name == best:
            best_run = run_id
    out = pd.DataFrame({"run_id": best_run, "customer_id": df["customer_id"],
                        "churn_probability": proba})
    out["risk_level"] = pd.cut(proba, [-0.01, 0.4, 0.7, 1.0],
                               labels=["Düşük", "Orta", "Yüksek"]).astype(str)
    out["data_split"] = "train"
    out.loc[X_test.index, "data_split"] = "test"
    out.to_sql("predictions", conn, if_exists="append", index=False)

print(f"En iyi model: {best}. {len(out)} tahmin kaydedildi.")
