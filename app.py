
from flask import Flask, render_template, request, jsonify
import pandas as pd

from analysis_engine import (
    df,
    get_life_expectancy,
    get_country_summary,
    get_trend_data,
    get_survival_analysis,
    get_mortality_risk,
    get_age_group_analysis,
    compare_countries
)

app = Flask(__name__)

# The latest available projection year for the game.
GAME_YEAR = 2026


@app.route("/")
def home():
    return render_template("index.html")

@app.route("/just-kidding")
def just_kidding():
    return render_template("just_kidding.html")


@app.route("/api/countries", methods=["GET"])
def countries():
    country_list = sorted(df["Location"].dropna().unique().tolist())
    return jsonify(country_list)


@app.route("/api/check-in", methods=["POST"])
def check_in():
    try:
        data = request.get_json(silent=True) or {}

        age = int(data.get("age"))
        country = str(data.get("country", "")).strip()

        if not country:
            return jsonify({"error": "Please select a country."}), 400

        if age < 0 or age > 100:
            return jsonify({"error": "Please enter an age between 0 and 100."}), 400

        result = get_life_expectancy(
            country=country,
            year=GAME_YEAR,
            age=age
        )

        return jsonify(result)

    except (ValueError, TypeError):
        return jsonify({"error": "Please enter valid information."}), 400

    except Exception:
        return jsonify({"error": "We couldn't calculate your result. Check the country name and try again."}), 500


@app.route("/api/dashboard", methods=["GET"])
def dashboard():
    try:
        country = request.args.get("country", "Egypt").strip()
        year = int(request.args.get("year", GAME_YEAR))

        if not country:
            return jsonify({"error": "Please select a country."}), 400

        if year < 1950 or year > 2100:
            return jsonify({"error": "Choose a year between 1950 and 2100."}), 400

        summary = get_country_summary(country, year)

        trend = get_trend_data(
            country=country,
            start_year=1950,
            end_year=2100
        )

        survival = get_survival_analysis(country, year)
        mortality = get_mortality_risk(country, year)
        age_groups = get_age_group_analysis(country, year)

        comparison_countries = list(dict.fromkeys([
            country,
            "Egypt",
            "Japan",
            "United States of America",
            "Brazil",
            "United Kingdom"
        ]))

        comparison, unavailable = compare_countries(
            countries=comparison_countries,
            year=year,
            age=0
        )

        return jsonify({
            "country": summary["country"],
            "year": year,
            "period_type": str(df.loc[
                (df["Location"] == summary["country"]) &
                (df["Time"] == year),
                "PeriodType"
            ].iloc[0]),
            "summary": summary,
            "trend": trend.to_json(orient="records"),
            "survival": survival.to_json(orient="records"),
            "mortality": mortality.to_json(orient="records"),
            "age_groups": age_groups.head(10).to_json(orient="records"),
            "comparison": comparison.to_json(orient="records"),
            "unavailable_countries": unavailable
        })

    except ValueError as error:
        return jsonify({"error": str(error)}), 404

    except Exception:
        return jsonify({"error": "Dashboard data could not be loaded. Please try another country or year."}), 500


if __name__ == "__main__":
    app.run(debug=True)
