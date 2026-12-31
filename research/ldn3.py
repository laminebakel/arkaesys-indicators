import json,pickle,pandas as pd
from core import trades,play
m=pickle.load(open('M_new.pkl','rb'));T=trades(m,mkt=True);J=json.load(open('/home/claude/report.json'));f=lambda t:t['t']+pd.Timedelta(minutes=5)
J['L']['recent']=[[f(t).strftime('%a %-d %b'),f(t).strftime('%H:%M'),'long' if t['dir']==1 else 'short',float(t['R']),float(play(t['p'],.6,.7)),float(play(t['p'],5.,1.)),bool(f(t).dst())] for t in T[-12:]]
J['L']['hits']=[[f(t).strftime('%a %-d %b %Y'),f(t).strftime('%H:%M'),'long' if t['dir']==1 else 'short',float(5*t['R'])] for t in T if t['t'].year>=2025 and play(t['p'],5.,1.)>=4.99]
print(len(T));[print(r) for r in J['L']['recent']];print(len(J['L']['hits']),J['L']['hits']);json.dump(J,open('/home/claude/report.json','w'),default=float)
