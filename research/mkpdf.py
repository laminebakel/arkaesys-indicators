import json
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import *
from reportlab.lib.styles import ParagraphStyle as PS
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
F='/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-'
for n,f in(('F','Regular'),('FB','SemiBold'),('FI','Italic')): pdfmetrics.registerFont(TTFont(n,F+f+'.ttf'))
pdfmetrics.registerFontFamily('F',normal='F',bold='FB',italic='FI',boldItalic='FB')
J=json.load(open('/tmp/real/numbers.json'));H,B,A=J['high'],J['bal'],J['all']
ink=colors.HexColor('#1b2333');blue=colors.HexColor('#1f5fae');soft=colors.HexColor('#f3f5f9');rule=colors.HexColor('#cfd6e2')
b=PS('b',fontName='F',fontSize=11,leading=15,textColor=ink,spaceAfter=6);h=PS('h',parent=b,fontName='FB',fontSize=16,leading=20,textColor=blue,spaceBefore=10,spaceAfter=5,keepWithNext=1)
t=PS('t',parent=b,fontName='FB',fontSize=27,leading=32,spaceAfter=2);st=PS('st',parent=b,textColor=colors.HexColor('#5a6475'),spaceAfter=12);c=PS('c',parent=b,fontSize=10,leading=13.5,spaceAfter=0);ch=PS('ch',parent=c,fontName='FB',textColor=colors.white);cap=PS('cap',parent=b,fontSize=9.5,leading=13,textColor=colors.HexColor('#5a6475'))
import re
P=lambda x,s=b:Paragraph(re.sub(r'(?<![\w-])-(?=\d)','−',x),s)
def table(rows,w,bold=()):
    T=Table([[P(x,ch) for x in rows[0]]]+[[P(('<b>%s</b>'%x) if i in bold else x,c) for x in r] for i,r in enumerate(rows[1:])],colWidths=[x*mm*165.7/sum(w) for x in w],repeatRows=1,hAlign='LEFT')
    T.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),ink),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LINEBELOW',(0,1),(-1,-1),.5,rule),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,soft]),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4.5)]));return T
def box(x):
    T=Table([[P(x,PS('bx',parent=b,spaceAfter=0))]],colWidths=[165.7*mm],hAlign='LEFT');T.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#fff6df')),('LINEBEFORE',(0,0),(0,-1),3,colors.HexColor('#e0a92e')),('LEFTPADDING',(0,0),(-1,-1),10),('RIGHTPADDING',(0,0),(-1,-1),10),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8)]));return T
def lst(xs,num=True): return ListFlowable([ListItem(P(x,PS('li',parent=b,spaceAfter=4)),leftIndent=18) for x in xs],bulletType='1' if num else 'bullet',start=1 if num else '•',bulletFontName='FB' if num else 'F',bulletFontSize=11,leftIndent=18,bulletColor=blue)
R=lambda x:f"{x:+.0f}R";p=lambda x:f"{x:.0f}%";d1=lambda x:f"{x:.0f}R"
S=[P('5R London Hunt',t),P('Strategy guide for Nasdaq 100 on the 5-minute chart. ARKAESYS Indicators, 31 December 2026',st),
P('The strategy in short',h),
P('London often runs the stops above or below the Asia range, then turns. This strategy waits for that sweep, waits for a candle to confirm the turn, and trades the reversal with the stop behind the wick and a target of 5R. It trades Nasdaq only, Tuesday to Thursday, about once a week.'),
P(f'Every trade has the same entry and stop. You choose how to take profit. These are the results over three years, {J["N"]} trades, after costs:'),
table([['Style','Wins','Total','Worst drop','Longest losing run'],['High win rate (default)',p(H['win']),R(H['net']),d1(H['dd']),str(H['streak'])],['Balanced',p(B['win']),R(B['net']),d1(B['dd']),str(B['streak'])],['All or nothing',p(A['win']),R(A['net']),d1(A['dd']),str(A['streak'])]],[56,24,26,28,36],(0,)),Spacer(1,9),
box(f'<b>Read this first.</b> The {p(H["win"])} win rate comes from taking most of the position off early, not from better entries. A coin-flip entry also reaches 0.4R before the stop about 71% of the time. The part that may be a real edge is the runner: {p(J["hit5p"])} of trades reached 5R, against about 17% by chance. The strategy is promising, not proven.'),
P('Three ways to take profit',h),
table([['Style','What you do','Loss','Target 1, then stop','Full winner'],['High win rate','80% off at 0.4R, 20% to 5R','-1R','+0.12R','+1.32R'],['Balanced','70% off at 0.6R, 30% to 5R','-1R','+0.12R','+1.92R'],['All or nothing','100% to 5R','-1R','no target 1','+5R']],[34,56,20,34,26]),Spacer(1,8),
P(f'<b>High win rate</b> is easy to follow and keeps losing runs short, but one full loss cancels about two average wins. <b>All or nothing</b> made about {A["net"]/H["net"]:.0f} times as much, and still about {A["net"]/A["dd"]/(H["net"]/H["dd"]):.0f} times as much for the same worst drop. The price is sitting through up to {A["streak"]} losses in a row.'),
P('Position size and risk',h),
P('Lots = money at risk / (stop in points x value of 1 point for 1 lot). Script 5 does this for you and always rounds down. Check the point value in your broker\'s contract details first. The table shows the money lost in the worst drop of the test. Plan for a drop twice as deep.'),
table([['Risk per trade','High win rate','Balanced','All or nothing']]+[[f'${r}']+[f"${round(r*x['dd']/50)*50:,.0f}" for x in(H,B,A)] for r in(100,250,500)],[40,42,42,42]),
PageBreak(),P('The rules',h),Image('/home/claude/pack/setup.png',width=146*mm,height=146*mm*4.7/8),P('A long setup. A short is the mirror image, after a sweep of the Asia high or the previous-day high.',cap),
lst(['<b>Day:</b> Tuesday, Wednesday or Thursday. Nasdaq 100 only.','<b>Time:</b> the signal must come from 01:30 to 04:30 New York. In Algeria that is 07:30 to 10:30 in winter, and 06:30 to 09:30 while New York is on summer time.','<b>Sweep:</b> after London opens (00:00 New York), price trades beyond the Asia high or low, or the previous-day high or low. A swept low means look for a long. A swept high means look for a short.','<b>CISD:</b> a candle closes back through the open of the candle run that made the extreme.','<b>Size:</b> the move away from the wick is bigger than 10% of the 5-day average daily range (ADR). Smaller moves are skipped.','<b>Entry:</b> at the close of that candle, with a market order as soon as the alert comes.','<b>Stop:</b> 2 ticks beyond the wick, and never less than 5 points. It does not move.','<b>Targets:</b> in the default style, close 80% at 0.4R and let the last 20% run to 5R.','<b>Day end:</b> close what is still open at 16:45 New York.','<b>Limit:</b> at most two trades a day.']),P('Enter fast',h),P('The results in this guide assume you enter as soon as the alert comes. A limit order placed late misses the trades that run and catches the ones that fail.'),table([['How you enter','High win rate','Balanced','All or nothing'],['Market order at once','71% wins, +12R','64% wins, +23R','28% wins, +85R'],['Market order 5 minutes late','53% wins, +9R','48% wins, +22R','27% wins, +71R'],['Limit order 5 minutes late','65% wins, -3R','57% wins, +4R','26% wins, +57R']],[50,38,38,38]),
PageBreak(),P('Test results',h),Image('/home/claude/ICT_5R_hunt_test.png',width=165*mm,height=165*mm*4.6/8),
table([['After costs','Dec 2023 to Nov 2024','Dec 2024 to Nov 2025','Dec 2025 to Nov 2026']]+[[n]+[f"{p(x['winy'][k])} wins, {R(x['y'][k])}" for k in range(3)] for n,x in(('High win rate',H),('Balanced',B),('All or nothing',A))],[35,45,45,45]),Spacer(1,8),
P('<b>How it was tested:</b> 204,727 real five-minute Nasdaq candles. Each trade pays 1.5 points of cost. When one candle touches both the stop and a target, the stop counts first. The setup was chosen on the first two years and then checked on the third.'),
P(f'<b>Higher costs:</b> at 3.5 points per trade the totals become {R(H["c35"])}, {R(B["c35"])} and {R(A["c35"])}. The high win rate style has the least room for bad fills.'),
CondPageBreak(60*mm),P('Why it is not proven yet',h),
lst([f'<b>The total is small in the default style.</b> With {J["N"]} trades, the true value of that {R(H["net"])} could be anywhere from {R(H["lo"])} to {R(H["hi"])}.',f'<b>The win rate moves.</b> It was {p(H["winy"][0])} in the first year, {p(H["winy"][1])} in the second and {p(H["winy"][2])} in the third.','<b>Many ideas were tried:</b> 783 entry variants and 177 filters. The best of so many always looks better than it is.','<b>It did not work elsewhere.</b> Held to 5R, the same rules lost 4R on US500 and 24R on US30.','<b>Higher win rates did not last.</b> Two extra filters won 81% on the first two years, then 70% and 63% on the third. They were left out.','<b>Real trading is slower.</b> Entering 5 minutes late cuts the default style to 53% wins and +9R.'],False),
PageBreak(),P('How to trade it',h),
lst(['Add script 5 to a NAS100 5-minute chart in TradingView. Set your risk and point value.','Create one alert on the script with the condition "Any alert() function call".','When a plan alert comes, open two market orders in cTrader at once: 80% of the lots with TP1, and 20% with TP2. Use the stop, targets and lots from the alert.<br/><font size="9.5" color="#5a6475">Example: LONG 27850.0 | SL 27810.0 | TP1 27866.0 (80%) | TP2 28050.0 | 6.25 lots | 40.0 pts</font>','Skip the trade if price has already reached TP1 or the stop. Never leave a late limit order at the entry.','If a CANCEL alert comes while you are in the trade, keep the trade.','When the day-end alert comes (16:45 New York), close what is still open.','Write the trade down: time, level swept, result in R, and whether you followed the rules.']),
CondPageBreak(70*mm),P('The six indicators',h),
table([['#','Indicator','Question it answers','In this strategy'],['1','Quarterly Clock','When are we?','Shows the London window'],['2','Liquidity Map','Where can price go?','Levels and sweep tags'],['3','MMXM Mapper','Which stage are we in?','Optional context'],['4','CISD and Confluence','Is there a trigger?','Shows CISD candles and SMT'],['5','5R Playbook','What is the plan and the size?','<b>Runs this strategy</b>'],['6','ADR Fuel Gauge','Is there enough range left?','Shows if 5R still fits']],[9,41,55,65]),Spacer(1,6),
P('Script 5 is enough on its own. Add 2 and 4 when you want to see the levels and the triggers.'),
P('The next 60 trades',h),
P(f'Only new trades can prove this. Trade it on demo for 60 trades, about a year, without changes.'),
lst([f'<b>High win rate:</b> expect about {60*H["win"]/100:.0f} wins out of 60. Anything from 36 to 49 fits the test.',f'<b>All or nothing:</b> expect about {60*J["hit5p"]/100:.0f} full 5R winners.','<b>Stop and review</b> if the total drops more than 12R in the high win rate style, or more than 30R in all or nothing.'],False),
P('This guide describes past test results. It is not financial advice, and past results do not promise future ones.',PS('e',parent=cap,spaceBefore=8))]
def foot(cv,doc): cv.setFont('F',9);cv.setFillColor(colors.HexColor('#7a8393'));cv.drawString(20*mm,11*mm,'5R London Hunt');cv.drawRightString(190*mm,11*mm,str(doc.page))
SimpleDocTemplate('/home/claude/pack/ARKAESYS_5R_London_Hunt_Strategy.pdf',pagesize=A4,leftMargin=20*mm,rightMargin=20*mm,topMargin=17*mm,bottomMargin=19*mm,title='5R London Hunt: strategy guide',author='ARKAESYS Indicators').build(S,onFirstPage=foot,onLaterPages=foot)
