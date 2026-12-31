from pathlib import Path
import sqlite3
import pandas as pd
DATA=Path("data/processed"); DB=DATA/"retail_analysis.sqlite"
def main():
    src=DATA/"sales_gross.csv"
    if not src.exists(): raise SystemExit("Missing sales_gross.csv. Run python export_sales.py")
    with sqlite3.connect(DB) as con:
        con.execute("DROP TABLE IF EXISTS sales")
        for chunk in pd.read_csv(src,chunksize=50000,dtype={"Invoice":str,"StockCode":str}):
            chunk.to_sql("sales",con,index=False,if_exists="append")
        for fn,table in [("returns_detail.csv","returns"),("return_allocations_inferred.csv","return_allocations_inferred"),("rfm_gross.csv","rfm_gross")]:
            pd.read_csv(DATA/fn).to_sql(table,con,index=False,if_exists="replace")
        import re
        text=re.sub(r"--[^\n]*","",Path("sql/queries.sql").read_text(encoding="utf-8"))
        for q in [x.strip() for x in text.split(";") if x.strip()]:
            result=pd.read_sql_query(q,con); print("\n"+q.splitlines()[0]); print(result.head(20).to_string(index=False))
    print(f"Created {DB}")
if __name__=="__main__": main()
