"""R3 result: 'calm day in a weak market' long, Nasdaq 100, 5m candles, New York time.
Needs only m (ix,O,H,L,C,n,day,dow,m18,adr). Every input is known when the decision candle closes. Needs 50 trading days of history first.
SIGNAL (once per trading day, 18:00 to 18:00 NY)
  1. previous trading day's last close is below the average of the last 50 daily closes (that day included)
  2. previous trading day's range (high - low) is below 1.0 x ADR, ADR = m.adr = average range of the last 5 full trading days
  3. today is Tuesday, Wednesday or Thursday
ENTRY  long at the open of the 01:30 NY candle (decision candle = the one that closes at 01:30)
STOP   0.12 x ADR below the decision close (rule2: 0.20 x ADR)     TARGET 5R     EXIT trading-day end
Run:  i,d,s=rule1(m); D=sim(i,d,s,**EXIT1)      (sim from lab.py)"""
import numpy as np,pandas as pd
EXIT1=dict(tgt=5.,exit_m18=None,maxday=1);EXIT2=dict(tgt=5.,exit_m18=None,maxday=1);EXIT3=dict(tgt=5.,exit_m18=None,maxday=2);EXITB=dict(tgt=5.,exit_m18=None,maxday=1)
def days(m):
    f=np.r_[True,m.day[1:]!=m.day[:-1]];s=np.where(f)[0];e=np.r_[s[1:],m.n]-1;di=np.cumsum(f)-1
    return di,s,e,np.maximum.reduceat(m.H,s),np.minimum.reduceat(m.L,s),m.C[e]
def lag(x): return np.r_[np.nan,np.asarray(x,float)[:-1]]
def decision(m,t,di,nd):
    """last finished candle at t minutes after 18:00 NY (450 = 01:30), per day; -1 if none closed in the last 15 minutes"""
    k=np.where((m.m18+5<=t)&(m.m18>=t-20))[0];o=np.full(nd,-1);o[di[k]]=k;return o
def state(m,sma=50,calm=1.0):
    """per trading day: True when the previous day closed below its average AND had a small range"""
    di,s,e,h,l,c=days(m);avg=pd.Series(c).rolling(sma).mean().values;adr=m.adr[np.minimum(s+60,e)]
    with np.errstate(invalid='ignore'): return di,(lag(c)<lag(avg))&((lag(h)-lag(l))<calm*adr)
def _rule(m,ts,stop,dows,ok=None,**k):
    di,g=state(m,**k) if ok is None else (days(m)[0],None);nd=di[-1]+1;out=[]
    for t in ts:
        i=decision(m,t,di,nd);q=(i>=0)&(g if g is not None else True);i=i[q];out.append(i[np.isin(m.dow[i],dows)])
    i=np.sort(np.concatenate(out));i=i[~np.isnan(m.adr[i])];return i,np.ones(len(i),int),m.C[i]-stop*m.adr[i]
def rule1(m,t=450,stop=.12,dows=(1,2,3),**k): return _rule(m,(t,),stop,dows,**k)              # main
def rule2(m,t=450,stop=.20,dows=(1,2,3),**k): return _rule(m,(t,),stop,dows,**k)              # same signal, wider stop
def rule3(m,ts=(450,600),stop=.12,dows=(1,2,3),**k): return _rule(m,ts,stop,dows,**k)         # rule1 plus a second try at 04:00 if the first trade is already closed
def bench(m,t=450,stop=.12,dows=(1,2,3)): return _rule(m,(t,),stop,dows,ok=False)             # long every Tue-Thu, no filter
