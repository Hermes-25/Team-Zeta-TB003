# Private PS-01 holdouts

Call `GENERATORS["A1"](seed)` or `GENERATORS["A2"](seed)` for 100 labelled cases. Pass `n` to vary the count. Keep labels separate from model inputs. Each generator independently shuffles blocks covering one to six months and eight occupations. Random identifiers carry no occupation or income fields.

## A1

Grocers, tiffin sellers, tailors, fruit sellers, printers, mechanics, florists and barbers serve customers on working days. Demand varies with weekends, closures and busy months. Shops collect UPI payments and periodically deposit part of their cash. They settle input bills in batches. Monthly income averages all sales less inputs and business rent over the full simulated months, including unbanked cash. This assumes replenishment at cost and ignores inventory changes.

## A2

Tutors, domestic cleaners, bookkeepers, designers, coaches, translators, attendants and cooks have recurring clients. Monthly income sums agreed fees for normal workloads. Clients cover materials. Workload fluctuations, staggered payments, arrears and travel reimbursements change observed receipts. Fees remain fixed throughout the window.

## Shared assumptions and limits

Both targets precede household expenses and debt service. Existing EMI sums scheduled instalments once per active loan, even if a debit reverses or disappears. Statements can include family transfers, savings movements, refunds, recurring bills, truncated descriptions, missing days and partial months. Draws below INR 6,500 monthly income or outside the kit’s validation limits are resampled. This selection favours visible receipts. Opening balances and credit lines are unmodelled.

The starter kit v0.9 README files and `bfb_checker.py` supplied the schema and checks. All amounts, probabilities, names and records are invented. No personal records or external datasets were used. These scenarios cannot establish population accuracy or lending safety.
