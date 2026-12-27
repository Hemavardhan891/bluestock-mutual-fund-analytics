
import pandas as pd
from pathlib import Path

RAW_DIR = Path("data/raw")
OUTPUT_FILE = Path("data/processed/dataset_columns.txt")

files = sorted(
    file for file in RAW_DIR.glob("*.csv")
    if file.name[:2].isdigit()
)

with OUTPUT_FILE.open("w", encoding="utf-8") as report:
    for file in files:
        try:
            df = pd.read_csv(file)
            report.write(f"\n{'=' * 60}\n")
            report.write(f"FILE: {file.name}\n")
            report.write(f"ROWS: {len(df)}\n")
            report.write(f"COLUMNS: {list(df.columns)}\n")
            report.write(f"DATA TYPES:\n{df.dtypes.to_string()}\n")
            report.write(f"MISSING VALUES:\n{df.isnull().sum().to_string()}\n")
        except Exception as error:
            report.write(f"\nERROR: {file.name}: {error}\n")

print(f"Inspection complete. Report saved to: {OUTPUT_FILE}")
