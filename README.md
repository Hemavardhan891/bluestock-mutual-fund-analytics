# Bluestock Mutual Fund Analytics Capstone

## Project Overview

This project develops a Mutual Fund Analytics Platform for analysing mutual fund industry trends, scheme performance, investor transactions and historical risk.

The project uses Python, Pandas, NumPy, SQLite and Power BI to process datasets, calculate financial metrics and present analytical insights through an interactive dashboard.

**Environment:** Windows 10, Python 3.12, VS Code, Jupyter Notebook and Power BI Desktop.

## Project Objectives

- Analyse mutual fund AUM and industry trends.
- Study monthly SIP inflows and category-wise investments.
- Analyse mutual fund NAV and benchmark performance.
- Calculate performance and risk metrics.
- Examine investor transaction patterns and demographics.
- Calculate historical VaR and CVaR.
- Perform investor cohort retention analysis.
- Build an interactive four-page Power BI dashboard.

## Project Structure

```text
bluestock_mf_capstone/
│
├── data/
│   ├── processed/
│   │   ├── Cleaned datasets
│   │   ├── Risk analysis CSV files
│   │   └── Cohort retention CSV
│   └── db/
│       └── bluestock_mf.db
│
├── notebooks/
│   ├── 03_eda_analysis.ipynb
│   ├── Performance_Analytics.ipynb
│   └── 05_advanced_analytics.ipynb
│
├── scripts/
│   ├── data_ingestion.py
│   ├── data_cleaning.py
│   ├── live_nav_fetch.py
│   ├── load_database.py
│   ├── inspect_columns.py
│   └── run_sql_queries.py
│
├── sql/
│   ├── schema.sql
│   └── queries.sql
│
├── reports/
│   ├── eda_charts/
│   └── performance_analytics/
│
├── bluestock_mf_dashboard.pbix
├── bluestock_mf_dashboard.pbit
├── requirements.txt
└── README.md
```

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data processing and analytics |
| Pandas | Data cleaning and manipulation |
| NumPy | Numerical calculations |
| Matplotlib | Data visualization |
| Seaborn | Statistical visualization |
| SQLite | Relational database |
| Jupyter Notebook | Analytical workflows |
| Power BI | Interactive dashboard |
| Git and GitHub | Version control |

## Setup Instructions

Open PowerShell in the project root.

Activate the existing virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Data Processing

Run the scripts from the project root:

```powershell
python scripts/data_ingestion.py
python scripts/live_nav_fetch.py
python scripts/data_cleaning.py
python scripts/load_database.py
python scripts/run_sql_queries.py
```

The live NAV fetch script requires internet access.

## Analytical Notebooks

The project includes:

1. `03_eda_analysis.ipynb` – Exploratory Data Analysis.
2. `Performance_Analytics.ipynb` – Mutual fund performance and benchmark analysis.
3. `05_advanced_analytics.ipynb` – Historical risk metrics and investor cohort analysis.

Open notebooks using Jupyter:

```powershell
jupyter lab
```

## Advanced Analytics Outputs

The following outputs are generated in `data/processed/`:

- `advanced_risk_metrics.csv`
- `fund_risk_analysis.csv`
- `investor_cohort_retention.csv`

The cohort retention heatmap is generated as a PNG chart.

Risk analysis includes historical VaR and CVaR at 95% and 99% confidence levels.

## Power BI Dashboard

Open `bluestock_mf_dashboard.pbix` using Power BI Desktop.

The dashboard contains four analytical pages:

1. Industry Overview
2. Fund Performance
3. Investor Analytics
4. SIP & Market Trends

## Data Limitations

- Investor transaction data is synthetically generated, as specified in the project brief.
- Historical VaR and CVaR are based on observed NAV returns and do not guarantee future risk.
- Cohort retention measures observed monthly transaction activity.
- Dataset results should not automatically be interpreted as current industry statistics.

## Project Status

Completed analytical components include data ingestion, cleaning, database loading, EDA, performance analysis, Power BI dashboard development and advanced risk analysis.

Final documentation, presentation and deployment are part of the submission stage.

## Author

Bluestock Fintech – Mutual Fund Analytics Capstone Project