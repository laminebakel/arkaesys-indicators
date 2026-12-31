import json,trend,ny
from delay import *
import prop
import ny as nym
R_={};N=('Mon','Tue','Wed','Thu','Fri')
A5,A2=dict(tgt=5),dict(tgt=2);T5,T2=go(0,keep=False,**A5),go(0,keep=False,**A2);L5,L2=go(1,keep=False,cost=4.,**A5),go(1,keep=False,cost=4.,**A2)
for X in(T5,T2,L5,L2): X['w']=X.t.dt.dayofweek;X['hm']=(X.t+pd.Timedelta(minutes=5)).dt.strftime('%H:%M');X['y']=X.t.dt.year;X['d']=X.t.dt.date
w=lambda v:float(100*(v>0).mean())
R_['day']=[[N[k],int((T5.w==k).sum()),w(T5.net[T5.w==k]),float(T5.net[T5.w==k].sum()),float(L5.net[L5.w==k].sum()),int((T5.g[T5.w==k]>=4.999).sum()),w(T2.net[T2.w==k]),float(T2.net[T2.w==k].sum()),float(L2.net[L2.w==k].sum())] for k in range(5)]
R_['time']=[[h,int((T5.hm==h).sum()),w(T5.net[T5.hm==h]),float(T5.net[T5.hm==h].sum()),int((T5.g[T5.hm==h]>=4.999).sum()),w(T2.net[T2.hm==h]),float(T2.net[T2.hm==h].sum())] for h in sorted(set(T5.hm))]
R_['year']=[[int(y),int((T5.y==y).sum()),float(T5.net[T5.y==y].sum()),float(T2.net[T2.y==y].sum()),float(L5.net[L5.y==y].sum()),float(L2.net[L2.y==y].sum())] for y in range(2005,2027)]
z=T5.t>='2025-12-01';z2=T2.t>='2025-12-01';cp=2.
def pip(X,m): p=(X.g[m]*X.R[m])-cp;return dict(n=int(m.sum()),stop=[float(q) for q in np.percentile(X.R[m],[10,25,50,75,90])],win=float(p[p>0].mean()),loss=float(p[p<=0].mean()),tot=float(p.sum()),avg=float(p.mean()),best=float(p.max()),winp=w(p))
R_['pips']={'5R':pip(T5,z),'2R':pip(T2,z2)};R_['stopyear']=[[int(y),float(np.median(T5.R[T5.y==y]))] for y in range(2019,2027)]
R_['side']=[[nm,int((T5.dir==s).sum()),float(T5.net[T5.dir==s].sum()),float(T2.net[T2.dir==s].sum())] for nm,s in(('Long',1),('Short',-1))]
R_['out']={'5R':[float(100*(T5.g>=4.999).mean()),float(100*((T5.g<4.999)&(T5.net>0)).mean()),float(100*(T5.g<=-.95).mean()),float(100*((T5.g>-.95)&(T5.net<=0)).mean())],'2R':[float(100*(T2.g>=1.999).mean()),float(100*((T2.g<1.999)&(T2.net>0)).mean()),float(100*(T2.g<=-.95).mean()),float(100*((T2.g>-.95)&(T2.net<=0)).mean())]}
def run_(v):
    l=c=0
    for q in v: c=c+1 if q<=0 else 0;l=max(l,c)
    return l
def dd(v): q=np.r_[0,np.cumsum(v)];return float((np.maximum.accumulate(q)-q).max())
R_['risk']={}
for nm,X in(('5R',L5),('2R',L2)):
    v=X.net.values;s60=[run_(v[i:i+60]) for i in range(0,len(v)-60)];t=X.t.values.astype('datetime64[D]').astype(int);q=[v[(t>=a)&(t<a+365)] for a in range(t[0],t[-1]-365,7)]
    R_['risk'][nm]=dict(streak60=[float(np.percentile(s60,50)),float(np.percentile(s60,90)),max(s60)],dd12=[float(np.percentile([dd(a) for a in q],p)) for p in(50,90,100)],ret12=[float(np.percentile([a.sum() for a in q],p)) for p in(0,10,50,90)],up12=float(100*np.mean([a.sum()>0 for a in q])),dd=dd(v),streak=run_(v))
g0=prop.go;prop.go=lambda dl,**k:g0(dl,cost=4.,**k);R_['prop']={}
for nm,k in(('2R','2R target'),('5R','5R target')):
    s=prop.daily(k);v=s.values;d=s.index.values.astype('datetime64[D]').astype(int)
    for r in(.25,.33,.5,.75,1.,1.25):
        p,b_,both,m=prop.challenge(s,r);f=[]
        for a in range(np.datetime64('2008-01-01','D').astype(int),np.datetime64('2025-11-28','D').astype(int),7):
            eq=0;bust=0
            for x in v[np.searchsorted(d,a):np.searchsorted(d,a+365)]*r:
                eq+=x
                if x<=-5 or eq<=-10: bust=1;break
            f.append((bust,eq))
        f=np.array(f);R_['prop'][f'{nm}|{r}']=[p,b_,both,float(m) if m==m else None,float(100*f[:,0].mean()),float(np.median(f[:,1])),float(100*(f[:,1]>0).mean())]
c=pd.read_csv('/tmp/hist/x_trading-ict/v1/ict_engine/news/us_calendar.csv');c['t']=pd.to_datetime(c.ts,utc=True).dt.tz_convert('America/New_York');c['d']=c.t.dt.date
E_={'CPI':'^CPI','NFP (jobs report)':'^NFP','FOMC rate decision':'FOMC statement','FOMC minutes':'FOMC minutes','PPI':'^PPI','Retail sales':'^Retail','PCE':'^PCE','GDP':'^GDP','Jobless claims':'^Jobless','ISM manufacturing':'ISM manu','ISM services':'ISM serv'}
ev={k:set(c[c.name.str.contains(v,case=False)].d) for k,v in E_.items()};hi=set(c[c.impact=='high'].d);allnews=set(c.d)
def nw(X,m): v=X.net[m&(X.t>='2019-10-01')];return [int(len(v)),w(v) if len(v) else 0,float(v.sum()),float(v.mean()) if len(v) else 0]
R_['news']=[[k]+nw(T5,T5.d.isin(v))+nw(T2,T2.d.isin(v)) for k,v in ev.items()]+[['Any big news day']+nw(T5,T5.d.isin(hi))+nw(T2,T2.d.isin(hi)),['No big news']+nw(T5,~T5.d.isin(hi))+nw(T2,~T2.d.isin(hi)),['All days']+nw(T5,T5.net==T5.net)+nw(T2,T2.net==T2.net)]
h=T5[(T5.g>=4.999)&(T5.t>='2025-01-01')];R_['hits']=[[t.strftime('%a %d %b %Y'),q,'long' if s==1 else 'short',float(r)] for t,q,s,r in zip(h.t,h.hm,h.dir,h.R)]
u=pd.read_csv('/tmp/real/nasdaq.gz',compression='gzip',parse_dates=['timestamp']).set_index('timestamp').tz_localize('UTC')[['open','high','low','close']].astype(float);U=trend.Day5(u);nym.S=U;Q=trend.run(U,last_entry=630,trail=None);Q=Q[Q.t>='2026-09-15'];P=nym.paths(Q)
R_['recent']=[[(t+pd.Timedelta(minutes=5)).strftime('%a %d %b'),(t+pd.Timedelta(minutes=5)).strftime('%H:%M'),'long' if s==1 else 'short',float(r),float(nym.manage(p,tgt=2)),float(nym.manage(p,tgt=5))] for t,s,r,p in zip(Q.t,Q.dir,Q.R,P)]
# London hunt, market entry, 2 points of cost
o=market('old');x=market('exam');F=pd.concat([table(trades(o,mkt=True),cost=2.),table([t for t in trades(x,mkt=True) if t['t']>=pd.Timestamp('2020-05-14 04:00',tz='America/New_York')],cost=2.)],ignore_index=True);F['y']=F.t.dt.year;F['w']=F.t.dt.dayofweek;F['d']=F.t.dt.date;m_=(F.t.dt.hour*60+F.t.dt.minute+5);F['b']=np.where(m_<=120,'01:35 to 02:00',np.where(m_<=150,'02:05 to 02:30',np.where(m_<=180,'02:35 to 03:00',np.where(m_<=210,'03:05 to 03:30',np.where(m_<=240,'03:35 to 04:00','04:05 to 04:30')))))
C3=('high','bal','all');f3=lambda k:[int(k.sum())]+sum([[w(F[q][k]),float(F[q][k].sum())] for q in C3],[])
new=F.y>=2019;G={'era':[[n]+f3(k) for n,k in(('2005 to 2018',F.y<=2018),('2019 to 2026',new),('All years',F.y>0))],'day':[[N[k]]+f3(new&(F.w==k)) for k in(1,2,3)],'dayold':[[N[k]]+f3(~new&(F.w==k)) for k in(1,2,3)],'time':[[b]+f3(new&(F.b==b)) for b in sorted(set(F.b))],'year':[[int(y)]+f3(F.y==y) for y in range(2005,2027)],'news':[[k]+f3(new&(F.t>='2019-10-01')&F.d.isin(v)) for k,v in list(ev.items())[:4]]+[['Any big news day']+f3((F.t>='2019-10-01')&F.d.isin(hi)),['No big news']+f3((F.t>='2019-10-01')&~F.d.isin(hi))]}
l=F.t>='2025-12-01';G['stop']=[float(q) for q in np.percentile(F.R[l],[10,50,90])]+[int(l.sum())];G['dd']={q:[dd(F[q][new].values),run_(F[q][new].values),dd(F[q].values),run_(F[q].values)] for q in C3};G['hit']=[float(100*(F.all_g[k]>=4.99).mean()) for k in(F.y<=2018,new)]
q=F[(F.all_g>=4.99)&(F.t>='2026-01-01')];G['hits']=[[t.strftime('%a %d %b %Y'),(t+pd.Timedelta(minutes=5)).strftime('%H:%M')] for t in q.t];R_['london']=G;F[['t','high','bal','all']].to_pickle('eqL.pkl');json.dump(R_,open('/home/claude/report.json','w'),default=float)
r_=lambda v:[round(a,1) if isinstance(a,float) else a for a in v]
for k in('day','time','news','recent','stopyear','side'): print('##',k);[print('  ',r_(v)) for v in R_[k]]
print('## pips',{k:{a:(r_(b) if isinstance(b,list) else round(b,1)) for a,b in v.items()} for k,v in R_['pips'].items()});print('## out',{k:r_(v) for k,v in R_['out'].items()});print('## risk',{k:{a:(r_(b) if isinstance(b,list) else round(b,1)) for a,b in v.items()} for k,v in R_['risk'].items()})
print('## prop: pass, bust, both, days | funded year: bust, median %, up');[print('  ',k,r_([a if a is not None else -1. for a in v])) for k,v in R_['prop'].items()];print('## london');[print('  ',k,[r_(v) if isinstance(v,list) else v for v in G[k]] if k!='dd' else {a:r_(b) for a,b in G[k].items()}) for k in('era','day','dayold','time','news','stop','dd','hit','hits')]
