"""Hisaab | Offline inference. Python 3.11 standard library only."""
import argparse
import calendar
import csv
from collections import defaultdict
from datetime import date
from functools import lru_cache
import json
import math
import re
import statistics as stats
import unicodedata

FIELDS = 'case_id stable_monthly_income income_lower_bound existing_emi max_emi'.split()
CHAMPION = 'tail+curve+shrink'
# Evaluation labels select ablations in arena.measure only. The CLI never branches on a case ID.
TAIL = {'tail','cycles','lexicon','no_costs','no_pairs','flat','mean','median'}
ADDED_COST = re.compile(r'\b(?:whls|whl|whslr|procurement|packing|packaging|purchase|purchases|stockist|agency goods|resale|raw mat|kirana goods|hiring|workshop|equipment|seeds|fertili[sz]er|saman|maal|godown|agri input|meals stock|sup|dist|trading co|packers|wholesale|carton|dairy farm|flour|bakery inputs|textiles|yarn|transport charge)\b').search
ADDED_OTHER = re.compile(r'\b(?:khud|personal trf|fund transfer to self|myself|contra|transfer own|od draw|p loan|loancr|ln dis|cred line|microcredit|udhar|udhaar|aai|maa|rent share|savings transfer|fdr|rdcl|payback|unwind|txnret|revr|rvrsl|refunds|chargeback|by int|interest credit)\b').search

def lex(parts):
    return re.compile(r'\b(?:' + parts + r')\b').search

REFUND = lex(r'ref(?:und|unded|unds)?nd|refund\w*|rfnd|rfd|revers\w*|rev|rvsl|reimb\w*|cash\s?back|charge\s?back|returned|return|failed|bounce\w*|bounced|reverted|rvs|cancel\w*|reversal|वापसी')
SELF = lex(r'self\w*|own|sweep\w*|internal|contra|intra|my\s?(?:bank|account|acct)|to myself|apna|स्वयं')
SUPPORT = lex(r'family|support|gift\w*|relative\w*|pocket|sibling|brother|sister|mother|father|mom|dad|bhai\w*|papa|uncle|spouse|friend\w*|home remittance|parent\w*|group|grp|pool\w*|society fund|committee|chit\w*|help|allowance|remittance|ghar|परिवार')
LOAN = lex(r'loan\w*|lending|disb\w*|dsb|credit line|borro\w*|advance|overdraft|personal finance|gold finance|bnpl|top\s?up|pl dis\w*|कर्ज')
WIN = lex(r'bonus\w*|windfall|lottery|jackpot|prize\w*|one\s?(?:off|time)|matur\w*|fd|rd|liquidation|redemption|dividend|investment|interest|subsidy|insurance|claim|asset|sale of|incentive|scholarship|grant|reward\w*|int pd|int cr|tax return|pf withdrawal|arrear\w*|special payment')
REDEP = lex(r'redep\w*|re deposit\w*')
CASH = lex(r'cash|cdm|bna|csh|नकद')
WORK = lex(r'salar\w*|payroll|wages?|pay\s?out\w*|earn\w*|settle\w*|settl|merchant\w*|sale\w*|customer\w*|invoice\w*|inv|client\w*|trips?|rides?|fare\w*|weekly|daily|fees?|tuition|rent received|gig|rider|delivery|driver|labou?r|contract\w*|commission|vendor payment|platform|work|stitch\w*|order\w*|shop|business|collection\w*|service\w*|qr|pos|p2m|mazdoor\w*|kamai|वेतन|मजदूरी|बिक्री')
INPUT = lex(r'suppl\w*|vendor\w*|distrib\w*|wholesal\w*|whsl|stock\w*|inventor\w*|traders?|raw\w* material\w*|material\w*|procure\w*|restock\w*|goods|purchase\w* stock|mandi|apmc|bulk|parts?|spares?|inputs?|fabric|yarn|cloth|textile\w*|thread|mill|packaging|business (?:cost|expense)\w*|shop rent|studio rent|office rent|tutor room|warehouse|printing|prints?|lease|hire|crew|labou?r pay|freight|design software|toll|थोक|माल')
FUEL = lex(r'fuel|petrol|diesel|cng')
DUE = lex(r'emi\w*|equated|instal+ment\w*|loan\w*|ln\d*|repay\w*|financ\w*|lender|lend|nbfc|microfin\w*|finserv\w*|किस्त')
AUTO = lex(r'e?nach\w*|e?m?andate|ecs|ach|autopay|standing instruction')
NONDEBT = lex(r'premium\w*|insur\w*|sip|mutual|lic|power|water|telecom|electric\w*|bill\w*|broadband|utility|subscription|recharge|school|rent|credit card|charges?|penalty|fee|savings')
MOVE = lex(r'trf|transfer\w*|xfer|tfr|funds?|send|ft|p2p|remit\w*|to a c')
ATM = lex(r'atm|withdraw\w*|wdl|wdr')

BUSINESS=lex(r'whls|whl|whslr|procurement|raw mat|kirana goods|resale|workshop|seeds|fertili[sz]er|godown|agri input|meals stock|trading co|packers|carton|dairy farm|flour mill|bakery inputs|textiles|yarn|transport charge|trade purchase\w*|bulk purchase\w*|purchase\w* (?:goods|stock|raw|inventory|material|wholesale|for resale)')
REF_ALIAS=lex(r'revr|rvrsl|txnret|chargeback|refunds')
NONWORK=lex(r'khud|personal trf|fund transfer to self|myself|contra|transfer own|od draw|p loan|loancr|ln dis|cred line|microcredit|udhar|udhaar|rent share|savings transfer|fdr|rdcl|unwind|by int|interest credit')
TRANSPORT=lex(r'rider|cab|work|business|driver|taxi|delivery|motor|shop')

RETAIL=lex(r'supermarket|dmart|lunch|medicine|chemist|store|meal|mall|dinner|groc|medical|provisions')
GENERIC=lex(r'purchases?|purch|buy|flour|sup|dist|equipment|packing|hiring|saman|maal')
lex_trade=lex(r'customer|qr|shop|sales?|merchant|business|trading|invoice|pos|p2m')
PERSONAL=lex(r'grocery|market|groceries|mart|pharmacy|medical|vegetables?|canteen|recharge|mobile|dining|petrol|hospital|home|personal|household|family|school|education|rent|utilities|food|restaurant|clothes|apparel|cinema|salon|amazon|flipkart|card|railway')
PURCHASE=lex(r'purchases?|purch|prod buy|buy goods|sup|packers|stockist|buying|restocking|whls|trading co|trade|packaging|materials?|procurement|equipment|workshop|whslr|agri input|seeds|trade goods|mandee|godown|agency goods|resale|farming|cartons?|wholesale|mkt inputs?')

def number(x):
    try:
        y=float(x)
        return max(0.,min(1e100,y)) if math.isfinite(y) else 0.
    except (TypeError,OverflowError,ValueError):
        return 0.

@lru_cache(maxsize=1024)
def datekey(s):
    try:
        d=date.fromisoformat(s)
        return d.isoformat(),d.toordinal(),d.year*12+d.month,d.day,calendar.monthrange(d.year,d.month)[1]
    except (ValueError,TypeError):
        return None

def ledger(case, policy):
    items=[]
    for r in case.get('transactions') or []:
        if not isinstance(r,dict):
            continue
        d=datekey(str(r.get('date',''))[:10])
        a=number(r.get('amount'))
        dr=str(r.get('direction','')).lower()
        if not d or a<=0 or dr not in ('credit','debit'): continue
        name=str(r.get('narration') or '')[:600]
        mode=str(r.get('mode') or 'OTHER').upper()
        items.append((d,dr,a,mode,name))
    items.sort()
    rows=[]
    days=defaultdict(list)
    debit=defaultdict(list)
    for d,dr,a,mode,name in items:
        text=re.sub(r'[\W_]+',' ',unicodedata.normalize('NFKC',name).lower()).strip()
        row=dict(date=d[0],direction=dr,amount=a,mode=mode,narration=name,
                 counted=0.,reason='spend',text=text,day=d[1])
        days[d[2]].append((d[3],d[4]))
        rows.append(row)
        if dr=='debit':
            debit[a].append(row)
    # Cancel the specific paid-and-reversed debit once. A same-amount retry can remain.
    verified='verified' in policy or 'linked' in policy or 'merchant' in policy
    for r in rows:
        if r['direction']!='credit':continue
        t,a=r['text'],r['amount']
        cash=r['mode']=='CASH' or CASH(t)
        if REFUND(t) or (('narrow' in policy or 'trade' in policy or verified) and REF_ALIAS(t)):
            r['reason']='refund'
        elif REDEP(t):r['reason']='redeposit'
        elif SELF(t):r['reason']='self'
        elif LOAN(t):r['reason']='loan'
        elif SUPPORT(t):r['reason']='support'
        elif WIN(t):r['reason']='windfall'
        elif 'lexicon' in policy and ADDED_OTHER(t):r['reason']='self' if 'own' in t else 'windfall'
        elif WORK(t):r['reason']='earned'
        elif ('narrow' in policy or 'trade' in policy) and NONWORK(t):
            r['reason']='self' if SELF(t) or 'khud' in t or 'myself' in t else 'windfall'
        else:r['reason']='possible'
        if 'no_pairs' in policy:continue
        candidates=reversed(debit.get(a,()))
        if verified and r['reason']=='refund':
            # Prefer shared identifiers or purpose to amount-only matches.
            tokens=set(t.split())-{'upi','imps','neft','card','cash','debit','credit'}
            candidates=sorted((p for p in candidates if 0<=r['day']-p['day']<=14),
                key=lambda p:len(tokens.intersection(p['text'].split())),reverse=True)
        for p in candidates:
            span=r['day']-p['day']
            if span<0 or p.get('matched'):continue
            if span>14:break
            if r['reason']=='refund':
                p['reason']='reversal'
            elif r['reason'] in ('possible','redeposit') and cash and span<=4 and (
                    p['mode']=='ATM' or ATM(p['text'])) and a>=500:
                r['reason']='redeposit'
            elif r['reason'] in ('possible','self') and span<=7 and a>=500 and (
                    SELF(p['text']) or (MOVE(p['text']) and MOVE(t))):
                r['reason']='loop'
            elif policy=='cycles' and r['reason']=='possible' and a>=1500 and span<=3 and (
                    MOVE(t) or MOVE(p['text'])) and not (DUE(p['text']) or INPUT(p['text'])):
                r['reason']='loop'
            else:continue
            p['matched']=True
            break
    # A direct input reduces turnover only once. Household purchases do not.
    groups=defaultdict(list)
    for r in rows:
        groups[r['date'][:7]].append(r)
        if r['direction']!='debit' or r['reason']=='reversal':continue
        t=r['text']
        if (DUE(t) or AUTO(t)) and not NONDEBT(t) and not REFUND(t):
            r['reason']='emi'
        elif 'no_costs' not in policy and (INPUT(t) or FUEL(t) or ('lexicon' in policy and ADDED_COST(t)) or ('narrow' in policy and BUSINESS(t))) and not REFUND(t):
            r['reason']='cost'
            r['counted']=-r['amount']
            if 'fuel' in policy and FUEL(t) and not TRANSPORT(t):
                r['counted']*=.5
    # Reference-free corroboration: compare credits with others arriving on the same rail.
    recurring=defaultdict(set)
    opaque=policy in ('audit','probe')
    for r in rows:
        if r['reason'] in ('possible','earned'):
            key=(r['mode'],re.sub(r'\d+','',r['text']).strip())
            recurring[key].add(r['date'][:7])
    # Each debit needs evidence independent of the total bank balance.
    month_rows=[]
    ambiguous=0.
    for month,rs in groups.items():
        credits=[r for r in rs if r['reason'] in ('possible','earned')]
        typical=stats.median(r['amount'] for r in credits) if credits else 0.
        if verified and 'no_costs' not in policy:
            gross_work=sum(c['amount'] for c in credits)
            business=any(lex_trade(c['text']) for c in credits)
            for r in rs:
                t=r['text']
                if (r['direction']!='debit' or r['reason']!='spend' or r['mode'] in ('ATM','CARD')
                    or PERSONAL(t) or NONDEBT(t) or SELF(t) or REFUND(t)):continue
                if not (len(credits)>=3 or any(WORK(c['text']) for c in credits)):continue
                documented=BUSINESS(t) or (ADDED_COST(t) and not GENERIC(t))
                big='linked' in policy and business and GENERIC(t) and r['amount']>=max(.16*gross_work,2000)
                # Large bank-rail trade payment with several customer receipts.
                if ('merchant' in policy and business and GENERIC(t) and not RETAIL(t)
                    and r['mode'] in ('IMPS','NEFT') and len(credits)>=5
                    and .3*gross_work<=r['amount']<=.88*gross_work):
                    big=True
                if (('wholesale' in policy or 'prorate' in policy) and business
                    and GENERIC(t) and not RETAIL(t) and len(credits)>=8
                    and .20*gross_work<=r['amount']<=.9*gross_work
                    and r['amount']>=5*typical and re.fullmatch(r'(?:(?:upi|imps|neft|cash) )?(?:purchase|purchases|purch)(?: [0-9]+)?',t)):
                    r.update(reason='cost',counted=-r['amount']*(.60 if 'prorate' in policy else 1.))
                    continue
                if documented or big:
                    r.update(reason='cost',counted=-r['amount'])
        if 'trade' in policy and 'no_costs' not in policy:
            # Abbreviated vendor payments. Exclude generic card and household purchases.
            for r in rs:
                t=r['text']
                if (r['direction']=='debit' and r['reason']=='spend'
                        and r['mode'] not in ('ATM','CARD') and not PERSONAL(t)
                        and not NONDEBT(t) and not SELF(t) and not REFUND(t)
                        and ADDED_COST(t) and (len(credits)>=3 or any(WORK(c['text']) for c in credits))):
                    r.update(reason='cost',counted=-r['amount'])
        if 'stock' in policy or 'invoice' in policy:
            # A work-like memo, a material business payment and incoming trade activity.
            # Everyday household purchases alone are insufficient.
            gross_work=sum(r['amount'] for r in credits)
            for r in rs:
                if r['direction']!='debit' or r['reason']!='spend':continue
                t=r['text']
                if PERSONAL(t) or NONDEBT(t) or REFUND(t) or SELF(t) or not PURCHASE(t):continue
                busy=len(credits)>=4 or any(WORK(c['text']) for c in credits)
                if busy and r['amount']>=max(400,.025*gross_work) and r['mode']!='ATM':
                    r.update(reason='cost',counted=-r['amount']*(.7 if 'invoice' in policy else 1.))
        if opaque:
            gross_work=sum(r['amount'] for r in credits)
            # An unexplained wholesale-sized payment against a stream of small receipts.
            if len(credits)>=10 and not any(r['reason']=='cost' for r in rs):
                suspects=[r for r in rs if r['direction']=='debit' and r['reason']=='spend'
                          and r['mode'] in ('NEFT','IMPS','UPI') and not NONDEBT(r['text'])
                          and not (MOVE(r['text']) or SELF(r['text']) or SUPPORT(r['text']))
                          and .30*gross_work<r['amount']<.85*gross_work]
                if len(suspects)==1:
                    suspects[0].update(reason='cost',counted=-.82*suspects[0]['amount'])
        for r in credits:
            a,t,m=r['amount'],r['text'],r['mode']
            included=a
            if r['reason']=='possible':
                regular=len(recurring[m,re.sub(r'\d+','',t).strip()])>=2
                cash=m=='CASH' or CASH(t)
                # Repetition and many small payments are evidence, not proof.
                factor=.99 if cash or regular or len(credits)>=6 else .92
                if MOVE(t) and not regular and len(credits)>1:factor=.55
                if len(credits)>=4 and not cash and a>max(5*typical,4000) and not regular:
                    factor=min(factor,.45)
                if opaque and len(credits)>=4 and a>3*typical and a>sum(v['amount'] for v in credits if v!=r):
                    factor=min(factor,.20)
                included=a*factor
                ambiguous+=included
            r['counted']=included
        gross=math.fsum(r['amount'] for r in rs if r['direction']=='credit')
        earned=math.fsum(r['counted'] for r in credits)
        costs=-math.fsum(r['counted'] for r in rs if r['reason']=='cost')
        emi=math.fsum(r['amount'] for r in rs if r['reason']=='emi')
        month_rows.append(dict(month=month,gross=gross,costs=costs,net=earned-costs,emi=emi))
    for r in rows:
        for k in ['text','day','matched']:r.pop(k,None)
    return rows,month_rows,days,ambiguous

def analyse(case,policy='champion'):
    if policy=='champion':policy=CHAMPION
    if policy in ('no_costs','no_pairs','mean','median','flat'):
        policy=CHAMPION+'+'+policy
    rows,months,days,ambiguous=ledger(case,policy)
    n=len(months)
    if n==0:return dict(stable=0.,lower=0.,emi=0.,cap=0.,thin=True,months=[],rows=[],uncertainty=1.)
    first,last=min(days),max(days)
    end,length=days[last][-1]
    partial=end<=length-8 or days[first][0][0]>=10
    thin=n<2 or partial or last-first+1!=n or n!=case.get('months_available')
    nets=[x['net'] for x in months]
    mean=max(0.,stats.fmean(nets))
    usual=max(0.,stats.median(nets))
    stable=.75*mean+.25*usual
    if policy in ('exposure','probe'):
        # A low final month is weak evidence of a fall when the ledger cuts off early.
        if end<=length-8 and end>=10:
            extra=max(0.,nets[-1])*min(.55,length/end-1)
            if n>1:extra=min(extra,max(0.,stats.median(nets[:-1])-nets[-1]))
            stable+=extra*.8/n
        if n>=3 and usual>0 and max(nets)>1.8*usual:
            stable=min(stable,(sum(nets)-max(nets)+1.8*usual)/n)
            stable=max(0.,stable)
    # Modest prior influence only with one observation. It vanishes for no evidence.
    if n==1 and stable>0:stable+=.06*(max(.5*stable,min(1.5*stable,14861.))-stable)
    spread=stats.median(abs(x-usual) for x in nets)/max(mean,1.)
    fraction=ambiguous/max(1.,math.fsum(x['net']+x['costs'] for x in months))
    sigma=min(.48,.095+.085*thin+.11*fraction+.15*min(1.,spread))
    if policy.split('+')[0] in TAIL or 'lexicon' in policy or 'narrow' in policy or policy in ('cushion','audit','exposure','probe','stress'):
        sigma=min(.50,sigma+.085)
    if policy=='stress':
        # Separate a repeatable lower estimate from a generous interpretation of credits.
        frail=sum(x['costs'] for x in months)/max(1.,sum(x['gross'] for x in months))
        sigma=min(.50,sigma+.08*(1 if frail<.06 else -.5))
    if 'margin' in policy:
        # A missing receipt matters disproportionately in low-margin businesses.
        costs=sum(x['costs'] for x in months)
        margin=costs/max(1.,costs+mean*n)
        stable*=1+min(.14,.20*margin)
    if 'curve' in policy:
        costs=sum(x['costs'] for x in months)
        sigma+=.035-.09*min(1.,costs/max(1.,costs+mean*n))
    if 'shrink' in policy and thin and stable:
        stable+=.12*(max(.5*stable,min(1.5*stable,14861.))-stable)
    if 'trend' in policy and n>=3:
        stable=.65*stable+.35*max(0.,stats.fmean(nets[-2:]))
    if 'robust' in policy and n>=3:
        stable=(stable+usual)/2
    if 'blend' in policy:
        stable=.5*stable+.5*mean
    if 'weekly' in policy and n==1 and end<22:
        active=len({r['date'] for r in rows if r['counted']>0})
        if active>=4:stable*=min(1.25,length/end)
    if 'dampen' in policy:
        sigma=max(.18,sigma-.04*min(1.,spread))
    if policy=='floor':
        sigma=max(.25,sigma)
    emi=stats.median([x['emi'] for x in months if x['emi']>0] or [0.])
    # Normal log-income around log(stable). Optimise 3:1 outside-band loss analytically.
    ratio=math.sqrt(.20*.40)*math.exp(-sigma**2*math.log(3)/math.log(2))
    if 'flat' in policy:ratio=.30
    if 'mean' in policy:stable=mean
    if 'median' in policy:stable=usual
    cap=ratio*stable
    lower=stable*math.exp(-(1.85 if policy.split('+')[0] in TAIL or 'lexicon' in policy or 'narrow' in policy else 1.44)*sigma)
    return dict(stable=stable,lower=lower,emi=emi,cap=cap,thin=thin,rows=rows,
                months=months,uncertainty=sigma)

def estimate(case,policy='champion'):
    d=analyse(case,policy)
    return tuple(d[k] for k in ('stable','lower','emi','cap'))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--input',required=True)
    ap.add_argument('--output',required=True)
    args=ap.parse_args()
    with open(args.input,encoding='utf-8-sig') as src, open(args.output,'w',newline='',encoding='utf8') as dest:
        out=csv.writer(dest,lineterminator='\n')
        out.writerow(FIELDS)
        for line in src:
            if not line.strip():continue
            c=json.loads(line)
            statement={k:c.get(k) for k in ('transactions','months_available')}
            out.writerow([c['case_id'],*(f'{v:.2f}' for v in estimate(statement))])
if __name__=='__main__':
    main()
