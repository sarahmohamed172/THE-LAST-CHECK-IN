
import pandas as pd

from pathlib import Path


# 1. LOAD PROCESSED DATA

DATA_PATH = Path("data/processed/life_tables.parquet")

df = pd.read_parquet(DATA_PATH)

# COUNTRY NAME MAPPING

COUNTRY_ALIASES = {
    "usa": "United States of America",
    "us": "United States of America",
    "united states": "United States of America",

    "uk": "United Kingdom",
    "uae": "United Arab Emirates",

    "tanzania": "United Republic of Tanzania"
}


# 2. GET LIFE EXPECTANCY


def get_life_expectancy(country, year, age=0):

    # Convert common country names to official names
    country_key = country.strip().lower()

    official_name = COUNTRY_ALIASES.get(
        country_key,
        country.strip()
    )

    result = df[
        (df["Location"].str.lower() == official_name.lower()) &
        (df["Time"] == year) &
        (df["AgeGrpStart"] == age)
    ]

    if result.empty:
        raise ValueError(
            f"No data found for {country}, year {year}, age {age}"
        )

    row = result.iloc[0]

    return {
        "country": row["Location"],
        "year": year,
        "age": age,
        "remaining_life_expectancy": round(row["ex"], 2),
        "expected_age": round(age + row["ex"], 2),
        "period_type": row["PeriodType"]
    }


# 3. TEST THE FUNCTION

result = get_life_expectancy(
    country="Egypt",
    year=2023,
    age=20
)

print("LIFE EXPECTANCY RESULT")
print("=" * 40)

for key, value in result.items():
    print(f"{key}: {value}")


# 4. COMPARE TWO YEARS

def compare_years(country, year1, year2, age=0):

    result1 = get_life_expectancy(country, year1, age)
    result2 = get_life_expectancy(country, year2, age)

    difference = (
        result2["remaining_life_expectancy"]
        - result1["remaining_life_expectancy"]
    )

    return {
        "country": country,
        "age": age,
        "first_year": year1,
        "first_value": result1["remaining_life_expectancy"],
        "second_year": year2,
        "second_value": result2["remaining_life_expectancy"],
        "difference": round(difference, 2)
    }


# 5. TEST YEAR COMPARISON

comparison = compare_years(
    country="Egypt",
    year1=1950,
    year2=2023,
    age=0
)

print("\nYEAR COMPARISON")
print("=" * 40)

for key, value in comparison.items():
    print(f"{key}: {value}")


# 6. COMPARE COUNTRIES


def compare_countries(countries, year, age=0):

    results = []
    unavailable = []

    for country in countries:

        try:
            result = get_life_expectancy(
                country=country,
                year=year,
                age=age
            )

            results.append({
                "country": result["country"],
                "life_expectancy": result["remaining_life_expectancy"]
            })

        except ValueError:
            unavailable.append(country)

    comparison = pd.DataFrame(results)

    if not comparison.empty:
        comparison = comparison.sort_values(
            by="life_expectancy",
            ascending=False
        ).reset_index(drop=True)

    return comparison, unavailable

# SURVIVAL ANALYSIS

def get_survival_analysis(country, year):

    country_key = country.strip().lower()

    official_name = COUNTRY_ALIASES.get(
        country_key,
        country.strip()
    )

    result = df[
        (df["Location"].str.lower() == official_name.lower()) &
        (df["Time"] == year)
    ].copy()

    if result.empty:
        raise ValueError(
            f"No data found for {country}, year {year}"
        )

    result = result.sort_values("AgeGrpStart")

    result["survival_percentage"] = (
        result["lx"] / 100000
    ) * 100

    return result[
        [
            "AgeGrp",
            "AgeGrpStart",
            "lx",
            "survival_percentage"
        ]
    ].reset_index(drop=True)



def get_mortality_risk(country, year):
    country_clean = country.strip().lower()

    official_country = COUNTRY_ALIASES.get(
        country_clean,
        country.strip()
    )

    result = df[
        (df["Location"].str.lower() == official_country.lower()) &
        (df["Time"] == year)
    ].copy()

    if result.empty:
        raise ValueError(
            f"No mortality data found for {country} in {year}"
        )

    result = result.sort_values(
        by="AgeGrpStart"
    )

    result["mortality_percentage"] = result["qx"] * 100

    return result[
        [
            "AgeGrp",
            "AgeGrpStart",
            "qx",
            "mortality_percentage"
        ]
    ].reset_index(drop=True)


# AGE GROUP ANALYSIS

def get_age_group_analysis(country, year):

    mortality = get_mortality_risk(
        country=country,
        year=year
    )

    result = mortality.sort_values(
        by="mortality_percentage",
        ascending=False
    ).reset_index(drop=True)

    result.insert(
        0,
        "risk_rank",
        range(1, len(result) + 1)
    )

    return result[
        [
            "risk_rank",
            "AgeGrp",
            "AgeGrpStart",
            "mortality_percentage"
        ]
    ]


# SUMMARY STATISTICS

def get_country_summary(country, year):

    life_result = get_life_expectancy(
        country=country,
        year=year,
        age=0
    )

    survival = get_survival_analysis(
        country=country,
        year=year
    )

    mortality = get_mortality_risk(
        country=country,
        year=year
    )

    age_60 = survival[
        survival["AgeGrpStart"] == 60
    ]

    age_80 = survival[
        survival["AgeGrpStart"] == 80
    ]

    return {
        "country": life_result["country"],
        "year": year,
        "life_expectancy_at_birth":
            life_result["remaining_life_expectancy"],
        "survival_at_60": (
            round(float(age_60.iloc[0]["survival_percentage"]), 2)
            if not age_60.empty else None
        ),
        "survival_at_80": (
            round(float(age_80.iloc[0]["survival_percentage"]), 2)
            if not age_80.empty else None
        ),
        "highest_mortality_risk": round(
            float(mortality["mortality_percentage"].max()), 2
        ),
        "lowest_mortality_risk": round(
            float(mortality["mortality_percentage"].min()), 4
        ),
        "age_groups_count": len(mortality)
    }

# HISTORICAL TREND ANALYSIS

def get_historical_trend(country, start_year, end_year):

    country_clean = country.strip().lower()

    official_country = COUNTRY_ALIASES.get(
        country_clean,
        country.strip()
    )

    result = df[
        (df["Location"].str.lower() == official_country.lower()) &
        (df["Time"] >= start_year) &
        (df["Time"] <= end_year) &
        (df["AgeGrpStart"] == 0)
    ].copy()

    if result.empty:
        raise ValueError(
            f"No historical data found for {country}"
        )

    result = result.sort_values(
        by="Time"
    ).reset_index(drop=True)

    first_value = float(result.iloc[0]["ex"])
    last_value = float(result.iloc[-1]["ex"])

    total_change = last_value - first_value

    years_count = (
        result.iloc[-1]["Time"] - result.iloc[0]["Time"]
    )

    average_annual_change = (
        total_change / years_count
        if years_count > 0 else 0
    )

    return {
        "country": result.iloc[0]["Location"],
        "start_year": int(result.iloc[0]["Time"]),
        "end_year": int(result.iloc[-1]["Time"]),
        "starting_life_expectancy": round(first_value, 2),
        "ending_life_expectancy": round(last_value, 2),
        "highest_life_expectancy": round(
            float(result["ex"].max()), 2
        ),
        "lowest_life_expectancy": round(
            float(result["ex"].min()), 2
        ),
        "total_change": round(total_change, 2),
        "average_annual_change": round(
            average_annual_change, 3
        ),
        "yearly_data": result[["Time", "ex"]].copy()
    }


# TREND DATA FOR VISUALIZATION

def get_trend_data(country, start_year, end_year):

    country_clean = country.strip().lower()

    official_country = COUNTRY_ALIASES.get(
        country_clean,
        country.strip()
    )

    result = df[
        (df["Location"].str.lower() == official_country.lower()) &
        (df["Time"] >= start_year) &
        (df["Time"] <= end_year) &
        (df["AgeGrpStart"] == 0)
    ].copy()

    if result.empty:
        raise ValueError(
            f"No trend data found for {country}"
        )

    result = result.sort_values(
        by="Time"
    ).reset_index(drop=True)

    return result[
        ["Location", "Time", "ex", "PeriodType"]
    ].rename(
        columns={
            "Location": "Country",
            "Time": "Year",
            "ex": "Life Expectancy",
            "PeriodType": "Period Type"
        }
    )


# 7. TEST COUNTRY COMPARISON

countries_comparison, unavailable = compare_countries(
    countries=[
        "Egypt",
        "Japan",
        "USA",
        "Brazil",
        "Atlantis"
    ],
    year=2023,
    age=0
)

print("\nCOUNTRY COMPARISON")
print("=" * 40)

print(countries_comparison.to_string(index=False))

print("\nUnavailable countries:", unavailable)



# 8. TEST COUNTRY ALIAS

usa_result = get_life_expectancy(
    country="USA",
    year=2023,
    age=0
)

print("\nCOUNTRY ALIAS TEST")
print("=" * 40)
print(usa_result)


# 9. TEST FUTURE PROJECTIONS

print("\nFUTURE PROJECTION TEST")
print("=" * 40)

for year in [2023, 2024, 2050, 2100]:

    result = get_life_expectancy(
        country="Egypt",
        year=year,
        age=0
    )

    print(
        year,
        "|",
        result["remaining_life_expectancy"],
        "|",
        result["period_type"]
    )


# 10. TEST SURVIVAL ANALYSIS

survival = get_survival_analysis(
    country="Egypt",
    year=2023
)

print("\nSURVIVAL ANALYSIS")
print("=" * 40)

print(
    survival[
        survival["AgeGrpStart"].isin([0, 20, 40, 60, 80, 100])
    ].to_string(index=False)
)


# 11. TEST MORTALITY RISK

mortality = get_mortality_risk(
    country="Egypt",
    year=2023
)

print("\nMORTALITY RISK ANALYSIS")
print("=" * 40)

print(
    mortality[
        mortality["AgeGrpStart"].isin([0, 20, 40, 60, 80, 100])
    ].to_string(index=False)
)


# 12. TEST AGE GROUP ANALYSIS

age_analysis = get_age_group_analysis(
    country="Egypt",
    year=2023
)

print("\nAGE GROUP ANALYSIS")
print("=" * 40)

print(age_analysis.head(10).to_string(index=False))


# 13. TEST COUNTRY SUMMARY

summary = get_country_summary(
    country="Egypt",
    year=2023
)

print("\nCOUNTRY SUMMARY")
print("=" * 40)

for key, value in summary.items():
    print(f"{key}: {value}")


# 14. TEST HISTORICAL TREND

trend = get_historical_trend(
    country="Egypt",
    start_year=1950,
    end_year=2023
)

print("\nHISTORICAL TREND ANALYSIS")
print("=" * 40)

for key, value in trend.items():
    if key != "yearly_data":
        print(f"{key}: {value}")

print("\nFIRST 5 YEARS:")
print(trend["yearly_data"].head().to_string(index=False))

print("\nLAST 5 YEARS:")
print(trend["yearly_data"].tail().to_string(index=False))


# 15. TEST TREND DATA

trend_data = get_trend_data(
    country="Egypt",
    start_year=2020,
    end_year=2030
)

print("\nTREND DATA FOR VISUALIZATION")
print("=" * 40)

print(trend_data.to_string(index=False))

print("\nPERIOD COUNTS:")
print(trend_data["Period Type"].value_counts())

