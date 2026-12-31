import json
from delay import *
from core import market,trades,table
J=json.load(open('/home/claude/report.json'));N=('Mon','Tue','Wed','Thu','Fri')
c=pd.read_csv('/tmp/hist/x_trading-ict/v1/ict_engine/news/us_calendar.csv');c['d']=pd.to_datetime(c.ts,utc=True).dt.tz_convert('America/New_York').dt.date;hi=set(c[c.impact=='high'].d);bad=set(c[c.name.str.contains('^CPI|^PPI|^Retail',case=False,regex=True)].d)
def row(X,m): p=(X.g*X.R-2.)[m];q=X.R[m];return [int(m.sum()),float(np.median(q)),float(p[p>0].mean()),float(p[p<=0].mean()),float(p.mean()),float(p.sum()),float(100*(p>0).mean())]
J['pipday'],J['pipnews']={},{}
for nm,a in(('5R',dict(tgt=5)),('2R',dict(tgt=2))):
    X=go(0,keep=False,**a);X=X[X.t>='2023-12-01'].reset_index(drop=True);w=X.t.dt.dayofweek;d=X.t.dt.date
    J['pipday'][nm]=[[N[k]]+row(X,w==k) for k in range(5)]+[['All']+row(X,w>=0)]
    J['pipnews'][nm]=[['No big news']+row(X,~d.isin(hi)),['Big news, but not CPI, PPI, retail']+row(X,d.isin(hi)&~d.isin(bad)),['CPI, PPI or retail sales']+row(X,d.isin(bad))]
    print(nm);[print('  ',[round(z,1) if isinstance(z,float) else z for z in r]) for r in J['pipday'][nm]+J['pipnews'][nm]]
print('data',X.t.min(),X.t.max())
x=market('exam');T=[t for t in trades(x,mkt=True) if t['t']>=pd.Timestamp('2020-05-14 04:00',tz='America/New_York')];F=table(T,cost=2.);print(F.columns.tolist())
l=F.t>='2025-12-01';w=F.t.dt.dayofweek;J['london']['pips']={}
for q in('high','bal','all'):
    g=F[q+'_g'];p=(g*F.R-2.);J['london']['pips'][q]=[int(l.sum()),float(100*(p[l]>0).mean()),float(p[l][p[l]>0].mean()),float(p[l][p[l]<=0].mean()),float(p[l].mean()),float(p[l].sum())];print('London 12m',q,[round(v,1) for v in J['london']['pips'][q]])
l3=F.t>='2023-12-01'
J['london']['pipday']=[[N[k],int((l3&(w==k)).sum()),float(np.median(F.R[l3&(w==k)]))]+[float((F[q+'_g']*F.R-2.)[l3&(w==k)].sum()) for q in('high','bal','all')] for k in(1,2,3)];print(J['london']['pipday'])
json.dump(J,open('/home/claude/report.json','w'),default=float)
