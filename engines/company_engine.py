from dataclasses import dataclass, asdict
from typing import Dict, Any, List

@dataclass
class ScoreBlock:
    name: str
    score: float
    weight: float
    explanation: str

@dataclass
class CompanyScoreResult:
    company: str
    ticker: str
    year: int
    total_score: float
    rating: str
    blocks: List[ScoreBlock]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "company": self.company,
            "ticker": self.ticker,
            "year": self.year,
            "total_score": self.total_score,
            "rating": self.rating,
            "blocks": [asdict(block) for block in self.blocks],
        }

class CompanyEngine:
    DEFAULT_WEIGHTS = {
        "growth": 0.14,
        "profitability": 0.13,
        "capital_efficiency": 0.12,
        "competitive_advantage": 0.14,
        "management": 0.10,
        "balance_sheet": 0.09,
        "cash_flow": 0.10,
        "tam": 0.08,
        "innovation": 0.06,
        "risk": 0.04,
    }

    def evaluate(self, row: Dict[str, Any]) -> CompanyScoreResult:
        blocks = [
            self._growth(row), self._profitability(row), self._capital_efficiency(row),
            self._competitive_advantage(row), self._management(row), self._balance_sheet(row),
            self._cash_flow(row), self._tam(row), self._innovation(row), self._risk(row),
        ]
        total_score = sum(block.score * block.weight for block in blocks)
        return CompanyScoreResult(
            company=str(row.get("company", "Unknown")),
            ticker=str(row.get("ticker", "UNKNOWN")),
            year=int(row.get("year", 0)),
            total_score=round(total_score, 1),
            rating=self._rating(total_score),
            blocks=blocks,
        )

    def score(self, row: Dict[str, Any]) -> Dict[str, Any]:
        passport = self.evaluate(row)
        business_quality = passport.total_score
        moat = self._block(passport, "competitive_advantage")
        financial_strength = self._block(passport, "balance_sheet") * 0.45 + self._block(passport, "cash_flow") * 0.55
        growth_visibility = self._block(passport, "growth") * 0.55 + self._block(passport, "tam") * 0.25 + self._block(passport, "innovation") * 0.20
        return {
            "business_quality": round(business_quality, 1),
            "moat": round(moat, 1),
            "financial_strength": round(financial_strength, 1),
            "growth_visibility": round(growth_visibility, 1),
            "valuation": float(row.get("valuation", 0)),
        }

    def _block(self, passport: CompanyScoreResult, name: str) -> float:
        for block in passport.blocks:
            if block.name == name:
                return block.score
        return 0.0

    def _rating(self, score: float) -> str:
        if score >= 95: return "Exceptional"
        if score >= 90: return "Excellent"
        if score >= 80: return "Good"
        if score >= 70: return "Average"
        return "Weak"

    def _clamp(self, value: float) -> float:
        return max(0.0, min(100.0, float(value)))

    def _growth(self, row):
        rg = float(row.get("revenue_growth", 0)); kg = float(row.get("data_center_growth", 0))
        return ScoreBlock("growth", round(self._clamp(50 + rg * 0.55 + kg * 0.20), 1), self.DEFAULT_WEIGHTS["growth"], f"Revenue growth {rg:.1f}%, key segment growth {kg:.1f}%.")

    def _profitability(self, row):
        gm = float(row.get("gross_margin", 0))
        return ScoreBlock("profitability", round(self._clamp(40 + gm * 0.85), 1), self.DEFAULT_WEIGHTS["profitability"], f"Gross margin {gm:.1f}%.")

    def _capital_efficiency(self, row):
        roic = row.get("roic", None)
        if roic is None:
            score = float(row.get("capital_efficiency_score", 85)); exp = "ROIC not supplied; using capital efficiency proxy."
        else:
            score = 50 + float(roic) * 1.5; exp = f"ROIC {float(roic):.1f}%."
        return ScoreBlock("capital_efficiency", round(self._clamp(score), 1), self.DEFAULT_WEIGHTS["capital_efficiency"], exp)

    def _competitive_advantage(self, row):
        moat = float(row.get("moat", row.get("competitive_advantage", 0)))
        return ScoreBlock("competitive_advantage", round(self._clamp(moat), 1), self.DEFAULT_WEIGHTS["competitive_advantage"], "Moat from ecosystem, switching costs, platform strength, and market position.")

    def _management(self, row):
        management = float(row.get("management", row.get("management_quality", 90)))
        return ScoreBlock("management", round(self._clamp(management), 1), self.DEFAULT_WEIGHTS["management"], "Management quality proxy: execution, capital allocation, strategic consistency.")

    def _balance_sheet(self, row):
        fs = float(row.get("financial_strength", 0))
        return ScoreBlock("balance_sheet", round(self._clamp(fs), 1), self.DEFAULT_WEIGHTS["balance_sheet"], "Balance sheet strength proxy from liquidity, leverage, and resilience.")

    def _cash_flow(self, row):
        fcf = row.get("fcf_score", None)
        if fcf is None:
            eps = float(row.get("eps_growth", 0)); gm = float(row.get("gross_margin", 0))
            score = 60 + min(max(eps, -50), 100) * 0.20 + gm * 0.25
            exp = "FCF score estimated from EPS growth and gross margin."
        else:
            score = float(fcf); exp = "FCF score supplied directly."
        return ScoreBlock("cash_flow", round(self._clamp(score), 1), self.DEFAULT_WEIGHTS["cash_flow"], exp)

    def _tam(self, row):
        tam = float(row.get("tam_score", row.get("market_opportunity", 85)))
        return ScoreBlock("tam", round(self._clamp(tam), 1), self.DEFAULT_WEIGHTS["tam"], "TAM score reflects market opportunity and room for long-term growth.")

    def _innovation(self, row):
        inn = float(row.get("innovation_score", row.get("innovation", 85)))
        return ScoreBlock("innovation", round(self._clamp(inn), 1), self.DEFAULT_WEIGHTS["innovation"], "Innovation score reflects product cadence, technology leadership, and platform evolution.")

    def _risk(self, row):
        penalty = float(row.get("risk_penalty", 10))
        return ScoreBlock("risk", round(self._clamp(100 - penalty), 1), self.DEFAULT_WEIGHTS["risk"], f"Risk score after penalty {penalty:.1f}; higher is safer.")
