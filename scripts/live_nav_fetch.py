"""
Fetch live historical NAV for the six schemes specified in the Bluestock brief.

Run from project root:
    python scripts/live_nav_fetch.py

Requires internet access. Original supplied CSVs are not overwritten.
"""
from pathlib import Path
import time
import requests
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"

SCHEMES = {
    "HDFC_Top_100_Direct": "125497",
    "SBI_Bluechip": "119551",
    "ICICI_Bluechip": "120503",
    "Nippon_Large_Cap": "118632",
    "Axis_Bluechip": "119092",
    "Kotak_Bluechip": "120841",
}

def fetch_scheme_nav(session: requests.Session, name: str, code: str) -> pd.DataFrame:
    """Fetch one MFAPI scheme and return normalized NAV records."""
    url = f"https://api.mfapi.in/mf/{code}"
    response = session.get(url, timeout=30)
    response.raise_for_status()
    payload = response.json()

    if "data" not in payload or not isinstance(payload["data"], list):
        raise ValueError(f"Unexpected API response for {name} ({code}).")

    df = pd.DataFrame(payload["data"])
    required = {"date", "nav"}
    if not required.issubset(df.columns):
        raise ValueError(f"API response for {name} is missing {required - set(df.columns)}")

    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
    df["amfi_code"] = str(code)
    df["scheme_label"] = name

    df = df.dropna(subset=["date", "nav"])
    df = df.loc[df["nav"] > 0]
    df = df.drop_duplicates(subset=["amfi_code", "date"])
    df = df.sort_values("date").reset_index(drop=True)

    return df[["amfi_code", "scheme_label", "date", "nav"]]

def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers.update({"User-Agent": "Bluestock-MF-Capstone-Student-Project/1.0"})

    summary = []
    for name, code in SCHEMES.items():
        try:
            df = fetch_scheme_nav(session, name, code)
            output = RAW_DIR / f"mfapi_{code}_{name}.csv"
            df.to_csv(output, index=False, date_format="%Y-%m-%d")
            summary.append({
                "scheme": name,
                "amfi_code": code,
                "rows": len(df),
                "first_date": df["date"].min().date().isoformat() if not df.empty else None,
                "last_date": df["date"].max().date().isoformat() if not df.empty else None,
                "status": "SUCCESS",
                "file": output.name,
            })
            print(f"SUCCESS: {name} ({code}) — {len(df):,} rows -> {output}")
        except (requests.RequestException, ValueError, KeyError) as exc:
            summary.append({
                "scheme": name, "amfi_code": code, "rows": 0,
                "first_date": None, "last_date": None,
                "status": f"FAILED: {exc}", "file": None,
            })
            print(f"FAILED: {name} ({code}) — {exc}")
        time.sleep(0.5)  # Be polite to the public API.

    pd.DataFrame(summary).to_csv(
        RAW_DIR / "mfapi_fetch_summary.csv", index=False
    )
    print("\nFetch summary saved to data/raw/mfapi_fetch_summary.csv")

if __name__ == "__main__":
    main()
