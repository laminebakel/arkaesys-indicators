"""Rules found by worker R1. Each rule(m) returns arrays (i, dir, stop): decision candle, +1/-1, absolute stop price.
Market entry at the open of candle i+1. Use sim(i,dir,stop,**rule.kw). Only `m` and the helpers below are used; no look-ahead
(signals are unchanged when the data are cut at a later candle). m.lv[:,6] must be the 00:00 NY open. The first n days have no average, so no trades.
STATUS: candidates only, none proven. rule1 = dip buy below the 20-day average (mostly a market-regime effect); rule2 = short half of rule3;
rule3 = deep OTE with the 20-day trend (stop only about 10 points at 22,000, dies with a 3-pt cost); rule4 = rule1 without any ICT pattern (control)."""
import numpy as np
def _days(m):
    f=np.r_[True,m.day[1:]!=m.day[:-1]];s=np.where(f)[0];di=np.cumsum(f)-1;return di,s,np.r_[s[1:],m.n]-1
def _below_sma(m,n):
    """per candle: previous trading day's close minus its n-day simple average (18:00-18:00 NY days)"""
    di,s,e=_days(m);c=m.C[e];a=np.full(len(c),np.nan)
    if len(c)>=n: a[n-1:]=np.convolve(c,np.ones(n)/n,'valid')
    return np.r_[np.nan,(c-a)[:-1]][di]
def dip_fvg(m,n=20,buf=.10,days=(1,2,3),lo=450,hi=630,start=360,trig='F',level='M',against=True,side=1):
    """side=1 long: previous close below the n-day average, price under the 00:00 NY open since 00:00,
    then a bullish FVG (low[i] > high[i-2], i-2 >= low candle - 1) after the lowest low. Stop = low - buf x ADR."""
    di,s,e=_days(m);tr=side*_below_sma(m,n);d=side;X,Y=(m.L,m.H) if d==1 else (-m.H,-m.L);CC=d*m.C;mo=d*m.lv[:,6];out=[]
    g=np.where((m.m18>=start)&(m.m18+5<=hi)&np.isin(m.dow,days))[0];g=g[g<m.n-2]
    if not len(g): return np.array([],int),np.array([],int),np.array([])
    for q in np.split(g,np.where(np.diff(di[g])>0)[0]+1):
        if not (tr[q[0]]<0)==against or tr[q[0]]!=tr[q[0]]: continue
        ext=None;done=False
        for i in q:
            if ext is None and not X[i]<mo[i]: continue
            if ext is None or X[i]<ext: ext=X[i];eb=i;done=False
            ok=(i-2>=eb-1 and X[i]>Y[i-2]) if trig=='F' else CC[i]>mo[i]
            if ok and not done:
                done=True
                if m.m18[i]>=lo and m.adr[i]==m.adr[i]: out.append((i,d,d*(ext-buf*m.adr[i])))
    a=np.array(out,float).reshape(-1,3);return a[:,0].astype(int),a[:,1].astype(int),a[:,2]
def rule1(m): return dip_fvg(m)
rule1.kw=dict(exit_m18=1080,tgt=5.)       # close the rest at 12:00 NY
def ote(m,side=-1,n=20,f=.79,buf_pts=.2,buf_adr=0.,days=(1,2,3),lo=450,hi=630,start=360,with_trend=True):
    """side=-1 short: previous close BELOW the n-day average. From 00:00 NY price trades above the 00:00 open; keep the highest high.
    CISD: a close (01:30-04:30 NY) below the open of the last run of up candles before that high. Then the first candle that
    retraces f (79%) of the leg high -> lowest low so far without touching the high is the decision candle. Stop = high + 0.2 pt (at 22,000)."""
    di,s,e=_days(m);tr=side*_below_sma(m,n);d=side;X,Y=(m.L,m.H) if d==1 else (-m.H,-m.L);CC=d*m.C;OO=d*m.O;mo=d*m.lv[:,6];out=[]
    g=np.where((m.m18>=start)&(m.m18+5<=hi)&np.isin(m.dow,days))[0];g=g[g<m.n-2]
    if not len(g): return np.array([],int),np.array([],int),np.array([])
    for q in np.split(g,np.where(np.diff(di[g])>0)[0]+1):
        t=tr[q[0]]
        if t!=t or (t>0)!=with_trend: continue
        ext=None;ev=[]
        for i in q:
            if ext is None and not X[i]<mo[i]: continue
            if ext is None or X[i]<ext:
                ext=X[i];eb=i;done=False;x=i
                while x>i-6 and CC[x]>=OO[x]: x-=1
                while CC[x-1]<OO[x-1]: x-=1
                ref=OO[x]
            if CC[i]>ref and not done:
                done=True
                if m.m18[i]>=lo: ev.append((i,ext,Y[eb:i+1].max()))
        for i,ex,top in ev:
            j=i+1
            while j<m.n-2 and di[j]==di[i] and m.m18[j]+5<=hi and X[j]>ex:
                if X[j]<=top-f*(top-ex):
                    if m.adr[j]==m.adr[j]: out.append((j,d,d*(ex-buf_pts*m.C[j]/22000.-buf_adr*m.adr[j])))
                    break
                top=max(top,Y[j]);j+=1
    a=np.array(sorted(out),float).reshape(-1,3);return a[:,0].astype(int),a[:,1].astype(int),a[:,2]
def rule2(m): return ote(m)
rule2.kw=dict(exit_m18=1080,tgt=5.)
def rule3(m):
    """rule 2 in both directions, always with the 20-day average: longs when yesterday closed above it, shorts when below"""
    a=[np.concatenate(z) for z in zip(ote(m,side=1),ote(m,side=-1))];o=np.argsort(a[0],kind='stable');return tuple(z[o] for z in a)
rule3.kw=dict(exit_m18=1080,tgt=5.)
def rule4(m,n=20,s=.20,days=(1,2,3),lo=450,hi=630,below=0.):
    """No pattern at all: previous close below the n-day average; the first candle closing 01:35-04:30 NY under the 00:00 NY open
    (by `below` x ADR) is the decision candle. Long only, once a day. Stop = that close - s x ADR (sim enters at the next open)."""
    di,_,_=_days(m);tr=_below_sma(m,n);k=np.where((m.m18>=lo)&(m.m18+5<=hi)&np.isin(m.dow,days)&(tr<0)&(m.C<m.lv[:,6]-below*m.adr)&(m.adr==m.adr))[0]
    if len(k): k=k[np.r_[True,di[k][1:]!=di[k][:-1]]]
    return k,np.ones(len(k),int),m.C[k]-s*m.adr[k]
rule4.kw=dict(exit_m18=1080,tgt=5.)
