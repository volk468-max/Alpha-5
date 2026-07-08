import json
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

from engines.classification_engine import ClassificationEngine
from engines.company_engine import CompanyEngine
from engines.forecast_engine import ForecastEngine
from engines.recommendation_engine import RecommendationEngine
from engines.learning_engine import LearningEngine

st.set_page_config(page_title="ALPHA OS", layout="wide")

BASE = Path(__file__).resolve().parent
DATA_PATH = BASE / "data" / "nvda_history.csv"
VERSION_PATH = BASE / "version.json"

def load_version():
    return json.loads(VERSION_PATH.read_text(encoding="utf-8"))

@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)

def run_model(df: pd.DataFrame):
    classifier = ClassificationEngine()
    company_engine = CompanyEngine()
    forecast_engine = ForecastEngine()
    recommender = RecommendationEngine()
    learner = LearningEngine()

    rows = df.to_dict(orient="records")
    by_year = {int(row["year"]): row for row in rows}
    results, passports, errors = [], [], []
    prior_error_state = {}

    for row in rows:
        year = int(row["year"])
        classification = classifier.classify(row)
        passport = company_engine.evaluate(row)
        scores = company_engine.score(row)
        forecast = forecast_engine.forecast(row, classification, prior_error_state)
        recommendation = recommender.recommend(row, scores, classification, forecast)
        error = learner.evaluate(year, forecast, by_year.get(year + 1))
        prior_error_state = error

        results.append({
            "year": year,
            "company": row.get("company", "Unknown"),
            "ticker": row.get("ticker", "UNKNOWN"),
            "company_score": passport.total_score,
            "company_rating": passport.rating,
            "company_class": classification.company_class,
            "transition_mode": classification.transition_mode,
            "class_confidence": classification.class_confidence,
            **scores,
            **forecast,
            **recommendation,
        })
        passports.append(passport.to_dict())
        errors.append(error)

    return pd.DataFrame(results), passports, pd.DataFrame(errors)

version = load_version()
df = load_data()
results, passports, errors = run_model(df)
latest = results.iloc[-1]

st.title("ALPHA OS")
st.caption("Core v1.0 — validation-first investment engine")

with st.sidebar:
    st.subheader("System")
    st.write(f"**Version:** {version['version']}")
    st.write(f"**Build:** {version['build']}")
    st.write(f"**Environment:** {version['environment']}")
    st.write(f"**Company Engine:** {version['company_engine']}")
    st.write(f"**Forecast Engine:** {version['forecast_engine']}")
    st.divider()
    st.subheader("Diagnostics")
    st.success("Company Engine: OK")
    st.success("Classification Engine: OK")
    st.success("Forecast Engine: OK")
    st.success("Recommendation Engine: OK")
    st.success("Learning Engine: OK")
    st.info("Storage: CSV prototype")

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Latest Class", latest["company_class"])
col2.metric("Company Score", f"{latest['company_score']:.1f}")
col3.metric("Rating", latest["company_rating"])
col4.metric("Action", latest["action"])
col5.metric("Weight", f"{latest['recommended_weight']:.1f}%")

st.divider()

tab1, tab2, tab3, tab4, tab5 = st.tabs(["Dashboard", "Company Passport", "Model Results", "Error Log", "Version"])

with tab1:
    st.subheader("Decision Timeline")
    st.dataframe(results, use_container_width=True)
    st.plotly_chart(px.line(results, x="year", y=["company_score", "class_confidence"], markers=True, title="Company Score and Class Confidence"), use_container_width=True)
    st.plotly_chart(px.line(results, x="year", y=["forecast_revenue_growth_low", "forecast_revenue_growth_high"], markers=True, title="Forecast Revenue Growth Range"), use_container_width=True)

with tab2:
    st.subheader("Company Passport v1")
    years = [p["year"] for p in passports]
    selected_year = st.selectbox("Year", years, index=len(years) - 1)
    passport = next(p for p in passports if p["year"] == selected_year)
    st.markdown(f"### {passport['company']} ({passport['ticker']}) — {passport['year']}")
    c1, c2 = st.columns(2)
    c1.metric("Total Company Score", passport["total_score"])
    c2.metric("Rating", passport["rating"])
    block_df = pd.DataFrame([{"Block": b["name"], "Score": b["score"], "Weight": b["weight"], "Explanation": b["explanation"]} for b in passport["blocks"]])
    st.dataframe(block_df, use_container_width=True)
    st.plotly_chart(px.bar(block_df, x="Block", y="Score", title="Company Engine Block Scores"), use_container_width=True)

with tab3:
    st.subheader("Full Model Output")
    st.dataframe(results, use_container_width=True)

with tab4:
    st.subheader("Forecast Error Log")
    st.dataframe(errors, use_container_width=True)
    if "actual_available" in errors.columns and "error_pp" in errors.columns:
        plot_df = errors[errors["actual_available"] == True]
        if not plot_df.empty:
            st.plotly_chart(px.bar(plot_df, x="year", y="error_pp", title="Forecast Error vs Actual Next Year"), use_container_width=True)

with tab5:
    st.subheader("Version and Release Notes")
    st.json(version)

st.divider()
st.warning("Prototype status: ALPHA OS Core v1.0 is for validation and research only.")
