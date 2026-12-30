"""Intraday trend rule (published: noise boundary + 8-bar breakout + efficiency ratio), own implementation on 5m candles.
anchor = clock minute of the reference open (570 = 09:30 NY)."""
import sys;sys.path.insert(0,'/tmp/hist/work')
from core import *
def full(lo=None,hi=None):
    o=pd.read_pickle('/tmp/hist/work/m5.pkl')[:'2016-01-03'];h=pd.read_pickle('/tmp/hist/work/hd_m5.pkl')['2016-01-03 23:00':];b=pd.concat([o,h]);b=b[~b.index.duplicated()].sort_index()
    return b[lo:hi] if lo or hi else b
class Day5:
    def __init__(s,b):
        s.b=b;ny=b.index.tz_convert('America/New_York');s.ix=ny;s.mn=np.asarray(ny.hour*60+ny.minute);s.date=np.asarray(ny.date);s.wd=np.asarray(ny.dayofweek);s.O,s.H,s.L,s.C=[b[c].values for c in('open','high','low','close')]
        s.n=len(b);pc=np.r_[s.C[0],s.C[:-1]];tr=np.maximum(s.H-s.L,np.maximum(abs(s.H-pc),abs(s.L-pc)));s.atr=pd.Series(tr).rolling(14).mean().values
        ch=np.r_[0,np.abs(np.diff(s.C))];s.er=np.abs(s.C-np.r_[np.full(20,np.nan),s.C[:-20]])/pd.Series(ch).rolling(20).sum().values
        s.ema=pd.Series(s.C).ewm(span=16,adjust=False).mean().values;s.hh=pd.Series(s.H).shift(1).rolling(8).max().values;s.ll=pd.Series(s.L).shift(1).rolling(8).min().values
def run(S,anchor=570,first_entry=580,last_entry=900,exit_min=955,prevclose=955,width=1.,look=14,er=.40,stop=2.,trail=3.5,cost=2.0,rearm=True,one=False,sides=(1,-1),days=(0,1,2,3,4),need=70,usenoise=True,tgt=None):
    """signals on finished 5m candles, entry at the next open; stop first; trail with the ATR of the last finished candle"""
    b=S;hist={};out=[];byday={}
    st=np.where((b.mn==anchor)&(b.wd<5))[0]
    prevC=np.nan
    for a in st:
        e=a
        while e+1<b.n and b.date[e+1]==b.date[a] and b.mn[e+1]<=max(exit_min,prevclose): e+=1
        sess=np.arange(a,e+1);mn=b.mn[a:e+1];op=b.O[a]
        ok=(mn[-1]>=prevclose-5) and len(sess)>=need*(max(exit_min,prevclose)-anchor)/385/1.02*.9
        if not ok: continue
        mv=np.abs(b.C[a:e+1]/op-1)
        pos=0;armed=True;R=E=sl=best=0
        for x,i in enumerate(sess):
            M=mn[x];h=hist.get(M,[])
            if pos:   # manage on candle i
                hit=(b.L[i]<=sl) if pos==1 else (b.H[i]>=sl);px=None
                if hit: px=min(sl,b.O[i]) if pos==1 else max(sl,b.O[i])
                elif tgt and (b.H[i]>=E+tgt*R if pos==1 else b.L[i]<=E-tgt*R): px=E+pos*tgt*R
                elif M+5>=exit_min: px=b.C[i]
                if px is not None:
                    out.append((i0,pos,E,R,pos*(px-E)/R,b.C[i0]/REF*cost/R));pos=0;armed=not rearm
                else:
                    best=max(best,b.H[i]) if pos==1 else min(best,b.L[i])
                    if trail:
                        t=best-pos*trail*b.atr[i];sl=max(sl,t) if pos==1 else min(sl,t)
            if len(h)>=look and prevC==prevC and not pos:
                m_=np.mean(h[-look:]);up=max(op,prevC)*(1+width*m_);dn=min(op,prevC)*(1-width*m_);c=b.C[i]
                if not armed and dn<=c<=up: armed=True
                if armed and first_entry<=M+5<last_entry and x+1<len(sess) and mn[x+1]==M+5 and b.wd[i] in days and not(one and out and b.date[out[-1][0]]==b.date[i]):
                    s=0
                    if c>b.hh[i] and b.er[i]>er and c>b.ema[i] and b.ema[i]>b.ema[i-3] and (c>up or not usenoise): s=1
                    elif c<b.ll[i] and b.er[i]>er and c<b.ema[i] and b.ema[i]<b.ema[i-3] and (c<dn or not usenoise): s=-1
                    if s in sides and s:
                        pos=s;i0=i;E=b.O[i+1];R=stop*b.atr[i];sl=E-pos*R;best=E
        for x,M in enumerate(mn): hist.setdefault(M,[]).append(mv[x])
        k=np.where(mn+5==prevclose+5)[0];prevC=b.C[a+k[0]] if len(k) else b.C[e]
    D=pd.DataFrame(out,columns=['i','dir','E','R','g','cr']);D['net']=D.g-D.cr;D['t']=b.ix[D.i.values.astype(int)];return D
PER=(('2005-07',2005,2007),('2008-11',2008,2011),('2012-15',2012,2015),('2016-19',2016,2019),('2020-23',2020,2023),('2024-26',2024,2026))
def line(nm,D,years=False):
    y=D.t.dt.year;s=st(D.net);p=' '.join(f"{n}:{D.net[(y>=a)&(y<=b)].sum():+5.0f}" for n,a,b in PER);yy=D.groupby(y).net.sum()
    print(f"{nm[:44]:44s} n={s['n']:5d} win={s['win']:4.1f}% avg={s['avg']:+.3f} t={s['t']:+.2f} tot={s['tot']:+7.1f} drop={s['dd']:5.1f} | {p} | years up {(yy>0).sum()}/{len(yy)}",flush=True)
    if years: print('    ',' '.join(f"{k%100:02d}:{v:+.0f}" for k,v in yy.items()))
if __name__=='__main__':
    import time;t0=time.time();S=Day5(full());pickle.dump(S,open('/tmp/hist/work/S5.pkl','wb'));print(S.n,S.ix[0],S.ix[-1],round(time.time()-t0),'s')
    line('published rule (3.5 ATR trail)',run(S),True);line('plain stop + 15:55 exit',run(S,trail=None),True);print(round(time.time()-t0),'s')
