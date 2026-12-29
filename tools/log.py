"""Regenerate IMPROVEMENT_LOG.md. Do not count a vetoed branch as an accepted win."""
from pathlib import Path
from tools.evidence import get
import run

# (chosen index, paired hypothesis, substantive outcome and process correction)
ROUNDS=[
(1,"Allow for unrecognised expenses with a wider log spread, or impose a minimum spread.",
 "Uniform buffer wins. Track the lowest generator as well as the mean. Several files hit the score floor."),
(0,"Discount concentrated inflows and opaque inventory transfers, or prorate a truncated last month.",
 "Neither beats the buffer. An early last transaction alone cannot prove a cutoff. Add a short-month counterexample."),
(1,"Widen only the lower tail, or vary the buffer sharply at a work-cost threshold.",
 "The tail wins. Track bound size alongside coverage and avoid abrupt thresholds that reverse nearly identical decisions."),
(0,"Catch short transfer cycles, or expand exclusions and purchase terms.",
 "Veto lexicon despite the high score. Routine purchases and names can trigger it. Test household wording, separately from score."),
(None,"Provisional lexicon branch. Smooth cost-related uncertainty or compensate low-margin net receipts.",
 "Diagnostic only. Neither wins and the parent failed review. Re-test the curve on the last valid parent using fresh seeds."),
(2,"Use business-specific vocabulary or smoothly vary uncertainty with observed input share.",
 "Curve wins on both gated statistics. Record branch lineage explicitly and keep a fixed dev split."),
(0,"Require material, qualified purchases. Deduct either the full amount or a discounted amount.",
 "Tie. Similar numbers can mask different row assignments. Compare individual controls and narrations."),
(2,"Restrict additional purchase terms by context, or give thin histories a second, bounded pull toward the survey anchor.",
 "The trade branch loses review on unlabelled household purchases. Use the eligible shrink alternative. Retest ablations with all cost paths disabled."),
(None,"Provisional trade branch. Favour recent months or favour the median.",
 "Diagnostic only. Neither fixes the parent ambiguity. Require a same-amount refund collision test before trusting any new vocabulary."),
(None,"Safety replay on the unshrunk parent. Require business language with token-aware pairing or also admit large generic purchase debits.",
 "Large household purchases can still be misclassified. Carry evidence-based matching forward only as a new challenger on the eligible branch."),
(0,"On the shrink winner, try qualified payments with reversal matching, or add large bank-rail purchases against a sales stream.",
 "First variant ties. A household furniture payment defeats the second. Veto the tiny improvement. Keep economically indistinguishable pairs."),
(0,"Look for an unusually large bare purchase among many credits with a trade cue. Charge all or only part.",
 "No score gain. A single trade cue cannot establish the purpose of multiple purchases. Add repeated-payment checks."),
(0,"Combine qualified matching with greater median weight, or lean back toward the arithmetic mean.",
 "Neither improves the mean. Dev performance alone would choose the second. Stop tuning and evaluate the frozen policy on the unused final seeds.")
]
def main():
    ref,core=get('reference')['sealed']['base'],get('core')['sealed']['core']
    s=['# Paired improvement record','',
    'All results are synthetic. Every run uses two fixed development sources and four separate held-out sources, with three 100-case files per source. The solver author received only aggregate scores from the latter. New seeds provide new statements, not new simulator designs. Repeated selection can still adapt to the four families. A score is clipped before averaging. Worst means the lowest source average. Raw penalties can sum to more than 100.',
    '',f"Reference on the same starting seeds, mean / worst. All-credit rule {ref['mean']['score']:.2f} / {ref['worst']['score']:.2f}, initial ledger {core['mean']['score']:.2f} / {core['worst']['score']:.2f}.",
    '', 'Reproduce from the root with ' + chr(96)+'python -m arena.measure --round r1 --policies core cushion floor --kit ../starter-kit'+chr(96)+'. Replace the round and policy names with any row group. For the repeated CLI check use '+chr(96)+'python -m tools.gate ../starter-kit core cushion floor'+chr(96)+'. Early gates predate the final purpose-text edits to the submission set. The paired generators are separate from those edits. Original JSON files store all terms under report/.',
    '', 'The checker and deterministic CLI were exercised on each contender. The paired score is necessary but insufficient. An independent reviewer can veto regressions. Some provisional branches ran before the veto arrived. They are shown for transparency and do not advance the stopping counter. Internal reviews and generators used separate AI contexts, not unaffiliated human teams.']
    parent='core'
    streak=0
    for i,(chosen,idea,note) in enumerate(ROUNDS,1):
        d=get(f'r{i}')
        values=d['sealed']
        names=list(values)
        losses=['over','under','coverage','degradation']
        term=max(losses,key=lambda k:values[names[0]]['mean'][k+'_pts'])
        s+=['',f'## R{i}'+(' · diagnostic' if chosen is None else ''),'',
            f'Largest raw loss on the comparison parent was {term}. {idea}','','| Policy | Dev mean | Held mean | Worst | Over pts | Under pts | Bound pts | Gap pts | Coverage |',
            '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
        for p,v in values.items():
            row=v['mean']
            nums=[d['dev'][p]['mean']['score'],row['score'],v['worst']['score']]+[row[k+'_pts'] for k in losses]
            s.append('| '+p+' | '+' | '.join(f'{x:.2f}' for x in nums)+f" | {row['coverage']:.1%} |")
        s+=['',note]
        if chosen is not None:
            assert parent==names[0]
            v=values[names[chosen]]
            gain=v['mean']['score']-values[parent]['mean']['score']
            if chosen:
                assert gain>0 and v['worst']['score']>=values[parent]['worst']['score']-1
            streak=streak+1 if gain<.5 else 0
            parent=names[chosen]
            s+=['',f'Keep {parent}. Accepted gain {gain:+.3f}. Consecutive gains below half a point {streak}.']
    assert parent==run.CHAMPION and streak==3
    t=get('final')['sealed']['champion']
    s+=['','## One final evaluation','',f"Frozen policy {parent}. Mean {t['mean']['score']:.2f}, worst {t['worst']['score']:.2f}, lower-bound coverage {t['mean']['coverage']:.1%}. No tuning followed this result. Use report/final.json for ablations."]
    Path('IMPROVEMENT_LOG.md').write_text('\n'.join(s)+'\n',encoding='utf8')
if __name__=='__main__':main()
