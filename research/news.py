from delay import *
c=pd.read_csv('/tmp/hist/x_trading-ict/v1/ict_engine/news/us_calendar.csv');c['t']=pd.to_datetime(c.ts,utc=True).dt.tz_convert('America/New_York');c['d']=c.t.dt.date;c['hm']=c.t.dt.strftime('%H:%M')
print(c.groupby(['name','impact','hm']).size().sort_values(ascending=False).head(24).to_string())
X=go(0,tgt=5,keep=False);Y=go(0,tgt=5,keep=False,tp=((.5,.75),));X=X[(X.t>='2019-10-01')&(X.t<'2026-12-01')];Y=Y[(Y.t>='2019-10-01')&(Y.t<'2026-12-01')]
dd=X.t.dt.date
def s_(nm,m):
    a,b=X.net[m.values],Y.net[m.values]
    if len(a)>4: print(f"{nm:34s} n={len(a):4d} | 5R target: avg {a.mean():+.3f} (t {a.mean()/a.std()*len(a)**.5:+.1f}) total {a.sum():+6.1f} | 75% at 0.5R: win {100*(b>0).mean():4.1f}% avg {b.mean():+.3f} total {b.sum():+6.1f}")
print();s_('all days since Oct 2019',dd==dd)
def days(rx,hm=None): q=c[c.name.str.contains(rx,case=False,regex=True)&((c.hm==hm) if hm else True)];return set(q.d)
E={'NFP':days('^NFP'),'CPI':days('^CPI'),'FOMC decision':days('FOMC (statement|decision|rate)|^FOMC$'),'FOMC minutes':days('FOMC minutes'),'ISM manufacturing 10:00':days('ISM manu'),'ISM services 10:00':days('ISM serv'),'PPI':days('PPI'),'Retail sales':days('retail'),'Jobless claims':days('jobless|claims'),'PCE':days('PCE'),'GDP':days('GDP')}
for k,v in E.items(): s_(k,dd.isin(v))
hi=set(c[c.impact=='high'].d);s_('any high-impact day',dd.isin(hi));s_('no high-impact news',~dd.isin(hi));ten=set(c[(c.hm=='10:00')].d);m=S.mn[X.i.astype(int)]
s_('10:00 news, entry before 10:00',dd.isin(ten)&(m+5<600));s_('10:00 news, entry after 10:00',dd.isin(ten)&(m+5>=600));s_('08:30 news days',dd.isin(set(c[c.hm=='08:30'].d)))
