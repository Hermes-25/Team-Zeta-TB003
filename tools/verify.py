"""CLI repeatability, resource and metamorphic checks. Run from the repository root."""
import argparse
import csv
import hashlib
import json
import math
import os
import platform
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from arena.measure import measure, loadkit
import run

def read(path):
    return [json.loads(x) for x in path.read_text(encoding='utf8').splitlines() if x.strip()]

def clean(c):
    return {k:c[k] for k in ['case_id','months_available','transactions']}

def bench(cases, directory, copies):
    file=directory/'cases.jsonl'
    output=directory/'out.csv'
    with file.open('w',encoding='utf8',newline='\n') as f:
        for i in range(copies):
            for c in cases:
                f.write(json.dumps(dict(clean(c),case_id=f"{i}_{c['case_id']}"),ensure_ascii=False)+'\n')
    results=[]
    secs=[]
    for seed in ['217','367']:
        start=time.perf_counter()
        subprocess.run([sys.executable,'-S','-B',str(Path('run.py').resolve()),'--input',file.name,'--output',output.name],
                       cwd=directory,check=True,timeout=1200,env=dict(os.environ,PYTHONHASHSEED=seed))
        secs.append(round(time.perf_counter()-start,4))
        results.append(output.read_bytes())
        output.unlink()
    assert results[0]==results[1]
    lines=list(csv.reader(results[0].decode().splitlines()))
    assert lines[0]==run.FIELDS and len(lines)==copies*len(cases)+1
    for j,row in enumerate(lines[1:]):
        assert len(row)==5 and row[0]==str(j//len(cases))+'_'+cases[j%len(cases)]['case_id']
        assert all(math.isfinite(float(x)) and float(x)>=0 for x in row[1:])
        assert float(row[1])>=float(row[2])
        assert row[1:]==lines[1+j%len(cases)][1:]
    return dict(cases=len(lines)-1,transactions=copies*sum(len(c['transactions']) for c in cases),
                seconds=secs,byte_identical=True,sha256=hashlib.sha256(results[0]).hexdigest())

def stress():
    examples=[]
    def case(tx,m=1):
        c=dict(case_id=f"probe{len(examples)}",months_available=m,transactions=tx)
        examples.append(c)
        return c
    def row(amount,text,month=2):
        return dict(date=f"2024-{month:02d}-29",amount=amount,narration=text,mode='OTHER',direction='credit')
    for text in [None,'','UNKNOWN REF','नकद बिक्री','🌿'*1000,'௦ • Ｃａｓｈ','XFER-🧾','xx\n"</script>', 'رمز','सब्ज़ी','PAYMENT🌀','तनख्वाह']:
        case([row(a,text) for a in [0.01,10**13,1e99,1e305,100,2500]])
    gap=case([row(5000,'PAYROLL',1),row(6000,'PAYROLL',3)],2)
    assert run.analyse(gap)['thin']
    case([dict(row(1,'?'),date='no-date'),row('N/A','?')],6)
    assert run.estimate(case([]))==(0,0,0,0)
    assert run.estimate(case([dict(row(1900,'EMI'),direction='debit')]))==(0,0,1900,0)
    case([row(900,'cash'),row(0,'weird'),row(-1,'negative')],5)
    return examples

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('kit',type=Path)
    args=ap.parse_args()
    kit=loadkit(args.kit)
    sample=read(args.kit/'ps01-paycheque-finder/sample/cases.jsonl')
    own=read(Path('testcases/cases.jsonl'))
    for c in own:
        prediction=run.estimate(clean(c))
        assert prediction==run.estimate(dict(clean(c),case_id='new',transactions=list(reversed(c['transactions']))))
        assert prediction==run.estimate(dict(c,truth={'true_monthly_income':9999999,'existing_emi':1}))
    size=sum(x.stat().st_size for x in Path('models').rglob('*') if x.is_file())
    assert size<=500_000_000
    with tempfile.TemporaryDirectory() as d:
        summary=dict(python=platform.python_version(),system=platform.system(),model_dir_bytes=size,
                     sample10=bench(sample,Path(d),10),own10=bench(own,Path(d),10),stress=bench(stress(),Path(d),1),
                     invariants=len(own),own=measure(own,kit=kit),sample=measure(sample,kit=kit),
                     sample_base=measure(sample,policy='base',kit=kit),own_base=measure(own,policy='base',kit=kit))
    print(json.dumps(summary,indent=2))
    Path('report/verification.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':main()
