from pathlib import Path

PROJECT_DIR = Path(r"E:\bluestock_mf_capstone")

folders = [
    "data/processed",
    "data/db",
    "notebooks",
    "scripts",
    "sql",
    "dashboard",
    "reports"
]

print("DAY 7 PROJECT FILE CHECK")
print("=" * 50)

for folder in folders:
    path = PROJECT_DIR / folder

    print(f"\n{folder}")

    if path.exists():
        for file in path.iterdir():
            print("  ", file.name)
    else:
        print("   Folder not found")

print("\nRoot files:")
for file in PROJECT_DIR.iterdir():
    if file.is_file():
        print("  ", file.name)