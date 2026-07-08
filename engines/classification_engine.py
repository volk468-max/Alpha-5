from dataclasses import dataclass

@dataclass
class ClassificationResult:
    company_class: str
    transition_mode: bool
    transition_mix_old: float
    transition_mix_new: float
    class_confidence: int

class ClassificationEngine:
    def classify(self, row: dict) -> ClassificationResult:
        confidence = int(float(row.get("class_confidence", 0)))
        if confidence >= 80:
            return ClassificationResult("Infrastructure Platform", False, 0.0, 1.0, confidence)
        if confidence >= 60:
            return ClassificationResult("Growth Leader → Infrastructure Platform", True, 0.70, 0.30, confidence)
        return ClassificationResult("Growth Leader", False, 1.0, 0.0, confidence)
