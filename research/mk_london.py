"""Builds London_Report.pdf from report.json (made by ldn.py, ldn_stats.py, ldn2.py, ldn3.py). Helpers come from mk_docs.py"""
src=open('/home/claude/mk_docs.py').read();exec(src[:src.index("S=[P('NY AM Report',t)")])
import pandas as pd,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt,matplotlib.dates as md
from matplotlib import font_manager as fm
for q in('Regular','Bold'): fm.fontManager.addfont(f'/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-{q}.ttf')
plt.rcParams['font.family']='Fira Sans';L=D['L'];NM={'high':'High win rate','bal':'Balanced','all':'All or nothing'};col={'all':'#2a78d6','bal':'#d9822b','high':'#1f9d75'};ix={'high':2,'bal':6,'all':10}
X=pd.read_pickle('/tmp/hist/work/eqL1.pkl').dropna();tt=[a.tz_localize(None) for a in X.t]
fig,a=plt.subplots(figsize=(8,3.9),dpi=170);a.axvspan(pd.Timestamp('2019-01-01'),tt[-1],color='#eef7f1',zorder=0)
for k in('all','bal','high'):
    y=np.cumsum(X[k+'_n'].values);a.plot(tt,y,color=col[k],lw=1.9);a.text(tt[-1]+pd.Timedelta(days=90),y[-1],f"{NM[k]}\n{y[-1]:+.0f}R".replace('-','\u2212'),color=col[k],va='center',fontsize=10,fontweight='bold',bbox=dict(fc='white',ec='none',pad=1.5))
tp_=a.get_ylim()[1]*.93;a.text(pd.Timestamp('2005-05-01'),tp_,'2005 to 2018: lost money',fontsize=10,color='#555');a.text(pd.Timestamp('2019-02-15'),tp_,'2019 to 2026: made money',fontsize=10,color='#555')
a.plot([tt[0],tt[-1]],[0,0],color='#999',lw=.8);a.set_ylabel('Total R after costs');[a.spines[q].set_visible(False) for q in('top','right')];a.grid(axis='y',color='#e6e6e6');a.set_xlim(tt[0],tt[-1]+pd.Timedelta(days=1500));a.xaxis.set_major_locator(md.YearLocator(3));a.xaxis.set_major_formatter(md.DateFormatter('%Y'));fig.tight_layout();fig.savefig('/home/claude/pack/equityL.png');plt.close(fig)
old,new,al=L['era'];sl=round(L['stop'][2]);pr=L['prop'];rk=L['risk'];dq=L['dd'];cb=L['combo'];sta=L['state'];wt=lambda r,n:f'{p(r[ix[n]])}, {R(r[ix[n]+1])}';lr=lambda r,n:R(r[ix[n]+3]);fl=lambda x:f'{math.floor(x*100+1e-9)/100:.2f}';pf=lambda v:f'{p(v[0])} / {p(v[1])}'
aft=[r for r in L['recent']];ls=max(i for i,r in enumerate(aft) if r[5]>=4.99);tail=aft[ls+1:];lost=sum(r[5]<0 for r in tail)
Z=[P('London Report',t),P('5R London Hunt on Nasdaq 100: strategy, statistics and risk plan. 31 December 2026',cap),sp(3),
box('<b>Status: not proven.</b> These rules lost money from 2005 to 2018 and made money from 2019 to 2026. Nobody can know which of the two comes next. So demo first, and small risk after that. The NY AM plan made money in both periods, so it comes first.'),sp(3)]+sec('1. The plan on one page',False)+[
kv([('What do I trade?','Nasdaq 100 (US100 or NAS100) on the 5-minute chart, with script 5'),
('What is the idea?','London often runs the stops beyond the Asia range or the previous day, then turns. You trade the turn'),
('Which days?','Tuesday to Thursday. Since 2019 Wednesday was the best and Tuesday the weakest'),
('News?','Trade every news day. They did better than quiet days, unlike in New York'),
('What time?','Signals from 01:30 to 04:30 New York. In Algeria that is <b>07:30 to 10:30</b> in winter, and 06:30 to 09:30 from 16 March to 4 November 2027'),
('How do I enter?','At market, as soon as the alert comes'),
('Risk in pips?',f'Usually <b>{sl}</b>, mostly {L["stop"][0]:.0f} to {L["stop"][4]:.0f} (last 12 months)'),
('Reward in pips?',f'Usually <b>{5*sl}</b> to the full 5R target'),
('Risk in money?','After a good demo: <b>0.25% a trade</b> ($375 on 150k), and never more than 0.5%. Section 7 shows why'),
('When am I out?','At the stop, at the target, or at 16:45 New York (22:45 in Algeria in winter, 21:45 in summer)'),
('How often?','About once a week, never more than 2 a day'),
('What is normal?',f'All or nothing style: about 1 win in 4, and up to {dq["all|new"][1]} losses in a row even in the good years')]),sp(8),pipbox(sl),sp(8),
P('<b>Every section is one page:</b> 2 rules, 3 results, 4 pips, 5 days and times, 6 news, 7 risk plan, 8 bad patches and your rules, 9 London and New York together, 10 step by step, 11 check it on your chart.')]
Z+=sec('2. The rules')+[Image('/home/claude/pack/setup.png',width=146*mm,height=146*mm*4.7/8),P('A long setup. A short is the mirror image, after a sweep of the Asia high or the previous-day high.',cap),
lst(['<b>Sweep:</b> after 00:00 New York, price trades beyond the Asia high or low, or the previous-day high or low. A swept low means look for a long. A swept high means look for a short.','<b>CISD:</b> a candle closes back through the open of the candle run that made the extreme.','<b>Size:</b> the move away from the wick is bigger than 10% of the 5-day average daily range (ADR).','<b>Time:</b> the signal comes from 01:30 to 04:30 New York, Tuesday to Thursday.','<b>Entry:</b> at market when the alert comes. A late limit order misses the trades that run and catches the ones that fail.','<b>Stop:</b> 2 ticks beyond the wick, and never less than 5 pips. It does not move.','<b>Day end:</b> close what is still open at 16:45 New York.']),
P('<b>Three ways to take profit</b>'),
table([['Style','What you do','Loss','Target 1, then stop','Full winner'],['High win rate','80% off at 0.4R, 20% to 5R','-1R','+0.12R','+1.32R'],['Balanced','70% off at 0.6R, 30% to 5R','-1R','+0.12R','+1.92R'],['All or nothing','100% to 5R','-1R','no target 1','+5R']],[34,56,20,34,26]),
cp('This report uses all or nothing as the main style, because it is the only one with a clear profit after real-life costs.')]
yr=L['year']
Z+=sec('3. Results over 22 years')+[
table([['Style','Before 2019: test','Before 2019: real-life','Since 2019: test','Since 2019: test wins','Since 2019: real-life','Since 2019: real-life wins']]+[[NM[n],R(old[ix[n]+1]),R(old[ix[n]+3]),R(new[ix[n]+1]),p(new[ix[n]]),R(new[ix[n]+3]),p(new[ix[n]+2])] for n in('all','bal','high')],[32,22,24,22,22,24,24]),
cp(f'{old[1]} trades before 2019 and {new[1]} since. Test: enter at once, 2 pips of cost. Real-life: 1 minute late, 4 pips.'),
Image('/home/claude/pack/equityL.png',width=160*mm,height=160*mm*3.9/8),
table([['Year','Trades','All','Balanced','Year','Trades','All','Balanced']]+[[str(q[0]),str(q[1]),R(q[11]),R(q[7]),str(z[0]),str(z[1]),R(z[11]),R(z[7])] for q,z in zip(yr[:11],yr[11:])],[18,20,20,22,18,20,20,22]),
cp('Test results, after 2 pips of cost. 2026 ends in November.'),
P(f'<b>The high win rate melts away.</b> {p(new[2])} wins in the test became {p(new[4])} with real-life costs, and {R(new[3])} became {R(new[5])}. When the first target is hit and the rest is stopped out, only +0.12R is left. Real costs can turn that into a loss.')]
pd3=L['pipday']
Z+=sec('4. Risk and reward in pips')+[P('<b>The last 12 months</b> (December 2025 to November 2026)'),
table([['Style','Trades','Wins','Average win','Average loss','Per trade','Total','Total, real-life']]+[[NM[k],str(v[0]),p(v[1]),pp(v[2]),pp(v[3]),pp(v[4]),pp(v[5]),pp(v[6])] for k,v in((k,L['pips'][k]) for k in('all','bal','high'))],[32,17,15,24,24,22,18,20]),
cp('In pips, after cost: 2 pips a trade, or 1 minute late and 4 pips in the real-life column.'),
P('<b>By day, last 3 years</b> (December 2023 to November 2026)'),
table([['Day','Trades','Usual risk','All or nothing: average win','All or nothing: average loss','All or nothing: total','Balanced: total']]+[[q[0],str(q[16]),f'{q[1]:.0f}',pp(q[18]),pp(q[19]),pp(q[21]),pp(q[14])] for q in pd3],[16,18,22,32,32,28,24],(3,)),
cp(f'In pips, after 2 pips of cost. Wednesday made {100*pd3[1][21]/pd3[3][21]:.0f}% of the all or nothing pips with {100*pd3[1][16]/pd3[3][16]:.0f}% of the trades.'),
P('<b>From the stop in your alert to target and lots</b>'),
table([['Stop','5R target','Loss with 1 lot','Lots for $375 (0.25%)','Lots for $750 (0.5%)']]+[[f'{x} pips',f'{5*x} pips',f'${x}',fl(375/x),fl(750/x)] for x in(30,40,50,60,80,100,125)],[26,28,30,38,38]),
cp('If 1 pip is worth $1 for 1 lot. Your symbol details in cTrader show the real value. If it is $10, divide the lots by 10. Script 5 works out the exact lots for you.'),
P('<b>The stop grows with the market.</b> Usual stop by year: '+', '.join(f'{y}: {v:.0f}' for y,v in L['stopyear'])+' pips.')]
hm=lambda e:f'{e//60:02d}:{e%60:02d}';tm=L['time'];dO=L['dayold'];dN=L['day']
Z+=sec('5. Days and times')+[P('<b>By day since 2019</b>'),
table([['Day','Trades','All or nothing: wins, total','Real-life total','Full 5R winners','Balanced: wins, total','Real-life total']]+[[q[0],str(q[1]),wt(q,'all'),lr(q,'all'),f'{q[14]} ({p(100*q[14]/q[1])})',wt(q,'bal'),lr(q,'bal')] for q in dN],[14,17,34,22,28,32,22]),
cp(f'Before 2019 no day was good. All or nothing made {R(dO[0][11])} on Tuesdays, {R(dO[1][11])} on Wednesdays and {R(dO[2][11])} on Thursdays.'),
P('<b>By signal time since 2019</b>'),
table([['New York','Algeria, winter','Algeria, summer','Trades','All or nothing: wins, total','Full 5R winners']]+[[f'{hm(q[0]-25)} to {hm(q[0])}',f'{hm(q[0]+335)} to {hm(q[0]+360)}',f'{hm(q[0]+275)} to {hm(q[0]+300)}',str(q[1]),wt(q,'all'),str(q[14])] for q in tm],[32,32,32,18,36,28]),
cp('Summer means New York summer time, from mid-March to early November.'),
lst([f'<b>Wednesday stands out.</b> It gave {100*dN[1][1]/new[1]:.0f}% of the trades and {100*dN[1][11]/new[11]:.0f}% of the profit since 2019. But it lost money before 2019, so trade all three days and do not raise the risk on Wednesdays.',f'<b>Two half hours did most of the work.</b> Signals from 03:05 to 03:30 and from 04:05 to 04:30 made {100*(tm[3][11]+tm[5][11])/new[11]:.0f}% of the profit.','<b>The weakest half hour</b> was 02:35 to 03:00. With 45 trades that can be chance, so it is not a rule.'],False)]
nl={q[0]:q for q in L['news']};o8=L['open830']
Z+=sec('6. News or no news')+[
box(f'<b>Trade every news day in London, and do not close early because of the 08:30 news.</b> Per trade, big news days made {nl["Any big news day"][11]/nl["Any big news day"][1]:+.2f}R and quiet days {nl["No big news"][11]/nl["No big news"][1]:+.2f}R in the all or nothing style.'),sp(8),
table([['Kind of day','Trades','All or nothing: wins, total','Real-life total','Balanced: wins, total','Real-life total']]+[[n,str(nl[k][1]),wt(nl[k],'all'),lr(nl[k],'all'),wt(nl[k],'bal'),lr(nl[k],'bal')] for n,k in(('No big news','No big news'),('Any big news day','Any big news day'),('PPI','PPI'),('CPI','CPI'),('Retail sales','Retail sales'),('Jobless claims (Thursday)','Jobless claims'),('GDP','GDP'),('Fed rate decision (FOMC)','FOMC rate decision'),('Fed minutes','FOMC minutes'))],[46,17,34,22,32,22]),
cp('October 2019 to November 2026. A day can appear in more than one row.'),
P(f'<b>Trades still open at 08:30 New York</b> (14:30 in Algeria in winter). That was {p(o8["all"][0])} of all trades.'),
table([['Day','Open trades','All or nothing: kept','All or nothing: closed before','Balanced: kept','Balanced: closed before'],['News at 08:30',str(o8['all'][1])]+[R(v) for v in(o8['all'][2],o8['all'][3],o8['bal'][2],o8['bal'][3])],['No news at 08:30',str(o8['all'][6])]+[R(v) for v in(o8['all'][4],o8['all'][5],o8['bal'][4],o8['bal'][5])]],[34,22,30,34,26,30]),
cp('Before costs. "Closed before" means out at 08:30, at the last price before the news.'),
lst([f'<b>These trades were already winning.</b> At 08:30 they were {(o8["all"][3]+o8["all"][5])/(o8["all"][1]+o8["all"][6]):+.1f}R on average, so the news hit a trade that already had room.','<b>The danger:</b> at 08:30 price can jump past your stop, so a loss can be bigger than 1R. The test assumes the stop is filled at its price.','<b>The limit of this test:</b> the news calendar starts in October 2019, so it only covers the good years.','<b>New York is different:</b> on CPI, PPI and retail sales mornings, skip the New York trade.'],False)]
rl=(.25,.33,.5,.75,1.0);P1=lambda r,e,n='all':pr[f'{n}|{r}|{e}']
Z+=sec('7. Risk management plan')+[
P(f'<b>Lots = money at risk / (stop in pips x value of 1 pip for 1 lot).</b> With $375 at risk, a {sl}-pip stop and $1 per pip, that is {fl(375/sl)} lots.'),
P('<b>What each risk level did</b> with the all or nothing style, on a 150k account with a 6% target, 10% maximum loss, 5% daily loss, 40% best-day rule and 90 days:'),
table([['Risk a trade','Good years: challenge pass / fail','Good years: funded, hit the limit','Good years: funded, usual year','Losing years: challenge pass / fail','Losing years: funded, hit the limit','Losing years: funded, usual year']]+[[f'{usd(150000*r/100)} ({r:g}%)',pf(P1(r,'new')),p(P1(r,'new')[3]),f"{P1(r,'new')[4]:+.0f}%",pf(P1(r,'old')),p(P1(r,'old')[3]),f"{P1(r,'old')[4]:+.0f}%"] for r in rl],[28,25,24,23,25,24,23],(0,)),
cp('Good years: 2019 to 2026. Losing years: 2005 to 2018. Every possible start date, with real-life costs. Pass: one stage done within 90 days. Fail: the loss limit was hit. In all other cases the 90 days ran out.'),
lst([f'<b>0.25% survives both.</b> No funded year hit the loss limit in either period. The usual good year made {P1(.25,"new")[4]:+.0f}%, the usual losing year {P1(.25,"old")[4]:+.0f}%.',f'<b>0.5% is the ceiling.</b> Above it a challenge does not pass more often, because one 5R day breaks the 40% rule. But in the losing years, 1% risk ended {p(P1(1.0,"old")[3])} of funded years.',f'<b>London alone is slow.</b> It gives about 14 trades in 90 days. At 0.5% only {p(P1(.5,"new")[2])} passed both stages in a row, even in the good years.',f'<b>Balanced is not safer for a challenge.</b> At 0.5% it passed {p(P1(.5,"new","bal")[0])}, and at 1% {p(P1(1.0,"new","bal")[0])}.'],False),
P('<b>The plan by phase</b>'),
table([['Phase','Style','Risk a trade','Why'],['<b>Demo</b>','All or nothing','Same % as later','At least 20 trades to learn the routine, and 60 to judge it'],['<b>Challenge, London only</b>','All or nothing','0.5% ($750)',f'{p(P1(.5,"new")[0])} pass and {p(P1(.5,"new")[1])} fail in the good years, {p(P1(.5,"old")[0])} and {p(P1(.5,"old")[1])} in the losing years'],['<b>Together with NY AM</b>','All or nothing','0.25% ($375)','New York keeps its own 1%. See section 9'],['<b>Funded</b>','All or nothing','0.25% ($375)','No year hit the loss limit in either period']],[36,30,32,68])]
kn,ko,bn=rk['all|new'],rk['all|old'],rk['bal|new'];h5o,h5n=P1(.5,'old'),P1(.5,'new')
Z+=sec('8. Bad patches and your rules')+[P('<b>What a normal bad patch looks like</b> (all or nothing style)'),
table([['','Good years: usual','1 in 10','Worst','Losing years: usual','1 in 10','Worst']]+[['Losses in a row, per 60 trades']+[f'{v:.0f}' for v in kn['streak60']+ko['streak60']],['Deepest drop within a year']+[f'{v:.0f}R' for v in kn['dd12']+ko['dd12']],['Result of a year']+[R(v) for v in kn['ret12']+ko['ret12']]],[42,24,18,18,26,18,18]),
cp(f'With real-life costs. "1 in 10" means it was this bad or worse one time in ten. The balanced style in the good years: usually {bn["streak60"][0]:.0f} losses in a row, {bn["dd12"][0]:.0f}R deepest drop and {R(bn["ret12"][0])} in a year.'),
P('<b>The same in money, on a 150k account</b>'),
table([['Risk a trade','1R','Losses in a row that end the account','Usual deepest drop in a good year','Worst drop in a good year','Usual deepest drop in a losing year']]+[[f'{r:g}%',usd(1500*r),str(math.ceil(10/(r*1.02))),usd(round(15*r*kn['dd12'][0])*100),usd(round(15*r*kn['dd12'][2])*100),usd(round(15*r*ko['dd12'][0])*100)] for r in(.25,.33,.5)],[22,18,34,32,30,32]),
cp('The account ends at $15,000 below its start.'),P('<b>Your rules</b>'),
lst(['<b>Same risk on every trade.</b> Never raise it to win back a loss, and not on Wednesdays either.','<b>Leave the trade alone.</b> The stop does not move, winners are not closed early, and the 08:30 news is no reason to get out.','<b>Two London trades a day at most.</b>',f'<b>Down 10R from your best total:</b> cut the risk in half until you are back there. At 0.5% risk this cut the funded years that hit the loss limit from {p(h5o[3])} to {p(h5o[6])} in the losing years. A usual good year fell from {h5n[4]:+.1f}% to {h5n[7]:+.1f}%.','<b>Down 20R (balanced: 12R):</b> stop London. No drop since 2019 was that deep, so the losing years may be back. Return to demo.','<b>Stop for the day at -2%,</b> London and New York together. If the next trade could take you past it, make it smaller or skip it.','<b>Count in R, not in dollars.</b>'])]
u1,u2=sta['2R|bal|2019-26'][0],sta['2R|bal|2005-18'][0]
Z+=sec('9. London and New York together')+[P('<b>Does London help your challenge?</b> One 90-day stage, with New York at 1% a trade in the 2R style:'),
table([['Plan','2019 to 2026: pass / fail','Both stages','2008 to 2018: pass / fail','Both stages']]+[[n,pf(cb[k][0]),p(cb[k][0][2]),pf(cb[k][1]),p(cb[k][1][2])] for n,k in(('New York alone','NY only'),('+ London 0.25%, balanced','NY + London balanced 0.25%'),('+ London 0.25%, all or nothing','NY + London all 0.25%'),('+ London 0.5%, all or nothing','NY + London all 0.5%'))],[52,34,24,34,24]),
cp('With real-life costs, from every possible start date.'),
lst(['<b>At 0.25% London changes little.</b> It helped a bit since 2019 and hurt a bit before.',f'<b>At 0.5% it is a bet on the good years.</b> It passed more often since 2019, but before that it failed {cb["NY + London all 0.5%"][1][1]/cb["NY only"][1][1]:.0f} times as often as New York alone.',f'<b>Skip New York when London is already up?</b> It made almost no difference. Over 22 years those {u1[1]+u2[1]} New York trades made {R(u1[3]+u2[3])} in total (2R style). They lost {-u1[3]:.0f}R since 2019 and made {u2[3]:.0f}R before. So skip them if you want to protect a good day, not because it is an edge.'],False),
P('The scripts in this folder',h),
table([['#','Script','Question it answers','In this strategy'],['1','Quarterly Clock','When are we?','Shows the London window'],['2','Liquidity Map','Where can price go?','Levels and sweep tags'],['3','MMXM Mapper','Which stage are we in?','Optional context'],['4','CISD and Confluence','Is there a trigger?','Shows CISD candles and SMT'],['5','5R Playbook','What is the plan and the size?','<b>Runs this strategy</b>'],['6','ADR Fuel Gauge','Is there enough range left?','Shows if 5R still fits']],[9,41,55,65]),
cp('Script 5 is enough on its own. Add 2 and 4 when you want to see the levels and the triggers.')]
Z+=sec('10. Step by step')+[P('<b>Set up once</b>'),lst(['Open a US100 or NAS100 5-minute chart in TradingView that trades around the clock, and add script 5.','Open its settings and fill in this table:']),
table([['Setting in script 5','Put this','It starts at'],['Hunt style','All or nothing: full 5R','High win rate: 80% off at 0.4R'],['Hunt setup','Big sweep, enter at the CISD close','The same'],['Account size','150000','5000'],['Risk % per trade','0.25','1'],['Value of 1 point for 1 lot','See your symbol details in cTrader','1'],['Cost per trade (points)','4, so its record shows real-life results','1.5']],[48,66,52]),sp(6),
ListFlowable([ListItem(P(x,PS('li',parent=b,spaceAfter=4)),leftIndent=18) for x in('Create one alert on the script with the condition "Any alert() function call".','Do the pip check from section 1 on a demo account.')],bulletType='1',start=3,bulletFontName='FB',bulletFontSize=11,leftIndent=18,bulletColor=blue),
P('<b>Every Tuesday, Wednesday and Thursday</b>'),
table([['New York','Algeria, winter','Algeria, summer','What you do'],['01:25','07:25','06:25','Be at the chart with cTrader open'],['01:30 to 04:30','07:30 to 10:30','06:30 to 09:30','Act only on an alert: market order with the lots, stop and target from the alert'],['After the fill','','','Check that the stop and target are in place. Then leave the trade alone'],['04:30','10:30','09:30','No alert? London is done for today'],['08:30','14:30','13:30','US news. Keep the trade'],['16:45','22:45','21:45','Close what is still open'],['Evening','','','Write down the time, side, stop, result in R, and whether you followed the rules']],[28,28,30,80]),sp(6),
P('<b>An alert looks like this:</b> LONG 27850.0 | SL 27810.0 | TP 28050.0 | 9.37 lots | 40.0 pts'),
lst([f'<b>A few minutes late is fine.</b> Since 2019, 3 minutes late made the same {R(new[13])} as 1 minute late in the all or nothing style. Use the stop and target from the alert, not new ones.','Skip the trade if price has already reached the stop.','If a CANCEL alert comes while you are in the trade, keep the trade.'],False)]
hh=[q for q in L['hits'][7:] if not any(q[0].startswith(r[0]) and q[0].endswith('2026') for r in aft)];g2=[[q[0],q[1],q[2],f'{q[3]:.0f} pips'] for q in hh];hl=(len(g2)+1)//2
Z+=sec('11. Check it on your chart')+[P('These are the last 12 trades on your own price data, up to 30 November 2026. If script 5 shows the same trades on your chart, it works on your TradingView. Small differences in the stop are normal.'),
table([['Date (2026)','New York','Algeria','Side','Stop','Balanced','All or nothing']]+[[q[0],q[1],alg(q[1],5 if q[6] else 6),q[2],f'{q[3]:.0f} pips',f'{q[4]:+.1f}R',f'{q[5]:+.1f}R'] for q in aft],[30,22,22,20,24,24,28]),
cp(f'Before costs. After the last full winner on {aft[ls][0]}, {lost} of the next {len(tail)} trades lost in the all or nothing style. There was no trade in November. So the strategy was in a bad patch when this data ended.'),
P('<b>Earlier full 5R winners since July 2025</b>'),
table([['Date','New York','Side','Reward','Date','New York','Side','Reward']]+[g2[i]+(g2[i+hl] if i+hl<len(g2) else ['']*4) for i in range(hl)],[33,19,13,20,33,19,13,20]),
sp(7),P('<b>Next:</b> trade it on demo for 60 trades without changes, about a year. In the all or nothing style, 10 to 23 wins fits the good years. Fewer than 10, or a drop of 20R, means the edge is probably gone.'),disc]
build('/home/claude/pack/London_Report.pdf',Z,'London Report')
