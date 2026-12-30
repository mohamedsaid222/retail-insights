"""Customer segmentation by Recency, Frequency, Monetary value."""
import pandas as pd
s=pd.read_csv('data/sales_clean.csv',parse_dates=['InvoiceDate'],dtype={'Invoice':str}).dropna(subset=['CustomerID'])
ref=s.InvoiceDate.max()+pd.Timedelta(days=1)
r=s.groupby('CustomerID').agg(Recency=('InvoiceDate',lambda x:(ref-x.max()).days),Frequency=('Invoice','nunique'),Monetary=('Revenue','sum'))
q=lambda x,l:pd.qcut(x.rank(method='first'),5,labels=l).astype(int)
r['R']=q(r.Recency,[5,4,3,2,1]); r['F']=q(r.Frequency,[1,2,3,4,5]); r['M']=q(r.Monetary,[1,2,3,4,5])
def seg(x):
    if x.R>=4 and x.F>=4: return 'Champions'
    if x.F>=4: return 'Loyal at risk' if x.R<=2 else 'Loyal'
    if x.R>=4: return 'Recent'
    return 'Lost' if x.R<=2 else 'Needs attention'
r['Segment']=r.apply(seg,axis=1); r.to_csv('data/rfm.csv')
t = r.groupby('Segment').agg(
    Customers=('R', 'size'),
    Revenue=('Monetary', 'sum'),
    MedianRecency=('Recency', 'median'),
    MedianFrequency=('Frequency', 'median'),
)

t['Revenue %'] = (100 * t['Revenue'] / t['Revenue'].sum()).round(1)

print(t.sort_values('Revenue', ascending=False))
