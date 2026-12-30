import sqlite3, pandas as pd
con=sqlite3.connect(':memory:')
pd.read_csv('data/sales_clean.csv',dtype={'Invoice':str,'StockCode':str}).to_sql('sales',con,index=False)
for q in open('sql/queries.sql').read().split(';'):
    if q.strip():
        x=pd.read_sql(q,con); print(q.strip().splitlines()[0]); print(x.to_string(index=False) if len(x) <= 30 else x.head(20).to_string(index=False), '\n')
