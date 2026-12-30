from delay import *
import json
ST7={'S1 80% at 0.4R':dict(tgt=5,tp=((.4,.8),)),'S2 2R':dict(tgt=2),'S3 5R':dict(tgt=5)};J=json.load(open('num7.json'));J['live']={}
for k,a in ST7.items():
    for nm,dl,c in(('test: at once, 2 pts',0,2.),('1 min late, 4 pts',1,4.),('1 min late, 6 pts',1,6.),('3 min late, 6 pts',3,6.)):
        X=go(dl,keep=False,cost=c,**a);s=st(X.net);r=X[X.t>='2020-01-01'].net;q=X[X.t>='2023-12-01'].net;print(f"{k:16s}{nm:24s} win={s['win']:4.1f}% avg={s['avg']:+.3f} t={s['t']:+.1f} tot={s['tot']:+6.0f} drop={s['dd']:4.0f} | since 2020: {r.mean():+.3f} {r.sum():+5.0f} | last 3 yrs {q.mean():+.3f} {q.sum():+5.0f}")
        J['live'][k[:2]+'|'+nm]=[s['win'],s['avg'],s['tot'],s['dd'],float(r.sum()),float(q.sum())]
json.dump(J,open('num7.json','w'),default=float)
