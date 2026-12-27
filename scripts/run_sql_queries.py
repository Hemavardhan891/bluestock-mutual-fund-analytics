
from pathlib import Path
import sqlite3

BASE_DIR = Path(__file__).resolve().parent.parent

DB_FILE = BASE_DIR / "data" / "db" / "bluestock_mf.db"
SQL_FILE = BASE_DIR / "sql" / "queries.sql"

if not DB_FILE.exists():
    raise FileNotFoundError(f"Database not found: {DB_FILE}")

if not SQL_FILE.exists():
    raise FileNotFoundError(f"SQL file not found: {SQL_FILE}")

sql_text = SQL_FILE.read_text(encoding="utf-8")

queries = [
    query.strip()
    for query in sql_text.split(";")
    if query.strip()
]

with sqlite3.connect(DB_FILE) as conn:

    print("BLUESTOCK MUTUAL FUND ANALYTICS")
    print("=" * 55)

    for number, query in enumerate(queries, start=1):

        print(f"\nQUERY {number}")
        print("-" * 55)

        try:
            cursor = conn.execute(query)

            if cursor.description is None:
                print("SQL command executed successfully.")
                continue

            columns = [column[0] for column in cursor.description]
            rows = cursor.fetchall()

            print(" | ".join(columns))

            for row in rows[:15]:
                print(" | ".join(str(value) for value in row))

            print(f"\nRows returned: {len(rows)}")

        except sqlite3.Error as error:
            print(f"SQL ERROR: {error}")

print("\n" + "=" * 55)
print("SQL EXECUTION FINISHED")
print(f"Total statements processed: {len(queries)}")
