import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd
from engines.company_engine import CompanyEngine

df = pd.read_csv("data/nvda_history.csv")
engine = CompanyEngine()
passport = engine.evaluate(df.iloc[0].to_dict())
assert passport.total_score > 0
assert hasattr(engine, "evaluate")
assert hasattr(engine, "score")
print("CompanyEngine test passed:", passport.total_score)
