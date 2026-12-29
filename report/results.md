# Synthetic evaluation

For each of six generators, score three files of 100 statements at CSV precision using the kit formula. The two development sources were visible. Two independent agent contexts each wrote two of the four holdout sources. The solver author had aggregate metrics and no access to their implementations or cases. These are distinct generators with some shared design assumptions. Final seeds were held back during model selection. The simulator families themselves recur across rounds, so this is weaker evidence than an independent field test. See arena/measure.py for seeds and report/final.json for all measures.

## Frozen scores

| Split | Source | Score | Over | Under | Covered | MAPE | Short | Long | EMI MAE | Lower / truth |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dev | D1 | 85.00 | 0.00% | 15.00% | 100.00% | 10.23% | 11.38% | 9.25% | ₹0.00 | 50.5% |
| dev | D2 | 99.67 | 0.00% | 0.33% | 100.00% | 3.68% | 4.14% | 3.41% | ₹0.00 | 56.5% |
| dev | mean | 92.33 | 0.00% | 7.67% | 100.00% | 6.96% | 7.76% | 6.33% | ₹0.00 | 53.5% |
| dev | worst | 85.00 | 0.00% | 15.00% | 100.00% | 10.23% | 11.38% | 9.25% | ₹0.00 | 50.5% |
| sealed | A1 | 2.00 | 23.67% | 22.33% | 80.33% | 52.14% | 42.42% | 59.24% | ₹778.30 | 72.2% |
| sealed | A2 | 71.15 | 1.33% | 21.67% | 98.67% | 16.01% | 23.58% | 12.07% | ₹658.76 | 53.5% |
| sealed | B1 | 59.67 | 6.00% | 22.33% | 94.33% | 25.93% | 22.46% | 34.64% | ₹437.76 | 60.4% |
| sealed | B2 | 90.33 | 1.00% | 6.33% | 99.67% | 18.17% | 20.36% | 15.39% | ₹198.83 | 62.2% |
| sealed | mean | 55.79 | 8.00% | 18.17% | 93.25% | 28.06% | 27.21% | 30.33% | ₹518.41 | 62.1% |
| sealed | worst | 2.00 | 23.67% | 22.33% | 80.33% | 52.14% | 42.42% | 59.24% | ₹778.30 | 72.2% |

MAPE is mean absolute percentage error for stable income. Short and long use one or two and five or six months. EMI MAE is the mean absolute rupee error on existing payments. Bound size is the mean of case-level lower estimate divided by true income. Each source has equal weight. Worst is the lowest generator mean. The 0–100 score floors each file separately and the gap and coverage penalties also apply within files. Mean rates alone cannot reconstruct it.

## What the method changes

| Held-out policy | Mean | Worst | Over | Under | Coverage | Over pts | Under pts | Coverage pts | Gap pts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hisaab | 55.79 | 2.00 | 8.00% | 18.17% | 93.25% | 24.00 | 18.17 | 2.42 | 0.88 |
| Gross median | 3.29 | 0.00 | 58.25% | 0.08% | 55.75% | 174.75 | 0.08 | 34.50 | 4.33 |
| Flat 30% of estimated income | 47.87 | 0.00 | 16.75% | 5.67% | 93.25% | 50.25 | 5.67 | 2.42 | 0.88 |
| Ignore work costs | 35.46 | 0.00 | 23.50% | 9.00% | 80.83% | 70.50 | 9.00 | 12.92 | 0.79 |
| Disable amount matching | 55.88 | 2.33 | 8.00% | 18.08% | 93.25% | 24.00 | 18.08 | 2.42 | 0.87 |

Against the flat rate, the uncertainty-aware cap gained 7.92 points while increasing under-lending by 12.50 percentage points. Removing cost recognition also changes the uncertainty input and cost share, so that comparison is a total effect. Disabling amount matching helped slightly on this draw. We retained the frozen pairing policy and report the cost. We did not use this sample for selection.

The worst generator lost 71.00 raw points to excessive caps. Its 80.33% coverage misses the target despite the pooled result. The mechanism is unverified. We did not inspect sealed cases. The separate Stress-R1 loan is an example of a known weakness. It cannot explain a specific hidden outcome.

## Access and consistency checks

| Pooled development subset | Cases | Under | Over | Coverage | Income MAPE |
| --- | ---: | ---: | ---: | ---: | ---: |
| One or two months | 291 | 14.4% | 0.0% | 100.0% | 7.7% |
| Five or six months | 174 | 1.1% | 0.0% | 100.0% | 6.7% |
| Cash ≥30% of credit value | 244 | 17.6% | 0.0% | 100.0% | 10.8% |
| Other credit mix | 356 | 0.8% | 0.0% | 100.0% | 4.3% |

History and payment subgroups overlap. The 30% cut is diagnostic. Differences can reflect trade mix and the simulation itself. We measured access risk, not parity across protected groups. The cases have no demographic labels. Provide equal opportunities to clarify cash work, request another period and dispute a transaction. A lower cap can harm access as well as prevent overextension.

## Does a prompt help?

After freezing the CSV policy we added a clarification when the counted value of unlabelled receipts reaches a quarter of all credits. This is a design assumption. It flagged 20 of 40 excessive stress caps but also 528 of 600 development statements, including all 46 low caps, with no excessive caps in that development group. This tests burden and reach only. No one corrected a statement in this experiment.

We sorted the same synthetic rows by estimated log spread and split them into thirds by count. Income MAPE by increasing spread was 6.6%, 5.7%, 8.6% on development and 39.1%, 136.3%, 44.0% on stress cases. The order is not monotonic. Treat the spread as a decision heuristic. No claim of individual calibration follows from aggregate coverage.

## Own cases and reproducibility

The selected cases scored 100.00 versus 0.00 for the starter. The kit sample scored 100.00 versus 30.00. These tests measure execution and a known convention. They are unsuitable for estimating hidden performance.

Across the five selector methods, 68.2% of case–method pairs fell outside the band, against 47.748% on 500 random draws from 6,000 synthetic candidates. The single prespecified random set gave 46.8%. All five selected-set scores hit zero. The guarded forest, added after selection, missed 17%. This is a local proxy for difficulty. Judges provide the actual quality points.

The separate ledger audit flagged 16 cases for interpretation and reconciled all 100 under stated assumptions. In explicit development probes the frozen rule misses some supplier abbreviations and reversal targets. See report/probes.json and report/review.md for the limits.

## Repeatability

CPython 3.11.9 on Windows, one process, model directory 0 bytes. Wall time includes process launch. This is a host observation, not a run in the organisers’ hardware sandbox. Results match byte for byte under two hash seeds. All 100 statements retain all estimates when IDs or ordering change. No loading of third-party packages.

| CLI input | Cases | Rows | Seconds | SHA-256 |
| --- | ---: | ---: | --- | --- |
| sample10 | 50 | 3,950 | [0.2548, 0.2371] | 11fde5cedcb38b4c52c866728b4a26d1a7a3ef8cb89202e10645f63e8d8659b4 |
| own10 | 1000 | 141,160 | [2.1053, 2.1756] | 026c3ac11cb19340effd8bb9d4aa0224276930e575bb02f5e1bb7e6f966e8502 |
| stress | 17 | 80 | [0.2078, 0.2126] | 5f5347fb71279325c4651e02fdf81df5c4d3dde46280d5ffbb86173dc0429e00 |
