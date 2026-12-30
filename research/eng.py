import json,gzip,numpy as np,pandas as pd,pickle,os
def load(k):
    d=pd.read_csv(f'/tmp/real/{k}.gz',compression='gzip',parse_dates=['timestamp']).set_index('timestamp').tz_localize('UTC');return d
def r1(x):return x
class M:  # one market, everything known at each candle close
    def __init__(s,k,tick=0.1):
        d=load(k);s.k=k;s.tick=tick;s.O,s.H,s.L,s.C=[d[c].values.astype(float) for c in('open','high','low','close')];s.n=len(d)
        s.ix=d.index.tz_convert('America/New_York');mn=(s.ix.hour*60+s.ix.minute).values;s.m18=(mn-1080+1440)%1440;s.sess=s.m18//360;s.q90=s.m18//90
        td=(d.index+pd.Timedelta('6h')).tz_convert('America/New_York');s.dow=td.dayofweek.values;s.day=td.date
        s.run()
    def run(s):
        O,H,L,C,n=s.O,s.H,s.L,s.C,s.n;na=np.nan
        hiX=pd.Series(H).rolling(10).max().values;loX=pd.Series(L).rolling(10).min().values
        ef=pd.Series(C).ewm(span=9,adjust=False).mean().values;es=pd.Series(C).ewm(span=15,adjust=False).mean().values;s.ef,s.es=ef,es
        tdH=tdL=pdH=pdL=rAH=rAL=asH=asL=rLH=rLL=loH=loL=rQH=rQL=pqH=pqL=na
        run=dn=up=0;dO=uO=na;on=[0,0];ext=[na,na];bar=[-9999]*2;lvl=[na,na];ln=[0,0];sw=['','']; swb=[-9999]*2
        fu=(na,na,-9999);fd=(na,na,-9999);s.fires=[];s.fuT=np.full(n,na);s.fuB=np.full(n,na);s.fuI=np.full(n,-9999);s.fdT=np.full(n,na);s.fdB=np.full(n,na);s.fdI=np.full(n,-9999)
        s.lv=np.full((n,10),na)  # pdH pdL asH asL tdH tdL mid dayopen prevclose -
        asr=[];dr=[];s.adr=np.full(n,na);s.arat=np.full(n,na);mid=dop=na;arat=na;cnt=0
        for i in range(n):
            h,l,c,o=H[i],L[i],C[i],O[i];ns=i==0 or s.sess[i]!=s.sess[i-1];se=s.sess[i];nt=ns and se==0
            if nt:
                if tdH==tdH and cnt>=144: dr.append(tdH-tdL);dr=dr[-5:]
                pdH,pdL=tdH,tdL;tdH,tdL=h,l;asH=asL=loH=loL=na;mid=na;dop=o;arat=na;cnt=1
            else: tdH=h if tdH!=tdH else max(tdH,h);tdL=l if tdL!=tdL else min(tdL,l);cnt+=1
            if ns and se==1:
                asH,asL=rAH,rAL;mid=o
                if asH==asH:
                    r=asH-asL;arat=r/np.mean(asr) if len(asr)>=3 else na;asr=(asr+[r])[-10:]
            if ns and se==2: loH,loL=rLH,rLL
            if se==0: rAH=h if ns or rAH!=rAH else max(rAH,h);rAL=l if ns or rAL!=rAL else min(rAL,l)
            if se==1: rLH=h if ns or rLH!=rLH else max(rLH,h);rLL=l if ns or rLL!=rLL else min(rLL,l)
            if i==0 or s.q90[i]!=s.q90[i-1]: pqH,pqL,rQH,rQL=rQH,rQL,h,l
            else: rQH=max(rQH,h);rQL=min(rQL,l)
            pc=C[i-1] if i else o
            hl=[nm for nm,v in(('ASIA L',asL),('PDL',pdL),('LON L',loL)) if v==v and l<v and pc>=v]
            hh=[nm for nm,v in(('ASIA H',asH),('PDH',pdH),('LON H',loH)) if v==v and h>v and pc<=v]
            hl=' + '.join(hl) or('90m L' if pqL==pqL and l<pqL and pc>=pqL else '');hh=' + '.join(hh) or('90m H' if pqH==pqH and h>pqH and pc<=pqH else '')
            if c<o:
                run=run-1 if run<0 else -1
                if run==-1:dO=o
                dn=-run
            elif c>o:
                run=run+1 if run>0 else 1
                if run==1:uO=o
                up=run
            for sd in(0,1):
                e=l if sd==0 else h;isx=(l<=loX[i]) if sd==0 else (h>=hiX[i]);hit=hl if sd==0 else hh
                if on[sd] and i-bar[sd]>24:on[sd]=0
                if isx and not(on[sd] and (e>ext[sd] if sd==0 else e<ext[sd])):
                    if not on[sd] or i-swb[sd]>12: sw[sd]=''
                    on[sd]=1;ext[sd]=e;bar[sd]=i;lvl[sd]=dO if sd==0 else uO;ln[sd]=dn if sd==0 else up
                if hit:
                    if hit not in sw[sd]: sw[sd]=hit if sw[sd]=='' else sw[sd]+' + '+hit
                    swb[sd]=i
                if on[sd] and lvl[sd]==lvl[sd] and ln[sd]>=2 and ((c>lvl[sd] and c>o) if sd==0 else (c<lvl[sd] and c<o)):
                    on[sd]=0
                    if sw[sd]: s.fires.append(dict(i=i,dir=1-2*sd,ext=ext[sd],xb=bar[sd],sw=sw[sd],lvl=lvl[sd]))
                    sw[sd]=''
            if i>1:
                if l>H[i-2]:fu=(l,H[i-2],i)
                if h<L[i-2]:fd=(L[i-2],h,i)
            s.fuT[i],s.fuB[i],s.fuI[i]=fu;s.fdT[i],s.fdB[i],s.fdI[i]=fd
            s.lv[i]=[pdH,pdL,asH,asL,tdH,tdL,mid,dop,loH,loL];s.adr[i]=np.mean(dr) if len(dr)==5 else na;s.arat[i]=arat
def sim(m,ok=lambda f:True,okp=None,maxtr=2,tgt=5.,be=2.5,part=.25,beon=True,mxs=0,endm=None,entry='fvg'):
    """plays the plans exactly like script 5. ok = filter on the CISD, okp = filter on the finished plan"""
    O,H,L,C,n=m.O,m.H,m.L,m.C,m.n;F={}
    for f in m.fires:
        if ok(f): F[f['i']]=f          # last one on the same candle wins, like the script
    out=[];keys=sorted(F);ps=0;ki=0;ntr=0;i=keys[0] if keys else n;curday=None
    while i<n:
        if m.day[i]!=curday:
            newd=curday is not None;curday=m.day[i];ntr=0
        else:newd=False
        res=None;drop=False
        if newd and ps>0:
            if ps==3: r=d*(C[i-1]-E)/R;res=(part*be+(1-part)*r) if half else r
            else: drop=True
        f=F.get(i)
        if not drop and res is None and f and ps<3 and ntr<maxtr:
            ps=1;cf=f;d=f['dir'];pb=i;xb=f['xb'];S=f['ext']-d*2*m.tick;half=False
        if 0<ps<3 and i>pb and not drop and (L[i]<=S if d==1 else H[i]>=S) and not(ps==2 and (L[i]<=E if d==1 else H[i]>=E)): drop=True
        if ps==3 and res is None and i>fb:
            sn=E if half and beon else S
            if (L[i]<=sn if d==1 else H[i]>=sn): res=(part*be+(0 if beon else -(1-part))) if half else -1.
            else:
                if not half and be<tgt and (H[i]>=B if d==1 else L[i]<=B): half=True
                if (H[i]>=T if d==1 else L[i]<=T): res=part*be+(1-part)*tgt if half else tgt
                elif endm is not None and m.m18[i]>=endm: r=d*(C[i]-E)/R;res=(part*be+(1-part)*r) if half else r
        if ps==2 and not drop:
            if (L[i]<=E if d==1 else H[i]>=E):
                ps=3;fb=i;ntr+=1
                if (L[i]<=S if d==1 else H[i]>=S):res=-1.
            elif i-eb>24: drop=True
        if ps==1 and not drop:
            e=None;c=C[i]
            if entry=='close': e=c
            elif d==1:
                if m.fuI[i]>xb and c>m.fuT[i]:e=m.fuT[i]
                elif m.fdI[i]>xb-12 and m.fdI[i]<i and c>m.fdT[i]:e=m.fdT[i]
            else:
                if m.fdI[i]>xb and c<m.fdB[i]:e=m.fdB[i]
                elif m.fuI[i]>xb-12 and m.fuI[i]<i and c<m.fuB[i]:e=m.fuB[i]
            if e is not None:
                E=e;R=abs(E-S)
                if R<=0 or (mxs and R>mxs) or (okp and not okp(cf,i,E,S,d)): drop=True
                else:
                    ps=2;eb=i;T=E+d*tgt*R;B=E+d*be*R
                    if entry=='close': ps=3;fb=i;ntr+=1
            elif i-pb>10: drop=True
        if res is not None: out.append(dict(cf,pi=eb,fb=fb,ob=i,E=E,S=S,risk=R,res=res))
        if drop or res is not None: ps=0
        if ps==0:
            while ki<len(keys) and keys[ki]<=i: ki+=1
            if ki>=len(keys):break
            i=keys[ki]
        else: i+=1
    D=pd.DataFrame(out)
    if len(D):
        D['t']=m.ix[D.i];D['m']=m.m18[D.i];D['dow']=m.dow[D.i];D['yr']=np.where(D.t<pd.Timestamp('2024-12-01',tz='America/New_York'),0,np.where(D.t<pd.Timestamp('2025-12-01',tz='America/New_York'),1,2))
    return D
