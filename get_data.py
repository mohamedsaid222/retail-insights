"""Downloads Online Retail II (real UK online retail transactions, Dec 2009 - Dec 2011)."""
import urllib.request, pyreadr
url='https://github.com/allanvc/onlineretail2/raw/HEAD/data/onlineretail2.rda'
urllib.request.urlretrieve(url,'data/raw.rda')
df=next(iter(pyreadr.read_r('data/raw.rda').values()))
df.to_csv('data/raw.csv',index=False); print(len(df),'rows')
