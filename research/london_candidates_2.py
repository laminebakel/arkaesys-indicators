"""Three LONG-only candidates for the Nasdaq 100 London session, 5-minute candles. Each rule returns arrays (i, dir, stop) for lab.sim:
i = decision candle (finished), entry at the open of candle i+1, dir = +1, stop = price. Built for: one trade a day, target 5R, exit at the trading-day end.
STATUS: not a proven edge. The day filter carries the result; the breakout / gap triggers add little over a random long on the same days.
Uses only m (O,H,L,C,n,day,m18,dow,adr) and the helpers below. m18 = minutes since 18:00 New York."""
import numpy as np,pandas as pd
def days(m):
    """per candle: day number, previous day's range, 20-day average of daily closes up to yesterday"""
    f=np.r_[True,m.day[1:]!=m.day[:-1]];di=np.cumsum(f)-1;s=np.where(f)[0];e=np.r_[s[1:],m.n]-1
    c=pd.Series(m.C[e]);r=pd.Series(np.maximum.reduceat(m.H,s)-np.minimum.reduceat(m.L,s))
    return di,r.shift(1).values[di],c.rolling(20).mean().shift(1).values[di]
def window(m,lo=450,hi=630,dow=(1,2,3)):
    """candles that open at or after 01:30 and close by 04:30 New York, Tuesday to Thursday"""
    return (m.m18>=lo)&(m.m18+5<=hi)&np.isin(m.dow,dow)
def quiet(m,pr=1.,ext=1.):
    """day filter: yesterday's range below pr x the 5-day average range AND price below the 20-day average + ext x that range"""
    di,r,a=days(m)
    with np.errstate(invalid='ignore'): return di,(r<pr*m.adr)&(m.C<a+ext*m.adr)
def out(m,i,di,stop):
    """first signal of each day, stop = a fraction of the 5-day average range below the close"""
    i=np.asarray(i,int);i=i[np.r_[True,di[i][1:]!=di[i][:-1]]] if len(i) else i
    return i,np.ones(len(i),int),m.C[i]-stop*m.adr[i]
def rule1(m,k=.7,stop=.12,pr=1.,ext=1.,wait=24,dow=(1,2,3)):
    """GAP RETEST. Three candles leave a gap (low of the 3rd above the high of the 1st) and the middle body is over k x the average range of the
    20 candles before it. Signal: first of the next 24 candles that touches the top of the gap, as long as no candle closes below its bottom."""
    O,H,L,C=m.O,m.H,m.L,m.C;w=window(m,dow=dow);di,q=quiet(m,pr,ext);a=np.r_[np.nan,pd.Series(H-L).rolling(20).mean().values[:-1]];s=[]
    with np.errstate(invalid='ignore'): g=np.where(w[3:]&(di[3:]==di[1:-2])&(L[3:]>H[1:-2])&(C[2:-1]-O[2:-1]>k*a[2:-1]))[0]+3
    for i in g:
        for j in range(i+1,min(m.n,i+1+wait)):
            if not w[j] or di[j]!=di[i] or C[j]<H[i-2]: break
            if L[j]<=L[i]: s.append(j);break
    s=np.unique(np.array(s,int));return out(m,s[q[s]],di,stop)
def rule2(m,a=480,b=540,stop=.12,pr=1.,ext=1.,dow=(1,2,3)):
    """RANGE BREAK. First candle from 03:00 that closes above the 02:00-03:00 high (the candle before closed at or below it)."""
    di,q=quiet(m,pr,ext);k=(m.m18>=a)&(m.m18<b);h=np.full(di[-1]+1,-np.inf);np.maximum.at(h,di[k],m.H[k]);h[~np.isfinite(h)]=np.nan;h=h[di];C=m.C;p=np.r_[np.nan,C[:-1]]
    with np.errstate(invalid='ignore'): i=np.where(window(m,dow=dow)&(m.m18>=b)&(C>h)&(p<=h)&(np.r_[-1,di[:-1]]==di)&q)[0]
    return out(m,i,di,stop)
def rule3(m,stop=.12,pr=1.,ext=1.,at=450,dow=(1,2,3)):
    """CONTROL, no breakout at all: same day filter, buy after the 01:30 candle. If rules 1 and 2 do not beat this, the trigger is worthless."""
    di,q=quiet(m,pr,ext);return out(m,np.where(window(m,dow=dow)&(m.m18==at)&q)[0],di,stop)
