
import matplotlib.pyplot as plt

from analysis_engine import get_trend_data


# Get Egypt's life expectancy data
trend_data = get_trend_data(
    country="Egypt",
    start_year=1950,
    end_year=2100
)

# Separate historical data from projections
historical = trend_data[
    trend_data["Period Type"] == "Historical"
]

projection = trend_data[
    trend_data["Period Type"] == "Projection"
]

# Create the chart
plt.figure(figsize=(14, 7))

plt.plot(
    historical["Year"],
    historical["Life Expectancy"],
    label="Historical",
    linewidth=2
)

plt.plot(
    projection["Year"],
    projection["Life Expectancy"],
    label="Projection",
    linewidth=2,
    linestyle="--"
)

# Mark the transition between historical and projected data
plt.axvline(
    x=2023,
    linestyle=":",
    linewidth=1.5,
    label="Projection Starts (2024)"
)

plt.title(
    "Egypt Life Expectancy (1950–2100)",
    fontsize=16
)

plt.xlabel("Year")
plt.ylabel("Life Expectancy at Birth (Years)")

plt.legend()
plt.grid(alpha=0.3)

plt.tight_layout()

plt.savefig(
    "egypt_life_expectancy_trend.png",
    dpi=300
)

plt.show()
