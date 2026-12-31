import json,prop
from delay import *
g0=prop.go;prop.go=lambda dl,**k:g0(dl,cost=4.,**k);J=json.load(open('/home/claude/report.json'));J['half']={}
def year(v,r,rule,cut=10.):
    eq=cum=pk=0.;half=False;low=0.
    for x in v:
        rr=r/2 if (rule and half) else r;eq+=x*rr;cum+=x;pk=max(pk,cum);low=min(low,eq)
        if half and cum>=pk: half=False
        elif pk-cum>=cut: half=True
        if x*rr<=-5 or eq<=-10: return 1,eq
    return 0,eq
for nm,k,rs in(('5R','5R target',(.5,.75,1.)),('2R','2R target',(.5,.75,1.))):
    s=prop.daily(k);v=s.values;d=s.index.values.astype('datetime64[D]').astype(int);A=range(np.datetime64('2008-01-01','D').astype(int),np.datetime64('2025-11-28','D').astype(int),7)
    for r in rs:
        o=[]
        for rule in(0,1):
            f=np.array([year(v[np.searchsorted(d,a):np.searchsorted(d,a+365)],r,rule) for a in A]);o+=[100*f[:,0].mean(),float(np.median(f[:,1])),100*(f[:,1]>0).mean()]
        J['half'][f'{nm}|{r}']=o;print(nm,r,'same risk: bust %.1f%% median %+.1f%% up %.0f%% | half after 10R: bust %.1f%% median %+.1f%% up %.0f%%'%tuple(o))
c=pd.read_csv('/tmp/hist/x_trading-ict/v1/ict_engine/news/us_calendar.csv');c['d']=pd.to_datetime(c.ts,utc=True).dt.tz_convert('America/New_York').dt.date;hi=set(c[c.impact=='high'].d);bad=set(c[c.name.str.contains('^CPI|^PPI|^Retail',case=False,regex=True)].d)
for nm,a in(('5R',dict(tgt=5)),('2R',dict(tgt=2))):
    X=go(0,keep=False,**a);X=X[X.t>='2019-10-01'];e=X.t.dt.date;m=e.isin(hi)&~e.isin(bad);q=~e.isin(hi)&~e.isin(bad);J['avoid'][nm+'_other']=[int(m.sum()),float(X.net[m].sum()),float(X.net[m].mean())];J['avoid'][nm+'_quiet']=[int(q.sum()),float(X.net[q].sum()),float(X.net[q].mean())];print(nm,'other big news',J['avoid'][nm+'_other'],'quiet',J['avoid'][nm+'_quiet'])
json.dump(J,open('/home/claude/report.json','w'),default=float)
