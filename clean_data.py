import pandas as pd
df=pd.read_csv('data/raw.csv',dtype={'Invoice':str,'StockCode':str},parse_dates=['InvoiceDate'])
print('raw',len(df))
df=df.drop_duplicates(); print('after duplicates',len(df))       # assumption: identical lines are double entries
df=df[df.StockCode.str.match(r'^\d{5}')]; print('products only',len(df))  # drops postage, fees, manual lines
ret=df[df.Invoice.str.startswith('C')]
s=df[~df.Invoice.str.startswith('C')&(df.Quantity>0)&(df.Price>0)].copy()
s['Revenue']=s.Quantity*s.Price
s['Month']=s.InvoiceDate.dt.strftime('%Y-%m')
s.to_csv('data/sales_clean.csv',index=False)
s.groupby(['Month','Country'],as_index=False).agg(Revenue=('Revenue','sum'),Orders=('Invoice','nunique')).to_csv('data/monthly_country.csv',index=False)
print('clean sales',len(s))
print('returns as % of sales value:',round(100*-(ret.Quantity*ret.Price).sum()/s.Revenue.sum(),1))
print('rows without CustomerID %:',round(100*s.CustomerID.isna().mean(),1))
