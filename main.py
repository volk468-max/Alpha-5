import csv, json
from pathlib import Path
from engines.classification_engine import ClassificationEngine
from engines.company_engine import CompanyEngine
from engines.forecast_engine import ForecastEngine
from engines.recommendation_engine import RecommendationEngine
from engines.learning_engine import LearningEngine

BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "nvda_history.csv"
OUT = BASE / "outputs"
OUT.mkdir(exist_ok=True)

def run():
    with DATA.open("r", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    by_year = {int(r["year"]): r for r in rows}
    classifier, company_engine, forecast_engine = ClassificationEngine(), CompanyEngine(), ForecastEngine()
    recommender, learner = RecommendationEngine(), LearningEngine()
    results, errors = [], []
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
        results.append({"year": year, "company_score": passport.total_score, "company_class": classification.company_class, **scores, **forecast, **recommendation})
        errors.append(error)
    summary = {"project": "ALPHA OS Core v1.0", "test": "NVIDIA 2020-2024", "final_year": results[-1], "errors": errors}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    run()
