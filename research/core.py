import sys;sys.path[:0]=['/tmp/real','/tmp/searchB']
import eng,pickle,numpy as np,pandas as pd,os
from eng import M
from lib import setups
REF=22000.
def market(name,df=None,tick=.1):
    f=f'/tmp/hist/work/M_{name}.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    eng.load=lambda k:df;m=M(name,tick);pickle.dump(m,open(f,'wb'));return m
BIG=10**9
def first(a):
    if not len(a): return BIG
    k=int(np.argmax(a));return k if a[k] else BIG
def play(p,p1,part,tgt=5.):
    w,b,x=p;i0=first(w<=-1);bb=b.copy();bb[0]=-9;i1=first(bb>=p1)
    if i1==BIG: return -1. if i0<BIG else x
    if i0<=i1: return -1.
    if part>=1: return p1
    i5=first(bb>=tgt);w2=w.copy();w2[:i1+1]=9;il=first(w2<=-1)
    r=-1. if il<=i5 and il<BIG else tgt if i5<BIG else x
    return part*p1+(1-part)*r
STY={'high':(.4,.8),'bal':(.6,.7),'all':(5.,1.)}
def trades(m,S0=None,leg=.10,rel=True,maxtr=2,hi=630,mkt=False,delay=0,flt=None,days=(1,2,3)):
    """rel: 5-pt min stop, 0.2-pt buffer and the cost scale with price (reference 22,000)"""
    O,H,L,C=m.O,m.H,m.L,m.C;S0=S0 if S0 is not None else sorted(setups(m,'cisd'),key=lambda s:s['i']);T=[];busy=-1;cd=None;nt=0
    for s in S0:
        i=s['i'];d=s['dir']
        if i<=busy or not s['adr']==s['adr'] or not s['top']-s['ext']>leg*s['adr'] or (flt and not flt(s)): continue
        if m.day[i]!=cd: cd=m.day[i];nt=0
        if nt>=maxtr: continue
        k=C[i]/REF if rel else 1.;e=s['close'];st=s['ext']-.2*k
        if e-st<5*k: st=e-5*k
        j=i+1+delay;fb=None
        while j<m.n and m.day[j]==cd and m.m18[j]<hi:
            if mkt:
                op=d*O[j]
                if op>st+1e-9: e=op;fb=j
                break
            if (L[j] if d==1 else -H[j])<=e: fb=j;break
            j+=1
        if fb is None: busy=j-1;continue
        E=d*e;R=e-st;q=fb
        while q+1<m.n and m.day[q+1]==cd: q+=1
        w=(L[fb:q+1]-E)/R if d==1 else (E-H[fb:q+1])/R;b=(H[fb:q+1]-E)/R if d==1 else (E-L[fb:q+1])/R
        a=first(w<=-1);bb=b.copy();bb[0]=-9;z=first(bb>=5);end=min(a,z);busy=fb+(end if end<BIG else q-fb);nt+=1
        T.append(dict(i=i,fb=fb,dir=d,E=E,R=R,t=m.ix[i],px=C[i],stop_adr=R/s['adr'],p=(w,b,d*(C[q]-E)/R),s=s,ob=busy))
    return T
def table(T,cost=1.5,rel=True):
    r=np.array([t['R'] for t in T]);k=np.array([t['px'] for t in T])/REF if rel else 1.
    D=pd.DataFrame({'t':[t['t'] for t in T],'R':r,'stop_adr':[t['stop_adr'] for t in T]})
    for n,(p1,pt) in STY.items(): D[n+'_g']=[play(t['p'],p1,pt) for t in T];D[n]=D[n+'_g']-cost*k/r
    return D
def st(x):
    x=np.asarray(x);q=np.r_[0,np.cumsum(x)];se=x.std(ddof=1)/len(x)**.5
    return dict(n=len(x),win=100*(x>0).mean(),tot=x.sum(),avg=x.mean(),t=x.mean()/se,dd=(np.maximum.accumulate(q)-q).max())
def show(nm,D,g=False):
    for k in STY:
        s=st(D[k]);h=st(D[k+'_g']);print(f"{nm:26s}{k:5s} n={s['n']:5d} win={s['win']:5.1f}% total={s['tot']:+7.1f}R avg={s['avg']:+.3f} t={s['t']:+.2f} drop={s['dd']:5.1f} | before cost {h['tot']:+7.1f}R avg={h['avg']:+.3f} t={h['t']:+.2f}"+(f" | 5R hit {100*(D['all_g']>=4.99).mean():.1f}%" if k=='all' else ''))
