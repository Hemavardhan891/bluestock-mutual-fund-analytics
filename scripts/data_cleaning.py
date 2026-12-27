
from pathlib import Path
import pandas as pd
import numpy as np

# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

quality_report = []


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def load_csv(filename):
    path = RAW_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    df = pd.read_csv(path)
    df.columns = df.columns.str.strip().str.lower()

    return df


def clean_dates(df, columns):
    for column in columns:
        if column in df.columns:
            df[column] = pd.to_datetime(
                df[column], errors="coerce"
            )

    return df


def clean_identifiers(df, columns):
    for column in columns:
        if column in df.columns:
            df[column] = (
                df[column]
                .astype("string")
                .str.strip()
            )

    return df


def clean_text(df):
    for column in df.select_dtypes(
        include=["object", "string"]
    ).columns:
        df[column] = df[column].str.strip()

    return df


def remove_exact_duplicates(df):
    before = len(df)
    df = df.drop_duplicates().copy()
    removed = before - len(df)

    return df, removed


def save_dataset(df, filename, removed_duplicates):
    output_path = PROCESSED_DIR / filename
    df.to_csv(output_path, index=False)

    quality_report.append({
        "dataset": filename,
        "rows_after_cleaning": len(df),
        "columns": len(df.columns),
        "missing_values": int(df.isna().sum().sum()),
        "duplicates_removed": removed_duplicates
    })

    print(
        f"SUCCESS: {filename} | "
        f"Rows: {len(df)} | "
        f"Duplicates removed: {removed_duplicates}"
    )


# --------------------------------------------------
# 1. FUND MASTER
# --------------------------------------------------

df = load_csv("01_fund_master.csv")

df = clean_identifiers(
    df, ["amfi_code", "sebi_category_code"]
)

df = clean_dates(df, ["launch_date"])
df = clean_text(df)

df, duplicates = remove_exact_duplicates(df)

save_dataset(df, "clean_fund_master.csv", duplicates)


# --------------------------------------------------
# 2. NAV HISTORY
# --------------------------------------------------

df = load_csv("02_nav_history.csv")

df = clean_identifiers(df, ["amfi_code"])
df = clean_dates(df, ["date"])

df["nav"] = pd.to_numeric(
    df["nav"], errors="coerce"
)

df = clean_text(df)

# Remove exact duplicate rows
df, duplicates = remove_exact_duplicates(df)

# Check scheme-date duplicate combinations
duplicate_keys = df.duplicated(
    subset=["amfi_code", "date"], keep=False
).sum()

# Sort NAV history
df = df.sort_values(
    ["amfi_code", "date"]
).reset_index(drop=True)

# Validate NAV values
invalid_nav = (
    df["nav"].isna() | (df["nav"] <= 0)
)

print("Invalid NAV records:", int(invalid_nav.sum()))
print("Duplicate scheme-date records:", int(duplicate_keys))

# Do not silently remove invalid NAV observations.
# Preserve them for review in the quality report.

save_dataset(df, "clean_nav.csv", duplicates)


# --------------------------------------------------
# 3. AUM BY FUND HOUSE
# --------------------------------------------------

df = load_csv("03_aum_by_fund_house.csv")

df = clean_dates(df, ["date"])
df = clean_text(df)

numeric_columns = [
    "aum_lakh_crore",
    "aum_crore",
    "num_schemes"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df, duplicates = remove_exact_duplicates(df)

save_dataset(df, "clean_aum.csv", duplicates)


# --------------------------------------------------
# 4. MONTHLY SIP INFLOWS
# --------------------------------------------------

df = load_csv("04_monthly_sip_inflows.csv")

df = clean_dates(df, ["month"])
df = clean_text(df)

numeric_columns = [
    "sip_inflow_crore",
    "active_sip_accounts_crore",
    "new_sip_accounts_lakh",
    "sip_aum_lakh_crore",
    "yoy_growth_pct"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Preserve the 12 unavailable YoY growth values as null.
df, duplicates = remove_exact_duplicates(df)

save_dataset(df, "clean_monthly_sip.csv", duplicates)


# --------------------------------------------------
# 5. CATEGORY INFLOWS
# --------------------------------------------------

df = load_csv("05_category_inflows.csv")

df = clean_dates(df, ["month"])
df = clean_text(df)

df["net_inflow_crore"] = pd.to_numeric(
    df["net_inflow_crore"], errors="coerce"
)

df, duplicates = remove_exact_duplicates(df)

save_dataset(df, "clean_category_inflows.csv", duplicates)


# --------------------------------------------------
# 6. INDUSTRY FOLIO COUNT
# --------------------------------------------------

df = load_csv("06_industry_folio_count.csv")

df = clean_dates(df, ["month"])
df = clean_text(df)

numeric_columns = [
    "total_folios_crore",
    "equity_folios_crore",
    "debt_folios_crore",
    "hybrid_folios_crore",
    "others_folios_crore"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df, duplicates = remove_exact_duplicates(df)

save_dataset(df, "clean_industry_folios.csv", duplicates)


# --------------------------------------------------
# 7. SCHEME PERFORMANCE
# --------------------------------------------------

df = load_csv("07_scheme_performance.csv")

df = clean_identifiers(df, ["amfi_code"])
df = clean_text(df)

numeric_columns = [
    "return_1yr_pct",
    "return_3yr_pct",
    "return_5yr_pct",
    "benchmark_3yr_pct",
    "alpha",
    "beta",
    "sharpe_ratio",
    "sortino_ratio",
    "std_dev_ann_pct",
    "max_drawdown_pct",
    "aum_crore",
    "expense_ratio_pct",
    "morningstar_rating"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Flag unusual expense ratios for review.
df["expense_ratio_flag"] = np.where(
    df["expense_ratio_pct"].between(0.1, 2.5),
    "Valid",
    "Review"
)

# Flag negative Sharpe ratios; they are not automatically invalid.
df["sharpe_flag"] = np.where(
    df["sharpe_ratio"] < 0,
    "Negative Sharpe",
    "Non-negative Sharpe"
)

df, duplicates = remove_exact_duplicates(df)

save_dataset(df, "clean_performance.csv", duplicates)


# --------------------------------------------------
# 8. INVESTOR TRANSACTIONS
# --------------------------------------------------

df = load_csv("08_investor_transactions.csv")

df = clean_identifiers(
    df, ["investor_id", "amfi_code"]
)

df = clean_dates(df, ["transaction_date"])
df = clean_text(df)

df["amount_inr"] = pd.to_numeric(
    df["amount_inr"], errors="coerce"
)

df["annual_income_lakh"] = pd.to_numeric(
    df["annual_income_lakh"], errors="coerce"
)

# Standardize transaction type labels.
df["transaction_type"] = (
    df["transaction_type"]
    .str.strip()
    .str.lower()
    .str.replace(r"[\s_-]+", "", regex=True)
    .map({
        "sip": "SIP",
        "lumpsum": "Lumpsum",
        "redemption": "Redemption"
    })
    .fillna(df["transaction_type"])
)

# Validate, but preserve records for review.
df["amount_validation"] = np.where(
    df["amount_inr"] > 0,
    "Valid",
    "Review"
)

df["kyc_validation"] = np.where(
    df["kyc_status"].str.lower().isin(
        ["verified", "pending", "rejected"]
    ),
    "Valid",
    "Review"
)

df, duplicates = remove_exact_duplicates(df)

save_dataset(
    df, "clean_transactions.csv", duplicates
)


# --------------------------------------------------
# 9. PORTFOLIO HOLDINGS
# --------------------------------------------------

df = load_csv("09_portfolio_holdings.csv")

df = clean_identifiers(
    df, ["amfi_code", "stock_symbol"]
)

df = clean_dates(df, ["portfolio_date"])
df = clean_text(df)

numeric_columns = [
    "weight_pct",
    "market_value_cr",
    "current_price_inr"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df, duplicates = remove_exact_duplicates(df)

save_dataset(df, "clean_portfolio_holdings.csv", duplicates)


# --------------------------------------------------
# 10. BENCHMARK INDICES
# --------------------------------------------------

df = load_csv("10_benchmark_indices.csv")

df = clean_dates(df, ["date"])
df = clean_text(df)

df["close_value"] = pd.to_numeric(
    df["close_value"], errors="coerce"
)

df, duplicates = remove_exact_duplicates(df)

df = df.sort_values(
    ["index_name", "date"]
).reset_index(drop=True)

save_dataset(df, "clean_benchmark_indices.csv", duplicates)


# --------------------------------------------------
# DATA QUALITY REPORT
# --------------------------------------------------

report_df = pd.DataFrame(quality_report)

report_path = PROCESSED_DIR / "data_quality_report.csv"

report_df.to_csv(report_path, index=False)

print("\n" + "=" * 55)
print("DAY 2 DATA CLEANING COMPLETED")
print("=" * 55)

print(report_df.to_string(index=False))

print("\nData quality report saved to:", report_path)
print("Cleaned datasets saved in:", PROCESSED_DIR)
