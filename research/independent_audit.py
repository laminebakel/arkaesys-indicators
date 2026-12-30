# Independent rebuild (auditor). Written only from the written rules.
import numpy as np, pandas as pd, datetime as dt
from numba import njit
NY='America/New_York'; MIN=60_000_000_000
COST=2.0/22000.0
PER=[(2005,2007),(2008,2011),(2012,2015),(2016,2019),(2020,2023),(2024,2026)]

def easter(y):
    a=y%19;b=y//100;c=y%100;d=b//4;e=b%4;f=(b+8)//25;g=(b-f+1)//3;h=(19*a+b-d-g+15)%30
    i=c//4;k=c%4;l=(32+2*e+2*i-h-k)%7;m=(a+11*h+22*l)//451
    mo=(h+l-7*m+114)//31;da=(h+l-7*m+114)%31+1
    return dt.date(y,mo,da)
def nth(y,m,wd,n):
    d=dt.date(y,m,1); d+=dt.timedelta((wd-d.weekday())%7); return d+dt.timedelta(7*(n-1))
def last(y,m,wd):
    d=dt.date(y+(m==12),m%12+1,1)-dt.timedelta(1); return d-dt.timedelta((d.weekday()-wd)%7)
def calendar(y0,y1):
    hol=set(); early=set(); D=dt.timedelta
    for y in range(y0,y1+1):
        j=dt.date(y,1,1)
        if j.weekday()==6: hol.add(j+D(1))
        else: hol.add(j)
        hol|={nth(y,1,0,3),nth(y,2,0,3),easter(y)-D(2),last(y,5,0),nth(y,9,0,1),nth(y,11,3,4)}
        fix=[dt.date(y,7,4),dt.date(y,12,25)]+([dt.date(y,6,19)] if y>=2022 else [])
        for f in fix:
            hol.add(f-D(1) if f.weekday()==5 else f+D(1) if f.weekday()==6 else f)
        early.add(nth(y,11,3,4)+D(1))
        if dt.date(y,12,24).weekday()<4: early.add(dt.date(y,12,24))
        if dt.date(y,7,3).weekday()<4: early.add(dt.date(y,7,3))
    hol|={dt.date(2007,1,2),dt.date(2012,10,29),dt.date(2012,10,30),dt.date(2018,12,5),dt.date(2025,1,9)}
    d=dt.date(y0,1,1); out=[]
    while d<=dt.date(y1,12,31):
        if d.weekday()<5 and d not in hol and d not in early: out.append(d)
        d+=D(1)
    return out

class Data:
    def __init__(s,df):
        t=df.index.as_unit('ns').asi8
        s.t=t; s.o,s.h,s.l,s.c=[df[k].to_numpy(float).copy() for k in ('open','high','low','close')]
        b=t//(5*MIN); st=np.flatnonzero(np.r_[True,b[1:]!=b[:-1]])
        s.t5=b[st]*5*MIN; s.o5=s.o[st]; s.h5=np.maximum.reduceat(s.h,st); s.l5=np.minimum.reduceat(s.l,st)
        s.c5=s.c[np.r_[st[1:]-1,len(t)-1]]
        y0=df.index[0].year; y1=df.index[-1].year
        cal=pd.DatetimeIndex([pd.Timestamp(x) for x in calendar(y0,y1)])
        open_=(cal+pd.Timedelta(hours=9,minutes=30)).tz_localize(NY).tz_convert('UTC').as_unit('ns').asi8
        # keep only sessions that have the 09:30 and the 15:55 candle
        def pos(x):
            i=np.searchsorted(s.t5,x); i2=np.minimum(i,len(s.t5)-1); return np.where(s.t5[i2]==x,i2,-1)
        K=np.stack([pos(open_+k*5*MIN) for k in range(78)],1)
        ok=(K[:,0]>=0)&(K[:,77]>=0)
        s.dropped=[str(cal[i].date()) for i in np.flatnonzero(~ok) if t[0]<open_[i]<t[-1]]
        s.miss5=(K[ok]<0).sum(1)
        s.days=cal[ok]; s.t930=open_[ok]; s.K=K[ok]
        C=np.where(s.K>=0,s.c5[np.maximum(s.K,0)],np.nan)
        C=pd.DataFrame(C).ffill(axis=1).to_numpy()
        s.C=C; s.O=s.o5[s.K[:,0]]; s.P=np.r_[np.nan,C[:-1,77]]
        s.i1555=np.searchsorted(t,s.t930+385*MIN)   # first minute with time >= 15:55
        s.mv=np.abs(C/s.O[:,None]-1)
        s.year=s.days.year.to_numpy()
        s.ind()
    def ind(s,n_hh=8,n_er=20,n_ema=16,lag=3,n_atr=14):
        h,l,c=pd.Series(s.h5),pd.Series(s.l5),pd.Series(s.c5)
        s.hh=h.shift(1).rolling(n_hh).max().to_numpy(); s.ll=l.shift(1).rolling(n_hh).min().to_numpy()
        dc=c.diff().abs(); 
        den=dc.rolling(n_er).sum().to_numpy(); num=(c-c.shift(n_er)).abs().to_numpy()
        s.er=np.where(den>1e-9,num/np.where(den>1e-9,den,1),0.)
        s.ema=c.ewm(span=n_ema,adjust=False).mean().to_numpy(); s.emal=np.r_[np.full(lag,np.nan),s.ema[:-lag]]
        pc=c.shift(1); tr=np.maximum(h,pc)-np.minimum(l,pc); tr.iloc[0]=h.iloc[0]-l.iloc[0]
        s.atr=tr.rolling(n_atr).mean().to_numpy()
    def band(s,n=14):
        m=pd.DataFrame(s.mv).rolling(n).mean().shift(1).to_numpy(); return m

@njit(cache=True)
def trade(o,h,l,c,i0,i1,entry,d,R,t1,t2,w):
    stop=entry-d*R; hit=False; bd=False; rA=rB=rC=0.0; xA=xB=i1-1; mfe=0.0
    for i in range(i0,i1):
        s=(l[i]<=stop) if d>0 else (h[i]>=stop)
        if s:
            px=stop
            if i>i0: px=min(o[i],stop) if d>0 else max(o[i],stop)
            r=(px-entry)*d/R; rA=r; xA=i
            if not bd: rB=r; xB=i; rC=w*t1+(1-w)*r if hit else r
            return rA,rB,rC,xA,xB,hit
        f=((h[i]-entry) if d>0 else (entry-l[i]))/R
        if not hit and f>=t1: hit=True
        if not bd and f>=t2: bd=True; rB=t2; rC=w*t1+(1-w)*t2; xB=i
    r=(c[i1-1]-entry)*d/R; rA=r; xA=i1-1
    if not bd: rB=r; xB=i1-1; rC=w*t1+(1-w)*r if hit else r
    return rA,rB,rC,xA,xB,hit

def signals(s,m,er=0.40,k0=1,k1=10,atrx=2.0,use=('band','hh','er','ema'),style='A',rearm='afterexit',t1=.4,t2=5.,w=.8,delay=0):
    """returns trade table; style decides when the position is over (A or B)."""
    out=[]
    o,h,l,c=s.o,s.h,s.l,s.c
    for q in range(len(s.days)):
        mm=m[q]
        if not np.isfinite(mm[k1]) or not np.isfinite(s.P[q]): continue
        up=max(s.O[q],s.P[q])*(1+mm); lo=min(s.O[q],s.P[q])*(1-mm)
        armed=True; busy_until=-1
        for k in range(0,k1+1):
            j=s.K[q,k]
            if j<0: continue
            tc=s.t5[j]+5*MIN; cl=s.c5[j]
            if tc<=busy_until: continue            # still in a trade at this close
            if not armed:
                if lo[k]<=cl<=up[k]: armed=True
                continue
            if k<k0: continue
            L=S=True
            if 'band' in use: L&=cl>up[k]; S&=cl<lo[k]
            if 'hh' in use: L&=cl>s.hh[j]; S&=cl<s.ll[j]
            if 'er' in use: e=s.er[j]>er; L&=e; S&=e
            if 'ema' in use: L&=(cl>s.ema[j]) and (s.ema[j]>s.emal[j]); S&=(cl<s.ema[j]) and (s.ema[j]<s.emal[j])
            if not (L or S): continue
            d=1 if L else -1
            i0=np.searchsorted(s.t,tc+delay*MIN); R=atrx*s.atr[j]
            if i0>=s.i1555[q] or not R>0: continue
            e0=o[i0]
            a=trade(o,h,l,c,i0,s.i1555[q],e0,d,R,t1,t2,w)
            x=a[3] if style=='A' else a[4]
            busy_until=s.t[x]; armed=False
            out.append((q,k,d,i0,s.i1555[q],e0,R,a[0],a[1],a[2],a[5],(s.t[i0]-tc)/MIN,x,j))
    T=pd.DataFrame(out,columns='q k d i0 i1 entry R A B C hit gapmin x j'.split())
    T['date']=s.days[T.q]; T['year']=T.date.dt.year; T['cost']=COST*T.entry/T.R
    for z in 'ABC': T[z]-=T.cost
    return T

def redo(s,T,d=None,shift=0,entry=None,i0=None,t1=.4,t2=5.,w=.8,cost=None):
    d=T.d.to_numpy() if d is None else d; i0=T.i0.to_numpy()+shift if i0 is None else i0
    en=s.o[i0] if entry is None else entry
    r=np.array([trade(s.o,s.h,s.l,s.c,a,b,e,x,R,t1,t2,w)[:3] for a,b,e,x,R in zip(i0,T.i1.to_numpy(),en,d,T.R.to_numpy())])
    cs=(T.cost.to_numpy() if cost is None else cost)
    return r-cs[:,None]

def stat(x):
    x=np.asarray(x,float); n=len(x)
    if n<2: return dict(n=n)
    e=np.cumsum(x); dd=(np.maximum.accumulate(np.r_[0,e])[1:]-e).max()
    return dict(n=n,avg=round(x.mean(),3),t=round(x.mean()/x.std(ddof=1)*n**.5,2),tot=round(x.sum(),1),win=round((x>0).mean()*100,1),dd=round(dd,1))
