# PS-01 submission contract

Checked 29 December 2026. Source order is organiser clarifications, latest kit and checker, full brief, site, then team preferences. No separate Q&A answer on maximum EMI was available. Read [PS‑01](https://buildforbillions.truebalance.net/#problems), [rules](https://buildforbillions.truebalance.net/#rules), [FAQ](https://buildforbillions.truebalance.net/#faq), [submit](https://buildforbillions.truebalance.net/#submit) and the [starter kit](https://buildforbillions.truebalance.net/starter-kit.zip). The team copy and the live download were byte-identical. Both still say draft 0.9. No changed or additional archive entries. ZIP SHA-256 4770f1c1bae8275e81b6e5841c1033df0b504c47b0c12d74093157743f69716d. Checker SHA-256 10adcf37491081f572a43e667453afe9a742c5de2dddd569fb1540ed19d8f1ec. The checker lives outside this repository.

## Deliverables and points

The live table overrides the overview's future-tense launch wording. Organiser cases carry 36 points, the mean across valid peer sets 24 and own-case quality 10. Approach and honesty, explanation and usability, originality and feasibility carry 10 apiece, each judged 1 to 10. Invalid cases earn zero for quality and are excluded. No published conversion from caught entries to points. Break ties by organiser score, judges and earlier submission. Ten finalists present for five minutes, then face five minutes of questions on 23 January 2027. One company and two faculty judges score technical depth 30, demo and explanation 30, customer impact 20 and answers 20. Finale alone decides, with screening to break ties.

The site adds at least six synthetic borrower types, an affordability paragraph, explicit handling of incomplete or single months, one borrower/reviewer screen in Hindi and English with transaction evidence, and exactly two memo pages covering inclusions, exclusions and generator weaknesses. It asks for generator and estimator code. The fixed CLI calls only inference. The generator is a separate reproducible module. The FAQ also asks for AI disclosure and omissions in the summary and a working video on own data with input, output and evaluation. One IITG team of one to three current students, one problem. Public or synthetic data only. No real individual records, set detection, checker attacks, hidden-test targeting or borrowed entries. AI use entails disclosure, ownership and oral understanding.

The public Git commit must contain README.md, requirements.txt, run.py, models/, testcases/cases.jsonl and a test README of at most 300 words, report/summary.md at most 150 words, report/memo.pdf and report/deck.pdf at most 10 MB. The checker uses whitespace words and binary MB, only warns for missing PDFs, skips layout on sample and tolerates an absent models directory. Follow the stricter complete list. Provide a full 40-character Git hash, public repo, login-free 3–5 minute demo, deck and identical summary. Last submission counts. Close 5 January 2027 23:59:59 IST. Team freeze 3 January and final target before 18:00 IST on the 5th.

## Execution and data

Run `python run.py --input cases.jsonl --output predictions.csv` on Python 3.11 with only pinned dependencies, CPU, 4 cores, 16 GB, 1,200 seconds per file, no network. Model ceiling 500 MB. Read only input plus delivered code. Two runs must agree byte for byte. The checker itself cannot disable the network.

Exactly 100 UTF-8 JSON lines. Unique case_id matching [A-Za-z0-9_-]{1,40}. Integer months_available 1–6 equals distinct year/month pairs, which the checker allows to be non-contiguous. Each month needs at least 15 rows. Use distinct transaction lists, ISO YYYY-MM-DD date, positive finite rupees with at most two decimals, direction credit/debit, mode UPI/CASH/NEFT/IMPS/ATM/CARD/OTHER, string narration. Truth is removed by the runner. True monthly income I > 0, I times months ≤ 1.5 times total credits and 0 ≤ existing EMI ≤ 0.8 I. The code checks lists in order. Reordering alone is no basis for a new case.

CSV columns in order are case_id, stable_monthly_income, income_lower_bound, existing_emi, max_emi. One per ID, all numeric outputs finite and nonnegative. The checker accepts any row order. Preserve input order and write two decimals.

## Scoring

O and U are fractions with a cap strictly above 0.40 I or strictly below 0.20 I. Coverage C is the fraction with lower bound ≤ I. For each group, MAPE is the mean of |stable − I| / I. D = max(0, MAPE of months 1–2 − MAPE of months 5–6 − 0.10), zero if either group is absent. Months 3–4 affect the other terms. Score = max(0, 100 − 300 O − 100 U − 100 max(0, 0.90 − C) − 100 D). No direct EMI accuracy term. A wrong income estimate can still score perfectly.

## Questions to send to organisers

1. Does max_emi mean total monthly debt service or the incremental instalment? The sample baseline never subtracts existing EMI. We treat it as total and display incremental room separately.
2. Should stable earnings be typical net business cash flow, observed mean or a prospective normal month? What do unobserved cash, supplier credits and incomplete months mean for truth?
3. Is a gap an omitted period or a zero month? Is there a reliable statement cutoff field?
4. How does the quality score combine failures across teams and cases? Does the standalone generator plus inference-only CLI meet the wording about run.py?
5. Has any revision superseded 0.9 or changed the IP terms? Does the form require a deck URL, upload or both?

Send only via the lead. No reply is implied by this checklist.
