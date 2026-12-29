# Hisaab · Paycheque Finder

**Team Zeta · TB-003 · PS-01 · Build for Billions**

A delivery rider received ₹40,293 in March. One credit was a ₹21,600 gold loan. After bike hire, the rider earned ₹14,188. The easiest error in this problem is to count borrowed money twice, once as cash and again as an excuse to lend more.

[Decision memo](report/memo.pdf) · [Screening deck](report/deck.pdf) · [Summary](report/summary.md) · [Results](report/results.md) · [Reproducibility log](IMPROVEMENT_LOG.md)

## Try the rider and the failure

Download [explain.html](report/explain.html) and open it locally. It contains only synthetic statements, no remote assets or telemetry. On the first case, open **Excluded** and inspect the disbursement. Switch between English and Hindi. Enable **Audit** to reveal the known answer, the kit-style comparison and the cap after changing one credit's purpose. The next case, **Stress-R1**, is a development counterexample outside the submitted 100. A cash borrowing marked only DEP looks like earnings. The reviewer should ask where it came from.

The bilingual interface translates explanations. It does not translate bank text. Devanagari combining marks can disappear in the parser and break keyword matches. The visible text remains available for a human to check.

The view is precomputed by the same function as the CLI. Answers enter a separate comparison panel after inference. The static file also contains the synthetic answer key. It is a demonstration, unsuitable for private statements.

## Run offline

Use CPython 3.11. The runtime requirements file has no dependencies and models/ holds no weights. From this directory, with the official starter kit unpacked alongside it, run the following commands. The first prediction command accepts any conforming input. The checker removes the answer block for its own runs.

~~~sh
python -m pip install --no-index -r requirements.txt
python run.py --input ../starter-kit/ps01-paycheque-finder/sample/cases.jsonl --output predictions.csv
python ../starter-kit/bfb_checker.py --problem PS-01 --repo . --run
python -m arena.measure --kit ../starter-kit --policies champion base flat no_costs no_pairs
~~~

The last command reports all four penalties for each source and equal-weighted averages. It validates each synthetic file and checks scoring against the original checker. Omit the kit argument to run the independent scorer alone. The checked package and hash are in [SPEC.md](SPEC.md). Only supply a trusted kit because the evaluation harness imports its Python code. Inference never loads it or any report, test case or answer key.

## How much can be paid each month?

We treat max_emi as total monthly debt service because the kit evaluates it directly against income. A high cap costs three times as much as a low one in that test. We model uncertainty around stable income, then choose the amount that minimises expected penalties for falling outside the 20–40% band. The amount falls when the evidence weakens. The borrower sees the remaining room after estimated current instalments, floored at zero. Confirm other debt, living costs and repayment headroom before considering a new loan. The contest band has no regulatory force.

The estimator assigns every usable credit a reason, pairs reversals, subtracts identifiable business costs and combines mean and median monthly net earnings. It reduces confidence in short, interrupted or volatile histories. [ASSUMPTIONS.md](ASSUMPTIONS.md) gives every active rule, the loss derivation and the limits of partial-month inference. Read [SOURCES.md](SOURCES.md) for public anchors and current RBI sources. This is an offline research prototype with no customer data, approval path, default predictor or household assessment.

## What could go wrong?

A perfect score on our selected cases conceals substantial error elsewhere. The [paired evaluation](report/results.md) includes the weakest source and every ablation, including a pairing rule that failed to improve the final mean. The final draw uses fresh seeds from previously scored simulator families. It is not an organiser test. Memos can omit purchases, spell loan debits differently and assign the same amount to unrelated transfers. Cash reliance is associated with underestimation in our development experiment. Never turn that association into a borrower rule. Before any pilot, test explanations in both languages, preserve a correction channel and obtain an independent review of consent, credit policy and errors.

The screen asks about unclear receipts if their counted amount reaches a quarter of all credits. It applies before revealing the answer and never changes a prediction. The post-freeze replay in [triage.json](report/triage.json) shows how easily a request for clarification could burden legitimate cash earners. It cannot serve as a rejection or a mandatory document request. A proposed pilot would stay in shadow if coverage fell below 90% in any prespecified group, or while a material access gap remained unexplained. A named credit officer should review disputes, correct the evidence with permission and document both kinds of errors.

## Rebuild and inspect

Run from the root in this order. See the [case design](arena/challenge.md) for proof rows, the five opponent designs and matched kit outputs. The [second audit](report/review.md) lists cases needing special care. Holdout source code is included for reproducibility. Its authors worked separately from the solver author. Treat it as disclosed after publication.

~~~sh
python -m arena.challenge --check --kit ../starter-kit
python tools/skeptic.py
python -m arena.attacks
python -m arena.probes
python tools/anchors.py
python -m tools.verify ../starter-kit
python -m tools.view --first TB003-c8e008952fab --stress
python -m arena.measure --kit ../starter-kit --policies champion base flat no_costs no_pairs --out report/final.json
python -m tools.evidence
python -m tools.triage
python -m tools.log
python -m tools.results
python -m tools.demo --out ../demo
python -m tools.release
~~~

Use `python -m arena.challenge` without --check to regenerate the selected cases and proof from seeds. The historical comparisons are in report/r1.json through r13.json, with starting measurements in reference.json and core.json. Run `python -m tools.replay ../starter-kit` to check every distinct contender against the current selected cases. Its runtime and determinism receipts are in report/replay.json. Gates use fixed development data, new holdout seeds and the pairing in [IMPROVEMENT_LOG.md](IMPROVEMENT_LOG.md). The optional probes report both explicit control failures and deliberately indistinguishable alternatives. Use --strict to make an explicit failure fatal. Scores do not override such warnings for a real pilot.

The PDF build is separate from inference. In a graphics environment with the licensed Windows Segoe UI and Georgia fonts, install tools/report-requirements.txt and run `python -m tools.publish`. The rendering environment here used Python 3.12.14. All numerical results come from scripts. Survey figures, contest constants and design parameters are transcribed inputs. Rounding is for display. Wall-clock timings vary by host.

## Tools, licences and data provenance

| Item | Use and terms |
| --- | --- |
| GPT Astra 6.3 and Claude | Prompt drafting, as named by the team. Proprietary hosted services under the applicable [OpenAI](https://openai.com/policies/terms-of-use/) and [Anthropic](https://www.anthropic.com/legal/consumer-terms) terms. No weights distributed. |
| OpenAI Codex and its subagents in ChatGPT | AI-assisted design, implementation, research, simulator construction, testing, editing, mock judging and production. Proprietary OpenAI service terms. No inference API, pretrained model or external AI service in the submission runtime. |
| CPython and standard library | Python Software Foundation licence. Only runtime software. The comparison forest, rules, generators and checks are original Python here. |
| All generated histories, labels and scenarios | Original synthetic fixtures for this competition. No third-party dataset embedded. No names, identity records or customer histories were used. No independent open-data licence granted here. |
| NPCI UPI statistics, MoSPI PLFS 2025 | Published aggregate facts only. NPCI retains its publication rights. MoSPI permits attributed reuse subject to its copyright policy. No microdata or database redistribution. |
| ReBIT deposit specification and RBI publications | Public reference material under the respective publishers' terms. No source documents or code copied into the package. See SOURCES.md. |
| Organiser starter kit 0.9 | Separate execution and comparison under contest terms. No redistribution licence assumed. No checker or sample code shipped. |
| Optional production | ReportLab (BSD), Pillow (HPND), charset-normalizer (MIT), Git (GPL-2.0), PowerShell 7 (MIT), Node.js (MIT), PDF.js (Apache-2.0), @napi-rs/canvas (MIT), pypdf (BSD-3-Clause). System fonts, Edge, Windows and Media Foundation use Microsoft terms. Browser review also used Brave (MPL-2.0 and component licences). No runtime dependency on these. |

The team must understand the submitted work and be able to explain every decision. The narrative and interface are written for synthetic cases. Nothing here is a lending recommendation to an individual.
