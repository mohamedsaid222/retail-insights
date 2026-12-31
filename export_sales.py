"""Export the one-million-row gross transaction fact table for SQL/Power BI."""
import argparse
from pathlib import Path
import pandas as pd
from retail_pipeline import prepare_raw, build_returns
if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--input",default="data/raw.csv")
    p.add_argument("--out",default="data/processed/sales_gross.csv")
    a=p.parse_args()
    raw=pd.read_csv(a.input,dtype={"Invoice":"string","StockCode":"string"})
    d,_=prepare_raw(raw); del raw
    sales,_,_,_=build_returns(d)
    cols=["Invoice","StockCode","Quantity","InvoiceDate","Price","CustomerID","Country","GrossSales","Month"]
    target=Path(a.out); target.parent.mkdir(parents=True,exist_ok=True)
    sales[cols].to_csv(target,index=False,chunksize=100000,float_format="%.2f",na_rep="")
    print(f"Created {target} ({len(sales):,} rows)")
