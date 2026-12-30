import sys,pickle; sys.path.insert(0,'/tmp/real')
from eng import *
def setups(m,mss='sw',lo=450,hi=630,cut=None):
    """London setups known at close of candle i. Tue-Thu only."""
    O,H,L,C=m.O,m.H,m.L,m.C;out=[]
    ok=(m.dow>=1)&(m.dow<=3)&(m.m18>=360)&(m.m18<hi)
    if cut is not None: ok=ok&(np.arange(m.n)<cut)
    ii=np.where(ok)[0]
    if not len(ii): return out
    for g in np.split(ii,np.where(np.diff(ii)>1)[0]+1):
        for d in (1,-1):
            X,Y=(L,H) if d==1 else (-H,-L)      # X = low side, Y = high side, mirrored for shorts
            CC,OO=d*C,d*O;sw=[];ext=None;eb=0;done=True
            for i in g:
                lv=m.lv[i];nm=[('A',lv[3] if d==1 else lv[2]),('P',lv[1] if d==1 else lv[0])]
                for k,v in nm:
                    if v==v and X[i]<d*v and k not in sw: sw.append(k)
                if not sw: continue
                if ext is None or X[i]<ext:
                    ext=X[i];eb=i;done=False
                    x=i-1;ref=None
                    if mss=='sw':
                        while x>i-40 and x>1:
                            if Y[x]>Y[x-1] and Y[x]>=Y[x+1]: ref=Y[x];break
                            x-=1
                    else:
                        x=i
                        while x>i-6 and CC[x]>=OO[x]: x-=1
                        while CC[x-1]<OO[x-1]: x-=1
                        ref=OO[x]
                if done or ref is None or not(CC[i]>ref): continue
                done=True
                if m.m18[i]<lo: continue
                top=Y[eb:i+1].max();fv=[(X[k],Y[k-2],X[k-2]) for k in range(max(eb,2),i+1) if X[k]>Y[k-2]]
                x=eb
                while x>eb-8 and CC[x]>=OO[x]: x-=1
                out.append(dict(i=i,dir=d,ext=ext,eb=eb,top=top,close=CC[i],fv=fv,ob=OO[x],obm=(OO[x]+X[x])/2,ref=ref,sw=''.join(sorted(sw)),m=m.m18[i],mid=d*lv[6],adr=m.adr[i],arat=m.arat[i]))
    return out
def play(m,S,entry,flt=None,maxtr=1,minst=5.,tgt=5.,buf=.2,hi=630,stop='ext'):
    O,H,L,C=m.O,m.H,m.L,m.C;out=[];busy=-1;cd=None;nt=0
    for s in sorted(S,key=lambda s:s['i']):
        i=s['i'];d=s['dir']
        if i<=busy or (flt and not flt(s)): continue
        if m.day[i]!=cd: cd=m.day[i];nt=0
        if nt>=maxtr: continue
        e=entry(s)
        if e is None or e>s['close']: continue
        st=s['ext']-buf
        if stop=='fvg':
            if not s['fv']: continue
            st=max(st,s['fv'][-1][2]-buf)
        R=e-st
        if R<minst: 
            st=e-minst;R=minst
        E=d*e;SS=d*st;T=E+d*tgt*R;j=i+1;fb=None;res=None
        while j<m.n and m.day[j]==cd:
            if fb is None:
                if m.m18[j]>=hi: break
                if (L[j]<=E if d==1 else H[j]>=E):
                    fb=j
                    if (L[j]<=SS if d==1 else H[j]>=SS): res=-1.;break
            else:
                if (L[j]<=SS if d==1 else H[j]>=SS): res=-1.;break
                if (H[j]>=T if d==1 else L[j]<=T): res=tgt;break
            j+=1
        busy=j-1 if fb is None else j
        if fb is None: continue
        if res is None: res=d*(C[j-1]-E)/R
        nt+=1;out.append(dict(i=i,fb=fb,dir=d,E=E,S=SS,risk=R,res=res))
    return pd.DataFrame(out,columns=['i','fb','dir','E','S','risk','res'])
ENT=dict(close=lambda s:s['close'],
 ote62=lambda s:s['top']-.62*(s['top']-s['ext']),ote70=lambda s:s['top']-.705*(s['top']-s['ext']),ote79=lambda s:s['top']-.79*(s['top']-s['ext']),eq50=lambda s:s['top']-.5*(s['top']-s['ext']),
 fvT=lambda s:s['fv'][-1][0] if s['fv'] else None,fvM=lambda s:sum(s['fv'][-1][:2])/2 if s['fv'] else None,fvB=lambda s:s['fv'][-1][1] if s['fv'] else None,
 fv1B=lambda s:s['fv'][0][1] if s['fv'] else None,ob=lambda s:s['ob'],obm=lambda s:s['obm'],brk=lambda s:s['ref'])
FL=dict(all=None,asia=lambda s:'A' in s['sw'],pd=lambda s:'P' in s['sw'],mid=lambda s:s['close']<s['mid'],sb=lambda s:540<=s['m']<600,early=lambda s:s['m']<540,
 disc=lambda s:s['ext']<s['mid']-.15*s['adr'],quiet=lambda s:s['arat']<1,big=lambda s:s['top']-s['ext']>.12*s['adr'])
def stat(m,D,cut):
    D=D[D.i<cut]
    if len(D)<1: return None
    n=D.res-1.5/D.risk;y=m.ix[D.i]<pd.Timestamp('2024-12-01',tz='America/New_York')
    return dict(n=len(D),hit=round((D.res>=5).mean()*100,1),net=round(n.mean(),2),y1=round(n[y].mean(),2),n1=int(y.sum()),y2=round(n[~y].mean(),2),risk=round(D.risk.median(),1),t=round(n.mean()/n.std()*len(n)**.5,2))
