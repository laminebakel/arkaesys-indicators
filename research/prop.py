from delay import *
ST_={'5R target':dict(tgt=5),'3R target':dict(tgt=3),'2R target':dict(tgt=2),'50% at 2R, rest 5R':dict(tgt=5,tp=((2,.5),)),'50% at 1R, rest 5R':dict(tgt=5,tp=((1,.5),)),'75% at 0.5R, rest 5R':dict(tgt=5,tp=((.5,.75),)),'all out at 1R':dict(tgt=1)}
def daily(style,delay=1,days=(0,1,2,3,4),maxday=2):
    X=go(delay,keep=False,**ST_[style]);X=X[X.t.dt.dayofweek.isin(days)];X['d']=X.t.dt.tz_localize(None).dt.normalize();X['k']=X.groupby('d').cumcount();return X[X.k<maxday].groupby('d').net.sum()
def challenge(s,risk,target=6.,maxloss=10.,dayloss=5.,cons=.40,limit=90,start='2008-01-01',end='2026-08-01',stages=2):
    """every weekday as a start date; constant risk in % of the starting balance; pass needs the target AND best day <= cons x total"""
    v=s.values;d=s.index.values.astype('datetime64[D]').astype(int);S0=np.arange(np.datetime64(start,'D').astype(int),np.datetime64(end,'D').astype(int));res=[];dur=[]
    for a in S0:
        if (a+3)%7>4: continue
        t=a;ok=True;tot=0
        for stg in range(stages):
            i=np.searchsorted(d,t);eq=0.;best=0.;out='time'
            while i<len(d) and d[i]<=t+limit:
                x=v[i]*risk
                if x<=-dayloss: out='bust';break
                eq+=x;best=max(best,x)
                if eq<=-maxloss: out='bust';break
                if eq>=target and best<=cons*eq+1e-9: out='pass';break
                i+=1
            if stg==0: r1=out;d1=(d[i]-a) if out=='pass' else None
            if out!='pass': break
            t=d[i]+1
        res.append((r1,out if r1=='pass' else 'no'));dur.append(d1)
    r=pd.DataFrame(res,columns=['s1','s2']);p=(r.s1=='pass').mean()*100;b=(r.s1=='bust').mean()*100;w=((r.s1=='pass')&(r.s2=='pass')).mean()*100;m=np.median([x for x in dur if x]) if p else np.nan
    return p,b,w,m
if __name__=='__main__':
    for dn,dy in(('Mon-Fri',(0,1,2,3,4)),('Tue-Thu',(1,2,3))):
        print(f'=== {dn}: chance to pass stage 1 / bust in stage 1 / pass both stages within 90 days each (1 min late, after cost)')
        for k in ST_:
            s=daily(k,days=dy);print(f"{k:22s} trades/yr {len(s)/21.9:4.0f} |",' | '.join(f"{r:.2f}%: {p:3.0f}/{b:2.0f}/{w:3.0f} ({m:.0f}d)" for r in(.33,.5,.75,1.,1.25,1.5) for p,b,w,m in [challenge(s,r)]),flush=True)
