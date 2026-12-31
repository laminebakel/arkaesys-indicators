"""Builds NY_AM_Report.pdf and London_Strategy.pdf from report.json (made by report.py, news2.py, pipday.py, chk3.py) and num7.json"""
import json,math,datetime as dt
src=open('/home/claude/mkpdf.py').read();exec(src[:src.index("S=[P('5R London Hunt',t)")].replace("J=json.load(open('/tmp/real/numbers.json'));H,B,A=J['high'],J['bal'],J['all']",""))
from reportlab.platypus import Flowable,KeepTogether
D=json.load(open('/home/claude/report.json'));J=json.load(open('/tmp/hist/work/num7.json'));A,B,H=J['S3'],J['S2'],J['S1'];Lv=J['live'];lv=lambda k:Lv[k+'|1 min late, 4 pts']
def R(x): v=round(x);return '0R' if v==0 else f'{v:+d}R'
p=lambda x:f'{x:.0f}%';pp=lambda x:f'{x:+,.0f}';usd=lambda x:f'${x:,.0f}';sp=lambda n=6:Spacer(1,n);cp=lambda x,b_=4,a=8:P(x,PS('cc',parent=cap,spaceBefore=b_,spaceAfter=a))
def alg(s,k): h_,m_=map(int,s.split(':'));return f'{h_+k:02d}:{m_:02d}'
class Mark(Flowable):
    def __init__(s,x): Flowable.__init__(s);s.x=x
    def wrap(s,*a): return 0,0
    def draw(s): s.canv.bookmarkPage(s.x);s.canv.addOutlineEntry(s.x,s.x,0)
def sec(x,new=True): return ([PageBreak()] if new else [])+[Mark(x),P(x,h)]
def build(path,S,title):
    def f(cv,doc): cv.setFont('F',9);cv.setFillColor(colors.HexColor('#7a8393'));cv.drawString(20*mm,11*mm,title);cv.drawRightString(190*mm,11*mm,str(doc.page))
    SimpleDocTemplate(path,pagesize=A4,leftMargin=20*mm,rightMargin=20*mm,topMargin=17*mm,bottomMargin=19*mm,title=title,author='ARKAESYS Indicators').build(S,onFirstPage=f,onLaterPages=f)
kv=lambda rows,w=(40,126):table([['Question','Answer']]+[[f'<b>{a}</b>',x] for a,x in rows],list(w))
p5,p2=D['pips']['5R'],D['pips']['2R'];pr=D['prop'];k5,k2=D['risk']['5R'],D['risk']['2R'];av=D['avoid'];nd={r[0]:r for r in D['news']};hf=D['half'];st=round(p5['stop'][2]);W5,W2=D['pipday']['5R'],D['pipday']['2R']
disc=P('These are past test results, not financial advice. They do not promise future results.',PS('dd',parent=cap,spaceBefore=8))
pipbox=lambda n:box(f'<b>Check your pips first.</b> Here 1 pip is 1 point of price, for example from 27,850 to 27,851. Some cTrader accounts count that as 10 pips. Place a tiny demo order with a stop of {n} pips. If the stop sits only {n/10:.1f} points away, multiply every pip number here by 10.')
# ───────────────────────── NY AM ─────────────────────────
S=[P('NY AM Report',t),P('NY Open Expansion on Nasdaq 100: strategy, statistics and risk plan. 31 December 2026',cap)]+sec('1. The plan on one page',False)+[
kv([('What do I trade?','Nasdaq 100 (US100 or NAS100) on the 5-minute chart, with script 7'),
('Which days?','Monday to Friday. Tuesday and Thursday made the most, Wednesday the least'),
('Which days not?','US holidays, and the mornings of <b>CPI, PPI and retail sales</b>. All 2027 dates are in section 6'),
('What time?','Entries from 09:40 to 10:30 New York. In Algeria that is <b>15:40 to 16:30</b> in winter, and 14:40 to 15:30 from 15 March to 5 November 2027. More than half come between 09:40 and 09:50'),
('How do I enter?','At market, as soon as the alert comes'),
('Risk in pips?',f'Usually <b>{st}</b>, mostly {p5["stop"][0]:.0f} to {p5["stop"][4]:.0f} (last 12 months)'),
('Reward in pips?',f'2R style: usually <b>{2*st}</b>. 5R style: usually <b>{5*st}</b>'),
('Risk in money?','Challenge: 1% a trade, 2R style. Funded account: 0.5% a trade, 5R style. Section 7 shows the odds'),
('When am I out?','At the stop, at the target, or at 15:55 New York (21:55 in Algeria in winter, 20:55 in summer)'),
('How often?','About 6 trades a month, never more than 2 a day'),
('What is normal?',f'5R style: about 1 win in 3, and up to {A["streak"]} losses in a row. 2R style: about 4 wins in 10, and up to {B["streak"]} losses in a row')]),sp(9),pipbox(st),sp(9),
P(f'<b>How solid is it?</b> The rule was tested on {A["n"]:,} trades over 22 years, and a second program rebuilt it with the same result. It has not been traded live yet, so start on demo.'),
P('<b>Every section is one page:</b> 2 rules, 3 results, 4 pips, 5 days and times, 6 news, 7 risk plan, 8 bad patches and your rules, 9 step by step, 10 check it on your chart.')]
S+=sec('2. The rules')+[Image('/home/claude/pack/setup7.png',width=146*mm,height=146*mm*4.5/8),P('A long trade. A short is the mirror image, below the lower band.',cap),
lst(['<b>Chart:</b> Nasdaq 100 around the clock, 5-minute candles. A chart with cash hours only cuts the edge in half.','<b>Band:</b> how far price normally is from the 09:30 open at this minute of the day, averaged over the last 14 full sessions.','<b>Signal:</b> a candle closes outside the band and beyond the last 8 candles, with EMA 16 pointing the same way.','<b>Clean move:</b> the efficiency ratio over 20 candles is above 0.40. It compares the net move with the whole path. This filter does most of the work.','<b>Entry:</b> at market when the alert comes. Long above the band, short below it.','<b>Stop:</b> 2 x ATR 14 from your fill.','<b>Target:</b> 2R or 5R from your fill, depending on your style.','<b>Time exit:</b> close what is still open at 15:55 New York.','<b>Second trade:</b> only after a candle has closed back inside the band.']),
P('You do not need to work this out by hand. Script 7 checks every rule and sends one alert with the lots, stop and target.'),
P('Being a little late is fine',h),
P(f'In the 5R style, entering 3 minutes late changed the total from {R(A["tot"])} to {R(A["late3"]["tot"])}, and 10 minutes late to {R(A["late10"]["tot"])}. Set the stop and target as <b>distances from your own fill</b>. Never leave a late limit order at the old price.')]
S+=sec('3. Results over 22 years')+[
table([['Style','Wins','Test','Real-life costs','Worst drop','Losing run']]+[[n,p(x['win']),R(x['tot']),R(lv(k)[2]),f"{x['dd']:.0f}R",str(x['streak'])] for n,x,k in(('5R target',A,'S3'),('2R target (Challenge)',B,'S2'),('80% off at 0.4R (High win rate)',H,'S1'))],[54,16,20,30,24,22]),
cp('Test: enter at once, 2 pips of cost. Real-life costs: 1 minute late, 4 pips. R is the money you risk on one trade.'),
Image('/home/claude/pack/equity7.png',width=160*mm,height=160*mm*4.3/8),
table([['Year','Trades','5R','2R','Year','Trades','5R','2R']]+[[str(a[0]),str(a[1]),R(a[2]),R(a[3]),str(q[0]),str(q[1]),R(q[2]),R(q[3])] for a,q in zip(D['year'][:11],D['year'][11:])],[18,20,20,20,18,20,20,20]),
cp(f'After 2 pips of cost. 2026 ends on 29 November. In the 5R style, long trades made {R(D["side"][0][2])} and short trades {R(D["side"][1][2])}.'),
P(f'<b>The 75% win rate is a trap.</b> The high win rate style made only {R(lv("S1")[2])} in 22 years with real-life costs. One full loss costs more than two average wins.')]
fl=lambda x:f'{math.floor(x*100+1e-9)/100:.2f}'
S+=sec('4. Risk and reward in pips')+[
P('<b>The last 12 months</b> (December 2025 to November 2026)'),
table([['','Trades','Wins','Average win','Average loss','Per trade','Total']]+[[n,str(x['n']),p(x['winp']),pp(x['win']),pp(x['loss']),pp(x['avg']),pp(x['tot'])] for n,x in(('5R style',p5),('2R style',p2))],[24,20,18,28,28,24,24]),
cp('In pips, after 2 pips of cost per trade.'),
P('<b>By day, last 3 years</b> (December 2023 to November 2026)'),
table([['Day','Trades','Usual risk','5R style: average win','5R style: average loss','5R style: total','2R style: total']]+[[a[0],str(a[1]),f'{a[2]:.0f}',pp(a[3]),pp(a[4]),pp(a[6]),pp(q[6])] for a,q in zip(W5,W2)],[18,20,22,32,32,24,24],(5,)),
cp(f'In pips, after cost. Tuesday and Thursday made {100*(W5[1][6]+W5[3][6])/W5[5][6]:.0f}% of the 5R pips. With about 40 trades per day of the week, part of that is chance.'),
P('<b>From the stop in your alert to target and lots</b>'),
table([['Stop','2R target','5R target','Lots for $500 risk','Lots for $750 risk','Lots for $1,500 risk']]+[[f'{x} pips',f'{2*x} pips',f'{5*x} pips']+[fl(m/x) for m in(500,750,1500)] for x in(50,60,70,80,100,125,150)],[24,26,26,30,30,32]),
cp('If 1 pip is worth $1 for 1 lot. Your symbol details in cTrader show the real value. If it is $10, divide the lots by 10. Script 7 works out the exact lots for you.'),
P('<b>The stop grows with the market.</b> Usual stop by year: '+', '.join(f'{y}: {v:.0f}' for y,v in D['stopyear'])+' pips. Always size the trade by its own stop, never by habit.')]
S+=sec('5. Days and times')+[
P('<b>By day</b> (22 years)'),
table([['Day','Trades','5R wins','5R total','5R real-life','Full 5R hits','2R total','2R real-life']]+[[d[0],str(d[1]),p(d[2]),R(d[3]),R(d[4]),str(d[5]),R(d[7]),R(d[8])] for d in D['day']],[16,18,20,20,24,26,20,24]),
cp('Tuesday is the best day in the 5R style and Wednesday the weakest. Every day made money, so trade every day the rules allow.'),
P('<b>By entry time</b> (22 years)'),
table([['New York','Algeria, winter','Algeria, summer','Trades','5R total','Full 5R hits','2R total']]+[[q[0],alg(q[0],6),alg(q[0],5),str(q[1]),R(q[3]),str(q[4]),R(q[6])] for q in D['time']],[22,30,32,20,22,26,20]),
cp('Summer means New York summer time, from mid-March to early November.'),
lst([f'<b>The first four slots do most of the work.</b> Entries from 09:40 to 09:55 made {100*sum(q[3] for q in D["time"][:4])/sum(q[3] for q in D["time"]):.0f}% of the 5R profit and {sum(q[4] for q in D["time"][:4])} of the {sum(q[4] for q in D["time"])} full 5R winners.',f'<b>From 10:00 on, a full 5R winner is rare:</b> {sum(q[4] for q in D["time"][4:])} in {sum(q[1] for q in D["time"][4:])} trades. These entries still made {R(sum(q[3] for q in D["time"][4:]))} together.','<b>When does a 5R winner get there?</b> Usually between 11:00 and 14:25 New York, which is 17:00 to 20:25 in Algeria in winter. So give the trade time.'],False)]
cpi=[(1,13),(2,11),(3,10),(4,13),(5,12),(6,10),(7,14),(8,11),(9,14),(10,14),(11,10),(12,10)];ppi=[(1,14),(2,12),(3,12),(4,14),(5,13),(6,11),(7,15),(8,10),(9,10),(10,15),(11,12),(12,15)];ret=[(1,15),(2,17),(3,16),(4,16),(5,14),(6,16),(7,16),(8,16),(9,16),(10,15),(11,16),(12,15)]
dd_=lambda x:dt.date(2027,*x).strftime('%a %-d');mo=lambda i:dt.date(2027,i+1,1).strftime('%B')
assert all(dt.date(2027,*x).weekday()<5 for x in cpi+ppi+ret)
S+=sec('6. News or no news')+[
box(f'<b>No trade on the mornings of CPI, PPI and retail sales.</b> Since October 2019 they gave {av["5R"][0]} trades and {R(av["5R"][2])} in the 5R style, and {R(av["2R"][2])} in the 2R style. All other days gave {av["5R"][3]} trades, {R(av["5R"][5])} and {R(av["2R"][5])}. <b>Script 7 does not know these dates, so ignore its alert on those mornings.</b>'),sp(8),
table([['Kind of day','Trades','5R wins','5R total','2R wins','2R total']]+[[n]+[str(nd[k][1]),p(nd[k][2]),R(nd[k][3]),p(nd[k][6]),R(nd[k][7])] for n,k in(('No big news','No big news'),('Jobless claims','Jobless claims'),('Jobs report (NFP)','NFP (jobs report)'),('PCE','PCE'),('Fed rate decision (FOMC)','FOMC rate decision'),('Fed minutes','FOMC minutes'),('ISM services','ISM services'),('ISM manufacturing','ISM manufacturing'),('GDP','GDP'),('PPI','PPI'),('CPI','CPI'),('Retail sales','Retail sales'))],[56,20,22,22,22,22]),
cp('October 2019 to November 2026, after 2 pips of cost. A day can appear in more than one row.'),
P(f'<b>Quiet days and the other news days are both fine.</b> Per trade they made {av["5R_quiet"][2]:+.1f}R and {av["5R_other"][2]:+.1f}R in the 5R style. The Fed decision comes at 14:00 New York, so an open trade can jump then. Most rows hold only 10 to 30 trades and the rule was chosen after seeing them, so treat it as a caution, not a law.'),
P('<b>Your no-trade mornings in 2027</b>'),
table([['Month','CPI','PPI','Retail','Month','CPI','PPI','Retail']]+[sum([[mo(k),dd_(cpi[k]),dd_(ppi[k]),dd_(ret[k])] for k in(i,i+6)],[]) for i in range(6)],[24,19,19,19,26,19,19,19]),
cp('All at 08:30 New York. Read on 31 December 2026 from the US Bureau of Labor Statistics (CPI, PPI) and the US Census Bureau (retail sales). Dates can move, so still check your calendar each morning.')]
S+=sec('7. Risk management plan')+[
P(f'<b>Lots = money at risk / (stop in pips x value of 1 pip for 1 lot).</b> With $750 at risk, a {st}-pip stop and $1 per pip, that is {fl(750/st)} lots.'),
P('<b>What each risk level did</b> on a 150k account with a 6% target, 10% maximum loss, 5% daily loss, 40% best-day rule and 90 days:'),
table([['Risk a trade','2R win','5R win','Challenge, 2R style: pass / fail','Challenge, 5R style: pass / fail','Funded year, 5R style: hit the loss limit','Funded year, 5R style: usual result']]+[[f'{usd(150000*r/100)} ({r:g}%)',usd(300000*r/100),usd(750000*r/100)]+[f"{p(pr[f'{q}|{r}'][0])} / {p(pr[f'{q}|{r}'][1])}" for q in('2R','5R')]+[p(pr[f'5R|{r}'][4]),f"{pr[f'5R|{r}'][5]:+.0f}%"] for r in(.33,.5,.75,1.0,1.25)],[28,18,20,27,27,27,24]),
cp('Every possible start date since 2008, with real-life costs. Pass: one stage done within 90 days. Fail: the loss limit was hit. In all other cases the 90 days ran out.'),
lst([f'<b>Small risk is safe but slow.</b> The strategy gives about 17 trades in 90 days. At about $500 a trade, the 2R style passed a stage only {p(pr["2R|0.33"][0])} of the time.',f'<b>More risk passes more often and also fails more often.</b> At 1% in the 2R style, {p(pr["2R|1.0"][0])} passed one stage and {p(pr["2R|1.0"][2])} passed both stages in a row.','<b>The 5R style suits a challenge less.</b> One 5R day is often too large a part of the profit for the 40% rule, so more risk does not help.','<b>These odds need the edge to continue.</b> If it fades, a higher risk only loses faster.'],False),
P('<b>The plan by phase</b>'),
table([['Phase','Style','Risk a trade','Why'],['<b>Demo</b>','The one you will use later','Same % as later','Learn the routine. At least 20 trades, and 60 to judge it'],['<b>Challenge</b>','2R','1% ($1,500)',f'{p(pr["2R|1.0"][0])} pass and {p(pr["2R|1.0"][1])} fail. At 1.25% it is {p(pr["2R|1.25"][0])} and {p(pr["2R|1.25"][1])}'],['<b>Funded</b>','5R','0.5% ($750)',f'{p(pr["5R|0.5"][4])} of past years hit the loss limit. The usual year made {pr["5R|0.5"][5]:+.0f}%']],[24,40,32,70])]
S+=sec('8. Bad patches and your rules')+[
P('<b>What a normal bad patch looks like</b>'),
table([['','5R style: usual','1 in 10','Worst','2R style: usual','1 in 10','Worst']]+[['Losses in a row, per 60 trades']+[f'{v:.0f}' for v in k5['streak60']]+[f'{v:.0f}' for v in k2['streak60']],['Deepest drop within a year']+[f'{v:.0f}R' for v in k5['dd12']]+[f'{v:.0f}R' for v in k2['dd12']],['Result of a year',R(k5['ret12'][2]),R(k5['ret12'][1]),R(k5['ret12'][0]),R(k2['ret12'][2]),R(k2['ret12'][1]),R(k2['ret12'][0])]],[42,24,18,18,24,18,18]),
cp(f'With real-life costs. "1 in 10" means it was this bad or worse one time in ten. Over all 22 years the deepest drop was {k5["dd"]:.0f}R in the 5R style and {k2["dd"]:.0f}R in the 2R style. Without the delay, the longest losing run was {A["streak"]}. {p(k5["up12"])} of 12-month periods made money in the 5R style, and {p(k2["up12"])} in the 2R style.'),
P('<b>The same in money, on a 150k account</b>'),
table([['Risk a trade','1R','Losses in a row that end the account','Usual deepest drop in a year, 5R style','Usual deepest drop in a year, 2R style']]+[[f'{r:g}%',usd(1500*r),str(math.ceil(10/(r*1.02))),usd(round(1500*r*k5['dd12'][0]/100)*100),usd(round(1500*r*k2['dd12'][0]/100)*100)] for r in(.33,.5,.75,1.0)],[26,24,38,39,39]),
cp('The account ends at $15,000 below its start. The longest losing run of the 2R style in 22 years was 10. At 1% risk, that run alone would end a new account.'),
P('<b>Your rules</b>'),
lst(['<b>Same risk on every trade.</b> Never raise it to win back a loss.','<b>Leave the trade alone.</b> The stop never moves further away, and winners are not closed early.',f'<b>Two trades a day at most,</b> and never lose more than 2% in one day, London trades included. The daily limit is 5%.',f'<b>Down 10R from your best total:</b> cut the risk in half until you are back there. At 0.75% risk this cut the funded years that hit the loss limit from {hf["5R|0.75"][0]:.1f}% to {hf["5R|0.75"][3]:.1f}%. The usual year fell from {hf["5R|0.75"][1]:+.0f}% to {hf["5R|0.75"][4]:+.0f}%.','<b>Down 25R in the 5R style, or 20R in the 2R style:</b> stop and review. No 12 months in the test were that bad.','<b>Count in R, not in dollars.</b> A good month is following every rule, not making money.']),
P('<b>How to review:</b> compare your trades with the record that script 7 shows for the same dates. If script 7 lost too, it is a bad patch. If only you lost, look at your fills, your lots and the trades you skipped.')]
S+=sec('9. Step by step')+[P('<b>Set up once</b>'),
lst(['Open a US100 or NAS100 5-minute chart in TradingView that trades around the clock, and add script 7.','Open its settings and fill in this table:']),
table([['Setting in script 7','Challenge','Funded'],['Take profit','Challenge: all out at 2R','5R target: all or nothing'],['Account size','150000 (it starts at 5000)','150000 (it starts at 5000)'],['Risk % per trade','1','0.5'],['Value of 1 point for 1 lot','See your symbol details in cTrader','See your symbol details in cTrader']],[50,58,58]),sp(6),
ListFlowable([ListItem(P(x,PS('li',parent=b,spaceAfter=4)),leftIndent=18) for x in('Create one alert on the script with the condition "Any alert() function call".','Do the pip check from section 1 on a demo account.')],bulletType='1',start=3,bulletFontName='FB',bulletFontSize=11,leftIndent=18,bulletColor=blue),
P('<b>Every trading day</b>'),
table([['New York','Algeria, winter','Algeria, summer','What you do'],['09:15','15:15','14:15','Check the calendar. US holiday, CPI, PPI or retail sales today: no trade'],['09:35','15:35','14:35','Be at the chart with cTrader open'],['09:40 to 10:30','15:40 to 16:30','14:40 to 15:30','Act only on an alert: market order with the lots shown, then stop and target in pips from your fill'],['After the fill','','','Check that the stop and target are in place. Then leave the trade alone'],['10:30','16:30','15:30','No alert? You are done for today'],['15:55','21:55','20:55','Close what is still open'],['Evening','','','Write down the time, side, stop, result in R, and whether you followed the rules']],[28,28,30,80]),sp(6),
P('<b>An alert looks like this:</b> SHORT NOW near 25122.6 | SL 141.1 pts | 0.17 lots, TP 705.3 pts'),
P('<b>Mistakes that kill the edge</b>'),
lst(['Skipping trades after a few losses. The best 5% of trades made 74% of the 5R profit, and you cannot know which ones they are.','Putting a limit order at the old price instead of entering at market.','Copying the price levels from the chart instead of the distances from your fill.','Trading a chart that only shows cash hours, or changing the settings after a bad week.'],False)]
hh=D['hits'][:-3];g2=[f'{q[0]}|{q[1]}|{q[2]}|{5*q[3]:.0f} pips'.split('|') for q in hh];hl=(len(g2)+1)//2
S+=sec('10. Check it on your chart')+[
P('These are the last 12 trades on your own price data, up to 30 November 2026. If script 7 shows the same trades on your chart, it works on your TradingView. Small differences in the stop are normal.'),
table([['Date (2026)','New York','Algeria','Side','Stop','2R style','5R style']]+[[q[0],q[1],alg(q[1],6 if 'Nov' in q[0] else 5),q[2],f'{q[3]:.0f} pips',f'{q[4]:+.1f}R',f'{q[5]:+.1f}R'] for q in D['recent']],[30,22,22,20,24,24,24]),
cp('Before costs. A winner below the target was closed at 15:55 New York.'),
P('<b>Earlier full 5R winners since January 2025</b>'),
table([['Date','New York','Side','Reward','Date','New York','Side','Reward']]+[g2[i]+(g2[i+hl] if i+hl<len(g2) else ['']*4) for i in range(hl)],[33,19,13,20,33,19,13,20]),
Mark('What could go wrong, and what comes next'),P('What could go wrong, and what comes next',h),
lst(['<b>Any edge can fade.</b> The 5R style lost money in 2 of the 22 years.','<b>Bad fills can kill it.</b> At the worst price of the first minute, almost no profit was left.','<b>Live is usually worse than a test.</b> So the risk plan uses the real-life numbers.'],False),
P('<b>Next:</b> trade it on demo for 60 trades without changes, about 10 months. In the 5R style, 14 to 28 wins fits the test. In the 2R style, 18 to 33 does.'),disc]
build('/home/claude/pack/NY_AM_Report.pdf',S,'NY AM Report')

