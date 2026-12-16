DROP TABLE IF EXISTS predictions, model_runs, customers_json, contracts, services, customers CASCADE;

CREATE TABLE customers (
    customer_id    VARCHAR(20) PRIMARY KEY,
    gender         VARCHAR(10) NOT NULL,
    senior_citizen SMALLINT    NOT NULL,
    partner        VARCHAR(3)  NOT NULL,
    dependents     VARCHAR(3)  NOT NULL,
    tenure         INTEGER     NOT NULL CHECK (tenure >= 0)
);

CREATE TABLE services (
    customer_id       VARCHAR(20) PRIMARY KEY REFERENCES customers ON DELETE CASCADE,
    phone_service     VARCHAR(20), multiple_lines    VARCHAR(20),
    internet_service  VARCHAR(20), online_security   VARCHAR(20),
    online_backup     VARCHAR(20), device_protection VARCHAR(20),
    tech_support      VARCHAR(20), streaming_tv      VARCHAR(20),
    streaming_movies  VARCHAR(20)
);

CREATE TABLE contracts (
    customer_id       VARCHAR(20) PRIMARY KEY REFERENCES customers ON DELETE CASCADE,
    contract_type     VARCHAR(20),
    paperless_billing VARCHAR(3),
    payment_method    VARCHAR(30),
    monthly_charges   NUMERIC(8,2),
    total_charges     NUMERIC(10,2),          -- veri setindeki boş değerler NULL olur
    churn             VARCHAR(3) NOT NULL
);

-- Karşılaştırma için aynı verinin doküman (JSONB) hali
CREATE TABLE customers_json (
    customer_id VARCHAR(20) PRIMARY KEY,
    doc         JSONB NOT NULL
);

CREATE TABLE model_runs (
    run_id     SERIAL PRIMARY KEY,
    model_name VARCHAR(50) NOT NULL,
    cv_f1      REAL, accuracy REAL, precision_score REAL, recall_score REAL, f1_score REAL,
    is_best    BOOLEAN NOT NULL DEFAULT FALSE,
    trained_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE predictions (
    prediction_id     SERIAL PRIMARY KEY,
    run_id            INTEGER NOT NULL REFERENCES model_runs,
    customer_id       VARCHAR(20) NOT NULL REFERENCES customers,
    churn_probability REAL NOT NULL CHECK (churn_probability BETWEEN 0 AND 1),
    risk_level        VARCHAR(10) NOT NULL,
    data_split        VARCHAR(5) NOT NULL      -- 'train' veya 'test'
);
CREATE INDEX idx_predictions_probability ON predictions (churn_probability DESC);
CREATE INDEX idx_predictions_customer    ON predictions (customer_id);
