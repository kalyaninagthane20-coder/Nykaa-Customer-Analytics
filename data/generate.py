"""Seeded fictional ledger. One row per invoice and SKU."""
import pandas as pd
import numpy as np
from pathlib import Path
rng=np.random.default_rng(42)
n=12000
first=rng.integers(0,731,n)
last=first+((730-first)*rng.choice([1,.55,.25],n,p=[.7,.2,.1])).astype(int)
counts=1+rng.poisson((last-first)/90*rng.lognormal(0,1,n))
ids=np.repeat(np.arange(n),counts)
days=rng.integers(first[ids],last[ids]+1)
days[counts.cumsum()-1]=first
states=rng.choice('Maharashtra Delhi Karnataka Telangana Gujarat Kerala Rajasthan Tamil_Nadu'.split(),n)
catalog={'Lip Tint':549,'Kajal':279,'SPF 50':699,'Face Wash':349,'Hair Mask':799,'Shampoo':499,'Eau de Parfum':1899,'Body Mist':849,'Serum':999,'Blush':650,'Conditioner':399,'Body Lotion':479}
order=np.repeat(np.arange(len(ids)),rng.integers(1,5,len(ids)))
sku=rng.integers(len(catalog),size=len(order))
dates=pd.Timestamp('2024-01-01')+pd.to_timedelta(days[order],unit='D')
df=pd.DataFrame(dict(Invoice=100001+order,StockCode=101+sku,Description=np.array(list(catalog))[sku],Quantity=rng.choice([1,2,3],len(order),p=[.8,.15,.05]),InvoiceDate=np.where(order%2,dates.strftime('%Y-%m-%d'),dates.strftime('%d-%m-%Y')),Price=np.array(list(catalog.values()))[sku],CustomerID=10001+ids[order],State=states[ids[order]])).drop_duplicates(['Invoice','StockCode'])
bad=df.sample(400,random_state=10).astype(str)
for j,(field,value) in enumerate(zip(['Quantity','InvoiceDate','Price','CustomerID'],['-1','invalid','0',''])):
    bad.iloc[j*100:(j+1)*100,bad.columns.get_loc(field)]=value
pd.concat([df,bad,df.sample(750,random_state=3)]).sample(frac=1,random_state=4).to_csv(Path(__file__).with_name('raw.csv'),index=False)
