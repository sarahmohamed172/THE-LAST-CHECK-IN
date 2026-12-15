
import pandas as pd
from pathlib import Path

files = sorted(Path("data/raw").glob("*.csv.gz"))

for file in files:
    print("\n" + "=" * 65)
    print("FILE:", file.name)

    total_rows = 0
    locations = set()
    years = set()
    sexes = set()
    ages = set()
    missing = {}

    for chunk in pd.read_csv(file, chunksize=250_000):
        total_rows += len(chunk)

        locations.update(chunk["Location"].dropna().unique())
        years.update(chunk["Time"].dropna().unique())
        sexes.update(chunk["Sex"].dropna().unique())
        ages.update(chunk["AgeGrpStart"].dropna().unique())

        for col in ["Location", "Time", "Sex", "AgeGrpStart",
                    "qx", "lx", "ex"]:
            missing[col] = missing.get(col, 0) + chunk[col].isna().sum()

    print("Total rows:", total_rows)
    print("Number of locations:", len(locations))
    print("Year range:", min(years), "-", max(years))
    print("Years available:", len(years))
    print("Sex categories:", sorted(sexes))
    print("Age groups:", len(ages))
    print("Age range:", min(ages), "-", max(ages))

    print("\nMissing values:")
    for col, count in missing.items():
        print(f"{col}: {count}")

    print("\nSample locations:")
    print(sorted(locations)[:15])
