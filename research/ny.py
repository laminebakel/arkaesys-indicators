from trend import *
S=pickle.load(open('/tmp/hist/work/S5.pkl','rb'))
def paths(D,exit_min=955):
    P=[]
    for i,d,E,R in zip(D.i.astype(int),D.dir,D.E,D.R):
        j=i+1;e=j
        while e+1<S.n and S.date[e+1]==S.date[j] and S.mn[e+1]+5<=exit_min: e+=1
        w=(S.L[j:e+1]-E)/R if d==1 else (E-S.H[j:e+1])/R;b=(S.H[j:e+1]-E)/R if d==1 else (E-S.L[j:e+1])/R;P.append((w,b,d*(S.C[j:e+1]-E)/R))
    return P
def manage(p,tp=(),tgt=None,stop=1.,be=None,lock=0.):
    """tp = [(R,part),...] banked on the way; rest to tgt or the time exit; be = move stop to lock R once be R is reached (next candle); stop first"""
    w,b,c=p;pos=1.;g=0.;sl=-stop;left=list(tp);moved=False
    for k in range(len(w)):
        if w[k]<=sl: return g+pos*sl
        for r,q in list(left):
            if b[k]>=r: g+=q*r;pos-=q;left.remove((r,q))
        if tgt and b[k]>=tgt: return g+pos*tgt
        if be and not moved and b[k]>=be: sl=lock;moved=True
    return g+pos*c[-1]
def ln(nm,D,g,cost=None):
    X=D.copy();X['net']=np.array(g)-(X.cr if cost is None else X.cr*cost/2.);line(nm,X);return X
if __name__=='__main__':
    D=run(S,last_entry=630,trail=None);P=paths(D);print('same trades, replay difference',round(abs(np.array([manage(p) for p in P])-D.g).max(),6))
    m=np.array([p[1].max() if (p[0]>-1).all() else p[1][:max(1,np.argmax(p[0]<=-1))].max() for p in P]);print('best move before the stop: share reaching',{r:f'{100*(m>=r).mean():.0f}%' for r in(.4,.5,.75,1,2,3,4,5,6,8,10)},'chance would be',{r:f'{100/(1+r):.0f}%' for r in(.4,.5,1,2,3,5)})
    ln('hold to 15:55',D,[manage(p) for p in P])
    for T in(3,4,5,6,8): ln(f'target {T}R',D,[manage(p,tgt=T) for p in P])
    for r,q in((.4,.8),(.5,.8),(.5,.7),(.6,.7),(.75,.6),(1,.5),(1,.33),(2,.5),(2,.33)): ln(f'{int(q*100)}% off at {r}R, rest to 5R',D,[manage(p,((r,q),),tgt=5) for p in P])
    for r,q in((.4,.8),(.5,.7),(1,.5)): ln(f'{int(q*100)}% off at {r}R, rest to 15:55',D,[manage(p,((r,q),)) for p in P])
    for be in(1,1.5,2,3): ln(f'stop to entry at {be}R, hold',D,[manage(p,be=be) for p in P])
    print('--- stop size (ATR multiples), hold to 15:55')
    for s in(1,1.5,2,2.5,3,4): line(f'stop {s} ATR',run(S,last_entry=630,trail=None,stop=s))
    print('--- costs in points at 22,000');
    for cst in(0,1,2,3,4,6): line(f'cost {cst} pts',run(S,last_entry=630,trail=None,cost=cst))
