
import pandas as pd

file_path = "data/processed/life_tables.parquet"

df = pd.read_parquet(file_path)

print("DATA VALIDATION")
print("=" * 40)

# 1. Check duplicate records
duplicates = df.duplicated(
    subset=["LocID", "Time", "AgeGrpStart"]
).sum()

print("Duplicate records:", duplicates)

# 2. Check missing values
print("\nMissing values:")
print(df[["qx", "lx", "ex"]].isna().sum())

# 3. Check invalid values
print("\nInvalid values:")
print("qx below 0:", (df["qx"] < 0).sum())
print("qx above 1:", (df["qx"] > 1).sum())
print("lx below 0:", (df["lx"] < 0).sum())
print("ex below 0:", (df["ex"] < 0).sum())

# 4. Check historical and projection boundary
print("\nPeriod boundaries:")
print(df.groupby("PeriodType")["Time"].agg(["min", "max"]))

# 5. Check Egypt
print("\nEgypt sample:")
egypt = df[
    (df["Location"] == "Egypt") &
    (df["AgeGrpStart"] == 0) &
    (df["Time"].isin([1950, 2000, 2023, 2024, 2050, 2100]))
]

print(egypt[["Time", "qx", "lx", "ex", "PeriodType"]].to_string(index=False))

print("\nVALIDATION COMPLETED")
