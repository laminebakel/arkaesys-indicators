import json
from delay import *
c=pd.read_csv('/tmp/hist/x_trading-ict/v1/ict_engine/news/us_calendar.csv');c['d']=pd.to_datetime(c.ts,utc=True).dt.tz_convert('America/New_York').dt.date;f=lambda r:set(c[c.name.str.contains(r,case=False)].d)
bad=f('^CPI')|f('^PPI')|f('^Retail');J=json.load(open('/home/claude/report.json'));J['avoid']={};rng=np.random.default_rng(0)
for nm,a in(('5R',dict(tgt=5)),('2R',dict(tgt=2))):
    X=go(0,keep=False,**a);X=X[X.t>='2019-10-01'];k=X.t.dt.date.isin(bad).values;v=X.net.values;p=np.mean([rng.permutation(v)[:k.sum()].mean()<=v[k].mean() for _ in range(5000)]);w=X.t.dt.dayofweek.values==2
    J['avoid'][nm]=[int(k.sum()),float(100*(v[k]>0).mean()),float(v[k].sum()),int((~k).sum()),float(100*(v[~k]>0).mean()),float(v[~k].sum()),float(p)];print(nm,[round(x,3) for x in J['avoid'][nm]],'| Wed all',round(v[w].sum(),1),w.sum(),'Wed without those days',round(v[w&~k].sum(),1),(w&~k).sum())
    for n,r in(('CPI','^CPI'),('PPI','^PPI'),('Retail','^Retail')): q=X.t.dt.date.isin(f(r)).values;print('   ',n,q.sum(),round(v[q].sum(),1))
json.dump(J,open('/home/claude/report.json','w'),default=float)
