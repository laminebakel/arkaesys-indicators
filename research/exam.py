import sys,importlib.util;sys.path.insert(0,'/tmp/hist/work')
from core import *
def mod(p,n): s=importlib.util.spec_from_file_location(n,p);x=importlib.util.module_from_spec(s);s.loader.exec_module(x);return x
b=pd.read_pickle('hd_m5.pkl')['2019-10-01':];m=market('exam',b)
def sim(m,i,d,stop,tgt=5.,exit_m18=None,cost=1.5,maxday=2,minstop=5.,**_):
    O,H,L,C=m.O,m.H,m.L,m.C;f=np.r_[True,m.day[1:]!=m.day[:-1]];DI=np.cumsum(f)-1;s0=np.where(f)[0];DE=np.r_[s0[1:],m.n]-1;K=C/REF;out=[];busy=-1;cd=-1;nt=0
    i=np.asarray(i);d=np.broadcast_to(np.asarray(d),i.shape);stop=np.broadcast_to(np.asarray(stop,float),i.shape)
    for q in np.argsort(i,kind='stable'):
        a=int(i[q]);dr=int(d[q]);j=a+1
        if a<=busy or j>=m.n or DI[j]!=DI[a] or not stop[q]==stop[q]: continue
        if DI[a]!=cd: cd=DI[a];nt=0
        if nt>=maxday: continue
        E=O[j];R=dr*(E-stop[q])
        if R<=0: continue
        R=max(R,minstop*K[a]);e=DE[DI[a]]
        if exit_m18 is not None:
            z=np.where(m.m18[j:e+1]>=exit_m18)[0]
            if len(z): e=j+z[0]
        w=(L[j:e+1]-E)/R if dr==1 else (E-H[j:e+1])/R;bb=(H[j:e+1]-E)/R if dr==1 else (E-L[j:e+1])/R;x=dr*(C[e]-E)/R
        s=first(w<=-1);bb[0]=-9;t=first(bb>=tgt);end=min(s,t);busy=j+(end if end<BIG else e-j);nt+=1
        g=-1. if s<=t and s<BIG else tgt if t<BIG else x;out.append((a,g,g-cost*K[a]/R))
    D=pd.DataFrame(out,columns=['i','g','net']);D['t']=m.ix[D.i.values.astype(int)];return D
P=(('Jun 2020-Nov 2023','2020-06-01','2023-12-01'),('Dec 2023-Nov 2026','2023-12-01','2026-12-01'))
def show_(nm,D):
    s=f'{nm:34s}'
    for _,a,z in P:
        x=D.net[(D.t>=a)&(D.t<z)];s+=f" | n={len(x):4d} win={100*(x>0).mean():4.1f}% avg={x.mean():+.3f} t={x.mean()/(x.std()/len(x)**.5):+.2f} tot={x.sum():+6.1f}"
    x=D.net[D.t>='2020-06-01'];print(s+f" || both avg={x.mean():+.3f} t={x.mean()/(x.std()/len(x)**.5):+.2f}")
print('HIDDEN EXAM, one run:',' and '.join(p[0] for p in P))
for w,rs in (('R1',('rule1','rule3','rule4')),('R2',('rule1','rule2','rule3')),('R3',('rule1','rule2','rule3','bench'))):
    x=mod(f'/tmp/hist/{w}/best.py',w)
    for r in rs:
        f=getattr(x,r);kw=dict(getattr(f,'kw',{}));i,d,s=f(m);show_(f'{w} {r} {kw}'[:34],sim(m,i,d,s,**kw))
rng=np.random.default_rng(3);k=np.where((m.m18>=450)&(m.m18+5<=630)&np.isin(m.dow,(1,2,3))&~np.isnan(m.adr))[0];p=np.sort(rng.choice(k,3000,replace=False));show_('random longs, stop 12% ADR',sim(m,p,1,m.C[p]-.12*m.adr[p]));show_('random shorts, stop 12% ADR',sim(m,p,-1,m.C[p]+.12*m.adr[p]))
