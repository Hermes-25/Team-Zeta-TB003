"""Publish every primary metric using saved evaluations. No holdout source or rows."""
from tools.evidence import get
from pathlib import Path
import csv
from collections import Counter

def main():
    d,e,v,z=get('final'),get('evidence'),get('verification'),get('zoo')
    h=d['sealed']
    triage=get('triage')
    u,a=triage['development'],triage['stress']
    m,w=h['champion']['mean'],h['champion']['worst']
    case=e['example']
    counts=Counter(row['status'] for row in csv.DictReader(Path('report/review.csv').read_text(encoding='utf8').splitlines()))
    summary=f"""Borrowing can look like earning. A rider received ₹{case['months'][0]['gross']:,.0f}, including a ₹{case['check'][0]:,.0f} gold loan. Hisaab traces earnings, removes transfers and work costs, then lowers the total EMI limit when the evidence is thin. Its Hindi and English screen shows the extra room after current instalments and how one disputed payment changes the answer.

On 1,200 fresh synthetic cases from four simulator families used during tuning, Hisaab averaged {m['score']:.2f}/100 against {h['base']['mean']['score']:.2f} for the starter rule. The weakest generator scored {w['score']:.2f}. Our lower estimate was at or below true income in {m['coverage']:.2%} of cases and averaged {m['bound_ratio']:.1%} of truth. Unmarked borrowing can still fool us. We built 100 auditable cases, with no customer data, repayment prediction or automated approval. GPT Astra 6.3 and Claude helped draft the prompt. OpenAI Codex and its agents helped build, test, review and explain the entry."""
    assert len(summary.split())<=150
    Path('report/summary.md').write_text(summary+'\n',encoding='utf8')
    out=['# Synthetic evaluation','',
         'For each of six generators, score three files of 100 statements at CSV precision using the kit formula. The two development sources were visible. Two independent agent contexts each wrote two of the four holdout sources. The solver author had aggregate metrics and no access to their implementations or cases. These are distinct generators with some shared design assumptions. Final seeds were held back during model selection. The simulator families themselves recur across rounds, so this is weaker evidence than an independent field test. See arena/measure.py for seeds and report/final.json for all measures.',
         '', '## Frozen scores', '',
         '| Split | Source | Score | Over | Under | Covered | MAPE | Short | Long | EMI MAE | Lower / truth |',
         '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for split in ['dev','sealed']:
        for name,r in d[split]['champion'].items():
            out.append(f"| {split} | {name} | {r['score']:.2f} | "+' | '.join(f"{r[k]:.2%}" for k in ('over','under','coverage','mape','short','long'))+f" | ₹{r['emi_mae']:,.2f} | {r['bound_ratio']:.1%} |")
    out+=['','MAPE is mean absolute percentage error for stable income. Short and long use one or two and five or six months. EMI MAE is the mean absolute rupee error on existing payments. Bound size is the mean of case-level lower estimate divided by true income. Each source has equal weight. Worst is the lowest generator mean. The 0–100 score floors each file separately and the gap and coverage penalties also apply within files. Mean rates alone cannot reconstruct it.',
          '', '## What the method changes', '',
          '| Held-out policy | Mean | Worst | Over | Under | Coverage | Over pts | Under pts | Coverage pts | Gap pts |',
          '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for k,label in [('champion','Hisaab'),('base','Gross median'),('flat','Flat 30% of estimated income'),('no_costs','Ignore work costs'),('no_pairs','Disable amount matching')]:
        r=h[k]['mean']
        out.append(f"| {label} | {r['score']:.2f} | {h[k]['worst']['score']:.2f} | {r['over']:.2%} | {r['under']:.2%} | {r['coverage']:.2%} | "+' | '.join(f"{r[t+'_pts']:.2f}" for t in ['over','under','coverage','degradation'])+' |')
    out+=['',f"Against the flat rate, the uncertainty-aware cap gained {m['score']-h['flat']['mean']['score']:.2f} points while increasing under-lending by {100*(m['under']-h['flat']['mean']['under']):.2f} percentage points. Removing cost recognition also changes the uncertainty input and cost share, so that comparison is a total effect. Disabling amount matching helped slightly on this draw. We retained the frozen pairing policy and report the cost. We did not use this sample for selection.",
          '',f"The worst generator lost {w['over_pts']:.2f} raw points to excessive caps. Its {w['coverage']:.2%} coverage misses the target despite the pooled result. The mechanism is unverified. We did not inspect sealed cases. The separate Stress-R1 loan is an example of a known weakness. It cannot explain a specific hidden outcome.",
          '', '## Access and consistency checks', '',
          '| Pooled development subset | Cases | Under | Over | Coverage | Income MAPE |',
          '| --- | ---: | ---: | ---: | ---: | ---: |']
    for k,label in [('short','One or two months'),('long','Five or six months'),('cash30','Cash ≥30% of credit value'),('other','Other credit mix')]:
        r=e['dev_groups'][k]
        out.append(f"| {label} | {r['n']} | {r['under']:.1%} | {r['over']:.1%} | {r['coverage']:.1%} | {r['mape']:.1%} |")
    out+=['', 'History and payment subgroups overlap. The 30% cut is diagnostic. Differences can reflect trade mix and the simulation itself. We measured access risk, not parity across protected groups. The cases have no demographic labels. Provide equal opportunities to clarify cash work, request another period and dispute a transaction. A lower cap can harm access as well as prevent overextension.',
          '', '## Does a prompt help?', '',
          f"After freezing the CSV policy we added a clarification when the counted value of unlabelled receipts reaches a quarter of all credits. This is a design assumption. It flagged {a['over_flagged']} of {a['over']} excessive stress caps but also {u['flagged']} of {u['n']} development statements, including all {u['under']} low caps, with no excessive caps in that development group. This tests burden and reach only. No one corrected a statement in this experiment.",
          '', 'We sorted the same synthetic rows by estimated log spread and split them into thirds by count. Income MAPE by increasing spread was '+', '.join(f"{x['mape']:.1%}" for x in u['thirds'])+' on development and '+', '.join(f"{x['mape']:.1%}" for x in a['thirds'])+' on stress cases. The order is not monotonic. Treat the spread as a decision heuristic. No claim of individual calibration follows from aggregate coverage.',
          '', '## Own cases and reproducibility', '',
          f"The selected cases scored {v['own']['score']:.2f} versus {v['own_base']['score']:.2f} for the starter. The kit sample scored {v['sample']['score']:.2f} versus {v['sample_base']['score']:.2f}. These tests measure execution and a known convention. They are unsuitable for estimating hidden performance.",
          '', f"Across the five selector methods, {e['zoo']['selected']:.1%} of case–method pairs fell outside the band, against {e['zoo']['controls']:.3%} on {z['control_repeats']} random draws from {z['pool_size']:,} synthetic candidates. The single prespecified random set gave {e['zoo']['random']:.1%}. All five selected-set scores hit zero. The guarded forest, added after selection, missed {z['selected']['guarded_ml']['fail_rate']:.0%}. This is a local proxy for difficulty. Judges provide the actual quality points.",
          '', f"The separate ledger audit flagged {counts['review']} cases for interpretation and reconciled all {sum(counts.values())} under stated assumptions. In explicit development probes the frozen rule misses some supplier abbreviations and reversal targets. See report/probes.json and report/review.md for the limits.",
          '', '## Repeatability', '',
          f"CPython {v['python']} on {v['system']}, one process, model directory {v['model_dir_bytes']} bytes. Wall time includes process launch. This is a host observation, not a run in the organisers’ hardware sandbox. Results match byte for byte under two hash seeds. All {v['invariants']} statements retain all estimates when IDs or ordering change. No loading of third-party packages.",
          '', '| CLI input | Cases | Rows | Seconds | SHA-256 |','| --- | ---: | ---: | --- | --- |']
    for k in ['sample10','own10','stress']:
        r=v[k]
        out.append(f"| {k} | {r['cases']} | {r['transactions']:,} | {r['seconds']} | {r['sha256']} |")
    Path('report/results.md').write_text('\n'.join(out)+'\n',encoding='utf8')
if __name__=='__main__':main()
