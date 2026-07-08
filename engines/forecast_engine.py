class ForecastEngine:
    def forecast(self, row: dict, classification, prior_error_state: dict | None = None) -> dict:
        revenue_growth = float(row.get("revenue_growth", 0))
        valuation = float(row.get("valuation", 70))
        base = max(20, min(45, revenue_growth * 0.55))
        bull = max(base + 15, min(75, revenue_growth * 0.85))
        breakout_probability = float(row.get("breakout_probability", 0.10))
        if classification.transition_mode:
            base += 8; bull += 15; breakout_probability += 0.10
        if classification.company_class == "Infrastructure Platform":
            base = max(base, 45); bull = max(bull, 80); breakout_probability = max(breakout_probability, 0.25)
        if prior_error_state and prior_error_state.get("positive_bull_breach", False):
            base += 7; bull += 12; breakout_probability += 0.05
        if valuation < 65:
            base -= 7; bull -= 5
        return {
            "forecast_revenue_growth_low": round(base * 0.85, 1),
            "forecast_revenue_growth_high": round(base * 1.15, 1),
            "forecast_eps_growth_low": round(base * 1.15, 1),
            "forecast_eps_growth_high": round(bull * 1.35, 1),
            "bear_return": "-20% to 0%" if valuation < 65 else "0% to 15%",
            "base_return": f"{round(base * 0.75, 1)}% to {round(base, 1)}%",
            "bull_return": f"{round(bull * 0.85, 1)}% to {round(bull, 1)}%",
            "breakout_probability": round(min(breakout_probability, 0.50), 2),
        }
