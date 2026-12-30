from pathlib import Path
import numpy as np
import pandas as pd
root=next(p for p in [Path.cwd(),Path.cwd().parent] if (p/'data/raw.csv').exists())
data=root/'data'
# Portable validation path for machines without SQL Server
raw=pd.read_csv(data/'raw.csv')
d=raw.drop_duplicates().copy()
d.InvoiceDate=pd.to_datetime(d.InvoiceDate,format='%Y-%m-%d',errors='coerce').fillna(pd.to_datetime(d.InvoiceDate,format='%d-%m-%Y',errors='coerce'))
clean=d.dropna().query('Quantity>0 and Price>0').astype({'CustomerID':int})
print(len(raw),'raw',len(raw)-len(d),'duplicates',len(d)-len(clean),'invalid')
def ordered(frame):
    return frame.sort_values(['Invoice','StockCode']).reset_index(drop=True)
sql=data/'RetailCleaned.csv'
if sql.exists():
    sales=pd.read_csv(sql,parse_dates=['InvoiceDate'])
    pd.testing.assert_frame_equal(ordered(clean),ordered(sales[clean.columns]),check_dtype=False)
else:
    sales=clean.copy()
sales=ordered(sales)
assert not sales.duplicated(['Invoice','StockCode']).any()
sales['Revenue']=sales.Quantity*sales.Price
# Customer snapshot
end=sales.InvoiceDate.max()
g=sales.groupby('CustomerID')
c=g.agg(Frequency=('Invoice','nunique'),Monetary=('Revenue','sum'),State=('State','first'))
c['Recency']=(end-g.InvoiceDate.max()).dt.days
for key in ['Recency','Frequency','Monetary']:
    score=pd.qcut(c[key].rank(method='first'),5,labels=False)+1
    c[key[0]]=6-score if key=='Recency' else score
r,f,m=c.R,c.F,c.M
c['Segment']=np.select([(r>=4)&(f>=4)&(m>=4),(r>=4)&(c.Frequency==1),(r<=2)&((f>=4)|(m>=4)),r==1,(r>=3)&(c.Frequency>=3)&(m>=3)],['Champions','New','At Risk','Lost','Loyal'],default='Needs Attention')
c['Churned']=(c.Recency>=90).astype(int)
report=sales.merge(c.drop(columns='State'),on='CustomerID',validate='many_to_one')
report['Month']=report.InvoiceDate.dt.strftime('%Y-%m')
report['Quarter']=report.InvoiceDate.dt.to_period('Q').astype(str)
report['Year']=report.InvoiceDate.dt.year
assert len(report)==len(sales) and report.Revenue.sum()==c.Monetary.sum()
assert c.Segment.nunique()==6 and len(c)==12000
c.to_csv(data/'customers.csv')
report.to_csv(data/'Retail.csv',index=False)
print(end,len(report),c.Monetary.sum(),c.Churned.mean())
print(c.groupby('Segment').agg(customers=('R','size'),sales=('Monetary','sum'),inactive=('Churned','sum')))
# Historical inactivity uses only facts available at each month end
history=[]
for t in pd.date_range(sales.InvoiceDate.min(),end,freq='ME'):
    recent=sales[sales.InvoiceDate<=t].groupby('CustomerID').InvoiceDate.max()
    history.append([t.strftime('%Y-%m'),len(recent),int(((t-recent).dt.days>=90).sum())])
assert history[-1][2]==c.Churned.sum()
pd.DataFrame(history,columns=['Month','Customers','Inactive']).to_csv(data/'history.csv',index=False)
