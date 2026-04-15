-- Overall KPI
SELECT
    COUNT(*) AS customers,
    SUM(churned) AS churned_customers,
    ROUND(100.0 * AVG(churned), 2) AS churn_rate_pct,
    ROUND(AVG(monthly_charges), 2) AS avg_monthly_charges,
    ROUND(AVG(satisfaction_score), 2) AS avg_satisfaction
FROM customer_churn;

-- Churn by contract type
SELECT
    contract_type,
    COUNT(*) AS customers,
    SUM(churned) AS churned_customers,
    ROUND(100.0 * AVG(churned), 2) AS churn_rate_pct
FROM customer_churn
GROUP BY contract_type
ORDER BY churn_rate_pct DESC;

-- Churn by payment method
SELECT
    payment_method,
    COUNT(*) AS customers,
    ROUND(100.0 * AVG(churned), 2) AS churn_rate_pct
FROM customer_churn
GROUP BY payment_method
ORDER BY churn_rate_pct DESC;

-- Churn by tenure bucket
SELECT
    CASE
        WHEN tenure_months <= 6 THEN '0-6 months'
        WHEN tenure_months <= 12 THEN '7-12 months'
        WHEN tenure_months <= 24 THEN '13-24 months'
        ELSE '25+ months'
    END AS tenure_bucket,
    COUNT(*) AS customers,
    ROUND(100.0 * AVG(churned), 2) AS churn_rate_pct
FROM customer_churn
GROUP BY tenure_bucket
ORDER BY churn_rate_pct DESC;

-- Churn by support adoption
SELECT
    CASE
        WHEN online_security = 'Yes' AND tech_support = 'Yes' THEN 'Both services'
        WHEN online_security = 'Yes' OR tech_support = 'Yes' THEN 'One service'
        ELSE 'No support add-ons'
    END AS support_bundle,
    COUNT(*) AS customers,
    ROUND(100.0 * AVG(churned), 2) AS churn_rate_pct
FROM customer_churn
GROUP BY support_bundle
ORDER BY churn_rate_pct DESC;
