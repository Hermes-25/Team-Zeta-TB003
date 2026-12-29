# Development cases for PS-01

From this directory, import `GENERATORS` from `dev`. Each callable takes a seed and an optional case count. For example, `GENERATORS["D1"](42)` returns 100 labelled dictionaries. Remove each truth block before prediction. Reserve fresh sources for final evaluation because these two sets support development.

All profiles, rates, ticket sizes, shocks, references and descriptions are invented assumptions. They do not estimate the prevalence or economics of any real population. The generators use independent random streams, share only formatting and calendar helpers, and never read borrower records. Each covers one to six consecutive calendar months. Amounts are rupees.

## D1 · Daily markets

Eight trades span flowers, metered rides, laundry, mobile repair, tea and snacks, mehendi, vegetables and printing. Working days drive order counts. A weekly day off, a short interruption, seasonal demand and a change in typical volume affect sales. Each sale goes to UPI or the cash drawer. Periodic deposits omit a small share retained in cash. Direct input payments track sales over each deposit cycle. Household spending, transfers between accounts, occasional unrelated credits and loan instalments also appear.

The label averages sales less direct inputs across the observed months. It includes the retained cash. No personal expense or loan payment reduces this business income. This convention reflects realised earnings over the window, including any temporary peaks.

## D2 · Service contracts

Tuition, cleaning, school transport, design, site labour, tiffin and delivery work use customer agreements with different payment schedules. Attendance and changing contract rates affect the amount earned. Some receipts arrive the following month, with all dues cleared by the window end. Group collections, reversals, special bonuses, rent and up to two loans complicate the statement.

The label uses earned fees less direct expenses in the month of work. Each earlier month receives 75% of the weight of its successor, normalised across all months. This favours more recent contract terms. Exceptional project payments and bonuses do not contribute to recurring income. In both sets the EMI label sums contractual monthly instalments. No simulated account balance or future repayment outcome is assumed.
