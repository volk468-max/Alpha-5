class LearningEngine:
    def evaluate(self, year: int, forecast: dict, actual_next_year: dict | None) -> dict:
        if not actual_next_year:
            return {"year": year, "actual_available": False, "positive_bull_breach": False, "error_note": "No actual data available"}
        low = forecast["forecast_revenue_growth_low"]; high = forecast["forecast_revenue_growth_high"]; actual = float(actual_next_year["revenue_growth"])
        error_pp = round(actual - high, 1)
        positive = actual > high * 1.5
        if positive: note = "Actual revenue growth exceeded forecast high by more than 50%; possible breakout."
        elif actual > high: note = "Actual revenue growth exceeded forecast high."
        elif actual < low: note = "Actual revenue growth below forecast low."
        else: note = "Actual growth within forecast range."
        return {"year": year, "actual_available": True, "forecast_low": low, "forecast_high": high, "actual_growth": actual, "error_pp": error_pp, "positive_bull_breach": positive, "error_note": note}
