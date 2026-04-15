from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DATA_PATH = BASE_DIR / "data" / "raw" / "customer_churn.csv"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DB_PATH = PROCESSED_DIR / "churn_analysis.db"
SCHEMA_PATH = BASE_DIR / "sql" / "schema.sql"
REPORT_PATH = BASE_DIR / "reports" / "insights.md"


def load_source_data() -> pd.DataFrame:
    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError(
            f"Missing source data at {RAW_DATA_PATH}. Run scripts/generate_dataset.py first."
        )
    return pd.read_csv(RAW_DATA_PATH)


def write_database(df: pd.DataFrame) -> sqlite3.Connection:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    schema = SCHEMA_PATH.read_text()
    connection.executescript(schema)
    df.to_sql("customer_churn", connection, if_exists="append", index=False)
    return connection


def add_analysis_columns(df: pd.DataFrame) -> pd.DataFrame:
    enriched = df.copy()
    enriched.loc[:, "tenure_bucket"] = pd.cut(
        enriched["tenure_months"],
        bins=[0, 6, 12, 24, 72],
        labels=["0-6 months", "7-12 months", "13-24 months", "25+ months"],
        include_lowest=True,
    )
    enriched.loc[:, "satisfaction_band"] = pd.cut(
        enriched["satisfaction_score"],
        bins=[0, 2.5, 3.5, 5.0],
        labels=["Low", "Medium", "High"],
        include_lowest=True,
    )
    enriched.loc[:, "support_bundle"] = "No support add-ons"
    enriched.loc[
        (enriched["online_security"] == "Yes") | (enriched["tech_support"] == "Yes"),
        "support_bundle",
    ] = "One service"
    enriched.loc[
        (enriched["online_security"] == "Yes") & (enriched["tech_support"] == "Yes"),
        "support_bundle",
    ] = "Both services"
    return enriched


def summarize(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    overall_kpis = pd.DataFrame(
        [
            {
                "customers": int(len(df)),
                "churned_customers": int(df["churned"].sum()),
                "churn_rate_pct": round(df["churned"].mean() * 100, 2),
                "avg_monthly_charges": round(df["monthly_charges"].mean(), 2),
                "avg_satisfaction": round(df["satisfaction_score"].mean(), 2),
            }
        ]
    )

    contract_summary = (
        df.groupby("contract_type", observed=False)
        .agg(
            customers=("customer_id", "count"),
            churned_customers=("churned", "sum"),
            churn_rate_pct=("churned", lambda values: round(values.mean() * 100, 2)),
        )
        .reset_index()
        .sort_values("churn_rate_pct", ascending=False)
    )

    payment_summary = (
        df.groupby("payment_method", observed=False)
        .agg(
            customers=("customer_id", "count"),
            churn_rate_pct=("churned", lambda values: round(values.mean() * 100, 2)),
        )
        .reset_index()
        .sort_values("churn_rate_pct", ascending=False)
    )

    tenure_summary = (
        df.groupby("tenure_bucket", observed=False)
        .agg(
            customers=("customer_id", "count"),
            churn_rate_pct=("churned", lambda values: round(values.mean() * 100, 2)),
        )
        .reset_index()
    )

    support_summary = (
        df.groupby("support_bundle", observed=False)
        .agg(
            customers=("customer_id", "count"),
            churn_rate_pct=("churned", lambda values: round(values.mean() * 100, 2)),
        )
        .reset_index()
        .sort_values("churn_rate_pct", ascending=False)
    )

    driver_summary = pd.DataFrame(
        [
            {
                "driver": "Month-to-month contract",
                "churn_rate_pct": round(df.loc[df["contract_type"] == "Month-to-month", "churned"].mean() * 100, 2),
            },
            {
                "driver": "Electronic check",
                "churn_rate_pct": round(df.loc[df["payment_method"] == "Electronic check", "churned"].mean() * 100, 2),
            },
            {
                "driver": "Low satisfaction",
                "churn_rate_pct": round(df.loc[df["satisfaction_band"] == "Low", "churned"].mean() * 100, 2),
            },
            {
                "driver": "No support add-ons",
                "churn_rate_pct": round(df.loc[df["support_bundle"] == "No support add-ons", "churned"].mean() * 100, 2),
            },
            {
                "driver": "New customers (0-6 months)",
                "churn_rate_pct": round(df.loc[df["tenure_bucket"] == "0-6 months", "churned"].mean() * 100, 2),
            },
        ]
    ).sort_values("churn_rate_pct", ascending=False)

    return {
        "overall_kpis": overall_kpis,
        "contract_summary": contract_summary,
        "payment_summary": payment_summary,
        "tenure_summary": tenure_summary,
        "support_summary": support_summary,
        "driver_summary": driver_summary,
    }


def write_summary_files(tables: dict[str, pd.DataFrame]) -> None:
    for name, table in tables.items():
        table.to_csv(PROCESSED_DIR / f"{name}.csv", index=False)


def write_report(df: pd.DataFrame, tables: dict[str, pd.DataFrame]) -> None:
    kpis = tables["overall_kpis"].iloc[0]
    top_contract = tables["contract_summary"].iloc[0]
    top_payment = tables["payment_summary"].iloc[0]
    top_driver = tables["driver_summary"].iloc[0]
    low_satisfaction_rate = df.loc[df["satisfaction_band"] == "Low", "churned"].mean() * 100
    high_satisfaction_rate = df.loc[df["satisfaction_band"] == "High", "churned"].mean() * 100

    report = f"""# Customer Churn Analysis Findings

## Executive Summary

- Customer base analyzed: {int(kpis["customers"]):,}
- Churned customers: {int(kpis["churned_customers"]):,}
- Overall churn rate: {kpis["churn_rate_pct"]:.2f}%
- Average monthly charges: ${kpis["avg_monthly_charges"]:.2f}
- Average satisfaction score: {kpis["avg_satisfaction"]:.2f} / 5

## Key Findings

1. The highest-risk contract segment is **{top_contract["contract_type"]}**, with a churn rate of **{top_contract["churn_rate_pct"]:.2f}%**.
2. The riskiest payment behavior is **{top_payment["payment_method"]}**, with a churn rate of **{top_payment["churn_rate_pct"]:.2f}%**.
3. The strongest observed churn driver in this project is **{top_driver["driver"]}**, where churn reaches **{top_driver["churn_rate_pct"]:.2f}%**.
4. Low-satisfaction customers churn at **{low_satisfaction_rate:.2f}%**, compared with **{high_satisfaction_rate:.2f}%** for high-satisfaction customers.

## Recommended Actions

1. Launch a save-offer program for month-to-month customers in their first 12 months.
2. Target customers with repeated late payments and electronic checks for billing migration campaigns.
3. Bundle online security and tech support into retention offers for high-ticket customers.
4. Create an early-life retention workflow for customers with low satisfaction and multiple support tickets.

## How To Present This In Interviews

Explain how you defined churn, segmented customers, measured churn rate across business dimensions, and translated patterns into actions that could lower churn and improve customer lifetime value.
"""
    REPORT_PATH.write_text(report)


def main() -> None:
    source = load_source_data()
    enriched = add_analysis_columns(source)
    connection = write_database(enriched.drop(columns=["tenure_bucket", "satisfaction_band", "support_bundle"]))
    connection.close()

    summary_tables = summarize(enriched)
    write_summary_files(summary_tables)
    write_report(enriched, summary_tables)

    print(f"Saved SQLite database to {DB_PATH}")
    print(f"Saved {len(summary_tables)} summary files to {PROCESSED_DIR}")
    print(f"Wrote report to {REPORT_PATH}")


if __name__ == "__main__":
    main()
