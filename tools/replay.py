"""Run the original checker twice per policy via its --run option, on the current challenge."""
import sys
from pathlib import Path
import json
from tools.evidence import get
from tools.gate import check
from tools.log import ROUNDS

def main():
    root=Path(__file__).resolve().parents[1]
    kit=Path(sys.argv[1]).resolve()
    policies=list(dict.fromkeys(p for i in range(1,len(ROUNDS)+1) for p in get(f'r{i}')['sealed']))
    results=[]
    for p in policies:
        row=check(p,kit,root)
        print(p,row['checker'],row['total_seconds'],flush=True)
        results.append(row)
    Path('report/replay.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':main()
