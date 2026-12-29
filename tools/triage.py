"""Post-freeze exploratory review check. No model edits, sealed cases or label-driven threshold search."""
from pathlib import Path
from statistics import mean
import json
from arena.dev import GENERATORS
from arena.attacks import attacks
from arena.measure import DEV_SEED
from run import analyse

def review(c):
    result=analyse({k:c[k] for k in ['months_available','transactions']})
    unclear=sum(t['counted'] for t in result['rows'] if t['reason']=='possible')
    gross=sum(m['gross'] for m in result['months'])
    # Same informational trigger as the bilingual view, chosen as a material share.
    flag=unclear>0 and unclear>=.25*gross
    truth=c['truth']['true_monthly_income']
    cap=round(result['cap'],2)
    return dict(flag=flag,high=cap>.4*truth,low=cap<.2*truth,sigma=result['uncertainty'],
                error=abs(round(result['stable'],2)/truth-1))

def summarize(cases):
    rows=[review(c) for c in cases]
    rows.sort(key=lambda r:r['sigma'])
    bins=[]
    for j in range(3):
        group=rows[j*len(rows)//3:(j+1)*len(rows)//3]
        bins.append(dict(n=len(group),spread=mean(r['sigma'] for r in group),mape=mean(r['error'] for r in group)))
    return dict(n=len(rows),flagged=sum(r['flag'] for r in rows),
                over=sum(r['high'] for r in rows),over_flagged=sum(r['high'] and r['flag'] for r in rows),
                under=sum(r['low'] for r in rows),under_flagged=sum(r['low'] and r['flag'] for r in rows),
                thirds=bins)
if __name__=='__main__':
    d=[c for j,gen in enumerate(GENERATORS.values()) for i in range(3) for c in gen(DEV_SEED+53*i+1009*j)]
    report=dict(development=summarize(d),stress=summarize(attacks()))
    Path('report/triage.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print(report)
