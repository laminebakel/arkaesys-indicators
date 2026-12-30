"""Shared test bench. Nasdaq 100, 5m candles, New York time. RESEARCH DATA ONLY: 2008 to May 2020.
SET A = 2008-2014 (look for ideas here)   SET B = 2015 to May 2020 (confirm here)."""
import sys;sys.path[:0]=['/tmp/hist/work','/tmp/real','/tmp/searchB']
from core import *
import time
m=market('old');O,H,L,C=m.O,m.H,m.L,m.C;N=m.n
YEAR=np.array(m.ix.year);SETA=(YEAR>=2008)&(YEAR<=2014);SETB=YEAR>=2015;OK=SETA|SETB
PDH,PDL,ASH,ASL,DAYH,DAYL,MIDO,DAYO,LONH,LONL=[m.lv[:,k] for k in range(10)]   # known at the close of each candle
ADR=m.adr                                                       # average range of the last 5 full trading days (price units)
K=C/REF                                                         # price scale: 1 "point" today = K price units then
# trading days (18:00 to 18:00 NY): one row per day
_f=np.r_[True,m.day[1:]!=m.day[:-1]];DI=np.cumsum(_f)-1;DSTART=np.where(_f)[0];DEND=np.r_[DSTART[1:],N]-1
DAYS=pd.DataFrame({'day':m.day[DSTART],'dow':m.dow[DSTART],'o':O[DSTART],'h':np.maximum.reduceat(H,DSTART),'l':np.minimum.reduceat(L,DSTART),'c':C[DEND],'start':DSTART,'end':DEND})
DAYS=DAYS.assign(ret=DAYS.c.pct_change(),sma20=DAYS.c.rolling(20).mean(),sma50=DAYS.c.rolling(50).mean(),sma200=DAYS.c.rolling(200).mean())
def prev(col):
    """value of a DAYS column for the PREVIOUS trading day, one per candle (no look-ahead)"""
    return DAYS[col].shift(1).values[DI]
def london(lo=450,hi=630,days=(1,2,3)):
    """mask of candles whose CLOSE falls in the window: 450 = 01:30 NY, 630 = 04:30 NY. days: Mon=0"""
    return OK&(m.m18>=lo)&(m.m18+5<=hi)&np.isin(m.dow,days)
def sim(i,d,stop,tgt=5.,exit_m18=None,cost=1.5,maxday=2,minstop=5.,maxstop_adr=None,tp1=None):
    """i = decision candles (finished), d = +1/-1, stop = absolute stop price. Market entry at the open of candle i+1.
    Stop counts first if one candle touches both. Closes at the trading-day end (or at the first close with m18 >= exit_m18).
    One trade at a time, at most maxday a day. tp1=(R,part): closes part at R, stop stays. Returns R before (g) and after (net) cost."""
    i=np.asarray(i);d=np.broadcast_to(np.asarray(d),i.shape);stop=np.broadcast_to(np.asarray(stop,float),i.shape);o=np.argsort(i,kind='stable');out=[];busy=-1;cd=-1;nt=0
    for q in o:
        a=int(i[q]);dr=int(d[q]);j=a+1
        if a<=busy or j>=N or DI[j]!=DI[a] or not stop[q]==stop[q]: continue
        if DI[a]!=cd: cd=DI[a];nt=0
        if nt>=maxday: continue
        E=O[j];R=dr*(E-stop[q])
        if R<=0: continue
        R=max(R,minstop*K[a])
        if maxstop_adr and not R<=maxstop_adr*ADR[a]: continue
        e=DEND[DI[a]]
        if exit_m18 is not None:
            z=np.where(m.m18[j:e+1]>=exit_m18)[0]
            if len(z): e=j+z[0]
        w=(L[j:e+1]-E)/R if dr==1 else (E-H[j:e+1])/R;b=(H[j:e+1]-E)/R if dr==1 else (E-L[j:e+1])/R;x=dr*(C[e]-E)/R
        s=first(w<=-1);b[0]=-9;t=first(b>=tgt);end=min(s,t);busy=j+(end if end<BIG else e-j);nt+=1
        g=-1. if s<=t and s<BIG else tgt if t<BIG else x
        if tp1:
            t1=first(b>=tp1[0])
            if t1<s: g=tp1[1]*tp1[0]+(1-tp1[1])*g
        out.append((a,dr,E,R,g,g-cost*K[a]/R,busy))
    D=pd.DataFrame(out,columns=['i','dir','E','R','g','net','exit']);D['t']=m.ix[D.i.values.astype(int)] if len(D) else [];D['set']=np.where(SETA[D.i.values.astype(int)],'A','B') if len(D) else [];return D
def rep(name,D,log='log.txt',col='net',years=False):
    """prints one line per idea and counts it in the log (needed for honest statistics: call it for EVERY variant you look at)"""
    def f(x):
        if len(x)<5: return f"n={len(x):4d}"
        v=x[col].values;return f"n={len(v):4d} win={100*(v>0).mean():4.1f}% 5R={100*(x.g>=4.99).mean():4.1f}% avg={v.mean():+.3f} t={v.mean()/(v.std(ddof=1)/len(v)**.5):+.2f} tot={v.sum():+6.1f}"
    a,b=D[D.set=='A'],D[D.set=='B'];y=D.groupby(D.t.dt.year)[col].sum() if len(D) else pd.Series(dtype=float)
    s=f"{name[:46]:46s} A: {f(a)} | B: {f(b)} | years up {(y>0).sum()}/{len(y)} | gross avg {D.g.mean() if len(D) else 0:+.3f}"
    print(s);open('/tmp/hist/work/'+log,'a').write(s+'\n')
    if years: print('   ',' '.join(f"{k%100:02d}:{v:+.0f}" for k,v in y.items()))
    return s
if __name__=='__main__':
    t=time.time();T=trades(m,mkt=True);S=np.array([x['E']-x['dir']*x['R'] for x in T]);i=np.array([x['i'] for x in T]);k=OK[i]
    D=sim(i[k],np.array([x['dir'] for x in T])[k],S[k]);rep('frozen Big sweep (market entry)',D,'log_check.txt',years=True)
    rng=np.random.default_rng(0);w=np.where(london())[0];p=np.sort(rng.choice(w,4000,replace=False));dr=rng.choice([-1,1],4000);rep('random entry, stop 12% ADR',sim(p,dr,C[p]-dr*.12*ADR[p]),'log_check.txt',years=True)
    rep('random long',sim(p,1,C[p]-.12*ADR[p]),'log_check.txt');rep('random short',sim(p,-1,C[p]+.12*ADR[p]),'log_check.txt');print(round(time.time()-t,1),'s')
