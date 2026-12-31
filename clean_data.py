"""Run the main gross-sales-first analysis pipeline."""
import argparse
from retail_pipeline import run
if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--input",default="data/raw.csv")
    p.add_argument("--out",default="data/processed")
    a=p.parse_args()
    run(a.input,a.out)
