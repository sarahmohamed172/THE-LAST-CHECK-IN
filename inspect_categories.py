
import pandas as pd
from pathlib import Path

file = Path("data/raw/WPP2024_Life_Table_Complete_Medium_Both_1950-2023.csv.gz")

types = set()
age_groups = set()
iso_codes = set()
egypt = set()

columns = [
    "Location", "LocTypeID", "LocTypeName",
    "ISO3_code", "AgeGrp", "AgeGrpStart", "AgeGrpSpan"
]

for chunk in pd.read_csv(file, usecols=columns, chunksize=250_000):
    types.update(
        map(tuple, chunk[["LocTypeID", "LocTypeName"]]
            .drop_duplicates().values)
    )

    age_groups.update(
        map(tuple, chunk[["AgeGrp", "AgeGrpStart", "AgeGrpSpan"]]
            .drop_duplicates().values)
    )

    iso_codes.update(chunk["ISO3_code"].dropna().unique())

    egypt.update(
        map(tuple, chunk[chunk["Location"] == "Egypt"][
            ["Location", "LocTypeID", "LocTypeName", "ISO3_code"]
        ].drop_duplicates().values)
    )

print("\nLOCATION TYPES:")
for item in sorted(types, key=lambda x: str(x[0])):
    print(item)

print("\nUNIQUE ISO3 CODES:", len(iso_codes))
print("\nEGYPT:")
for item in egypt:
    print(item)

print("\nLAST 10 AGE GROUPS:")
for item in sorted(age_groups, key=lambda x: x[1])[-10:]:
    print(item)
