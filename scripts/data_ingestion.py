"""
Bluestock MF Capstone — Day 1 CSV ingestion and initial validation.

Run from the project root:
    python scripts/data_ingestion.py

This script does not modify the source CSV files. It writes inspection outputs
to reports/ and a machine-readable inventory to data/processed/.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
REPORT_DIR = ROOT / "reports"

EXPECTED_FILES = [
    "01_fund_master.csv",
    "02_nav_history.csv",
    "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv",
    "05_category_inflows.csv",
    "06_industry_folio_count.csv",
    "07_scheme_performance.csv",
    "08_investor_transactions.csv",
    "09_portfolio_holdings.csv",
    "10_benchmark_indices.csv",
]

def read_source_csv(path: Path) -> pd.DataFrame:
    """Read a source CSV while preserving identifier columns as strings."""
    df = pd.read_csv(path, dtype={"amfi_code": "string", "investor_id": "string"})
    return df

def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    inventory = []
    datasets = {}

    for filename in EXPECTED_FILES:
        path = RAW_DIR / filename
        if not path.exists():
            raise FileNotFoundError(
                f"Required dataset not found: {path}. "
                "Place all 10 original Bluestock CSVs in data/raw/."
            )

        df = read_source_csv(path)
        datasets[filename] = df

        inventory.append({
            "file_name": filename,
            "rows": len(df),
            "columns": len(df.columns),
            "missing_cells": int(df.isna().sum().sum()),
            "exact_duplicate_rows": int(df.duplicated().sum()),
            "column_names": ", ".join(df.columns.astype(str)),
        })

        print(f"\n{'=' * 78}")
        print(f"FILE: {filename}")
        print(f"SHAPE: {df.shape}")
        print("\nDATA TYPES:")
        print(df.dtypes.to_string())
        print("\nFIRST FIVE ROWS:")
        print(df.head().to_string(index=False))
        print("\nMISSING VALUES:")
        print(df.isna().sum().to_string())
        print(f"\nEXACT DUPLICATE ROWS: {df.duplicated().sum()}")

    inventory_df = pd.DataFrame(inventory)
    inventory_df.to_csv(PROCESSED_DIR / "day1_dataset_inventory.csv", index=False)

    # Referential integrity checks. Keep IDs as strings for safe joins.
    fund_codes = set(datasets["01_fund_master.csv"]["amfi_code"].dropna())
    nav_codes = set(datasets["02_nav_history.csv"]["amfi_code"].dropna())
    transaction_codes = set(datasets["08_investor_transactions.csv"]["amfi_code"].dropna())
    performance_codes = set(datasets["07_scheme_performance.csv"]["amfi_code"].dropna())
    holding_codes = set(datasets["09_portfolio_holdings.csv"]["amfi_code"].dropna())

    checks = [
        ("fund_master_codes_missing_from_nav", sorted(fund_codes - nav_codes)),
        ("nav_codes_missing_from_fund_master", sorted(nav_codes - fund_codes)),
        ("transaction_codes_missing_from_fund_master", sorted(transaction_codes - fund_codes)),
        ("performance_codes_missing_from_fund_master", sorted(performance_codes - fund_codes)),
        ("holding_codes_missing_from_fund_master", sorted(holding_codes - fund_codes)),
    ]

    check_lines = ["# Day 1 Referential Integrity Checks", ""]
    for check_name, missing_codes in checks:
        status = "PASS" if not missing_codes else "REVIEW"
        check_lines.append(f"- **{check_name}: {status}** — {len(missing_codes)} unmatched code(s).")
        if missing_codes:
            check_lines.append(f"  - Values: {', '.join(missing_codes)}")

    check_lines += [
        "",
        "These are initial checks only. Day 2 must also validate dates, ranges, allowed categories, and natural-key uniqueness.",
    ]
    (REPORT_DIR / "day1_referential_checks.md").write_text(
        "\n".join(check_lines), encoding="utf-8"
    )

    print("\nDay 1 ingestion inspection completed.")
    print(f"Inventory saved to: {PROCESSED_DIR / 'day1_dataset_inventory.csv'}")
    print(f"Referential checks saved to: {REPORT_DIR / 'day1_referential_checks.md'}")

if __name__ == "__main__":
    main()
