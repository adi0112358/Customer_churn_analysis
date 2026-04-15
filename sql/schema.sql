DROP TABLE IF EXISTS customer_churn;

CREATE TABLE customer_churn (
    customer_id TEXT PRIMARY KEY,
    gender TEXT NOT NULL,
    senior_citizen INTEGER NOT NULL,
    partner TEXT NOT NULL,
    dependents TEXT NOT NULL,
    tenure_months INTEGER NOT NULL,
    contract_type TEXT NOT NULL,
    monthly_charges REAL NOT NULL,
    total_charges REAL NOT NULL,
    internet_service TEXT NOT NULL,
    online_security TEXT NOT NULL,
    tech_support TEXT NOT NULL,
    streaming_tv TEXT NOT NULL,
    streaming_movies TEXT NOT NULL,
    paperless_billing TEXT NOT NULL,
    payment_method TEXT NOT NULL,
    support_tickets_90d INTEGER NOT NULL,
    avg_monthly_gb REAL NOT NULL,
    late_payments_12m INTEGER NOT NULL,
    satisfaction_score REAL NOT NULL,
    churned INTEGER NOT NULL
);
