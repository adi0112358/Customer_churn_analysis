from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


BASE_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORT_PATH = BASE_DIR / "reports" / "insights.md"


@st.cache_data
def load_table(name: str) -> pd.DataFrame:
    return pd.read_csv(PROCESSED_DIR / f"{name}.csv")


def main() -> None:
    st.set_page_config(page_title="Customer Churn Analysis", layout="wide")
    st.title("Customer Churn Analysis")
    st.caption("Portfolio project: segment churn, identify drivers, and recommend retention actions.")

    kpis = load_table("overall_kpis").iloc[0]
    contract_summary = load_table("contract_summary")
    payment_summary = load_table("payment_summary")
    tenure_summary = load_table("tenure_summary")
    support_summary = load_table("support_summary")
    driver_summary = load_table("driver_summary")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Customers", f"{int(kpis['customers']):,}")
    col2.metric("Churned Customers", f"{int(kpis['churned_customers']):,}")
    col3.metric("Churn Rate", f"{kpis['churn_rate_pct']:.2f}%")
    col4.metric("Avg Satisfaction", f"{kpis['avg_satisfaction']:.2f} / 5")

    left, right = st.columns(2)

    with left:
        fig_contract = px.bar(
            contract_summary,
            x="contract_type",
            y="churn_rate_pct",
            text="churn_rate_pct",
            color="contract_type",
            title="Churn Rate by Contract Type",
        )
        fig_contract.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
        fig_contract.update_layout(showlegend=False)
        st.plotly_chart(fig_contract, use_container_width=True)

        fig_tenure = px.bar(
            tenure_summary,
            x="tenure_bucket",
            y="churn_rate_pct",
            text="churn_rate_pct",
            color="tenure_bucket",
            title="Churn Rate by Tenure Bucket",
        )
        fig_tenure.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
        fig_tenure.update_layout(showlegend=False)
        st.plotly_chart(fig_tenure, use_container_width=True)

    with right:
        fig_payment = px.bar(
            payment_summary,
            x="payment_method",
            y="churn_rate_pct",
            text="churn_rate_pct",
            color="payment_method",
            title="Churn Rate by Payment Method",
        )
        fig_payment.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
        fig_payment.update_layout(showlegend=False)
        st.plotly_chart(fig_payment, use_container_width=True)

        fig_support = px.bar(
            support_summary,
            x="support_bundle",
            y="churn_rate_pct",
            text="churn_rate_pct",
            color="support_bundle",
            title="Churn Rate by Support Adoption",
        )
        fig_support.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
        fig_support.update_layout(showlegend=False)
        st.plotly_chart(fig_support, use_container_width=True)

    st.subheader("Top Observed Churn Drivers")
    st.dataframe(driver_summary, use_container_width=True, hide_index=True)

    if REPORT_PATH.exists():
        st.subheader("Analyst Summary")
        st.markdown(REPORT_PATH.read_text())


if __name__ == "__main__":
    main()
