"""Score separate synthetic populations without exposing their labels to inference.

python -m arena.measure --kit ../starter-kit
Use --policies base to check the yardstick without a candidate implementation.
"""
import argparse
import importlib.util
import json
import statistics as st
from pathlib import Path
from . import base, dev

COLS = ['stable_monthly_income','income_lower_bound','existing_emi','max_emi']
DEV_SEED = 20261229
STARTS = {'reference':312067,'r1':418903,'r2':559081,'r3':738721,
          'r4':835117,'r5':904937,'r6':951793,'r7':1000051,'r8':1056541,
          'r9':1120421,'r10':1222531,'r11':1326611,'r12':1470271,'r13':1611197,'r14':1730213,'r15':1829807,'r16':1926541,'r17':2018521,'r18':2110649,'r19':2210059,'r20':2313581,'final':1595521}
def loadkit(path):
    if path is None:
        return
    s=importlib.util.spec_from_file_location('ref',Path(path)/'bfb_checker.py')
    module=importlib.util.module_from_spec(s)
    s.loader.exec_module(module)
    return module

def predict(case, policy):
    c={k:case[k] for k in ('case_id','transactions','months_available')}
    if policy=='base':
        values=base.estimate(c)
    else:
        import run
        values=run.estimate(c,policy)
    return dict(case_id=c['case_id'],**dict(zip(COLS,[float(f'{v:.2f}') for v in values],strict=True)))

def measure(cases,policy='champion',kit=None):
    predicted=[predict(c,policy) for c in cases]
    error,short,long,emi_error,ratio=[],[],[],[],[]
    over=under=cover=0
    for c,p in zip(cases,predicted,strict=True):
        y=c['truth']['true_monthly_income']
        m=c['months_available']
        high,low,existing,pay=[p[k] for k in COLS]
        over+=pay>0.40*y
        under+=pay<0.20*y
        cover+=y>=low
        emi_error.append(abs(c['truth']['existing_emi']-existing))
        ratio.append(low/y)
        v=abs(high-y)/y
        error.append(v)
        if m<=2: short.append(v)
        if m>=5: long.append(v)
    n=len(cases)
    o,u,h=over/n,under/n,cover/n
    s,l=[sum(g)/len(g) if g else 0 for g in [short,long]]
    deg=max(0,s-l-.10) if short and long else 0
    penalty=[300*o,100*u,100*max(0,.90-h),100*deg]
    score=max(0,100-penalty[0]-penalty[1]-penalty[2]-penalty[3])
    if kit:
        actual,terms=kit.score_ps01(cases,predicted)
        assert abs(actual-score)<1e-8
        for v,k in zip([o,u,h,deg],['over_lend_rate','under_lend_rate','coverage','degradation_penalty']):
            assert abs(v-terms[k])<1e-8,k
    return dict(score=score,over=o,under=u,coverage=h,degradation=deg,mape=st.mean(error),
                short=s,long=l,emi_mae=st.mean(emi_error),bound_ratio=st.mean(ratio),
                **dict(zip(('over_pts','under_pts','coverage_pts','degradation_pts'),penalty)))

def average(rows):
    return {k: st.mean(r[k] for r in rows) for k in rows[0]}

def sets(split):
    if split=='dev':return dev.GENERATORS
    from .hold_a import GENERATORS as a
    from .hold_b import GENERATORS as b
    return {**a,**b}

def evaluate(policies,split,round_name,reps,kit=None):
    store={p:{} for p in policies}
    for j,(name,make) in enumerate(sets(split).items()):
        rows={p:[] for p in policies}
        for i in range(reps):
            seed=(DEV_SEED if split=='dev' else STARTS[round_name])+i*53+j*1009
            cases=make(seed)
            if kit:
                check=kit.Report()
                kit.validate_ps01(cases,check)
                assert check.ok(),(name,seed,check.errors[:2])
            for p in policies:
                rows[p].append(measure(cases,p,kit))
        for p in policies:
            store[p][name]=average(rows[p])
    for p,table in store.items():
        vals=list(table.values())
        table['mean']=average(vals)
        table['worst']=min(vals,key=lambda row:row['score'])
    return store

def show(data,brief=False):
    print('Policy       Source   Score   Over%  Under%  Cover%   MAPE%  | Points lost (over/under/coverage/gap)')
    for p,table in data.items():
        for name,r in table.items():
            if brief and name not in ['mean','worst']:continue
            print(f"{p:12s} {name:6s} {r['score']:7.2f} {r['over']:7.1%} {r['under']:7.1%} {r['coverage']:7.1%} {r['mape']:7.1%}  |",
                  ' '.join(f"{r[x+'_pts']:6.2f}" for x in ['over','under','coverage','degradation']))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--kit',type=Path,help='Optional external directory containing original bfb_checker.py')
    ap.add_argument('--policies',nargs='+',default=['champion','base'])
    ap.add_argument('--split',choices=['dev','sealed','all'],default='all')
    ap.add_argument('--round',choices=list(STARTS),default='final')
    ap.add_argument('--reps',type=int,default=3)
    ap.add_argument('--out',type=Path)
    ap.add_argument('--brief',action='store_true')
    args=ap.parse_args()
    kit=loadkit(args.kit)
    results={}
    for split in (['dev','sealed'] if args.split=='all' else [args.split]):
        print(split, args.round, args.reps, 'sets per generator',flush=True)
        results[split]=evaluate(args.policies,split,args.round,args.reps,kit)
        show(results[split],args.brief)
    if args.out:
        args.out.write_text(json.dumps(results,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':
    main()
