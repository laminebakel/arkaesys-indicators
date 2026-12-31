"""London hunt on one-minute prices: levels and lots from the alert, entry `dl` minutes late, cost in points at 22,000 (scales with price)"""
import json,prop
from delay import *
import core
from core import market,trades
def F1(a): k=int(np.argmax(a)) if len(a) else 0;return k if len(a) and a[k] else 10**9
NYT='America/New_York';cut=pd.Timestamp('2020-05-14 04:00',tz=NYT);To=[t for t in trades(market('old'),mkt=True) if t['t']<cut];Tx=[t for t in trades(market('exam'),mkt=True) if t['t']>=cut]
Bs=[pd.read_pickle('m1.pkl'),pd.read_pickle('hd_m1.pkl')];AR=[(q.index.values.astype('datetime64[m]').astype(np.int64),)+tuple(q[c].values for c in('open','high','low','close')) for q in Bs]
STL={'high':(.4,.8),'bal':(.6,.7),'all':(5.,1.)}
def sim(dl,cost,news=None):
    out=[]
    for T,(tt,O,H,L,C) in((To,AR[0]),(Tx,AR[1])):
        for t in T:
            d=t['dir'];t0=int(np.datetime64(t['t'].tz_convert('UTC').tz_localize(None),'m').astype(np.int64));mn=t['t'].hour*60+t['t'].minute;a=int(np.searchsorted(tt,t0+5+dl))
            if a>=len(tt) or tt[a]-t0>8+dl: continue
            e=int(np.searchsorted(tt,t0+1005-mn))-1;st=d*t['E']-t['R'];al=t['s']['close'];Rp=al-st;x=d*O[a]
            if Rp<=0 or x<=st: continue
            lo,hi=(L[a:e+1],H[a:e+1]) if d==1 else (-H[a:e+1],-L[a:e+1]);k8=int(np.searchsorted(tt[a:e+1],t0+510-mn));r=dict(t=t['t'],Rp=Rp,dir=d,cr=cost*t['px']/22000./Rp,k=t['px']/22000.);hs=F1(lo<=st);xe=d*C[e]
            for n,(p1,q) in STL.items():
                T1,T2=al+p1*Rp,al+5*Rp
                if x>=T1: r[n]=np.nan;r[n+'_o']=False;r[n+'_c']=np.nan;continue
                k1=F1(hi>=T1);o8=lambda:d*O[a+k8] if a+k8<=e else xe
                if q>=1: end=min(hs,k1);g=(st-x)/Rp if hs<=k1 and hs<10**9 else (T1-x)/Rp if k1<10**9 else (xe-x)/Rp;op=end>=k8;cl=(o8()-x)/Rp if op else g
                elif hs<=k1: g=(st-x)/Rp if hs<10**9 else (xe-x)/Rp;op=hs>=k8;cl=(o8()-x)/Rp if op else g
                else:
                    k5=F1(hi>=T2);h2=hs if hs>k1 else 10**9;g2=(st-x)/Rp if h2<=k5 and h2<10**9 else (T2-x)/Rp if k5<10**9 else (xe-x)/Rp;g=q*(T1-x)/Rp+(1-q)*g2;op=min(h2,k5)>=k8
                    cl=g if not op else (q*(T1-x)/Rp+(1-q)*(o8()-x)/Rp if k1<k8 else (o8()-x)/Rp)
                r[n]=g;r[n+'_o']=op;r[n+'_c']=cl
            out.append(r)
    X=pd.DataFrame(out)
    for n in STL: X[n+'_n']=X[n]-X.cr
    return X
def dd(v): q=np.r_[0,np.cumsum(v)];return float((np.maximum.accumulate(q)-q).max())
def run_(v):
    l=c=0
    for q in v: c=c+1 if q<=0 else 0;l=max(l,c)
    return l
if __name__=='__main__':
    print('trades',len(To),len(Tx))
    for dl,cost in((0,2.),(1,2.),(1,4.),(3,4.)):
        X=sim(dl,cost);nw=X.t.dt.year>=2019
        for lab,m in(('2005-18',~nw),('2019-26',nw)): print(f'{dl} min late, {cost:.0f} pts',lab,' | '.join(f"{n}: n={int(X[n+'_n'][m].notna().sum())} win {100*(X[n+'_n'][m].dropna()>0).mean():.0f}% {X[n+'_n'][m].sum():+.0f}R dd {dd(X[n+'_n'][m].dropna().values):.0f} run {run_(X[n+'_n'][m].dropna().values)}" for n in STL))
    sim(1,4.).to_pickle('ldn_live.pkl');sim(0,2.).to_pickle('ldn_test.pkl')
