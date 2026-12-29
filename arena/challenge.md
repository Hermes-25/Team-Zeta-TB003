# Reproducing the 100-case challenge

Use Python 3.11 and the standard library from the repository root. The first command recreates the JSONL, proof CSV and zoo report, then audits the ledgers. The second reads existing files and additionally checks schema, baseline parity and scoring against a trusted local starter kit. Omit the kit argument for a standalone reconciliation.

```sh
python -m arena.challenge
python -m arena.challenge --check --kit /path/to/starter-kit
```

The challenge generator never calls the submission estimator. Opponents only see transactions. The selector uses simulated truth to identify failures. Identifiers are random 48-bit suffixes and the chosen cases are shuffled. The ledger never contains a generator role, trade label or row index. The hidden answers live only in the required truth block and separate reviewer files.

## Reconstructing a ledger

For this simulation, all earned cash reaches the bank, all direct inputs are paid from it and the accounting period is the observed window. These assumptions make a specific answer auditable. We assume opening savings cover the peak cash shortfall. A deficit over these months can draw down savings. The audit reports this explicitly. These assumptions can all fail in real life.

1. Start with all credits. Include salary, trade payments, QR customer receipts with a trade description, cash deposits and seasonal volume in full.
2. Remove family transfers, group funds later remitted, reimbursements, reversals, own sweeps, cash redeposits, savings maturity proceeds and bullet loan draws. Paired flows carry matching references or amounts. We model purpose text on pay-in slips, allowing a reviewer to identify banked receipts. Real deposit text can be much less informative. Exclude a self-redeposit following an equal withdrawal.
3. Deduct identifiable work costs. These include rider fuel and bike hire, tools and crew transport, classroom printing and rent, cloth and thread, wholesale stock, food supplies, parts, studio and printing bills, cab fuel and lease. Leave household rent, power, shopping, withdrawals, insurance and debt payments outside this calculation. Divide net earnings by observed months and round to two decimals.
4. Sum successful loan debits within each month. A reversed instalment cancels the previous matching payment. Count the subsequent successful retry once. All active monthly obligations remain constant. Ignore life premiums and single-payment bullet borrowing in this monthly figure.

`report/proof.csv` numbers transactions from 1 within each case. The columns `receipt_rows`, `cost_rows`, `other_rows` and `emi_rows` list earned credits, deductible inputs, excluded credits and successful instalments respectively. Remaining debits have no effect on either truth. The verifier separately applies the stated conventions to visible narrations and compares its row assignments with the sidecar before checking totals. It is specific to this simulation and has no role in scoring, selection or inference.

For example, in `TB003-c8e008952fab`, rows 3, 9, 13, 18 and 23 total ₹18,693. Row 15 is ₹4,505 bike hire, leaving ₹14,188 for March. Row 17 pays out a ₹21,600 gold loan. Row 5 is the existing ₹1,448 EMI. Treating every credit as income yields ₹40,293.

## Design and limits

Each of ten trades appears once under each of ten principal mechanisms, including an ordinary month pattern and a real sales peak. Additional variation includes payment channels, settlement sizes, cash share, bill noise, insurance, retry timing, direct costs and zero to two active loans. A seeded shuffle assigns windows within each trade. Of the 100 ledgers, 40 span one or two months, 20 span three or four and 40 span five or six. Across 350 account-months there are 14,116 transactions, at least 19 per month. Seventy-four borrowers have existing instalments and 14 show a retry.

The [NPCI UPI ecosystem table](https://www.npci.org.in/what-we-do/upi/upi-ecosystem-statistics) for August 2025 reports 12,705.16 million merchant payments worth ₹723,797.42 crore. Their aggregate mean is about ₹570. We use this as a rough scale for routine UPI shopping, sampling whole rupees uniformly from ₹35 through ₹1,105. Actual payment distributions, business margins and occupations are not estimated from these aggregates. Business receipts may represent batched settlements. All transaction data, payers and identifiers are fictional.

## Opponents and controls

The kit baseline uses median gross credits, a lower bound of 80% of the lowest month and an offer of 30% of the median. Its EMI estimate uses the median of months with matched debit terms. We independently implemented the rule and verified all four raw outputs against the kit on 100 selected ledgers and five samples. The mean shortcut instead offers 30% of average gross credits with a 75% lower bound and assumes no EMI.

The strict rule removes known non-earnings and cash, requires a positive term or repeated sender, deducts recognisable costs and uses a monthly median. It offers 27% with a 70% lower bound. The lenient rule keeps unflagged receipts including cash, deducts the same recognised costs and offers 30% of the monthly mean with a 75% bound. Both use the baseline debt estimate.

The ML comparison fits 21 bootstrap regression trees on 1,600 separate simulations. Trees learn the income and EMI ratios to average credits using counts, concentration, spread and payment-mode shares. Features contain no narrative rules. Splits consider eight random features, with depth at most ten and eight observations per leaf. Another 400 cases calibrate a lower-bound multiplier using the 40th smallest truth-to-estimate ratio. Offers equal 30% of predicted income. Training, calibration and challenge seeds are disjoint, but their generator is shared.

Each trade and mechanism pair gets 60 candidates at its assigned length. Each opponent earns one difficulty point for an offer outside the inclusive 20–40% band, 0.2 for a missed lower bound and 0.2 times absolute percentage error capped at 100%. The two gross-credit shortcuts receive half weight each. The other three receive one vote each. The highest total wins, with ties resolved by generation order. This deliberately enriches common errors. It cannot estimate performance on hidden data.

All five selectors reached the official score floor on the selected cases. We therefore also measured a sensitivity variant, `guarded_ml`, after observing saturation. It uses the same trees with a 24% offer and a 70% bound. It did not influence selection and is not independent validation.

| Method | Selected misses | Random misses | Mean across 500 draws | 5th–95th percentile |
| --- | ---: | ---: | ---: | ---: |
| Kit baseline | 90 | 77 | 78.1 | 71–85 |
| Gross mean | 92 | 90 | 84.4 | 78–90 |
| Strict | 84 | 48 | 54.8 | 46–63 |
| Lenient | 36 | 18 | 16.4 | 11–23 |
| ML | 39 | 1 | 5.1 | 2–9 |
| Guarded ML | 17 | 5 | 8.9 | 5–13 |

Each count is per 100 ledgers. A miss means an offer strictly outside the band. Coverage, point error, EMI error and degradation are recorded separately. Random controls sample uniformly from all 6,000 candidates without replacement within a draw. The single comparison draw happened to share zero selected cases. Repeated draws can overlap. Their empirical percentiles describe variation under this sampling design. They do not measure uncertainty about real borrowers.

The `generate(seed, trade, kind, months, audit=False)` API returns a case and optional proof. Choose the trade from `TRADES` and mechanism from `STRESSES`. The `train`, `pool`, `select` and `summary` functions reproduce the experiment. All seeds and full scores are in `report/zoo.json`.
