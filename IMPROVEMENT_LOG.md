# Paired improvement record

All results are synthetic. Every run uses two fixed development sources and four separate held-out sources, with three 100-case files per source. The solver author received only aggregate scores from the latter. New seeds provide new statements, not new simulator designs. Repeated selection can still adapt to the four families. A score is clipped before averaging. Worst means the lowest source average. Raw penalties can sum to more than 100.

Reference on the same starting seeds, mean / worst. All-credit rule 0.83 / 0.00, initial ledger 56.17 / 0.00.

Reproduce from the root with `python -m arena.measure --round r1 --policies core cushion floor --kit ../starter-kit`. Replace the round and policy names with any row group. For the repeated CLI check use `python -m tools.gate ../starter-kit core cushion floor`. Early gates predate the final purpose-text edits to the submission set. The paired generators are separate from those edits. Original JSON files store all terms under report/.

The checker and deterministic CLI were exercised on each contender. The paired score is necessary but insufficient. An independent reviewer can veto regressions. Some provisional branches ran before the veto arrived. They are shown for transparency and do not advance the stopping counter. Internal reviews and generators used separate AI contexts, not unaffiliated human teams.

## R1

Largest raw loss on the comparison parent was over. Allow for unrecognised expenses with a wider log spread, or impose a minimum spread.

| Policy | Dev mean | Held mean | Worst | Over pts | Under pts | Bound pts | Gap pts | Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| core | 98.00 | 57.28 | 0.00 | 26.00 | 12.00 | 5.42 | 1.78 | 86.7% |
| cushion | 93.50 | 58.64 | 13.13 | 20.00 | 16.50 | 3.08 | 1.78 | 91.9% |
| floor | 98.00 | 57.61 | 0.67 | 24.25 | 13.25 | 4.67 | 1.78 | 89.0% |

Uniform buffer wins. Track the lowest generator as well as the mean. Several files hit the score floor.

Keep cushion. Accepted gain +1.365. Consecutive gains below half a point 0.

## R2

Largest raw loss on the comparison parent was over. Discount concentrated inflows and opaque inventory transfers, or prorate a truncated last month.

| Policy | Dev mean | Held mean | Worst | Over pts | Under pts | Bound pts | Gap pts | Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| cushion | 93.50 | 58.03 | 3.00 | 25.00 | 15.00 | 4.25 | 1.55 | 90.2% |
| audit | 93.50 | 57.01 | 3.00 | 24.25 | 16.58 | 4.25 | 1.83 | 90.9% |
| exposure | 93.33 | 57.65 | 3.00 | 25.00 | 14.83 | 4.17 | 1.85 | 90.2% |

Neither beats the buffer. An early last transaction alone cannot prove a cutoff. Add a short-month counterexample.

Keep cushion. Accepted gain +0.000. Consecutive gains below half a point 1.

## R3

Largest raw loss on the comparison parent was over. Widen only the lower tail, or vary the buffer sharply at a work-cost threshold.

| Policy | Dev mean | Held mean | Worst | Over pts | Under pts | Bound pts | Gap pts | Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| cushion | 93.50 | 55.61 | 7.57 | 24.00 | 15.75 | 3.75 | 3.51 | 90.1% |
| tail | 93.50 | 57.03 | 12.91 | 24.00 | 15.75 | 1.58 | 3.51 | 93.7% |
| stress | 96.83 | 53.55 | 2.67 | 25.25 | 16.83 | 4.58 | 3.51 | 89.8% |

The tail wins. Track bound size alongside coverage and avoid abrupt thresholds that reverse nearly identical decisions.

Keep tail. Accepted gain +1.417. Consecutive gains below half a point 0.

## R4

Largest raw loss on the comparison parent was over. Catch short transfer cycles, or expand exclusions and purchase terms.

| Policy | Dev mean | Held mean | Worst | Over pts | Under pts | Bound pts | Gap pts | Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| tail | 93.50 | 55.05 | 1.00 | 28.50 | 14.75 | 2.75 | 3.65 | 92.6% |
| cycles | 93.50 | 55.05 | 1.00 | 28.50 | 14.75 | 2.75 | 3.65 | 92.6% |
| lexicon | 93.50 | 61.76 | 26.33 | 19.75 | 16.58 | 0.58 | 1.33 | 95.1% |

Veto lexicon despite the high score. Routine purchases and names can trigger it. Test household wording, separately from score.

Keep tail. Accepted gain +0.000. Consecutive gains below half a point 1.

## R5 · diagnostic

Largest raw loss on the comparison parent was under. Provisional lexicon branch. Smooth cost-related uncertainty or compensate low-margin net receipts.

| Policy | Dev mean | Held mean | Worst | Over pts | Under pts | Bound pts | Gap pts | Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| lexicon | 93.50 | 70.39 | 47.00 | 14.00 | 14.50 | 0.00 | 1.11 | 96.4% |
| lexicon+curve | 94.67 | 68.98 | 46.33 | 13.50 | 16.42 | 0.00 | 1.11 | 96.6% |
| lexicon+margin | 99.33 | 70.20 | 41.67 | 16.50 | 12.08 | 0.08 | 1.13 | 95.8% |

Diagnostic only. Neither wins and the parent failed review. Re-test the curve on the last valid parent using fresh seeds.

## R6

Largest raw loss on the comparison parent was over. Use business-specific vocabulary or smoothly vary uncertainty with observed input share.

| Policy | Dev mean | Held mean | Worst | Over pts | Under pts | Bound pts | Gap pts | Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| tail | 93.50 | 60.65 | 14.67 | 22.75 | 14.75 | 2.25 | 1.43 | 93.8% |
| narrow | 93.50 | 60.33 | 14.67 | 22.75 | 15.00 | 2.25 | 1.50 | 93.8% |
| tail+curve | 94.67 | 61.23 | 15.67 | 20.75 | 16.00 | 2.00 | 1.43 | 94.2% |

Curve wins on both gated statistics. Record branch lineage explicitly and keep a fixed dev split.

Keep tail+curve. Accepted gain +0.583. Consecutive gains below half a point 0.

## R7

Largest raw loss on the comparison parent was over. Require material, qualified purchases. Deduct either the full amount or a discounted amount.

| Policy | Dev mean | Held mean | Worst | Over pts | Under pts | Bound pts | Gap pts | Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| tail+curve | 94.67 | 57.03 | 3.67 | 26.50 | 16.75 | 2.83 | 2.29 | 93.0% |
| tail+curve+stock | 94.67 | 57.03 | 3.67 | 26.50 | 16.75 | 2.83 | 2.29 | 93.0% |
| tail+curve+invoice | 94.67 | 57.03 | 3.67 | 26.50 | 16.75 | 2.83 | 2.29 | 93.0% |

Tie. Similar numbers can mask different row assignments. Compare individual controls and narrations.

Keep tail+curve. Accepted gain +0.000. Consecutive gains below half a point 1.

## R8

Largest raw loss on the comparison parent was over. Restrict additional purchase terms by context, or give thin histories a second, bounded pull toward the survey anchor.

| Policy | Dev mean | Held mean | Worst | Over pts | Under pts | Bound pts | Gap pts | Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| tail+curve | 94.67 | 56.78 | 4.67 | 25.25 | 16.08 | 2.33 | 0.55 | 93.5% |
| tail+curve+trade | 94.67 | 64.11 | 34.00 | 17.25 | 17.50 | 0.50 | 0.64 | 95.5% |
| tail+curve+shrink | 92.33 | 58.09 | 7.67 | 23.75 | 16.67 | 2.25 | 0.24 | 93.7% |

The trade branch loses review on unlabelled household purchases. Use the eligible shrink alternative. Retest ablations with all cost paths disabled.

Keep tail+curve+shrink. Accepted gain +1.311. Consecutive gains below half a point 0.

## R9 · diagnostic

Largest raw loss on the comparison parent was over. Provisional trade branch. Favour recent months or favour the median.

| Policy | Dev mean | Held mean | Worst | Over pts | Under pts | Bound pts | Gap pts | Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| tail+curve+trade | 94.67 | 61.68 | 22.35 | 18.00 | 17.33 | 0.67 | 2.32 | 95.2% |
| tail+curve+trade+trend | 93.00 | 61.56 | 21.06 | 18.50 | 17.00 | 0.67 | 2.27 | 95.2% |
| tail+curve+trade+robust | 93.50 | 61.96 | 24.82 | 17.50 | 17.75 | 0.50 | 2.29 | 95.3% |

Diagnostic only. Neither fixes the parent ambiguity. Require a same-amount refund collision test before trusting any new vocabulary.

## R10 · diagnostic

Largest raw loss on the comparison parent was over. Safety replay on the unshrunk parent. Require business language with token-aware pairing or also admit large generic purchase debits.

| Policy | Dev mean | Held mean | Worst | Over pts | Under pts | Bound pts | Gap pts | Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| tail+curve | 94.67 | 60.22 | 19.67 | 21.75 | 15.42 | 1.17 | 1.44 | 94.8% |
| tail+curve+verified | 94.67 | 60.22 | 19.67 | 21.75 | 15.42 | 1.17 | 1.44 | 94.8% |
| tail+curve+linked | 94.67 | 61.56 | 25.00 | 20.50 | 15.83 | 0.67 | 1.44 | 95.2% |

Large household purchases can still be misclassified. Carry evidence-based matching forward only as a new challenger on the eligible branch.

## R11

Largest raw loss on the comparison parent was over. On the shrink winner, try qualified payments with reversal matching, or add large bank-rail purchases against a sales stream.

| Policy | Dev mean | Held mean | Worst | Over pts | Under pts | Bound pts | Gap pts | Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| tail+curve+shrink | 92.33 | 58.28 | 10.09 | 20.75 | 17.83 | 1.50 | 1.81 | 94.5% |
| tail+curve+shrink+verified | 92.33 | 58.28 | 10.09 | 20.75 | 17.83 | 1.50 | 1.81 | 94.5% |
| tail+curve+shrink+merchant | 92.33 | 58.32 | 10.27 | 20.75 | 17.83 | 1.50 | 1.76 | 94.5% |

First variant ties. A household furniture payment defeats the second. Veto the tiny improvement. Keep economically indistinguishable pairs.

Keep tail+curve+shrink. Accepted gain +0.000. Consecutive gains below half a point 1.

## R12

Largest raw loss on the comparison parent was over. Look for an unusually large bare purchase among many credits with a trade cue. Charge all or only part.

| Policy | Dev mean | Held mean | Worst | Over pts | Under pts | Bound pts | Gap pts | Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| tail+curve+shrink | 92.33 | 59.21 | 12.00 | 22.00 | 16.75 | 1.83 | 0.45 | 94.1% |
| tail+curve+shrink+verified+wholesale | 92.33 | 59.21 | 12.00 | 22.00 | 16.75 | 1.83 | 0.45 | 94.1% |
| tail+curve+shrink+verified+prorate | 92.33 | 59.21 | 12.00 | 22.00 | 16.75 | 1.83 | 0.45 | 94.1% |

No score gain. A single trade cue cannot establish the purpose of multiple purchases. Add repeated-payment checks.

Keep tail+curve+shrink. Accepted gain +0.000. Consecutive gains below half a point 2.

## R13

Largest raw loss on the comparison parent was over. Combine qualified matching with greater median weight, or lean back toward the arithmetic mean.

| Policy | Dev mean | Held mean | Worst | Over pts | Under pts | Bound pts | Gap pts | Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| tail+curve+shrink | 92.33 | 58.57 | 6.33 | 21.50 | 17.42 | 1.58 | 1.17 | 94.6% |
| tail+curve+shrink+verified+robust | 91.17 | 58.46 | 9.00 | 21.00 | 18.33 | 1.42 | 1.17 | 94.8% |
| tail+curve+shrink+verified+blend | 93.50 | 58.47 | 4.67 | 22.25 | 16.83 | 2.08 | 1.44 | 93.8% |

Neither improves the mean. Dev performance alone would choose the second. Stop tuning and evaluate the frozen policy on the unused final seeds.

Keep tail+curve+shrink. Accepted gain +0.000. Consecutive gains below half a point 3.

## One final evaluation

Frozen policy tail+curve+shrink. Mean 55.79, worst 2.00, lower-bound coverage 93.2%. No tuning followed this result. Use report/final.json for ablations.
