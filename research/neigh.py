from ny import *
import itertools,time
# make the 8-bar breakout and ER length adjustable
def setpar(hh=8,erl=20,atrl=14):
    b=S.b;S.hh=pd.Series(S.H).shift(1).rolling(hh).max().values;S.ll=pd.Series(S.L).shift(1).rolling(hh).min().values
    ch=np.r_[0,np.abs(np.diff(S.C))];S.er=np.abs(S.C-np.r_[np.full(erl,np.nan),S.C[:-erl]])/pd.Series(ch).rolling(erl).sum().values
    pc=np.r_[S.C[0],S.C[:-1]];tr=np.maximum(S.H-S.L,np.maximum(abs(S.H-pc),abs(S.L-pc)));S.atr=pd.Series(tr).rolling(atrl).mean().values
R=[];t0=time.time()
def one(nm,**k):
    a={x:k.pop(x) for x in('hh','erl','atrl') if x in k};setpar(**a);k={**dict(last_entry=630,trail=None,tgt=5),**k};D=run(S,**k);s=st(D.net);y=D.t.dt.year
    p=[D.net[(y>=u)&(y<=v)].sum() for _,u,v in PER];R.append((nm,s['n'],round(s['win'],1),round(s['avg'],3),round(s['t'],2),round(s['tot']),round(s['dd'],1),sum(x>0 for x in p),*[round(x) for x in p]))
one('BASE')
for v in(.2,.3,.35,.45,.5,.6): one(f'ER>{v}',er=v)
for v in(10,14,28,40): one(f'ER length {v}',erl=v)
for v in(4,6,12,20): one(f'breakout of {v} bars',hh=v)
for v in(7,10,20,30): one(f'ATR length {v}',atrl=v)
for v in(5,10,20,40): one(f'band days {v}',look=v)
for v in(0.,.5,.75,1.25,1.5,2.): one(f'band width {v}',width=v)
for v in(590,600,615,645,660,690,780,900): one(f'entries until {v//60}:{v%60:02d}',last_entry=v)
for v in(575,585,590,600): one(f'entries from {v//60}:{v%60:02d}',first_entry=v)
one('no band at all',usenoise=False);one('no ER filter',er=-1);one('one trade a day',one=True);one('no re-entry rule',rearm=False)
one('longs',sides=(1,));one('shorts',sides=(-1,))
for d,n in enumerate(('Mon','Tue','Wed','Thu','Fri')): one('only '+n,days=(d,))
one('Tue-Thu',days=(1,2,3))
Q=pd.DataFrame(R,columns='variant n win avg t total drop periods_up 05-07 08-11 12-15 16-19 20-23 24-26'.split());print(Q.to_string(index=False));print(round(time.time()-t0),'s');Q.to_pickle('neigh.pkl')
