# Bluestock Mutual Fund Capstone — Day 1 Data Inspection

This report describes the 10 CSV files supplied with the capstone. It is an initial inspection, not a replacement for the cleaning and validation steps in Day 2.

- Total records across the 10 files: **87,533**
- Schemes in fund master: **40**
- NAV records: **46,000** (1,150 per scheme)
- Investor IDs: **5,000**
- Investor transaction records: **32,778**

## File inventory

| File | Rows | Columns | Missing cells | Exact duplicate rows |
|---|---:|---:|---:|---:|
| `01_fund_master.csv` | 40 | 15 | 0 | 0 |
| `02_nav_history.csv` | 46,000 | 3 | 0 | 0 |
| `03_aum_by_fund_house.csv` | 90 | 5 | 0 | 0 |
| `04_monthly_sip_inflows.csv` | 48 | 6 | 12 | 0 |
| `05_category_inflows.csv` | 144 | 3 | 0 | 0 |
| `06_industry_folio_count.csv` | 21 | 6 | 0 | 0 |
| `07_scheme_performance.csv` | 40 | 19 | 0 | 0 |
| `08_investor_transactions.csv` | 32,778 | 13 | 0 | 0 |
| `09_portfolio_holdings.csv` | 322 | 8 | 0 | 0 |
| `10_benchmark_indices.csv` | 8,050 | 3 | 0 | 0 |

## Initial validation findings

- Fund-master AMFI codes absent from NAV history: **0**.
- NAV AMFI codes absent from fund master: **0**.
- Transaction AMFI codes absent from fund master: **0**.
- Performance AMFI codes absent from fund master: **0**.
- Portfolio holding AMFI codes absent from fund master: **0**.
- NAV date range: **2022-01-03 to 2026-05-29**.
- NAV values less than or equal to zero: **0**.
- Transaction dates: **2024-01-01 to 2025-05-30**.
- Transaction amounts less than or equal to zero: **0**.
- Portfolio holdings cover **34 of 40 schemes**; do not treat the remaining schemes as automatically invalid.
- Benchmark index series present: **BSE_SMALLCAP, CRISIL_GILT, CRISIL_LIQUID, NIFTY100, NIFTY50, NIFTY500, NIFTY_MIDCAP150**.
- SIP YoY growth missing cells: **12**; these are at the start of the supplied series, where a prior-year comparison is unavailable. Preserve as null rather than replacing with zero.

## Important modelling notes

1. Keep `amfi_code` as text in the cleaned data and database, even though the CSV parser may infer it as an integer. It is an identifier, not a quantity.
2. `fund_master.category` is a broad classification (for example, Equity/Debt), while `scheme_performance.category` is a more detailed category (for example, Large Cap). Preserve the distinction and document any mapping.
3. `scheme_performance.csv` contains precomputed metrics. Day 4 should independently recompute metrics from NAV and benchmark history, then compare results; do not blindly reuse supplied metric columns.
4. The project brief states that investor transactions are synthetically generated. Clearly disclose this in the final report.
5. The source PDF describes a 5-table star schema in one section but lists additional fact tables elsewhere. Agree the final model with the mentor/team before locking the schema.
6. The task board mentions eight dashboard tables, while the detailed schema inventory is not fully consistent. Confirm the required table count rather than creating arbitrary tables.

## Day 1 live NAV fetch list

| Scheme | AMFI code |
|---|---:|
| HDFC Top 100 Direct (brief's anchor example) | 125497 |
| SBI Bluechip | 119551 |
| ICICI Bluechip | 120503 |
| Nippon Large Cap | 118632 |
| Axis Bluechip | 119092 |
| Kotak Bluechip | 120841 |

The API fetch script is included, but live API retrieval must be run on your Windows machine with an internet connection. The supplied CSV files remain unchanged in `data/raw/`.