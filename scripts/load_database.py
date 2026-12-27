
from pathlib import Path
import sqlite3
import pandas as pd

# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DB_DIR = BASE_DIR / "data" / "db"
SCHEMA_FILE = BASE_DIR / "sql" / "schema.sql"

DB_DIR.mkdir(parents=True, exist_ok=True)

DB_FILE = DB_DIR / "bluestock_mf.db"


# --------------------------------------------------
# DATASET TO TABLE MAPPING
# --------------------------------------------------

DATASETS = {
    "clean_fund_master.csv": "dim_fund",
    "clean_nav.csv": "fact_nav",
    "clean_aum.csv": "fact_aum",
    "clean_transactions.csv": "fact_transactions",
    "clean_performance.csv": "fact_performance",
    "clean_monthly_sip.csv": "fact_monthly_sip",
    "clean_category_inflows.csv": "fact_category_inflows",
    "clean_industry_folios.csv": "fact_industry_folios",
    "clean_portfolio_holdings.csv": "fact_portfolio_holdings",
    "clean_benchmark_indices.csv": "fact_benchmark_indices"
}


# --------------------------------------------------
# COLUMN RENAMING
# --------------------------------------------------

COLUMN_RENAMES = {
    "fact_nav": {
        "date": "nav_date"
    },
    "fact_aum": {
        "date": "aum_date"
    },
    "fact_benchmark_indices": {
        "date": "benchmark_date"
    }
}


# --------------------------------------------------
# LOAD SCHEMA
# --------------------------------------------------

if not SCHEMA_FILE.exists():
    raise FileNotFoundError(
        f"Schema file not found: {SCHEMA_FILE}"
    )

if DB_FILE.exists():
    print("Existing database found. Adding data to it.")
else:
    print("Creating a new SQLite database.")


with sqlite3.connect(DB_FILE) as conn:

    # Enable foreign key validation
    conn.execute("PRAGMA foreign_keys = ON")

    # Create database tables
    schema = SCHEMA_FILE.read_text(encoding="utf-8")
    conn.executescript(schema)

    print("\nDatabase schema created successfully.")

    # --------------------------------------------------
    # LOAD ALL CLEANED DATASETS
    # --------------------------------------------------

    for filename, table_name in DATASETS.items():

        file_path = PROCESSED_DIR / filename

        if not file_path.exists():
            raise FileNotFoundError(
                f"Cleaned dataset missing: {file_path}"
            )

        # Keep scheme codes as text identifiers
        dtype = {}

        if table_name in [
            "dim_fund",
            "fact_nav",
            "fact_transactions",
            "fact_performance",
            "fact_portfolio_holdings"
        ]:
            dtype["amfi_code"] = "string"

        if table_name == "fact_transactions":
            dtype["investor_id"] = "string"

        df = pd.read_csv(file_path, dtype=dtype)

        # Rename columns to match database schema
        if table_name in COLUMN_RENAMES:
            df = df.rename(
                columns=COLUMN_RENAMES[table_name]
            )

        # Insert data
        df.to_sql(
            table_name,
            conn,
            if_exists="append",
            index=False,
            chunksize=1000
        )

        print(
            f"LOADED: {table_name} | "
            f"Records: {len(df)}"
        )

    # --------------------------------------------------
    # VERIFY DATABASE TABLES
    # --------------------------------------------------

    print("\nDATABASE VERIFICATION")
    print("-" * 45)

    cursor = conn.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name NOT LIKE 'sqlite_%'
        ORDER BY name
    """)

    tables = cursor.fetchall()

    for (table,) in tables:
        cursor.execute(
            f'SELECT COUNT(*) FROM "{table}"'
        )
        count = cursor.fetchone()[0]

        print(f"{table}: {count} records")

    # Check foreign key integrity
    violations = conn.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

    if violations:
        print("\nWARNING: Foreign key violations found:")
        for violation in violations:
            print(violation)
    else:
        print("\nForeign key integrity: PASSED")

print("\n" + "=" * 50)
print("DATABASE LOADING COMPLETED")
print("=" * 50)
print(f"Database location: {DB_FILE}")
