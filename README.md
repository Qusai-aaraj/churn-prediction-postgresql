# Müşteri Kayıp (Churn) Tahmini: PostgreSQL + Machine Learning

Telco Customer Churn verisi PostgreSQL'e aktarılır, SQL ile çekilir, scikit-learn ile
modellenir ve tahminler tekrar veritabanına yazılır.

![Mimari](docs/architecture.png)

## Çalıştırma (Docker Desktop yeterli)

    docker compose up --build

Terminalde "You can now view your Streamlit app" yazınca: http://localhost:8501

## Diğer komutlar (sistem açıkken, ikinci bir terminalde)

    docker compose exec app python app/benchmark.py
    docker compose exec db psql -U churn -d churn -c "SELECT * FROM model_runs;"
    docker compose exec db psql -U churn -d churn -c "SELECT * FROM predictions ORDER BY churn_probability DESC LIMIT 10;"

Durdurmak için: `docker compose down`

## Dosyalar

| Dosya | Görevi |
|---|---|
| sql/schema.sql | Tablolar ve indeksler |
| sql/features.sql | Model için veri çekme sorgusu |
| app/load_data.py | CSV'yi veritabanına aktarma |
| app/train.py | Ön işleme, eğitim, test, sonuçları kaydetme |
| app/dashboard.py | Streamlit paneli |
| app/benchmark.py | İlişkisel ve JSONB karşılaştırması |

Veri seti: https://www.kaggle.com/datasets/blastchar/telco-customer-churn
