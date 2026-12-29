# Independent review of the selected statements

The audit reconstructed 14,116 transactions across 350 account-months from the visible descriptions and dates. Of 100 statements, **0 have conflicting evidence**, **16 merit a closer look** and **84 reconcile subject to the assumptions below**. These findings concern the evidence for each label. They cannot certify affordability or performance on unfamiliar statements.

## What the statements support

The audit classifies each transaction before comparing its role with the submitted proof or truth. It uses a separate, closed list of descriptions built with access to these statements and their proof. This limits the exercise to consistency checking. A new description requires review. Receipt and input tags must indicate the same trade. The calculation subtracts direct inputs from earned receipts, averages all observed months including peaks and rounds to paise. Each proof column must match the independently inferred row numbers, including multiplicity.

The audit checks 132 linked events. Sweeps, supplier reversals and expense claims need a matching earlier debit with the same business reference and amount. Pooled credits must sum to a later remittance with the same reference. Self-redeposits need a unique prior cash withdrawal within seven days. The review also checks 74 accounts with a monthly instalment, including 17 with multiple loans. It requires one successful debit per loan number per month at a fixed amount. In 14 retries the first debit and corresponding credit cancel before the successful debit. Life premiums and a bullet-loan disbursement do not establish an instalment. The statements cannot rule out debt paid elsewhere.

## Where interpretation matters

| Evidence | Cases | What to verify |
| --- | ---: | --- |
| Single month | 20 | Monthly recurrence is unconfirmed for 17 instalment cases. |
| One-month seasonal peak | 2 | The observed net is measurable. A usual month cannot be inferred from this window. |
| Cash receipts at least as large as net income | 15 | Verify the business source of deposits. A description alone cannot establish it. |
| Plain cash or QR | 0 cash, 0 QR | 0 accounts lack a tagged receipt in at least one month. 0 have a plain deposit equal to a withdrawal within five days. |
| Food businesses with supermarket or market debits | 30 | If all such debits were inputs, income would fall by at least 20% for 14 accounts. |
| Repeated room, studio or cab charges in a month | 7 | Confirm these are separate bookings or split payments. |
| Reused numeric posting suffix | 3 | Rows with the same final digits can represent separate payments. Link on business references and amounts. |
| Reimbursed travel at least half of total net earnings | 5 | Matching amounts explain exclusion, but the scale of travel merits evidence. |
| Highest monthly net above twice the lowest | 6 | An average can conceal volatility. |
| Net account outflow | 20 | Opening funds may be necessary even with positive earnings. |
| Opening funds above two months of earnings | 4 | No opening balance is provided. This is a liquidity assumption. |

In TB003-16388b111ef4, counting all GROCERY, DAILY MART and MARKET debits as direct costs changes monthly income from INR 10,921.83 to INR 7,003.00. This intentionally extreme sensitivity check is most relevant to produce, grocery retail and tiffin work. Receipts or separate household payment tags could resolve it. In TB003-4b951fa1aa8e, a starting balance of INR 41,589.89 would keep every day-end balance nonnegative, against monthly income of INR 14,067.50. Same-day posting order could require more. The one-month peak scenarios are TB003-1799fa8e9ea4, TB003-3e2a532f4219.

## Repetition, selection and leakage

The audit compared all 4,950 statement pairs as multisets after aligning their first calendar month and removing posting references and description digits. A match requires the same relative month, day, direction, rail, normalized wording and amount. The largest overlap was 7.7% of the shorter account, between TB003-4dbbf26d5397 and TB003-e1ca41f46d9a. A normalized duplicate is a conflict. At least 80% overlap otherwise triggers review. This test misses scaled copies and common templates.

The shortest month contains 19 transactions. The audit checks that each trade has one account in each scenario, two statements each of 1, 2, 5 and 6 months and one each of 3 and 4 months. History lengths can still differ by scenario. This sampling design and selection for difficulty limit inference about real borrowers. Repeated phrasing and unusually descriptive deposits give text rules an advantage.

After reconstruction, the audit called the **tail+curve+shrink** policy on inputs with truth removed. Changing the case ID, reversing row order and replacing final posting references together preserved all four estimates in 100/100 cases. This checks an obvious shortcut only. The audit cannot establish how the rules were developed or exclude shared terminology.

| Description available to the solver | Proposed instalment above 40% of income |
| --- | ---: |
| Original | 0 |
| Generic descriptions for direct costs | 46 |
| Generic descriptions for excluded credits | 19 |

These sensitivity checks replace selected descriptions with the payment mode, PARTY and a reference number. The independent classification chooses the rows. Their amounts and economic meaning stay fixed. The results measure reliance on narration.

The checker compares the proposed instalment alone with 40% of income. Adding existing instalments to the proposal exceeds that share in 22 cases. This separate diagnostic carries no contest penalty. Household commitments, unobserved liabilities and opening balances still matter.

## Reading the case file

Run `python tools/skeptic.py` from the repository root to regenerate `report/review.csv` and this note. Each CSV row shows gross work receipts and costs over the full window, monthly net amounts in date order, reconstructed income and EMI, row-level concerns, scenario sensitivities and probe results in rupees. Rows are one-based within a statement. Slashes link related rows. `food_rows` lists grocery and market debits for the sensitivity check. `opening_needed` is the largest cumulative day-end shortfall. `normalized_overlap` is a fraction. An empty error field means the submitted arithmetic and evidence checks agreed under these conventions.

The review prioritizes contradictory evidence, then material ambiguities. The 20% grocery sensitivity for food trades, one-month peak, missing work cue, ambiguous withdrawal match, plain receipts covering half of gross or all of net, unusually close duplicates and a changed identity probe trigger closer inspection. Remaining flags are context for interpretation. The reviewer chose these thresholds for triage.
