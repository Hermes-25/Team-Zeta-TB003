# Public evidence for Paycheque Finder

All submitted cases are synthetic. We use the figures below to check the scale of individual payments and earnings. They cannot establish the true income of a particular worker or validate an EMI recommendation.

Run `python tools/anchors.py` from the repository root. The script checks that the two UPI payment groups reconcile to the published total, recalculates the means and prints the survey figures. It uses only the Python standard library and the numbers transcribed below. Inference runs separately.

## How large is one UPI payment?

The National Payments Corporation of India publishes [UPI Ecosystem Statistics](https://www.npci.org.in/what-we-do/upi/upi-ecosystem-statistics). These are the **August 2025** figures from the person-to-person and person-to-merchant split and the merchant category table. The live page uses JavaScript and the displayed period can change.

| Payment group | Transactions, millions | Value, ₹ crore | Mean per payment |
| --- | ---: | ---: | ---: |
| All UPI | 20,008.31 | 2,485,472.91 | ₹1,242.22 |
| Person to person | 7,303.15 | 1,761,675.49 | ₹2,412.21 |
| Person to merchant | 12,705.16 | 723,797.42 | ₹569.69 |
| Groceries and supermarkets, MCC 5411 | 3,129.40 | 68,115.89 | ₹217.66 |
| Fast food, MCC 5814 | 1,263.07 | 14,542.00 | ₹115.13 |

One crore is ten million. Divide value in crore by volume in millions and multiply by ten to get rupees per payment. The two merchant categories are subsets. Adding them to the totals would double count payments.

The ₹569.69 merchant mean covers many trades. A grocery shop can plausibly receive much smaller individual payments. A platform can also combine many sales in one payout. These transaction averages reveal neither monthly sales per worker nor the share left after costs. Payment mode alone cannot classify an incoming transfer as earnings.

## How large are reported earnings?

The National Statistics Office, Ministry of Statistics and Programme Implementation (MoSPI), reports the following means in the [2025 Periodic Labour Force Survey annual report](https://mospi.gov.in/uploads/publications_reports/publications_reports1780040415321_0624fb13-fb47-40bc-b470-7c7e9635c3ef_PLFS_2025_F_REV_29052026.pdf#page=53), printed page 23. Use the 2025 row and the “person” columns in Statements 13 and 12, respectively. The survey covers January–December 2025.

| Survey measure | Rural | Urban | All India |
| --- | ---: | ---: | ---: |
| Self-employment gross earnings over the preceding 30 days | ₹12,266 | ₹23,012 | ₹14,861 |
| Casual labour earnings per day, excluding public works | ₹433 | ₹549 | ₹453 |

Self-employment uses current weekly status and a single question about the prior 30 days. The survey excludes zero and unreported earnings from that mean (§2.4.3.1). The national estimate comes directly from the survey. These figures do not give the distribution of stable earnings, show what appears in a bank account or tell us how many days a casual worker worked. We make no population claims from the synthetic case mix.

## What a transaction can establish

The [ReBIT Account Aggregator deposit schema v2.0.0](https://specifications.rebit.org.in/api_schema/account_aggregator/documentation/deposit_v2.0.0.html) documents amount, direction, mode, narration, timestamps and additional fields. The [PS-01 brief](https://buildforbillions.truebalance.net/#problems) and starter kit v0.9 define a smaller interface. For example, the kit omits post-transaction balances and separate NACH or ECS modes. A debit narration can suggest an instalment, but cannot establish the remaining loan term or liabilities paid elsewhere.

## Limits on use in lending

**The 20% and 40% thresholds belong to the PS-01 checker.** It compares the proposed EMI alone to the synthetic person's true income. A high score does not establish affordability or regulatory compliance. The following sources explain why this exercise stops at a recommendation.

RBI consolidated its instructions on 28 November 2025. See [RBI/2025-26/100, paragraphs 3–4](https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13170) and the [withdrawal annex, Department of Regulation, item 44](https://www.rbi.org.in/Scripts/NotificationUserWithdrawnCircular.aspx). The annex lists the standalone Digital Lending Directions of 8 May 2025. The consolidated sources for two types of lenders are the [NBFC Credit Facilities Directions](https://www.rbi.org.in/Scripts/BS_ViewMasterDirections.aspx?id=12957) (updated 15 July 2026) and [Commercial Banks Credit Facilities Directions](https://rbi.org.in/SCRIPTS/BS_ViewMasDirections.aspx?id=13156) (updated 1 October 2026).

| Where to look | Implication for a real digital loan |
| --- | --- |
| Both directions, ¶8 | A lender must obtain and record at least the borrower's age, occupation and income for a credit assessment. A credit limit increase requires an explicit request, evaluation and a record. PS-01 provides only transactions and history length. |
| Both, ¶¶9 and 12 | The lender has disclosure and complaint-handling duties, including a Key Facts Statement. A predictions file cannot perform those functions. |
| Both, ¶¶13–15 | Lending apps need a specific purpose, prior explicit consent and an audit trail. Borrowers have controls over consent and sharing. The rules restrict access to phone resources such as contacts and call logs, limit service-provider retention and require storage in India. |
| NBFC directions, Chapter V, ¶¶51–58 | For microfinance, a collateral-free loan to a household with annual income up to ₹3 lakh falls within the definition. The repayment ceiling is at most 50% of **monthly household income**, counting principal and interest on all existing and proposed loans. The lender must check indebtedness beyond one account. PS-01 lacks the household facts to apply this test. |

These references describe the limits of a synthetic prototype. They do not constitute legal advice or approval to lend.

## Attribution and reuse

MoSPI describes aggregate reports as open access under its [2026 data dissemination guidance](https://mospi.gov.in/faq) and sets out attribution and third-party limits in its [copyright policy](https://www.mospi.gov.in/CopyrightPolicy). We cite selected published statistics and link to the underlying documents. No survey microdata, customer records or source documents are distributed here. We claim no licence over third-party publications, data portals or the organisers' materials. The [competition rules](https://buildforbillions.truebalance.net/#rules) and [FAQ](https://buildforbillions.truebalance.net/#faq) govern submissions.
