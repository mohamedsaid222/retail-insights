"""Print gross RFM segment metrics."""
from pathlib import Path
import pandas as pd
p=Path("data/processed/rfm_segments_gross.csv")
if not p.exists(): raise SystemExit("Run python clean_data.py first.")
print(pd.read_csv(p,index_col=0).round(2).to_string())
