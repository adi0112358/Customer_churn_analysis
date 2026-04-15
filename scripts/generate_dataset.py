from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DATA_PATH = BASE_DIR / "data" / "raw" / "customer_churn.csv"


def _weighted_choice(rng: np.random.Generator, choices: list[str], probs: list[float], size: int) -> np.ndarray:
    return rng.choice(choices, size=size, p=probs)


def build_dataset(row_count: int = 3500, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    gender = _weighted_choice(rng, ["Female", "Male"], [0.49, 0.51], row_count)
    senior = rng.binomial(1, 0.17, row_count)
    partner = np.where(rng.random(row_count) < np.where(senior == 1, 0.52, 0.6), "Yes", "No")
    dependents = np.where(rng.random(row_count) < np.where(partner == "Yes", 0.42, 0.18), "Yes", "No")

    tenure = rng.integers(1, 73, row_count)
    contract = _weighted_choice(
        rng,
        ["Month-to-month", "One year", "Two year"],
        [0.57, 0.23, 0.20],
        row_count,
    )
    tenure = np.where(contract == "Month-to-month", np.minimum(tenure, rng.integers(1, 31, row_count)), tenure)
    tenure = np.where(contract == "Two year", np.maximum(tenure, rng.integers(18, 73, row_count)), tenure)

    internet = _weighted_choice(rng, ["Fiber optic", "DSL", "No"], [0.48, 0.42, 0.10], row_count)
    online_security = np.where(
        internet == "No",
        "No internet service",
        np.where(rng.random(row_count) < np.where(contract == "Month-to-month", 0.28, 0.62), "Yes", "No"),
    )
    tech_support = np.where(
        internet == "No",
        "No internet service",
        np.where(rng.random(row_count) < np.where(contract == "Month-to-month", 0.24, 0.58), "Yes", "No"),
    )
    streaming_tv = np.where(
        internet == "No",
        "No internet service",
        np.where(rng.random(row_count) < 0.58, "Yes", "No"),
    )
    streaming_movies = np.where(
        internet == "No",
        "No internet service",
        np.where(rng.random(row_count) < 0.55, "Yes", "No"),
    )

    paperless = np.where(rng.random(row_count) < np.where(contract == "Month-to-month", 0.78, 0.61), "Yes", "No")
    payment_method = _weighted_choice(
        rng,
        ["Electronic check", "Bank transfer", "Credit card", "Mailed check"],
        [0.35, 0.24, 0.23, 0.18],
        row_count,
    )

    base_monthly = np.select(
        [internet == "Fiber optic", internet == "DSL", internet == "No"],
        [85, 65, 22],
        default=60,
    )
    monthly = (
        base_monthly
        + np.where(streaming_tv == "Yes", 12, 0)
        + np.where(streaming_movies == "Yes", 10, 0)
        + np.where(online_security == "Yes", 8, 0)
        + np.where(tech_support == "Yes", 9, 0)
        + np.where(senior == 1, 4, 0)
        + rng.normal(0, 6, row_count)
    )
    monthly = np.clip(monthly, 20, None).round(2)

    discounts = np.select(
        [contract == "Month-to-month", contract == "One year", contract == "Two year"],
        [1.00, 0.94, 0.89],
        default=1.00,
    )
    total = (monthly * tenure * discounts + rng.normal(0, 35, row_count)).round(2)
    total = np.clip(total, 18, None)

    support_tickets = rng.poisson(np.where(contract == "Month-to-month", 2.0, 1.2), row_count)
    support_tickets += np.where(tech_support == "No", 1, 0)
    support_tickets = np.clip(support_tickets, 0, 9)

    avg_monthly_gb = np.select(
        [internet == "Fiber optic", internet == "DSL", internet == "No"],
        [rng.normal(430, 85, row_count), rng.normal(220, 60, row_count), rng.normal(8, 3, row_count)],
        default=rng.normal(160, 50, row_count),
    )
    avg_monthly_gb = np.clip(avg_monthly_gb, 1, None).round(1)

    late_payments = rng.poisson(np.where(payment_method == "Electronic check", 1.6, 0.7), row_count)
    late_payments += np.where(contract == "Month-to-month", 1, 0)
    late_payments = np.clip(late_payments, 0, 8)

    satisfaction = 4.7 - 0.13 * support_tickets - 0.12 * late_payments + rng.normal(0, 0.45, row_count)
    satisfaction -= np.where(online_security == "No", 0.22, 0)
    satisfaction -= np.where(tech_support == "No", 0.18, 0)
    satisfaction = np.clip(satisfaction, 1.0, 5.0).round(1)

    logit = -4.1
    logit += np.where(contract == "Month-to-month", 1.5, 0)
    logit += np.where(contract == "One year", 0.45, 0)
    logit += np.where(tenure <= 6, 1.0, 0)
    logit += np.where((tenure > 6) & (tenure <= 12), 0.6, 0)
    logit += np.where(internet == "Fiber optic", 0.35, 0)
    logit += np.where(online_security == "No", 0.55, 0)
    logit += np.where(tech_support == "No", 0.5, 0)
    logit += 0.23 * support_tickets
    logit += 0.18 * late_payments
    logit += np.where(payment_method == "Electronic check", 0.35, 0)
    logit += np.where(monthly >= 95, 0.3, 0)
    logit += np.where(satisfaction <= 2.5, 1.25, 0)
    logit += np.where((satisfaction > 2.5) & (satisfaction <= 3.5), 0.55, 0)
    logit -= np.where(partner == "Yes", 0.18, 0)
    logit -= np.where(dependents == "Yes", 0.25, 0)

    churn_probability = 1 / (1 + np.exp(-logit))
    churned = rng.binomial(1, churn_probability)

    customer_ids = [f"CUST-{index:05d}" for index in range(1, row_count + 1)]

    return pd.DataFrame(
        {
            "customer_id": customer_ids,
            "gender": gender,
            "senior_citizen": senior,
            "partner": partner,
            "dependents": dependents,
            "tenure_months": tenure.astype(int),
            "contract_type": contract,
            "monthly_charges": monthly,
            "total_charges": total,
            "internet_service": internet,
            "online_security": online_security,
            "tech_support": tech_support,
            "streaming_tv": streaming_tv,
            "streaming_movies": streaming_movies,
            "paperless_billing": paperless,
            "payment_method": payment_method,
            "support_tickets_90d": support_tickets.astype(int),
            "avg_monthly_gb": avg_monthly_gb,
            "late_payments_12m": late_payments.astype(int),
            "satisfaction_score": satisfaction,
            "churned": churned.astype(int),
        }
    )


def main() -> None:
    RAW_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    dataset = build_dataset()
    dataset.to_csv(RAW_DATA_PATH, index=False)

    churn_rate = dataset["churned"].mean() * 100
    print(f"Saved {len(dataset)} rows to {RAW_DATA_PATH}")
    print(f"Overall churn rate: {churn_rate:.2f}%")


if __name__ == "__main__":
    main()
