"""Generate the public results and the worked-example numbers from labels after inference."""
from pathlib import Path
import json
from statistics import mean
from arena.attacks import attacks
from arena.measure import measure
from arena.dev import GENERATORS
from tools.view import make_record, benchmark
import run

def get(name):
    return json.loads(Path('report',name+'.json').read_text(encoding='utf8'))

def example(c):
    a=make_record(c,run.analyse)
    truth,emi,naive=benchmark(c)
    assert max(abs(float(f'{a[k]:.2f}')-v) for k,v in zip(('stable','lower','emi','cap'),run.estimate({k:c[k] for k in ('months_available','transactions')})))<.006
    return dict(a,truth=truth,actual_emi=emi,naive=naive,room=max(0,a['cap']-a['emi']),
                floor=.2*truth,ceiling=.4*truth,err=abs(a['stable']/truth-1),delta=a['check'][-1]-a['cap'])

def generate():
    own=[json.loads(x) for x in Path('testcases/cases.jsonl').read_text(encoding='utf8').splitlines()]
    rider=example(next(c for c in own if c['case_id']=='TB003-c8e008952fab'))
    stress=example(attacks()[1])
    zoo=get('zoo')
    voters=[p for p in zoo['selected'] if p!='guarded_ml']
    summary={g:mean(zoo[g][p]['fail_rate'] for p in voters) for g in ('random','selected')}
    summary['controls']=mean(zoo['repeats'][p]['fail_rate']['mean'] for p in voters)
    summary['gap']=summary['selected']-summary['controls']
    dev=[c for j,f in enumerate(GENERATORS.values()) for i in range(3) for c in f(20261229+1009*j+i*53)]
    def cash(c):
        cr=[x for x in c['transactions'] if x['direction']=='credit']
        return sum(x['amount'] for x in cr if x['mode']=='CASH')>=.3*sum(x['amount'] for x in cr)
    groups={}
    for k,b in [('short',lambda c:c['months_available']<=2),('long',lambda c:c['months_available']>=5),
                ('cash30',cash),('other',lambda c:not cash(c))]:
        sub=[c for c in dev if b(c)]
        groups[k]=dict(n=len(sub),**measure(sub))
    totals=dict(policy=run.CHAMPION,example=rider,stress=stress,zoo=summary,dev_groups=groups,
                attacks=measure(attacks()),selected=measure(own),selected_baseline=measure(own,'base'),
                hypothetical=100-300*.04-100*.07-100*max(0,.9-.86)-100*max(0,.26-.10-.10))
    path=Path('report/evidence.json')
    path.write_text(json.dumps(totals,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    return totals
if __name__=='__main__':
    t=generate()
    for k in ['example','stress','dev_groups','zoo']:
        print(k,{key:val for key,val in t[k].items() if key!='rows'})
