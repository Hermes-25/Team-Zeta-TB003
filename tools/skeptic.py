"""Independent evidence checks for the published PS-01 statements, Python 3.11+.

Run from the repository root with python tools/skeptic.py. No generator, solver
features, labels or proof indices are used to classify the visible transactions.
The optional final solver probe operates on unlabelled copies only.
"""
import csv
import json
import re
import runpy
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from itertools import combinations
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
REPORT = BASE / "report"
PAISE = Decimal("0.01")
RAILS = {"UPI", "CASH", "NEFT", "IMPS", "ATM", "CARD", "OTHER"}
KINDS = ("receipt", "cost", "other", "emi")

# A deliberately closed vocabulary derived from reading the statements. Force
# an explicit review of new descriptions instead of accepting unknown credits.
TRADES = {
    "bike mechanic": ("BIKE SERVICE|GARAGE JOB", "AUTO SPARES|PARTS SUPPLIER"),
    "delivery rider": ("RAPIDFOOD PAYOUT|RAPIDFOOD WEEKLY|RIDER TIPS", "BIKE HIRE|RIDER FUEL"),
    "freelance designer": ("DESIGN INV|ARTWORK FEES", "PRINT VENDOR|STUDIO RENT"),
    "home tutor": ("CLASS FEES|MATHS TUITION", "TUTOR ROOM RENT|CLASS PRINTS"),
    "kirana owner": ("KIRANA SETTLE|STORE QR SETTLEMENT|SHOP SALES", "FMCG STOCK|TRADE SUPPLIES"),
    "produce vendor": ("SABZI SALE|VEG CART QR", "MANDI STOCK|VEG WHOLESALE"),
    "salary plus rides": ("SALARY STAFF PAY|DRIVE SETTLE|CAB TRIP PAYOUT", "CAB LEASE|CAB FUEL"),
    "seasonal labourer": ("HARVEST WAGES|SITE MAZDOORI", "CREW VAN|TOOL HIRE"),
    "tailor": ("ALTERATIONS|BLOUSE STITCH", "FABRIC MILL|THREAD SUPPLY"),
    "tiffin cook": ("LUNCH ORDERS|TIFFIN PLAN", "BULK RATION"),
}
SALES = {s: trade for trade, (a, _) in TRADES.items() for s in a.split("|")}
SALES.update({
    "DELIVERY FEES": "delivery rider", "SITE WAGES": "seasonal labourer",
    "TUITION": "home tutor", "STITCHING": "tailor", "VEG SALES": "produce vendor",
    "TIFFIN ORDERS": "tiffin cook", "REPAIR SERVICE": "bike mechanic",
    "DESIGN FEES": "freelance designer", "TAXI FARES": "salary plus rides",
})
INPUTS = {s: trade for trade, (_, b) in TRADES.items() for s in b.split("|")}
PERSONAL = {
    "HOME RENT", "BBPS POWER BILL", "MOBILE RECHARGE", "NACH LIFE PREMIUM",
    "HOUSEHOLD", "PHARMACY", "CANTEEN", "MARKET", "GROCERY", "DAILY MART", "ATM WDL",
}
LOAN = re.compile(r"(?:ECS LOAN EMI|EMI|NACH LOAN REPAY|LOAN INSTALMENT) (LN\d+)")
# Debit and credit descriptions share a business reference. A bank's final
# posting number is distinct and is never the linking key.
LINKS = {
    "BULK ORDER": "REV BULK ORDER",
    "TRAVEL DESK": "TRAVEL REIMB",
    "TO OWN SB": "SB SWEEP IN",
    "SOCIETY FUND REMIT": "SOCIETY FUND",
}
PATTERNS = {
    "REV BULK ORDER": "supplier reversal", "SB SWEEP IN": "own sweep",
    "TRAVEL REIMB": "expense claim", "SOCIETY FUND": "group collection",
    "CDM SELF REDEP": "cash redeposit", "GOLD LOAN BULLET DISB": "gold loan draw",
    "RD MATURITY": "deposit closure", "HOME REMITTANCE": "family support",
    "SIBLING SUPPORT": "family support",
}


def money(a):
    return Decimal(str(a)).quantize(PAISE, rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class Entry:
    i: int
    d: date
    a: Decimal
    cr: bool
    rail: str
    text: str

    @property
    def month(self):
        return self.d.isoformat()[:7]


def inspect(case):
    """Return visible evidence first. No truth or proof argument."""
    errors, flags, reasons = [], [], []
    rows, duties, tags, patterns = [], {}, set(), set()
    ref_rows = defaultdict(list)
    links, dues = defaultdict(list), defaultdict(list)
    cash, qr, cashouts, redeposits = [], [], [], []
    for i, t in enumerate(case["transactions"], 1):
        if set(t) != {"date", "amount", "direction", "mode", "narration"}:
            errors.append(f"schema@{i}")
        day, amount = date.fromisoformat(t["date"]), Decimal(str(t["amount"]))
        if (day.isoformat() != t["date"] or amount <= 0 or money(amount) != amount or
                t["direction"] not in ("credit", "debit") or t["mode"] not in RAILS):
            errors.append(f"fields@{i}")
        words = re.findall(r"[A-Z0-9]+", t["narration"].upper())
        if len(words) < 3 or words[0] != t["mode"] or not words[-1].isdigit():
            errors.append(f"statement-format@{i}")
        if words:
            ref_rows[words[-1]].append(str(i))
        text = " ".join(words[1:-1])
        r = Entry(i, day, amount, t["direction"] == "credit", t["mode"], text)
        rows.append(r)
        stem, _, token = text.rpartition(" ")
        label = stem if token.isdigit() else text
        if r.cr and label in PATTERNS:
            patterns.add(PATTERNS[label])
        loan = LOAN.fullmatch(text.removeprefix("REV "))
        if loan and text.startswith("REV ") == r.cr:
            dues[loan[1]].append(r)
        elif label in (LINKS.values() if r.cr else LINKS) and token.isdigit():
            links[(label if r.cr else LINKS[label], token)].append(r)
        elif r.cr and text == "CDM SELF REDEP":
            redeposits.append(r)
        elif not r.cr and text == "CASH WDL":
            cashouts.append(r)
        elif not r.cr and text in INPUTS:
            duties[i] = "cost"
            tags.add(INPUTS[text])
        elif not r.cr and text in PERSONAL:
            duties[i] = "personal"
        elif r.cr and label in {"HOME REMITTANCE", "SIBLING SUPPORT", "RD MATURITY", "GOLD LOAN BULLET DISB"}:
            duties[i] = "other"
        elif r.cr:
            wrapper = re.match(r"^(CASH DEP|CDM BRANCH|QR\d+)(?: |$)", text)
            detail = text[wrapper.end():] if wrapper else text
            if wrapper and r.rail != ("UPI" if wrapper[1].startswith("QR") else "CASH"):
                errors.append(f"rail@{i}")
            if detail in SALES:
                tags.add(SALES[detail])
                duties[i] = "receipt"
                if r.rail == "CASH" and re.search(r"SETTLE|PAYOUT|WEEKLY|SALARY| QR", detail):
                    flags.append("cash_wording")
            elif wrapper and not detail:
                (qr if wrapper[1].startswith("QR") else cash).append(r)
                duties[i] = "receipt"
        if i not in duties and not (loan or label in (LINKS.values() if r.cr else LINKS)
                                    or text in ("CDM SELF REDEP", "CASH WDL")):
            errors.append(f"unclassified@{i}")

    months = sorted({r.month for r in rows})
    counts = Counter(r.month for r in rows)
    seq = [int(s[:4]) * 12 + int(s[5:]) for s in months]
    if len(months) != case["months_available"] or not 1 <= len(months) <= 6 or min(counts.values()) < 15:
        errors.append("months")
    if max(seq) - min(seq) + 1 != len(months):
        errors.append("gap")
    if rows != sorted(rows, key=lambda r: r.d):
        flags.append("order")
    if len(months) == 1:
        flags.append("one_month")
    repeated = ["/".join(items) for items in ref_rows.values() if len(items) > 1]
    if repeated:
        flags.append("reused_suffix")

    for (kind, ref), linked in links.items():
        plus = [r for r in linked if r.cr]
        minus = [r for r in linked if not r.cr]
        group = kind == "SOCIETY FUND"
        if (len(minus) != 1 or not plus or (len(plus) < 2 if group else len(plus) != 1) or
                sum(r.a for r in plus) != minus[0].a or
                any(not 0 < (r.d - minus[0].d).days * (-1 if group else 1) <= 31 for r in plus)):
            errors.append(f"unbalanced-{ref}")
        for r in linked:
            duties[r.i] = "other" if r.cr else "offset"
    for r in redeposits:
        hits = [x for x in cashouts if x.a == r.a and 0 < (r.d - x.d).days <= 7]
        if len(hits) != 1:
            errors.append(f"redeposit@{r.i}")
            continue
        duties[r.i], duties[hits[0].i] = "other", "offset"
        cashouts.remove(hits[0])
    if cashouts:
        errors.append("unpaired-cash")
    emi = Decimal(0)
    retries = []
    for account, stream in dues.items():
        if len({r.a for r in stream}) != 1:
            errors.append(f"variable-{account}")
        emi += stream[0].a
        for month in months:
            paid = [r for r in stream if r.month == month]
            if [r.cr for r in paid] == [False, True, False] and paid[0].d < paid[1].d < paid[2].d:
                duties[paid[0].i], duties[paid[1].i] = "offset", "other"
                retries.append("/".join(str(r.i) for r in paid))
            elif [r.cr for r in paid] != [False]:
                errors.append(f"instalment-{account}-{month}")
                continue
            duties[paid[-1].i] = "emi"
    if len(duties) != len(rows):
        errors.append("unresolved-rows")
    if len(tags) != 1:
        errors.append("trade-evidence")
    trade = next(iter(sorted(tags)), "unknown")
    if len(patterns) > 1:
        errors.append("mixed-pattern")
    by_kind = {k: {i for i, v in duties.items() if v == k} for k in KINDS}
    plain = {r.i for r in cash + qr}
    nets, missing = [], []
    sums = Counter()
    for month in months:
        within = [r for r in rows if r.month == month]
        sales = [r for r in within if r.i in by_kind["receipt"]]
        inputs = [r for r in within if r.i in by_kind["cost"]]
        if not sales or not inputs:
            errors.append("missing-work-" + month)
        if not any(r.i not in plain for r in sales):
            missing.append(month)
        if sum(r.text in ("TUTOR ROOM RENT", "STUDIO RENT", "CAB LEASE") for r in inputs) > 1:
            flags.append("split_rent")
        gross, out = sum(r.a for r in sales), sum(r.a for r in inputs)
        sums["gross"] += gross
        sums["cost"] += out
        nets.append(gross - out)
    total = sum(nets)
    income = money(total / len(months))
    if income <= 0 or emi > income * Decimal("0.8") or income * len(months) > sum(r.a for r in rows if r.cr) * Decimal("1.5"):
        errors.append("truth-limits")
    loose = sum(r.a for r in cash + qr)
    grocery = [r for r in rows if not r.cr and r.text in ("GROCERY", "MARKET", "DAILY MART")]
    collisions = [f"{x.i}/{r.i}" for r in cash for x in rows if x.rail == "ATM" and not x.cr
                  and x.a == r.a and 0 <= (r.d - x.d).days <= 5]
    if missing:
        reasons.append("no_work_cue")
    if collisions:
        reasons.append("cash_match")
    if loose >= total:
        reasons.append("plain_ge_net")
    elif 2 * loose >= total:
        flags.append("plain_ge_half")
    if 2 * loose >= sums["gross"]:
        reasons.append("plain_majority")
    if min(nets) * 2 < max(nets):
        flags.append("wide_range")
    food_trade = trade in {"kirana owner", "produce vendor", "tiffin cook"}
    if food_trade and grocery:
        flags.append("food_spend")
        if sum(r.a for r in grocery) * 5 >= total:
            reasons.append("food_ge_20pct")
    if "expense claim" in patterns and sum(r.a for r in rows if r.text.startswith("TRAVEL REIMB")) >= total / 2:
        flags.append("large_claim")
    if len(months) == 1 and emi:
        flags.append("emi_once")
    daily = Counter()
    for r in rows:
        daily[r.d] += r.a if r.cr else -r.a
    balance = low = Decimal(0)
    for d in sorted(daily):
        balance += daily[d]
        low = min(low, balance)
    if balance < 0:
        flags.append("net_outflow")
    if -low > 2 * income:
        flags.append("large_float")

    def indices(entries):
        return " ".join(str(r.i) for r in entries)

    banked = [r for r in rows if r.rail == "CASH" and r.i in by_kind["receipt"]]
    qr_paid = [r for r in rows if re.match(r"QR\d+", r.text) and r.i in by_kind["receipt"]]
    if sum(r.a for r in banked) >= total:
        flags.append("cash_ge_net")
    record = dict(case_id=case["case_id"], borrower=trade, mechanism="", months=len(months),
                  transactions=len(rows), min_month_rows=min(counts.values()), repeated_suffix_rows=" ".join(repeated),
                  gross=sums["gross"], costs=sums["cost"], income=income,
                  monthly_net=" ".join(map(str, nets)), emi=emi, loans=len(dues), retries=" ".join(retries),
                  links=len(links) + len(redeposits), banked_cash=sum(r.a for r in banked),
                  qr_code_receipts=sum(r.a for r in qr_paid), plain_cash=sum(r.a for r in cash), plain_qr=sum(r.a for r in qr),
                  plain_cash_rows=indices(cash), plain_qr_rows=indices(qr), atm_cash_pairs=" ".join(collisions),
                  months_without_cue=" ".join(missing), income_without_plain=money((total - loose) / len(months)),
                  food_rows=indices(grocery),
                  income_if_food_costs=money((total - sum(r.a for r in grocery)) / len(months)),
                  closing_change=money(balance), opening_needed=money(-low))
    # Relative dates remove shifts in observation year/month. Keep duplicate
    # postings in the multiset and remove inconsequential reference differences.
    shape = Counter((r.d.year * 12 + r.d.month - seq[0], r.d.day, r.cr, r.rail,
                     re.sub(r"\d+", "#", r.text), r.a) for r in rows)
    return record, by_kind, patterns, shape, errors, reasons, flags


def reconcile(case, proof, evidence):
    """Only here do we compare the independent classification with submitted labels."""
    row, kinds, patterns, shape, errors, reasons, flags = evidence
    cid = row["case_id"]
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", cid):
        errors.append("id")
    if (set(case) != {"case_id", "transactions", "months_available", "truth"} or
            set(case["truth"]) != {"true_monthly_income", "existing_emi"}):
        errors.append("metadata")
    for field, key in (("income", "true_monthly_income"), ("emi", "existing_emi")):
        if Decimal(str(case["truth"][key])) != row[field]:
            errors.append("label-" + field)
        if Decimal(proof[field]) != row[field]:
            errors.append("proof-" + field)
    if proof["borrower"] != row["borrower"] or int(proof["months"]) != row["months"]:
        errors.append("proof-description")
    row["mechanism"] = proof["mechanism"]
    if patterns != (set() if row["mechanism"] in ("ordinary", "seasonal peak") else {row["mechanism"]}):
        errors.append("proof-pattern")
    if row["mechanism"] == "seasonal peak" and row["months"] == 1:
        reasons.append("unobservable_peak")
    for kind in KINDS:
        marked = [int(i) for i in proof[kind + "_rows"].split()]
        if sorted(marked) != sorted(kinds[kind]):
            errors.append("proof-" + kind + "-rows")


def duplicates(audits):
    closest = {cid: (-1, "") for cid in audits}
    for left, right in combinations(audits, 2):
        a, b = audits[left][3], audits[right][3]
        share = (a & b).total() / min(a.total(), b.total())
        for cur, other in ((left, right), (right, left)):
            closest[cur] = max(closest[cur], (share, other))
            if a == b:
                audits[cur][4].append("duplicate")
            elif share >= 0.8:
                audits[cur][5].append("near_duplicate")
    for cid, (share, neighbor) in closest.items():
        audits[cid][0].update(closest_case=neighbor, normalized_overlap=f"{share:.4f}")


def balance_check(audits):
    """Check the design claimed in the test case README, apart from PS-01 validity."""
    quota = Counter({1: 2, 2: 2, 3: 1, 4: 1, 5: 2, 6: 2})
    expected = Counter(set(PATTERNS.values()) | {"ordinary", "seasonal peak"})
    for trade in TRADES:
        subset = [a for a in audits.values() if a[0]["borrower"] == trade]
        if (Counter(a[0]["months"] for a in subset) != quota or
                Counter(a[0]["mechanism"] for a in subset) != expected):
            for evidence in subset:
                evidence[4].append("design-grid")


def probe(public, audits):
    """Evaluate robustness separately, after the evidence review is complete."""
    runner = runpy.run_path(str(BASE / "run.py"))
    infer = runner["estimate"]
    for j, case in enumerate(public, 1):
        row, kinds, _, _, _, reasons, flags = audits[case["case_id"]]
        data = case["transactions"]
        base = infer(case)
        altered = [dict(t, narration=re.sub(r"\d+$", str(100000 + i), t["narration"]))
                   for i, t in enumerate(data)]
        mutated = dict(case, case_id=f"review-{j:03d}", transactions=altered[::-1])
        invariant = infer(mutated) == base
        if not invariant:
            reasons.append("identity_probe")
        row["invariant"] = int(invariant)
        for k in ("cost", "other"):
            masked = [dict(t, narration=f"{t['mode']}/PARTY/{i:06d}") if i in kinds[k] else t
                      for i, t in enumerate(data, 1)]
            output = infer(dict(case, transactions=masked))
            row["masked_" + k + "_cap"] = money(output[3])
        row["cap"] = money(base[3])
        if row["cap"] + row["emi"] > Decimal("0.4") * row["income"]:
            flags.append("combined_gt_40pct")
    return runner.get("CHAMPION", "default")


def summarize(records, champion):
    n = len(records)
    total = sum(r["transactions"] for r in records)
    months = sum(r["months"] for r in records)
    flags = Counter(key for r in records for key in r["flags"].split())
    counts = Counter(r["status"] for r in records)
    n_emi = sum(bool(r["emi"]) for r in records)
    retried = sum(len(r["retries"].split()) for r in records)
    linked = sum(r["links"] for r in records)
    worst = max(records, key=lambda r: float(r["normalized_overlap"]))
    float_case = max(records, key=lambda r: r["opening_needed"] / r["income"])
    food = [r for r in records if "food_spend" in r["flags"].split()]
    worst_food = min(food, key=lambda r: r["income_if_food_costs"] / r["income"])
    peak = [r["case_id"] for r in records if "unobservable_peak" in r["flags"].split()]
    one = flags["one_month"]
    plain_cash = sum(bool(r["plain_cash"]) for r in records)
    plain_qr = sum(bool(r["plain_qr"]) for r in records)
    def over(k):
        return sum(r[k] > Decimal("0.4") * r["income"] for r in records)
    return f"""# Independent review of the selected statements

The audit reconstructed {total:,} transactions across {months} account-months from the visible descriptions and dates. Of {n} statements, **{counts['conflict']} have conflicting evidence**, **{counts['review']} merit a closer look** and **{counts['conditional']} reconcile subject to the assumptions below**. These findings concern the evidence for each label. They cannot certify affordability or performance on unfamiliar statements.

## What the statements support

The audit classifies each transaction before comparing its role with the submitted proof or truth. It uses a separate, closed list of descriptions built with access to these statements and their proof. This limits the exercise to consistency checking. A new description requires review. Receipt and input tags must indicate the same trade. The calculation subtracts direct inputs from earned receipts, averages all observed months including peaks and rounds to paise. Each proof column must match the independently inferred row numbers, including multiplicity.

The audit checks {linked} linked events. Sweeps, supplier reversals and expense claims need a matching earlier debit with the same business reference and amount. Pooled credits must sum to a later remittance with the same reference. Self-redeposits need a unique prior cash withdrawal within seven days. The review also checks {n_emi} accounts with a monthly instalment, including {sum(r['loans'] > 1 for r in records)} with multiple loans. It requires one successful debit per loan number per month at a fixed amount. In {retried} retries the first debit and corresponding credit cancel before the successful debit. Life premiums and a bullet-loan disbursement do not establish an instalment. The statements cannot rule out debt paid elsewhere.

## Where interpretation matters

| Evidence | Cases | What to verify |
| --- | ---: | --- |
| Single month | {one} | Monthly recurrence is unconfirmed for {flags['emi_once']} instalment cases. |
| One-month seasonal peak | {len(peak)} | The observed net is measurable. A usual month cannot be inferred from this window. |
| Cash receipts at least as large as net income | {flags['cash_ge_net']} | Verify the business source of deposits. A description alone cannot establish it. |
| Plain cash or QR | {plain_cash} cash, {plain_qr} QR | {flags['no_work_cue']} accounts lack a tagged receipt in at least one month. {flags['cash_match']} have a plain deposit equal to a withdrawal within five days. |
| Food businesses with supermarket or market debits | {len(food)} | If all such debits were inputs, income would fall by at least 20% for {flags['food_ge_20pct']} accounts. |
| Repeated room, studio or cab charges in a month | {flags['split_rent']} | Confirm these are separate bookings or split payments. |
| Reused numeric posting suffix | {flags['reused_suffix']} | Rows with the same final digits can represent separate payments. Link on business references and amounts. |
| Reimbursed travel at least half of total net earnings | {flags['large_claim']} | Matching amounts explain exclusion, but the scale of travel merits evidence. |
| Highest monthly net above twice the lowest | {flags['wide_range']} | An average can conceal volatility. |
| Net account outflow | {flags['net_outflow']} | Opening funds may be necessary even with positive earnings. |
| Opening funds above two months of earnings | {flags['large_float']} | No opening balance is provided. This is a liquidity assumption. |

In {worst_food['case_id']}, counting all GROCERY, DAILY MART and MARKET debits as direct costs changes monthly income from INR {worst_food['income']:,.2f} to INR {worst_food['income_if_food_costs']:,.2f}. This intentionally extreme sensitivity check is most relevant to produce, grocery retail and tiffin work. Receipts or separate household payment tags could resolve it. In {float_case['case_id']}, a starting balance of INR {float_case['opening_needed']:,.2f} would keep every day-end balance nonnegative, against monthly income of INR {float_case['income']:,.2f}. Same-day posting order could require more. The one-month peak scenarios are {', '.join(peak) or 'absent'}.

## Repetition, selection and leakage

The audit compared all {n * (n - 1) // 2:,} statement pairs as multisets after aligning their first calendar month and removing posting references and description digits. A match requires the same relative month, day, direction, rail, normalized wording and amount. The largest overlap was {float(worst['normalized_overlap']):.1%} of the shorter account, between {worst['case_id']} and {worst['closest_case']}. A normalized duplicate is a conflict. At least 80% overlap otherwise triggers review. This test misses scaled copies and common templates.

The shortest month contains {min(r['min_month_rows'] for r in records)} transactions. The audit checks that each trade has one account in each scenario, two statements each of 1, 2, 5 and 6 months and one each of 3 and 4 months. History lengths can still differ by scenario. This sampling design and selection for difficulty limit inference about real borrowers. Repeated phrasing and unusually descriptive deposits give text rules an advantage.

After reconstruction, the audit called the **{champion}** policy on inputs with truth removed. Changing the case ID, reversing row order and replacing final posting references together preserved all four estimates in {sum(r['invariant'] for r in records)}/{n} cases. This checks an obvious shortcut only. The audit cannot establish how the rules were developed or exclude shared terminology.

| Description available to the solver | Proposed instalment above 40% of income |
| --- | ---: |
| Original | {over('cap')} |
| Generic descriptions for direct costs | {over('masked_cost_cap')} |
| Generic descriptions for excluded credits | {over('masked_other_cap')} |

These sensitivity checks replace selected descriptions with the payment mode, PARTY and a reference number. The independent classification chooses the rows. Their amounts and economic meaning stay fixed. The results measure reliance on narration.

The checker compares the proposed instalment alone with 40% of income. Adding existing instalments to the proposal exceeds that share in {flags['combined_gt_40pct']} cases. This separate diagnostic carries no contest penalty. Household commitments, unobserved liabilities and opening balances still matter.

## Reading the case file

Run `python tools/skeptic.py` from the repository root to regenerate `report/review.csv` and this note. Each CSV row shows gross work receipts and costs over the full window, monthly net amounts in date order, reconstructed income and EMI, row-level concerns, scenario sensitivities and probe results in rupees. Rows are one-based within a statement. Slashes link related rows. `food_rows` lists grocery and market debits for the sensitivity check. `opening_needed` is the largest cumulative day-end shortfall. `normalized_overlap` is a fraction. An empty error field means the submitted arithmetic and evidence checks agreed under these conventions.

The review prioritizes contradictory evidence, then material ambiguities. The 20% grocery sensitivity for food trades, one-month peak, missing work cue, ambiguous withdrawal match, plain receipts covering half of gross or all of net, unusually close duplicates and a changed identity probe trigger closer inspection. Remaining flags are context for interpretation. The reviewer chose these thresholds for triage.
"""


def main():
    with (BASE / "testcases" / "cases.jsonl").open(encoding="utf-8-sig") as stream:
        cases = [json.loads(line) for line in stream if line.strip()]
    public = [{k: c[k] for k in ("case_id", "months_available", "transactions")} for c in cases]
    audits = {c["case_id"]: inspect(c) for c in public}
    with (REPORT / "proof.csv").open(encoding="utf-8-sig", newline="") as stream:
        proof_rows = list(csv.DictReader(stream))
    proofs = {p["case_id"]: p for p in proof_rows}
    if not (len(cases) == len(audits) == len(proof_rows) == len(proofs) == 100 and proofs.keys() == audits.keys()):
        raise SystemExit("Expected exactly 100 distinct matching statement and proof IDs")
    for case in cases:
        cid = case["case_id"]
        reconcile(case, proofs[cid], audits[cid])
    duplicates(audits)
    balance_check(audits)
    champion = probe(public, audits)
    records = []
    for data, _, _, _, errors, reasons, flags in audits.values():
        status = "conflict" if errors else "review" if reasons else "conditional"
        row = dict(case_id=data["case_id"], status=status, errors=" ".join(sorted(set(errors))),
                   flags=" ".join(sorted(set(flags + reasons))), **{k: v for k, v in data.items() if k != "case_id"})
        records.append(row)
    note = summarize(records, champion)
    with (REPORT / "review.csv").open("w", encoding="utf8", newline="") as target:
        out = csv.DictWriter(target, fieldnames=records[0], lineterminator="\n")
        out.writeheader()
        out.writerows(records)
    (REPORT / "review.md").write_text(note, encoding="utf8", newline="\n")
    print(champion, dict(Counter(r["status"] for r in records)))
    if any(r["errors"] for r in records):
        raise SystemExit("Conflicting evidence found. See report/review.csv")


if __name__ == "__main__":
    main()
