"""Independent public counterexamples. Never read a sealed row or label."""
from random import Random
import json
from pathlib import Path

def attacks(seed=9018,n=100):
    rng=Random(seed)
    out=[]
    for i in range(n):
        m=i%6+1
        tx=[]
        net=[]
        for mo in range(1,m+1):
            def add(day,amount,label,rail='UPI'):
                tx.append(dict(date=f'2026-{mo:02}-{day:02}',amount=abs(amount),
                               narration=label,direction='credit' if amount>0 else 'debit',mode=rail))
            daycount=16 if i%5==3 and mo==m else 28
            margins=[]
            if i%5==0:
                # Opaque shop with inventory transfer to an unidentified payee.
                sales=[rng.randint(500,3200) for _ in range(28)]
                for j,a in enumerate(sales):add(j+1,a,'QR SALE')
                cost=round(sum(sales)*.62)
                add(17,-cost,'IMPS/A17','IMPS')
                net.append(sum(sales)-cost)
            elif i%5==1:
                # Payout splits, one bare cash loan. Only the generator knows its origin.
                for j in range(4):add(4+7*j,4100,'weekly wage','IMPS')
                add(6,19500,'DEP','CASH')
                net.append(16400)
            elif i%5==2:
                # Customer sends the same round amount as an unrelated ATM withdrawal.
                for j in range(3):
                    add(j*7+1,-4200,'ATM WDL','ATM')
                    add(j*7+2,4200,'CASH DEPOSIT','CASH')
                add(27,4000,'contract')
                net.append(16600)
            elif i%5==3:
                # Abrupt cutoff with enough rows for the checker. Non-work credit is explicit.
                for j in range(1,daycount+1):add(j,680,'daily fare')
                add(2,8500,'LOAN DISBURSED','NEFT')
                net.append(28*680)
            else:
                # Refund of an input. It should unwind the original expense.
                for j in range(4):add(3+7*j,4000,'weekly rider')
                add(5,-8900,'PARTS SUPPLIER')
                add(13,8900,'REVERSAL PARTS SUPPLIER')
                net.append(16000)
            for j in range(17):add(rng.randint(1,daycount),-rng.randint(60,440),'grocery','CARD')
        out.append(dict(case_id=f'R{i}',months_available=m,transactions=sorted(tx,key=lambda t:t['date']),
                        truth=dict(true_monthly_income=round(sum(net)/m,2),existing_emi=0)))
    return out

NAMES=['blind input','opaque loan','equal cash','abrupt cutoff','input refund']
if __name__=='__main__':
    from .measure import measure
    cases=attacks()
    for i,tag in enumerate(NAMES):
        r=measure(cases[i::5])
        print(tag,*(f"{k}={r[k]:.3f}" for k in ('score','over','under','coverage','mape')))
