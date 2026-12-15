
import pandas as pd
from pathlib import Path

files = sorted(Path("data/raw").glob("*.csv.gz"))

for file in files:
    print("\n" + "=" * 65)
    print(file.name)

    rows = []

    for chunk in pd.read_csv(
        file,
        usecols=[
            "Location", "LocTypeID", "Time",
            "AgeGrp", "AgeGrpStart", "ex", "qx", "lx"
        ],
        chunksize=250_000
    ):
        egypt = chunk[
            (chunk["Location"] == "Egypt") &
            (chunk["LocTypeID"] == 4) &
            (chunk["Time"].isin([1950, 2000, 2023, 2024, 2050, 2100])) &
            (chunk["AgeGrpStart"].isin([0, 20, 40, 60, 80, 100]))
        ]

        if not egypt.empty:
            rows.append(egypt)

    if rows:
        result = pd.concat(rows).sort_values(["Time", "AgeGrpStart"])

        print(result[
            ["Time", "AgeGrp", "AgeGrpStart", "ex", "qx", "lx"]
        ].to_string(index=False))
    else:
        print("No matching Egypt records found.")
