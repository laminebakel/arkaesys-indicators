from ny import *
o=pd.read_pickle('m1.pkl')[:'2016-01-03'];h=pd.read_pickle('hd_m1.pkl')['2016-01-03 23:00':];b1=pd.concat([o,h]);b1=b1[~b1.index.duplicated()].sort_index()
t1=b1.index.values.astype('datetime64[m]').astype(np.int64);O1,H1,L1,C1=[b1[c].values for c in('open','high','low','close')]
ts=S.b.index.values.astype('datetime64[m]').astype(np.int64);ny=b1.index.tz_convert('America/New_York');MN1=np.asarray(ny.hour*60+ny.minute)
D=run(S,last_entry=630,trail=None)
def go(delay=0,tp=(),tgt=None,keep=True,cost=2.,skip=None,exit_min=955,market_stop=0.):
    """fills on 1-minute candles. delay = minutes after the signal close. keep: stop, targets and lots as in the alert (results in planned R)"""
    out=[]
    for i,d,E,R,cr in zip(D.i.astype(int),D.dir,D.E,D.R,D.cr):
        a=np.searchsorted(t1,ts[i]+5+delay)
        if a>=len(t1) or t1[a]-ts[i]>5+delay+3: continue
        e=a+int(np.searchsorted(t1[a:a+400],ts[i]+(exit_min-S.mn[i])))-1    # last minute before 15:55
        px=O1[a];plan=S.C[i]
        if d*(px-(plan-d*R))<=0: continue
        if skip is not None and d*(px-plan)>=skip*R: continue
        base=plan if keep else px
        lo=(L1[a:e+1] if d==1 else -H1[a:e+1]);hi=(H1[a:e+1] if d==1 else -L1[a:e+1]);x=d*px;st=d*base-R;pos=1.;g=0.;left=[(d*base+r*R,q) for r,q in tp];T=d*base+tgt*R if tgt else None
        hs=first(lo<=st);dead=len(lo)
        for lv,q in left:
            k=first(hi>=lv)
            if k<hs: g+=q*(lv-x)/R;pos-=q
        kt=first(hi>=T) if T is not None else BIG
        if kt<hs: g+=pos*(T-x)/R
        elif hs<BIG: g+=pos*(st-x)/R
        else: g+=pos*(d*C1[e]-x)/R
        out.append((i,d,E,R,g,cr*cost/2.))
    X=pd.DataFrame(out,columns=['i','dir','E','R','g','cr']);X['net']=X.g-X.cr;X['t']=S.ix[X.i.values.astype(int)];return X
if __name__=='__main__':
    for nm,k in(('5R target',dict(tgt=5)),('80% at 0.4R, runner 5R',dict(tgt=5,tp=((.4,.8),))),('50% at 2R, runner 5R',dict(tgt=5,tp=((2,.5),)))):
        for dl in(0,1,2,3,5,10): line(f'{nm}, {dl} min late',go(dl,**k))
    line('5R target, 3 min late, skip if 0.4R gone',go(3,tgt=5,skip=.4));line('5R target, 3 min late, own stop distance',go(3,tgt=5,keep=False))
