"""Check the exact selected inference path under the unmodified external checker."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

def check(policy,kit,root):
    with tempfile.TemporaryDirectory() as folder:
        target=Path(folder)
        for name in ('README.md','requirements.txt','report','testcases','models'):
            source=root/name
            (shutil.copytree if source.is_dir() else shutil.copyfile)(source,target/name)
        source=(root/'run.py').read_text(encoding='utf8')
        lines=source.splitlines(True)
        if policy!='champion':
            idx=next(i for i,s in enumerate(lines) if s.startswith('CHAMPION = '))
            lines[idx]=f"CHAMPION = {policy!r}\n"
        dest=target/'run.py'
        dest.write_text(''.join(lines),encoding='utf8',newline='\n')
        tic=time.perf_counter()
        p=subprocess.run([sys.executable,str(kit/'bfb_checker.py'),'--repo',str(target),'--problem','PS-01','--run'],
                          capture_output=True,text=True,encoding='utf8',errors='replace',timeout=2400)
        duration=time.perf_counter()-tic
        assert p.returncode==0 and 'PASSED' in p.stdout and 'deterministic' in p.stdout,(p.stdout,p.stderr)
        score=next(s.strip() for s in p.stdout.splitlines() if 'score on these cases' in s)
        return dict(policy=policy,checker='PASSED',byte_identical=True,summary=score,
                    total_seconds=round(duration,3),sha256=hashlib.sha256(dest.read_bytes()).hexdigest())

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('kit',type=Path)
    ap.add_argument('policies',nargs='+')
    args=ap.parse_args()
    root=Path(__file__).resolve().parents[1]
    for policy in args.policies:
        print(json.dumps(check(policy,args.kit.resolve(),root)),flush=True)
