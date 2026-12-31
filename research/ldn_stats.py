import json,pickle
from ldn import *
A,B=pd.read_pickle('ldn_test.pkl'),pd.read_pickle('ldn_live.pkl');N=('Mon','Tue','Wed','Thu','Fri');Z={}
for X in(A,B): X['y']=X.t.dt.year;X['w']=X.t.dt.dayofweek;X['d']=X.t.dt.date;q=X.t.dt.hour*60+X.t.dt.minute+5;X['b']=(np.ceil(q/30)*30).astype(int)
w=lambda v:float(100*(v>0).mean()) if len(v) else 0.
def both(f):
    r=[int(f(A).sum())]
    for n in STL: a,b=A[n+'_n'][f(A)].dropna(),B[n+'_n'][f(B)].dropna();r+=[w(a),float(a.sum()),w(b),float(b.sum())]
    return r+[int((A['all'][f(A)]>=4.9).sum())]
new=lambda X:X.y>=2019;old=lambda X:X.y<2019
Z['era']=[[l]+both(f) for l,f in(('2005 to 2018',old),('2019 to 2026',new),('All years',lambda X:X.y>0))]
Z['year']=[[y]+both(lambda X,y=y:X.y==y) for y in range(2005,2027)]
Z['day']=[[N[k]]+both(lambda X,k=k:new(X)&(X.w==k)) for k in(1,2,3)];Z['dayold']=[[N[k]]+both(lambda X,k=k:old(X)&(X.w==k)) for k in(1,2,3)]
Z['time']=[[int(b)]+both(lambda X,b=b:new(X)&(X.b==b)) for b in sorted(set(A.b))]
c=pd.read_csv('/tmp/hist/x_trading-ict/v1/ict_engine/news/us_calendar.csv');c['t']=pd.to_datetime(c.ts,utc=True).dt.tz_convert(NYT);c['d']=c.t.dt.date;hi=set(c[c.impact=='high'].d);h8=set(c[(c.impact=='high')&(c.t.dt.hour==8)&(c.t.dt.minute==30)].d);ev=lambda r:set(c[c.name.str.contains(r,case=False,regex=True)].d);s_=lambda X:X.t>='2019-10-01'
G={'No big news':lambda X:~X.d.isin(hi),'Any big news day':lambda X:X.d.isin(hi),'News at 08:30':lambda X:X.d.isin(h8),'CPI':lambda X:X.d.isin(ev('^CPI')),'PPI':lambda X:X.d.isin(ev('^PPI')),'Retail sales':lambda X:X.d.isin(ev('^Retail')),'Jobless claims':lambda X:X.d.isin(ev('^Jobless')),'PCE':lambda X:X.d.isin(ev('^PCE')),'GDP':lambda X:X.d.isin(ev('^GDP')),'FOMC rate decision':lambda X:X.d.isin(ev('FOMC statement')),'FOMC minutes':lambda X:X.d.isin(ev('FOMC minutes'))}
Z['news']=[[k]+both(lambda X,f=f:s_(X)&f(X)) for k,f in G.items()]
m=s_(A);Z['open830']={n:[float(100*A[n+'_o'][m].mean()),int((A[n+'_o']&m&A.d.isin(h8)).sum()),float(A[n][m&A.d.isin(h8)&A[n+'_o']].sum()),float(A[n+'_c'][m&A.d.isin(h8)&A[n+'_o']].sum()),float(A[n][m&~A.d.isin(h8)&A[n+'_o']].sum()),float(A[n+'_c'][m&~A.d.isin(h8)&A[n+'_o']].sum()),int((A[n+'_o']&m&~A.d.isin(h8)).sum())] for n in STL}
def pips(X,m,n): v=(X[n+'_n']*X.Rp)[m].dropna();return [int(len(v)),w(v),float(v[v>0].mean()),float(v[v<=0].mean()),float(v.mean()),float(v.sum())]
l1=lambda X:X.t>='2025-12-01';l3=lambda X:X.t>='2023-12-01'
Z['pips']={n:pips(A,l1(A),n)+[pips(B,l1(B),n)[5]] for n in STL};Z['stop']=[float(v) for v in np.percentile(A.Rp[l1(A)],[10,25,50,75,90])];Z['stopyear']=[[y,float(np.median(A.Rp[A.y==y]))] for y in range(2019,2027)]
Z['pipday']=[[N[k] if k else 'All',float(np.median(A.Rp[l3(A)&((A.w==k)|(k==0))]))]+sum([pips(A,l3(A)&((A.w==k)|(k==0)),n)+[pips(B,l3(B)&((B.w==k)|(k==0)),n)[5]] for n in STL],[]) for k in(1,2,3,0)]
Z['pipnews']=[[k,float(np.median(A.Rp[l3(A)&f(A)]))]+sum([pips(A,l3(A)&f(A),n)+[pips(B,l3(B)&f(B),n)[5]] for n in STL],[]) for k,f in(('No big news',G['No big news']),('Big news day',G['Any big news day']))]
Z['dd']={f'{n}|{e}':[dd(X[n+'_n'][f(X)].dropna().values),run_(X[n+'_n'][f(X)].dropna().values)] for n in STL for e,f,X in(('new',new,A),('old',old,A),('all',lambda X:X.y>0,A),('newL',new,B),('oldL',old,B))}
def seq(X,f,n):
    q=X[f(X)&X[n+'_n'].notna()];v=q[n+'_n'].values;s=[run_(v[i:i+60]) for i in range(len(v)-60)];t=q.t.dt.tz_convert('UTC').dt.tz_localize(None).values.astype('datetime64[D]').astype(int);y=[v[(t>=a)&(t<a+365)] for a in range(t[0],t[-1]-365,7)];P=np.percentile
    return dict(streak60=[float(P(s,50)),float(P(s,90)),max(s)],dd12=[float(P([dd(a) for a in y],p)) for p in(50,90,100)],ret12=[float(P([a.sum() for a in y],p)) for p in(50,10,0)],up12=float(100*np.mean([a.sum()>0 for a in y])))
Z['risk']={f'{n}|{e}':seq(B,f,n) for n in STL for e,f in(('new',new),('old',old))}
def fund(s,r,a0,a1,half=False):
    v=s.values;d=s.index.values.astype('datetime64[D]').astype(int);o=[]
    for a in range(np.datetime64(a0,'D').astype(int),np.datetime64(a1,'D').astype(int),7):
        eq=cu=pk=0.;hf=False;bu=0
        for x in v[np.searchsorted(d,a):np.searchsorted(d,a+365)]:
            rr=r/2 if half and hf else r;eq+=x*rr;cu+=x;pk=max(pk,cu);hf=(cu<pk) if hf else (pk-cu>=10)
            if x*rr<=-5 or eq<=-10: bu=1;break
        o.append((bu,eq))
    o=np.array(o);return [float(100*o[:,0].mean()),float(np.median(o[:,1])),float(100*(o[:,1]>0).mean())]
day=lambda n:B[B[n+'_n'].notna()].assign(D=lambda q:q.t.dt.tz_localize(None).dt.normalize()).groupby('D')[n+'_n'].sum();SD={n:day(n) for n in STL};ER={'new':('2019-01-01','2026-08-01','2025-11-28'),'old':('2005-01-03','2018-08-01','2017-12-28')};Z['prop']={}
for n in STL:
    for r in(.25,.33,.5,.75,1.):
        for e,(a,b,cx) in ER.items(): p,bu,bo,mm=prop.challenge(SD[n],r,start=a,end=b);Z['prop'][f'{n}|{r}|{e}']=[float(p),float(bu),float(bo)]+fund(SD[n],r,a,cx)+fund(SD[n],r,a,cx,True)
g0=prop.go;prop.go=lambda dl,**k:g0(dl,cost=4.,**k);NYd={k:prop.daily(k) for k in('2R target','5R target')};Z['combo']={}
for nm,ny_,nr,ln,lr in(('NY only','2R target',1.,None,0),('NY + London balanced 0.25%','2R target',1.,'bal',.25),('NY + London all 0.25%','2R target',1.,'all',.25),('NY + London balanced 0.5%','2R target',1.,'bal',.5),('NY + London all 0.5%','2R target',1.,'all',.5)):
    s=NYd[ny_]*nr
    if ln: s=s.add(SD[ln]*lr,fill_value=0)
    Z['combo'][nm]=[list(map(float,prop.challenge(s,1.,start=a,end=b)[:3])) for a,b in(('2019-01-01','2026-08-01'),('2008-01-01','2018-08-01'))]
Z['after']={}
for k in NYd:
    for ln in('bal','all'):
        j=pd.concat([NYd[k].rename('ny'),SD[ln].rename('ld')],axis=1).dropna(subset=['ny']);j=j[j.index>='2019-01-01'];Z['after'][f'{k}|{ln}']=[[int(q.sum()),float(j.ny[q].mean()),float(j.ny[q].sum())] for q in(j.ld>0,j.ld<=0,j.ld.isna())]
J=json.load(open('/home/claude/report.json'));J['L']=Z;json.dump(J,open('/home/claude/report.json','w'),default=float);A[['t','high_n','bal_n','all_n']].to_pickle('eqL1.pkl')
r1=lambda v:[round(a,1) if isinstance(a,float) else a for a in v]
print('cols: n | high test win,tot live win,tot | bal .. | all .. | 5R hits')
for k in('era','day','dayold','time','news'): print('##',k);[print('  ',r1(v)) for v in Z[k]]
print('## open at 08:30: % of all | on 08:30 news days: n, hold R, close R | other days: hold, close, n');[print('  ',k,r1(v)) for k,v in Z['open830'].items()]
print('## pips 12m (test.. , live total)');[print('  ',k,r1(v)) for k,v in Z['pips'].items()];print('stop',r1(Z['stop']),[r1(v) for v in Z['stopyear']])
print('## pipday stop | high n,win,avgwin,avgloss,avg,tot,live | bal | all');[print('  ',r1(v)) for v in Z['pipday']+Z['pipnews']]
print('## dd',{k:r1(v) for k,v in Z['dd'].items()});print('## risk');[print('  ',k,{a:(r1(b) if isinstance(b,list) else round(b,1)) for a,b in v.items()}) for k,v in Z['risk'].items()]
print('## prop pass,bust,both | funded bust, med, up | half rule bust, med, up');[print('  ',k,r1(v)) for k,v in Z['prop'].items()]
print('## combo new|old');[print('  ',k,[r1(x) for x in v]) for k,v in Z['combo'].items()];print('## NY after London won / lost / no trade');[print('  ',k,[[x[0],round(x[1],2),round(x[2],1)] for x in v]) for k,v in Z['after'].items()]
