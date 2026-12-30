import pandas as pd
d=pd.read_csv('data/Retail.csv')
a=d.groupby(['CustomerID','Month']).Revenue.sum().reset_index()
open('Dashboard.html','w').write(open('template.html').read().replace('CUSTOMERS',pd.read_csv('data/customers.csv').set_index('CustomerID').to_json(orient='index')).replace('SALES',a.to_json(orient='values')).replace('HISTORY',pd.read_csv('data/history.csv').to_json(orient='values')))
