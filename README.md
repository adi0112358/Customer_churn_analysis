# Customer Churn Analysis

An end-to-end data analyst portfolio project focused on understanding customer churn, identifying key churn drivers, and recommending retention strategies. The project uses a realistic synthetic subscription dataset so it can run locally without external downloads while still mirroring common telecom and SaaS churn patterns.

## Business Goal

Reduce customer churn by answering three common analyst questions:

1. Which customer groups churn the most?
2. Which product, support, and payment behaviors are associated with churn?
3. What actions should the business take to improve retention?

## What This Project Demonstrates

- KPI definition and churn rate analysis
- SQL-based business analysis in SQLite
- Python analysis with pandas and numpy
- Stakeholder-ready insights and recommendations
- Interactive dashboarding with Streamlit and Plotly

## Tech Stack

- Python
- SQL (SQLite)
- pandas
- numpy
- Streamlit
- Plotly

## Project Layout

```text
customer-churn-analysis/
  dashboard/
  data/
    raw/
    processed/
  reports/
  scripts/
  sql/
  README.md
  requirements.txt
```

## Dataset

The dataset is generated locally by `scripts/generate_dataset.py`. It creates realistic customer records with churn influenced by factors such as:

- short tenure
- month-to-month contracts
- weak support adoption
- high support ticket volume
- low satisfaction scores
- late payments

## Quick Start

```bash
cd /Users/aditya/Desktop/DA/customer-churn-analysis
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/generate_dataset.py
python3 scripts/build_analysis_assets.py
streamlit run dashboard/app.py
```

## Key Outputs

- `data/raw/customer_churn.csv`: source dataset
- `data/processed/churn_analysis.db`: SQLite database
- `data/processed/*.csv`: summarized tables for dashboarding
- `reports/insights.md`: stakeholder-facing findings

## Example Resume Bullets

- Built an end-to-end customer churn analysis project using SQL, Python, SQLite, and Streamlit to identify retention risk segments and quantify churn drivers.
- Designed a local analytics pipeline that generated customer-level subscription data, modeled churn risk patterns, and surfaced actionable KPIs through an interactive dashboard.
- Produced executive-ready retention insights by analyzing churn trends across contract type, tenure, support usage, satisfaction, and payment behavior.

## Suggested Interview Talking Points

- Why churn is a high-impact metric for subscription businesses
- How you defined churn KPIs and segments
- Which variables most strongly correlated with churn
- What retention actions you would recommend and how to measure them
