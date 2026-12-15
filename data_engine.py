
import pandas as pd
from pathlib import Path

DATA_FOLDER = Path("data/raw")

historical_file = DATA_FOLDER / (
    "WPP2024_Life_Table_Complete_Medium_Both_1950-2023.csv.gz"
)

future_file = DATA_FOLDER / (
    "WPP2024_Life_Table_Complete_Medium_Both_2024-2100.csv.gz"
)

columns = [
    "LocID",
    "Location",
    "LocTypeID",
    "ISO3_code",
    "Time",
    "Sex",
    "AgeGrp",
    "AgeGrpStart",
    "AgeGrpSpan",
    "qx",
    "lx",
    "ex"
]

def load_data(file_path, period):
    print(f"Loading {period} data...")

    df = pd.read_csv(file_path, usecols=columns)

    df["PeriodType"] = period

    return df


historical = load_data(historical_file, "Historical")
future = load_data(future_file, "Projection")

data = pd.concat(
    [historical, future],
    ignore_index=True
)

# Keep countries and areas only
data = data[data["LocTypeID"] == 4].copy()

data["Time"] = data["Time"].astype(int)
data["AgeGrpStart"] = data["AgeGrpStart"].astype(int)

data = data.sort_values(
    ["Location", "Time", "AgeGrpStart"]
).reset_index(drop=True)

print("\nDATA ENGINE INITIALIZED")
print("-" * 40)

print("Total rows:", len(data))
print("Countries/areas:", data["Location"].nunique())
print("Years:", data["Time"].min(), "-", data["Time"].max())
print("Age range:", data["AgeGrpStart"].min(), "-", data["AgeGrpStart"].max())

print("\nPeriod distribution:")
print(data["PeriodType"].value_counts())

print("\nSample:")
print(data.head().to_string(index=False))

# Save the cleaned dataset
output_folder = Path("data/processed")
output_folder.mkdir(parents=True, exist_ok=True)

data.to_parquet(
    output_folder / "life_tables.parquet",
    index=False
)

print("\nProcessed dataset saved successfully!")
