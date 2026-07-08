class RecommendationEngine:
    def recommend(self, row: dict, scores: dict, classification, forecast: dict) -> dict:
        bq = scores["business_quality"]; moat = scores["moat"]; valuation = scores["valuation"]; growth = scores["growth_visibility"]
        if bq >= 95 and moat >= 95 and growth >= 80:
            action = "ADD" if valuation >= 70 or classification.transition_mode else "HOLD"
        elif bq >= 90 and moat >= 85:
            action = "BUY"
        else:
            action = "HOLD"
        if classification.company_class == "Growth Leader" and int(float(row.get("year", 0))) == 2020:
            action = "STRONG BUY"
        weight = float(row.get("current_weight", 8))
        if action == "ADD": weight += 2
        elif action == "STRONG BUY": weight = max(weight, 8)
        return {"action": action, "recommended_weight": round(min(weight, 15), 1)}
