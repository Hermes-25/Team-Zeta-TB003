"""Fail fast on incomplete delivery and drift between public artefacts. No network."""
import csv
from collections import Counter
from datetime import date
import json
import math
from pathlib import Path
import re
import statistics
from tools.evidence import get
from arena.measure import measure
from tools.view import render
from arena.attacks import attacks
import run

def main():
    for name in ('requirements.txt','run.py','README.md','ASSUMPTIONS.md','SPEC.md','IMPROVEMENT_LOG.md',
                 'testcases/cases.jsonl','testcases/README.md','report/memo.pdf','report/deck.pdf',
                 'report/summary.md','report/explain.html','models/.gitkeep'):
        assert Path(name).is_file(),name
    for name,maximum in [('testcases/README.md',300),('report/summary.md',150)]:
        words=len(Path(name).read_text(encoding='utf8').split())
        print(name,words,'words')
        assert 0<words<=maximum
    for name,maximum in [('memo',2),('deck',10)]:
        data=Path('report',name+'.pdf').read_bytes()
        assert data.startswith(b'%PDF-') and data.strip().endswith(b'%%EOF')
        pages=len(re.findall(rb'/Type\s*/Page\b',data))
        assert 0<pages<=maximum and (name!='memo' or pages==2)
        assert name!='deck' or len(data)<=10000000
        print(name,pages,'pages',len(data),'bytes')
    cases=[json.loads(x) for x in Path('testcases/cases.jsonl').read_text(encoding='utf8').splitlines()]
    ids={c['case_id'] for c in cases}
    assert len(ids)==len(cases)==100
    seen=set()
    months=[]
    for c in cases:
        tx=c['transactions']
        key=tuple(sorted(json.dumps(t,sort_keys=True,ensure_ascii=False) for t in tx))
        assert key not in seen
        seen.add(key)
        times=Counter(date.fromisoformat(t['date']).replace(day=1) for t in tx)
        assert 1<=len(times)==c['months_available']<=6 and min(times.values())>=15
        months.extend(times.values())
        bare={k:c[k] for k in ('transactions','months_available')}
        assert all(math.isfinite(x) and x>=0 for x in run.estimate(bare))
    print(len(months),'months',sum(months),'rows, minimum',min(months))
    for name in ['proof','review']:
        rows=list(csv.DictReader(Path('report',name+'.csv').read_text(encoding='utf8').splitlines()))
        assert len(rows)==len(ids) and {r['case_id'] for r in rows}==ids
        if name=='review':
            assert all(not r['errors'] for r in rows)
            print('audit',dict(Counter(r['status'] for r in rows)))
            print('EMIs',sum(int(r['loans'])>0 for r in rows),'retries',sum(bool(r['retries']) for r in rows))
    e=get('evidence')
    assert e['policy']==run.CHAMPION
    assert measure(cases)==e['selected']==get('verification')['own']
    stress=attacks()[1]
    stress['case_id']='Stress-R1'
    rebuilt=render([stress,*cases],run.analyse,e['example']['id'])
    assert rebuilt==Path('report/explain.html').read_text(encoding='utf8')
    assert not re.search(r'(?i)(?:<script|<img|<link)\b[^>]*(?:src|href)\s*=\s*["\x27]https?://',rebuilt)
    print('HTML verified, cases',len(cases)+1)
    d=get('final')
    for split,k in [('dev',2),('sealed',4)]:
        for p,table in d[split].items():
            scores=[v['score'] for name,v in table.items() if name not in ('mean','worst')]
            assert len(scores)==k and min(scores)==table['worst']['score']
            assert statistics.mean(scores)==table['mean']['score']
    for segment in ['over','under','coverage']:
        print(segment,'counts out of',1200,{p:round(t['mean'][segment]*1200) for p,t in d['sealed'].items()})
    r=e['example']
    print('Rider, prior, flat and adaptive fraction',r['truth']+.06*(14861-r['truth']),r['stable']*.3,r['cap']/r['stable'])
    print('Lower nominal coverage if normal',statistics.NormalDist().cdf(1.85))
    print('Active weight, min factor and max factor',1-.94*.88,.97*.94,1.03*1.06)
    for k,row in e['dev_groups'].items():
        print(k,round(row['under']*row['n']),'low of',row['n'])
    print('Contract and publication checks OK. Confirm the official checker separately.')
if __name__=='__main__':main()
