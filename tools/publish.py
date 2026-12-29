"""Build two PDFs with searchable text, embedded font subsets and repeatable calculations."""
from pathlib import Path
from collections import Counter
import os, csv
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from tools.evidence import get

E,D,V,Z=get('evidence'),get('final'),get('verification'),get('zoo')
r,f=E['example'],E['stress']
M=r['months'][0]
H=D['sealed']
h,w=H['champion']['mean'],H['champion']['worst']
g=E['dev_groups']
K=E['zoo']
A,U=get('triage')['stress'],get('triage')['development']
review=Counter(x['status'] for x in csv.DictReader(Path('report/review.csv').read_text(encoding='utf8').splitlines()))
def money(n,prec=0):
    return f'₹{n:,.{prec}f}'
def result(k):
    return H[k]['mean']['score']
def pct(x):
    return f'{x:.1%}'

fontdir=Path(os.environ.get('HISAAB_FONTS','C:/Windows/Fonts'))
for short,name in [('S','segoeui'),('B','segoeuib'),('G','georgia'),('I','georgiai')]:
    fonts.registerFont(TTFont(short,str(fontdir/(name+'.ttf'))))
ink='#073B3D'
paper='#FCFAF4'
green='#007458'
light='#ADE5CE'
green2='#DDF1E7'
muted='#476263'
rule='#C6D4CE'
gold='#FFC059'
rust='#9D411E'
warm='#F8E9CE'
def box(x,y,width,height,color):
    c.setFillColor(HexColor(color))
    c.rect(x,Y-y-height,width,height,stroke=0,fill=1)
def line(x,y,x2,y2,color=rule,width=.7):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(width)
    c.line(x,Y-y,x2,Y-y2)
def put(x,y,text,size=11,font='S',color=None,align='left',limit=None):
    text=str(text)
    if color is None:color=fg
    width=fonts.stringWidth(text,font,size)
    if limit and width>limit+.02:print('WIDE',page,text[:40],round(width-limit,1))
    if align=='right':x-=width
    if align=='center':x-=width/2
    if x<-.01 or x+width>X+.01 or y>Y-1:raise ValueError((page,text,x,y,width))
    c.setFillColor(HexColor(color))
    c.setFont(font,size)
    c.drawString(x,Y-y,text)
def para(x,y,s,width,size=11,dy=15,font='S',color=None,end=None):
    row=''
    for word in s.split():
        if row and fonts.stringWidth(row+' '+word,font,size)>width:
            put(x,y,row,size,font,color,limit=width)
            y+=dy
            row=''
        row+=(' ' if row else '')+word
    put(x,y,row,size,font,color,limit=width)
    if end and y>end:print('TALL',page,round(y-end,1),s[:70])
    return y
def start(file,size):
    global c,X,Y
    X,Y=size
    c=canvas.Canvas('report/'+file+'.pdf',pagesize=size,invariant=1,pageCompression=1)
    c.setTitle('Hisaab | '+('Paycheque Finder' if file=='deck' else 'Decision memo'))
    c.setAuthor('Team Zeta | TB-003')
    c.setCreator('Hisaab / tools.publish')
def mark(x,y,s):
    for points,fill in [([(0,2),(7,4.5),(7,14),(0,11)],fg),([(8.5,4.5),(15.5,2),(15.5,11),(8.5,14)],fg),
                        ([(0,0),(7.75,2.5),(15.5,0),(15.5,1.15),(7.75,3.65),(0,1.15)],gold if dark else green)]:
        path=c.beginPath()
        for j,(a,b) in enumerate(points):
            (path.lineTo if j else path.moveTo)(x+a*s,Y-y-b*s)
        path.close()
        c.setFillColor(HexColor(fill))
        c.drawPath(path,fill=1,stroke=0)
def base(i,night=False):
    global page,fg,dark,accent,sub
    page=i
    dark=night
    fg=paper if dark else ink
    sub=light if night else muted
    accent=gold if night else green
    box(0,0,X,Y,ink if night else paper)
def slide(i,topic,night=False):
    base(i,night)
    mark(48,32,1.17)
    put(74,47,'Hisaab',20,'G')
    put(163,46,'/    '+topic.upper(),11,'B',sub)
    put(912,46,'ZETA     ·     TB-003     /     PS-01',11,'B',sub,'right')
    put(912,514,f'{i:02}    /    08',11,'B',sub,'right')
def title(s):
    put(48,118,s,36,'G',limit=867)
def foot(s):
    put(48,514,s,10.7,'S',sub,limit=780)
    c.showPage()
def deck():
    start('deck',(960,540))
    slide(1,'Paycheque Finder',True)
    put(48,128,'MARCH    /    ONE DELIVERY RIDER    /    SYNTHETIC STATEMENT',12,'B',light)
    put(43,231,money(M['gross']),99,'G',gold)
    put(48,287,'came into this account.',40,'G')
    put(48,353,'How much did the rider earn?',31,'I')
    line(48,403,912,403,'#427071')
    para(48,442,'A new-to-credit worker can have regular work and no payslip. One loan deposit can make a month of earnings look much larger than it is.',795,18,25,'S',light,476)
    foot('Build for Billions     /     True Balance × IIT Guwahati                                   Synthetic example     ·     '+r['id'])

    slide(2,'Reading the statement')
    title('Take the gold loan out of the paycheque')
    # Receipt value is partitioned, preserving the dollar length of every component.
    x=48
    for amount,color in [(r['check'][0],'#9FADA8'),(M['costs'],gold),(M['net'],green)]:
        width=864*amount/M['gross']
        box(x,165,width-2,26,color)
        x+=width
    for x,lbl,val,note,co in [(48,'Borrowed',r['check'][0],'Gold loan disbursed on 18 March',muted),
                             (490,'Cost of work',M['costs'],'Bike hire',rust),(676,'Earned',M['net'],'Five work receipts less hire',green)]:
        put(x,229,lbl.upper(),12,'B',co)
        put(x,279,money(val),37,'G',co)
        put(x,309,note,15,'S',muted)
    line(48,354,912,354)
    put(48,400,money(r['naive'],2),31,'B',rust)
    para(48,428,'Starter cap from all credits. It exceeds the contest ceiling for this rider.',360,16,22,end=458)
    put(484,400,money(r['ceiling'],2),31,'B')
    para(484,428,'The contest band is 20–40% of true income. This is the rider’s upper edge.',418,16,22,end=458)
    foot('Source    /    report/proof.csv, '+r['id']+'     ·     Proportional bar shows all credits, split by purpose.')

    slide(3,'Affordability')
    title('One month calls for a smaller commitment')
    put(48,169,'MONTHLY INCOME ESTIMATE  /  S',12,'B',green)
    put(48,224,money(r['stable'],2),43,'G')
    para(48,262,'Average and median net earnings anchor S. One month raises our uncertainty heuristic σ. A bounded survey adjustment nudges S up.',375,16,22,end=314)
    put(48,345,f"σ = {r['uncertainty']:.3f} gives {r['cap']/r['stable']:.2%} of S. At 30%, the cap is {money(.30*r['stable'],2)}.",14,'B',green,limit=414)
    put(48,380,'Conservative estimate',16,'B',muted)
    put(48,423,money(r['lower'],2),29,'G')
    put(48,457,'Total cap = S √0.08 exp(−σ² ln 3 / ln 2)',14,'B',green)
    box(484,147,428,323,ink)
    put(513,187,'MONTHLY PAYMENT BUDGET',12,'B',light)
    for y,lab,num in [(232,'Total cap',r['cap']),(266,'Existing EMI',r['emi'])]:
        put(513,y,lab,17,'S',paper)
        put(882,y,money(num,2),19,'B',paper,'right')
    line(513,289,882,289,'#427071')
    put(513,323,'Room for a new EMI',17,'S',paper)
    put(511,382,money(r['room'],2),44,'G',gold)
    para(513,417,'A reviewer still needs to check essential expenses and debts paid elsewhere.',365,15,20,'S',light,447)
    foot('The contest penalises a high cap three times as heavily as a low one. More uncertainty reduces the proposed cap.')

    slide(4,'One transaction to verify',True)
    title('Which deposit could change the decision?')
    put(48,161,'Change one description, preserve the amount and date, then run the same estimator again.',17,'S',light)
    for x,lbl,startval,endval,question,detail in [
        (48,'RIDER   /   DOCUMENTED GOLD LOAN',r['cap'],r['check'][3],f"What if the {money(r['check'][0])} were work pay?",'The disbursement text supports exclusion. Counting it as income would put this rider above the band.'),
        (505,'STRESS-R1   /   UNMARKED CASH',f['cap'],f['check'][3],f"What if one {money(f['check'][0])} deposit were excluded?",f"Two cash loans look like work. Removing one brings the cap below the {money(f['ceiling'])} ceiling and inside the band. The other loan still counts as earnings. Verify both.")]:
        line(x,202,x+404,202,'#508080')
        put(x,232,lbl,11.5,'B',light)
        put(x,276,money(startval,2)+'   →   '+money(endval,2),25,'B',gold,limit=405)
        put(x,308,question,16,'B',paper,limit=410)
        para(x,351,detail,395,16,22,'S',paper,432)
    put(48,471,'Open the offline view and turn on Audit to see the evidence in English or Hindi.',15,'S',light)
    foot('Total monthly caps before and after one hypothetical edit. Stress-R1 is a development example outside our 100 cases.')

    slide(5,'Review workload')
    title('A warning can also burden a cash worker')
    para(48,169,'Before seeing any answer, the screen asks about unexplained deposits when their counted value reaches a quarter of all credits.',844,17,24,end=204)
    for x,txt,number,desc,co in [(48,'TARGETED STRESS TESTS',f"{A['over_flagged']} of {A['over']}",'excessive caps carried a warning. The test includes cash borrowing. It also includes missed business expenses that this prompt cannot detect.',green),
                                 (495,'DEVELOPMENT STATEMENTS',f"{U['flagged']} of {U['n']}",'would prompt a question. None exceeded the upper limit. Requiring documents on every alert would create a serious access barrier.',rust)]:
        line(x,234,x+409,234)
        put(x,265,txt,12,'B',muted)
        put(x,328,number,45,'G',co)
        para(x,365,desc,407,16,22,end=431)
    put(48,472,'Use the prompt to invite a correction. Never use it alone to refuse credit.',17,'B',green)
    foot('Post-freeze check    /    tools/triage.py    /    Synthetic data only. This warning leaves the competition predictions unchanged.')

    slide(6,'Evaluation')
    title('The weakest generator changes the story')
    put(48,162,'SYNTHETIC HOLDOUTS     /     SCORE OUT OF 100',12,'B',green)
    for j,key in enumerate(['A1','A2','B1','B2']):
        y=210+54*j
        score=H['champion'][key]['score']
        put(48,y,key,17,'B')
        box(97,y-15,363,15,'#E0E8E3')
        box(97,y-15,363*score/100,15,rust if key=='A1' else green)
        put(527,y,f'{score:.2f}',17,'B',rust if key=='A1' else ink,'right')
    line(565,163,565,390)
    put(602,185,'HELD-OUT MEAN',12,'B',green)
    put(599,248,f"{h['score']:.2f}",54,'G')
    put(602,282,f"Starter {result('base'):.2f}    /    Flat 30% cap {result('flat'):.2f}",16,'S',muted)
    para(602,333,f"On A1, {pct(w['over'])} of caps were too high. That cost {w['over_pts']:.0f} raw points. A1 coverage was {pct(w['coverage'])} vs the 90% target and {h['coverage']:.2%} overall.",311,16,23,end=394)
    box(48,415,864,57,green2)
    para(65,440,f"The adaptive cap cut over-lending from {pct(H['flat']['mean']['over'])} to {pct(h['over'])} versus a flat cap. Under-lending rose from {pct(H['flat']['mean']['under'])} to {pct(h['under'])}.",826,15,20,'B',ink,463)
    foot('1,200 fresh synthetic cases from four simulator families used in tuning. Coverage means the lower estimate is at or below true income.')

    slide(7,'Case design')
    title('What does a difficult, fair test look like?')
    put(48,164,'OFFER MISSES ACROSS FIVE COMPARISON METHODS',12,'B',green)
    for j,(label,val,color) in enumerate([('Random draws',K['controls'],muted),('Selected cases',K['selected'],green)]):
        y=220+72*j
        put(48,y,label,15,'B')
        box(179,y-17,353,18,'#E0E8E3')
        box(179,y-17,353*val,18,color)
        put(543,y,f'{val:.1%}',17,'B',color)
    line(633,162,633,347)
    put(668,214,f"{Z['pool_size']:,}",39,'G',green)
    para(668,247,'candidates across ten trades and ten situations. We kept one per combination.',239,16,22,end=320)
    para(48,350,'A miss is a cap outside the contest band. Selection targets these same methods, so the difference describes this pool alone.',541,15,21,'S',muted,396)
    line(48,414,912,414)
    para(48,443,f"Every answer points to statement rows. An independent reconstruction flagged {review['review']} interpretations for review, including grocery spending that might be a business expense.",856,16,21,'S',ink,473)
    foot('Source    /    report/zoo.json and report/review.csv     ·     500 random draws of 100. No competing entries used.')

    slide(8,'Proposed pilot',True)
    title('Start with a review, before any loan offer')
    put(48,190,'ACCESS RISK ON DEVELOPMENT DATA',12,'B',light)
    put(45,260,pct(g['cash30']['under'])+'  vs  '+pct(g['other']['under']),47,'G',gold)
    para(48,305,f"Under-lending for accounts with at least 30% cash by credit value ({round(g['cash30']['under']*g['cash30']['n'])} of {g['cash30']['n']}) versus others ({round(g['other']['under']*g['other']['n'])} of {g['other']['n']}). Trade mix may explain part of the gap.",364,16.5,23,'S',paper,408)
    for y,head,body in [(184,'Run in shadow','Compare with human reviews on consented histories. Keep credit decisions unchanged.'),
                        (286,'Ask about the deposit','A credit officer reviews disputes in Hindi or English and verifies other debt and essentials.'),
                        (388,'Stop on unequal harm','Pause if group coverage falls below 90% or an access gap remains unexplained.')]:
        put(468,y,head,19,'B',gold)
        para(468,y+27,body,433,16,21,'S',paper,y+76)
    foot(f"Proposed controls only. Synthetic development groups of {g['cash30']['n']} and {g['other']['n']} accounts. No demographic fairness or regulatory claim.")
    c.save()

def memohead(num,topic):
    base(num)
    mark(37,29,.9)
    put(57,41,'Hisaab',15,'G')
    put(139,41,topic.upper(),9,'B',green)
    put(575,41,'TEAM ZETA      /      TB-003      /      PS-01',8.7,'B',muted,'right')
    line(37,55,575,55)
def mfoot(text):
    line(37,795,575,795)
    put(37,813,text,8.6,'S',muted,limit=488)
    put(575,813,f'{page}  /  2',8.5,'B',muted,'right')
    c.showPage()
def body(y,text,end):
    return para(37,y,text,538,10.9,14.6,'S',ink,end)
def head(y,text):
    put(37,y,text,15,'B',green,limit=538)
def memo():
    start('memo',(612,842))
    memohead(1,'Decision memo')
    put(37,98,'When borrowed money looks like pay',26,'G')
    body(126,'A delivery rider has no payslip. A lender who trusts the bank’s credit total can count a gold loan as wages. Discarding all cash instead removes a genuine delivery payment. We estimate work income first, then make the cost of uncertainty explicit.',161)
    box(37,177,538,91,ink)
    for x,t,n in [(51,'Bank credits',M['gross']),(183,'Gold loan',r['check'][0]),(309,'Bike hire',M['costs']),(438,'Net earnings',M['net'])]:
        put(x,200,t,10,'B',light)
        put(x,229,money(n),20,'G',gold if x==438 else paper)
    for x,s in [(161,'−'),(286,'−'),(413,'=')]:put(x,228,s,15,'B',paper)
    put(51,253,f"Synthetic March statement    /    {r['id']}    /    Five work receipts total {money(M['net']+M['costs'])}.",9.4,'S',paper)
    head(299,'What counts as income')
    body(321,'Count wages, daily customer payments, weekly settlements and cash receipts linked to work. Discount ambiguous credits using repetition, size and mode. Exclude loan draws, family support, own transfers, windfalls and refunds. Match returned cash and reversals to earlier debits by amount and timing. Subtract business inputs such as stock and hire. Household spending affects affordability separately. Estimate existing EMI from the median positive monthly total of identified instalments.',392)
    head(422,'What one month cannot tell us')
    body(444,'Start with 75% of mean and 25% of median monthly net earnings. This keeps genuine peaks but limits their influence. One month gets a 6% pull toward a clipped ₹14,861 survey anchor. Thin histories get a further 12% pull. The anchor is gross self-employment income, so its influence is bounded. Gaps and early cutoffs widen uncertainty. A quiet end to March cannot tell us if work stopped. Ask for another period before relying on it.',511)
    head(539,'Why this payment limit')
    body(561,'We interpret the CSV cap as a total EMI budget because the checker compares it directly with income. Over-lending costs three times as much as under-lending. With normal errors in log income, choose the cap minimising expected loss outside the 20–40% band. Heuristic spread σ rises with weak history, unclear credits and volatility, with an adjustment for visible costs. This brings down the cap when evidence is weak. The separate lower estimate checks how often caution is justified.',627)
    box(37,641,538,36,green2)
    put(51,664,'Income S     /     Lower = S exp(−1.85σ)     /     Total cap = S √0.08 exp(−σ² ln 3 / ln 2)',11.2,'B',green,limit=514)
    body(702,f"Here S is {money(r['stable'],2)}, the lower estimate is {money(r['lower'],2)} and the cap is {money(r['cap'],2)}. After {money(r['emi'])} already due, {money(r['room'],2)} remains. The starter suggests {money(r['naive'],2)}. Treating just the gold loan as work would lift our cap to {money(r['check'][3],2)}. This change gives the reviewer a reason to check its source. Neither cap clears a loan without checking other debt and living costs.",770)
    mfoot('Method and derivation in ASSUMPTIONS.md   /   MoSPI PLFS 2025, Statement 13   /   Synthetic ledger in report/proof.csv')

    memohead(2,'Evidence and limits')
    put(37,96,'Where the estimate breaks down',25,'G')
    body(123,'Each generator supplied three synthetic files of 100 cases. The solver author saw development sources D1 and D2 and only aggregate scores for A and B. Final seeds were new. Repeated trials used the same families. These results cannot predict organiser scores or repayment.',161)
    box(37,175,538,22,ink)
    xs=[44,181,248,318,398,478,568]
    for j,(x,txt) in enumerate(zip(xs,['Source','Score','Over','Under','Covered','MAPE','EMI MAE'])):
        put(x,190,txt,9.6,'B',paper,'left' if j==0 else 'right')
    rows=[('D1  ·  markets','dev','D1'),('D2  ·  contracts','dev','D2')]+[(k+'  ·  held out','sealed',k) for k in ('A1','A2','B1','B2')]+[('Held-out mean','sealed','mean')]
    for i,(name,s,k) in enumerate(rows):
        y=212+i*19
        val=D[s]['champion'][k]
        if k in ('mean','A1'):box(37,y-14,538,19,warm if k=='A1' else green2)
        for j,(x,t) in enumerate(zip(xs,[name,f"{val['score']:.2f}"]+[f"{val[a]:.2%}" if a=='coverage' else pct(val[a]) for a in ['over','under','coverage','mape']]+[money(val['emi_mae'])])):
            put(x,y,t,10,'B' if k in ('A1','mean') else 'S',rust if k=='A1' else ink,'left' if j==0 else 'right')
    put(37,350,'MAPE is relative income error. EMI MAE is mean absolute error in existing instalments. Columns use equal source weights.',8.8,'S',muted,limit=538)
    head(379,'Costs matter more than transfer matching')
    body(400,f"The starter scored {result('base'):.2f} on held-out files. Ignoring inputs scored {result('no_costs'):.2f}. A flat 30% cap scored {result('flat'):.2f}, with {pct(H['flat']['mean']['over'])} over and {pct(H['flat']['mean']['under'])} under. Our rule trades access for fewer high caps. Removing amount matching scored {result('no_pairs'):.2f} but raised EMI error by {money(H['no_pairs']['mean']['emi_mae']-h['emi_mae'],2)}. A1 lost {w['over_pts']:.0f} raw points to high caps. Its cause is unknown. Lower estimates averaged {pct(h['bound_ratio'])} of truth. Overall coverage hides A1’s shortfall.",468)
    head(492,'What our own generator makes too easy')
    body(514,f"From {Z['pool_size']:,} candidates we kept one per trade and situation. Five comparison policies missed the band on {pct(K['selected'])} of case–policy pairs versus {pct(K['controls'])} across {Z['control_repeats']} random draws. We selected against those same policies. All five hit the score floor. Our own {V['own']['score']:.0f}/100 reflects shared conventions. We assume all work reaches the account, expenses carry useful text, debts stay constant and opening savings cover deficits. A second reconstruction flagged {review['review']} food-cost or seasonal cases for closer review.",590)
    head(615,'When to stop and ask')
    body(637,f"In Stress-R1, two {money(f['check'][0])} cash loans marked DEP look like work. The cap reaches {money(f['cap'],2)}, above {money(f['ceiling'])}. Ask the borrower where each came from. On development data, accounts with at least 30% cash by credit value had {pct(g['cash30']['under'])} under-lending versus {pct(g['other']['under'])} for the rest. Trade mix may confound that gap. We have no evidence of demographic parity. Offer cash earners an equal chance to correct the ledger.",711)
    para(37,728,'Before any pilot, test in shadow with consent, an audit trail and a human appeal. Confirm age, occupation, income, essential spending and all liabilities. RBI’s consolidated NBFC Credit Facilities Directions, Chapter III, cover credit assessment and consent. The contest band is no legal limit.',538,10,13.6,'S',muted,777)
    mfoot('Sources and links in SOURCES.md   /   NPCI UPI, Aug 2025   /   RBI, Ch III §§8, 13–15   /   report/results.md and review.md')
    c.save()
if __name__=='__main__':
    deck()
    memo()
