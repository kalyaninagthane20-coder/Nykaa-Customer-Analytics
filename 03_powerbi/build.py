"""Generate an editable PBIP using the Power BI enhanced report format."""
from pathlib import Path
import json,csv
base=Path(__file__).resolve().parent
report='Nykaa.Report'
model='Nykaa.SemanticModel'
def save(path,obj):
    p=base/path
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(json.dumps(obj,indent=2))
def schema(key):
    return {'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/'+key+'/schema.json'}
save('Nykaa.pbip',dict(version='1.0',artifacts=[dict(report=dict(path=report))],settings=dict(enableAutoRecovery=True)))
save(report+'/definition.pbir',dict(version='4.0',datasetReference=dict(byPath=dict(path='../'+model))))
save(model+'/definition.pbism',dict(version='1.0',settings={}))
measures={
'Customers':'DISTINCTCOUNT(Retail[CustomerID])',
'Sales INR':'SUM(Retail[Revenue])',
'Mean spend':'DIVIDE([Sales INR],[Customers])',
'Inactive %':'DIVIDE(COALESCE(CALCULATE([Customers], KEEPFILTERS(Retail[Churned]=1)),0),[Customers])',
'Mean R':'AVERAGEX(VALUES(Retail[CustomerID]),CALCULATE(MAX(Retail[R])))',
'Mean F':'AVERAGEX(VALUES(Retail[CustomerID]),CALCULATE(MAX(Retail[F])))',
'Mean M':'AVERAGEX(VALUES(Retail[CustomerID]),CALCULATE(MAX(Retail[M])))',
'Month end inactive %':"""VAR Cutoff = EOMONTH(MAX(Retail[InvoiceDate]),0)
VAR Buyers = CALCULATETABLE(SUMMARIZE(Retail,Retail[CustomerID],"LastBuy",MAX(Retail[InvoiceDate])),REMOVEFILTERS(Retail[Year],Retail[Month],Retail[Quarter]),Retail[InvoiceDate]<=Cutoff)
RETURN DIVIDE(COALESCE(COUNTROWS(FILTER(Buyers,DATEDIFF([LastBuy],Cutoff,DAY)>=90)),0),COUNTROWS(Buyers))"""}
fields=next(csv.reader(open(base.parent/'data/Retail.csv')))
types={k:'string' if k in 'Description State Segment Month Quarter'.split() else 'dateTime' if k=='InvoiceDate' else 'int64' for k in fields}
pairs=','.join('{"'+k+'",'+dict(string='type text',dateTime='type date',int64='Int64.Type')[v]+'}' for k,v in types.items())
query=['let','    Source = Csv.Document(File.Contents("C:\\Nykaa\\data\\Retail.csv"),[Delimiter=",",Encoding=65001]),','    Headers = Table.PromoteHeaders(Source),','    Typed = Table.TransformColumnTypes(Headers,{'+pairs+'},"en-US")','in Typed']
table=dict(name='Retail',columns=[dict(name=k,dataType=v,sourceColumn=k,summarizeBy='none') for k,v in types.items()],partitions=[dict(name='Retail',mode='import',source=dict(type='m',expression=query))],measures=[dict(name=k,expression=v,formatString='0.00%' if '%' in k else '0.00' if k.startswith('Mean ') and k!='Mean spend' else '#,##0') for k,v in measures.items()])
save(model+'/model.bim',dict(compatibilityLevel=1550,model=dict(culture='en-US',tables=[table],defaultPowerBIDataSourceVersion='powerBI_V3')))
save('Rose.json',dict(name='Rose',dataColors=['#D31362','#511437','#EE849E','#986298','#BA673E','#637766'],foreground='#39132C',background='#FFFFFF',tableAccent='#D31362'))
folder=report+'/definition/'
save(folder+'version.json',schema('versionMetadata/1.0.0')|dict(version='2.0.0'))
save(folder+'report.json',schema('report/2.1.0')|dict(themeCollection=dict(baseTheme=dict(name='CY24SU06',reportVersionAtImport='5.55',type='SharedResources'))))
names=['Home','Business overview','RFM analysis']
ids=[f'{i+1:020x}' for i in range(3)]
save(folder+'pages/pages.json',schema('pagesMetadata/1.0.0')|dict(pageOrder=ids,activePageName=ids[0]))
def field(k):
    return dict(field={('Measure' if k in measures else 'Column'):dict(Expression=dict(SourceRef=dict(Entity='Retail')),Property=k)},queryRef='Retail.'+k)
def visual(kind,x,y,w,h,**roles):
    global count
    count+=1
    uid=f'{count+100:020x}'
    obj=dict(visualType=kind)
    if roles:
        obj['query']=dict(queryState={role:dict(projections=[field(k) for k in keys]) for role,keys in roles.items()})
    if kind=='textbox':
        obj['objects']=dict(general=[dict(properties=dict(paragraphs=[dict(textRuns=[dict(value=t,textStyle=dict(fontSize=str(size)+'pt',color='#AE1054',fontFamily='Segoe UI Semibold'))]) for t,size in lines]))])
    save(page+'visuals/'+uid+'/visual.json',schema('visualContainer/2.1.0')|dict(name=uid,position=dict(x=x,y=y,width=w,height=h,z=count,tabOrder=count),visual=obj))
count=0
for i,title in enumerate(names):
    page=folder+'pages/'+ids[i]+'/'
    save(page+'page.json',schema('page/1.4.0')|dict(name=ids[i],displayName=title,displayOption='FitToPage',width=1280,height=720))
    lines=[('NYKAA   /   '+title+'    •    Simulated',19)]
    visual('textbox',20,10,620,55)
    visual('pageNavigator',650,10,610,50)
    if not i:
        lines=[('Beauty in numbers',44),('Customer value and retention    /    India    /    2024–25',22),('',20),('R    Recency     Days since the latest purchase',19),('F    Frequency     Distinct invoices',19),('M    Monetary     Total purchase value in INR',19),('',18),('Inactive    No purchase for at least 90 days',19),('Scores range from 1 to 5. Higher is better.',17),('Snapshot    31 December 2025    •    Fictional portfolio case study',15)]
        visual('textbox',80,140,1150,540)
        continue
    for j,k in enumerate(['Year','Quarter','Month','State','Segment','Churned']):
        visual('slicer',10+210*j,70,200,105,Values=[k])
    if i==1:
        for j,k in enumerate(list(measures)[:4]):
            visual('card',10+315*j,185,305,110,Values=[k])
        for j,k in enumerate(['Sales INR','Customers']):
            visual('clusteredBarChart',15+j*630,305,615,400,Category=['Segment'],Y=[k])
    else:
        visual('tableEx',15,185,1250,220,Values=['Segment','Customers','Sales INR','Mean spend','Mean R','Mean F','Mean M','Inactive %'])
        visual('lineChart',15,420,615,285,Category=['Month'],Y=['Month end inactive %'])
        visual('clusteredColumnChart',645,420,615,285,Category=['Month'],Y=['Sales INR'])
