"""PS-01 synthetic challenge. Rebuild with python -m arena.challenge, audit with --check."""
import argparse
import csv
import json
import math
import random
import re
import runpy
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple


ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "testcases" / "cases.jsonl"
PROOF = ROOT / "report" / "proof.csv"
ZOO = ROOT / "report" / "zoo.json"
SEEDS = dict(layout=39581, train=1300000, pool=2700000, forest=8065,
             control=48391, repeat=97834, shuffle=11303)
PER_SLOT = 60
TRAIN_SIZE = 2000
REPEATS = 500


class Trade(NamedTuple):
    name: str
    work: str
    inputs: str
    cost_range: tuple
    channels: tuple
    lots: tuple
    cash_max: float


# Cost share of banked receipts. Lot counts describe settlements, not units sold.
TRADES = (
    Trade("delivery rider", "RAPIDFOOD PAYOUT|RAPIDFOOD WEEKLY", "RIDER FUEL|BIKE HIRE",
          (.13, .32), ("IMPS", "NEFT"), (4, 5), .21),
    Trade("seasonal labourer", "SITE MAZDOORI|HARVEST WAGES", "CREW VAN|TOOL HIRE",
          (.02, .11), ("UPI", "IMPS"), (2, 7), .59),
    Trade("home tutor", "MATHS TUITION|CLASS FEES", "CLASS PRINTS|TUTOR ROOM RENT",
          (.04, .19), ("UPI",), (7, 16), .42),
    Trade("tailor", "BLOUSE STITCH|ALTERATIONS", "FABRIC MILL|THREAD SUPPLY",
          (.16, .49), ("UPI",), (14, 33), .56),
    Trade("produce vendor", "VEG CART QR|SABZI SALE", "MANDI STOCK|VEG WHOLESALE",
          (.46, .69), ("UPI",), (38, 78), .62),
    Trade("kirana owner", "STORE QR SETTLEMENT|KIRANA SETTLE", "FMCG STOCK|TRADE SUPPLIES",
          (.57, .79), ("NEFT", "IMPS"), (16, 26), .44),
    Trade("tiffin cook", "TIFFIN PLAN|LUNCH ORDERS", "KITCHEN SUPPLIES|BULK RATION",
          (.29, .59), ("UPI", "IMPS"), (9, 21), .51),
    Trade("bike mechanic", "GARAGE JOB|BIKE SERVICE", "AUTO SPARES|PARTS SUPPLIER",
          (.23, .52), ("UPI",), (8, 20), .51),
    Trade("freelance designer", "DESIGN INV|ARTWORK FEES", "STUDIO RENT|PRINT VENDOR",
          (.05, .28), ("NEFT", "IMPS", "UPI"), (2, 6), .13),
    Trade("salary plus rides", "CAB TRIP PAYOUT|DRIVE SETTLE", "CAB FUEL|CAB LEASE",
          (.05, .14), ("IMPS", "NEFT"), (3, 5), .12),
)
STRESSES = ("ordinary", "own sweep", "family support", "supplier reversal",
            "cash redeposit", "expense claim", "deposit closure", "group collection",
            "gold loan draw", "seasonal peak")


def allocate(rng, total, n, unit=1):
    """Split a cash amount without rounding drift."""
    weights = [rng.uniform(.35, 1.8) for _ in range(n)]
    amounts = [unit * round(total * w / sum(weights) / unit) for w in weights]
    amounts[amounts.index(max(amounts))] += total - sum(amounts)
    assert min(amounts) > 0
    return amounts


def stress(put, rng, kind, base, active, family, usual):
    """Generate visible non-earnings. No artificial labels go into narrations."""
    if not active:
        return
    amt = 100 * round(base * rng.uniform(.23, .82) / 100)
    day = rng.randint(3, 20)
    ref = str(rng.randint(10000, 99999))
    if kind == "own sweep":
        put(day, amt, "IMPS", "TO OWN SB " + ref)
        put(day + 5, amt, "NEFT", "SB SWEEP IN " + ref, "other")
    elif kind == "family support":
        put(day, usual, "UPI", family, "other")
    elif kind == "supplier reversal":
        put(day, amt, "UPI", "BULK ORDER " + ref)
        put(day + 1, amt, "UPI", "REV BULK ORDER " + ref, "other")
    elif kind == "cash redeposit":
        amt = min(10000, amt)
        put(day, amt, "ATM", "CASH WDL")
        put(day + 2, amt, "CASH", "CDM SELF REDEP", "other")
    elif kind == "expense claim":
        put(day, amt, "CARD", "TRAVEL DESK " + ref)
        put(day + 6, amt, "IMPS", "TRAVEL REIMB " + ref, "other")
    elif kind == "deposit closure":
        put(day, 3 * amt, "OTHER", "RD MATURITY " + ref, "other")
    elif kind == "group collection":
        parts = allocate(rng, amt, rng.randint(3, 6), 10)
        for i, part in enumerate(parts):
            put(day + i, part, "UPI", "SOCIETY FUND " + ref, "other")
        put(day + 7, amt, "NEFT", "SOCIETY FUND REMIT " + ref)
    elif kind == "gold loan draw":
        put(day, 4 * amt, "NEFT", "GOLD LOAN BULLET DISB " + ref, "other")


def generate(seed, trade, kind, months, audit=False):
    """Return a kit case and optional sidecar, with no files read or written."""
    rng = random.Random(seed)
    first = rng.randrange(2024 * 12, 2026 * 12 + 7 - months)
    base = 100 * rng.randint(118, 346)
    cost = rng.uniform(*trade.cost_range)
    cash = rng.uniform(.06, trade.cash_max)
    peak = rng.randrange(months)
    family = rng.choice(["FAMILY HELP", "FAMILY TFR", "SIBLING SUPPORT", "HOME REMITTANCE"])
    support = 500 * round(base * rng.uniform(.13, .61) / 500)
    rented = 500 * round(base * rng.uniform(.1, .24) / 500)
    payer = rng.choice(trade.work.split("|"))
    supplier = rng.choice(trade.inputs.split("|"))
    payroll = round(base * rng.uniform(.51, .76))
    instalments = []
    for j in range(rng.choices([0, 1, 2], [30, 53, 17])[0]):
        label = rng.choice(["EMI", "LOAN INSTALMENT", "NACH LOAN REPAY", "ECS LOAN EMI"])
        amount = round(base * rng.uniform(.045, .16 if j == 0 else .10))
        instalments.append((rng.randint(4, 11) + j * 10, amount, label + " LN" + str(rng.randint(101, 999))))
    retry = rng.random() < .21
    insurance = rng.choice([0, 0, 425, 690, 840, 1199])
    events = []
    earned = 0
    for k in range(months):
        year, m = divmod(first + k, 12)

        def put(day, amount, mode, text, role="personal"):
            nonlocal earned
            credit = role in ("receipt", "other")
            if role in ("receipt", "cost"):
                earned += amount if credit else -amount
            sep = rng.choice(["/", "/", "-", " "])
            note = sep.join([mode, text, str(rng.randint(100000, 999999))])
            if rng.random() < .17:
                note = note.lower()
            events.append((dict(date=date(year, m + 1, day).isoformat(), amount=amount,
                                direction="credit" if credit else "debit", mode=mode,
                                narration=note), role))

        factor = rng.uniform(.55, 1.44) if trade.name == "seasonal labourer" else rng.uniform(.84, 1.16)
        if kind == "seasonal peak" and k == peak:
            factor *= rng.uniform(1.36, 1.91)
        gross = round(base * factor / (1 - cost))
        operating = round(gross * cost * rng.uniform(.93, 1.07))
        # Heavier input purchases occur in multiple batches.
        for amount in allocate(rng, operating, min(7, 1 + operating // 5500)):
            put(rng.randint(1, 27), amount, rng.choice(["UPI", "NEFT"]), supplier, "cost")
        if trade.name == "salary plus rides":
            put(rng.choice([1, 2, 3]), payroll, "NEFT", "SALARY STAFF PAY", "receipt")
            gross -= payroll
        physical = max(100, 100 * round(gross * cash / 100))
        for amount in allocate(rng, physical, 1 + physical // 6500, 100):
            # Simulated business pay-in slip with a purpose field. Deposit channel alone
            # cannot distinguish fresh earnings from personal cash or an ATM return.
            purpose = ("DELIVERY FEES", "SITE WAGES", "TUITION", "STITCHING",
                       "VEG SALES", "SHOP SALES", "TIFFIN ORDERS", "REPAIR SERVICE",
                       "DESIGN FEES", "TAXI FARES")[TRADES.index(trade)]
            put(rng.randint(4, 28), amount, "CASH", rng.choice(["CASH DEP ", "CDM BRANCH "])+purpose, "receipt")
        lots = rng.randint(*trade.lots)
        payments = allocate(rng, gross - physical, lots)
        for i, amount in enumerate(payments):
            channel = rng.choice(trade.channels)
            day = min(28, round((i + .85) * 28 / lots)) if channel != "UPI" else rng.randint(1, 28)
            text = payer
            if channel == "UPI" and rng.random() < .44:
                text = "QR" + str(rng.randint(100, 999)) + " " + payer
            put(day, amount, channel, text, "receipt")

        singleton = kind in ("deposit closure", "gold loan draw", "supplier reversal")
        active = k == peak or (not singleton and rng.random() < .72)
        stress(put, rng, kind, base, active, family, support)
        for j, (day, amount, name) in enumerate(instalments):
            if retry and k == peak and j == 0:
                put(day, amount, "OTHER", name)
                put(day + 1, amount, "OTHER", "REV " + name, "other")
                day += 3
            put(day, amount, "OTHER", name, "emi")
        if insurance:
            put(16, insurance, "OTHER", "NACH LIFE PREMIUM")
        put(rng.randint(2, 6), rented, "UPI", "HOME RENT")
        put(rng.randint(8, 18), round(rng.uniform(378, 1620), 2), "UPI", "BBPS POWER BILL")
        put(rng.randint(1, 28), rng.choice([199, 249, 299, 349]), "CARD", "MOBILE RECHARGE")
        put(rng.randint(8, 28), 500 * rng.randint(1, 5), "ATM", "ATM WDL")
        for _ in range(rng.randint(8, 18)):
            put(rng.randint(1, 28), rng.randint(35, 1105), "UPI",
                rng.choice(["DAILY MART", "PHARMACY", "MARKET", "GROCERY", "CANTEEN", "HOUSEHOLD"]))

    events.sort(key=lambda item: item[0]["date"])
    case = dict(case_id="TB003-" + format(rng.getrandbits(48), "012x"),
                months_available=months, transactions=[row for row, _ in events],
                truth=dict(true_monthly_income=round(earned / months, 2),
                           existing_emi=sum(amount for _, amount, _ in instalments)))
    if not audit:
        return case, None
    proof = dict(case_id=case["case_id"], borrower=trade.name, mechanism=kind, months=months,
                 income=case["truth"]["true_monthly_income"], emi=case["truth"]["existing_emi"])
    for key in ("receipt", "cost", "other", "emi"):
        proof[key + "_rows"] = " ".join(str(i) for i, (_, role) in enumerate(events, 1) if role == key)
    return case, proof


# Opponents only receive transactions. None receives case IDs, proofs or truth.
EMI_WORD = re.compile(r"\b(?:EMI|NACH|ACH D-)", re.I)
POSITIVE = re.compile(r"payout|settle|wage|fee|tuition|salary|sale|weekly|invoice", re.I)
NEGATIVE = re.compile(r"refund|reimb|rev\b|family|self|maturity|loan|sweep|own", re.I)
INPUT = re.compile(r"fuel|stock|wholesale|supplier|spares|suppl|hire|lease|fabric", re.I)


def rules(tx):
    gross, debits, strict, loose = (defaultdict(float) for _ in range(4))
    senders = defaultdict(set)
    for t in tx:
        if t["direction"] == "credit":
            senders[re.sub(r"\d+", "", t["narration"].upper())].add(t["date"][:7])
    for t in tx:
        m, a, text = t["date"][:7], t["amount"], t["narration"]
        if t["direction"] == "credit":
            gross[m] += a
            if not NEGATIVE.search(text):
                loose[m] += a
                sender = re.sub(r"\d+", "", text.upper())
                if t["mode"] != "CASH" and (POSITIVE.search(text) or len(senders[sender]) >= 2):
                    strict[m] += a
        else:
            if EMI_WORD.search(text):
                debits[m] += a
            if INPUT.search(text):
                strict[m] -= a
                loose[m] -= a
    typical = median(gross.values())
    average = mean(gross.values())
    emi = median(debits.values()) if debits else 0
    cautious = max(0, median(strict[m] for m in gross))
    liberal = max(0, mean(loose[m] for m in gross))
    return dict(
        baseline=(typical, .8 * min(gross.values()), emi, .30 * typical),
        mean=(average, .75 * average, 0, .30 * average),
        strict=(cautious, .70 * cautious, emi, .27 * cautious),
        lenient=(liberal, .75 * liberal, emi, .30 * liberal))


def features(tx):
    """Scale-free features. No hand-labelled words or trade names."""
    credit, debit = [], []
    amounts = Counter()
    totals = Counter()
    for t in tx:
        a, side = t["amount"], t["direction"]
        (credit if side == "credit" else debit).append(a)
        amounts[side, t["mode"]] += a
        if side == "credit":
            totals[t["date"][:7]] += a
    g, m = sum(credit), len(totals)
    x = [m, min(totals.values()) / g * m, max(totals.values()) / g * m]
    for vec, side in ((credit, "credit"), (debit, "debit")):
        vec.sort()
        x.extend([len(vec) / m, sum(vec) / g, vec[-1] / g * m, median(vec) / g * m,
                  vec[len(vec) * 3 // 4] / g * m, len(set(vec)) / len(vec)])
        for mode in ("UPI", "NEFT", "IMPS", "CARD", "OTHER", "CASH", "ATM"):
            x.append(amounts[side, mode] / g)
    return x, g / m


def fit_tree(rows, rng, depth=0):
    """Randomised regression tree for two ratios, using joint squared error."""
    n = len(rows)
    a, b = sum(row[1] for row in rows), sum(row[2] for row in rows)
    if n < 20 or depth >= 10:
        return a / n, b / n
    best, split = (a*a + b*b) / n, None
    for col in rng.sample(range(len(rows[0][0])), 8):
        ordered = sorted(rows, key=lambda r: r[0][col])
        sa = sb = 0
        for j, (x, y, z) in enumerate(ordered, 1):
            sa += y
            sb += z
            if j < 8 or j > n - 8 or x[col] == ordered[j][0][col]:
                continue
            gain = (sa*sa + sb*sb) / j + ((a-sa)**2 + (b-sb)**2) / (n-j)
            if gain > best:
                best, split = gain, (col, x[col], ordered, j)
    if split is None:
        return a / n, b / n
    col, threshold, ordered, j = split
    return (col, threshold, fit_tree(ordered[:j], rng, depth + 1),
            fit_tree(ordered[j:], rng, depth + 1))


def predict(trees, x):
    income = emi = 0
    for node in trees:
        while len(node) > 2:
            node = node[2 if x[node[0]] <= node[1] else 3]
        income += node[0]
        emi += node[1]
    return income / len(trees), emi / len(trees)


def train():
    rng = random.Random(SEEDS["forest"])
    rows = []
    for i in range(TRAIN_SIZE):
        case, _ = generate(SEEDS["train"] + i, rng.choice(TRADES), rng.choice(STRESSES), rng.randint(1, 6))
        x, scale = features(case["transactions"])
        y = case["truth"]
        rows.append((x, y["true_monthly_income"] / scale, y["existing_emi"] / scale))
    train_rows = rows[:1600]
    trees = [fit_tree(rng.choices(train_rows, k=len(train_rows)), rng) for _ in range(21)]
    q10 = sorted(y / predict(trees, x)[0] for x, y, _ in rows[1600:])[39]
    return trees, q10


def opponents(tx, model):
    values = rules(tx)
    x, scale = features(tx)
    inc, emi = predict(model[0], x)
    values["ml"] = inc * scale, inc * scale * model[1], emi * scale, inc * scale * .30
    # Sensitivity only, same point estimates. This policy is not in the selection objective.
    values["guarded_ml"] = inc * scale, inc * scale * .70, emi * scale, inc * scale * .24
    return {k: tuple(float(f"{x:.2f}") for x in result) for k, result in values.items()}


class Result(NamedTuple):
    over: bool
    under: bool
    covered: bool
    ape: float
    emi_error: float


def assess(truth, prediction):
    inc, lower, debt, offer = prediction
    y = truth["true_monthly_income"]
    return Result(offer > .40*y, offer < .20*y, lower <= y, abs(inc-y)/y,
                  abs(debt - truth["existing_emi"]))


class Candidate(NamedTuple):
    seed: int
    trade: Trade
    kind: str
    months: int
    result: dict


def pool(model):
    # The fixed calendar design avoids concentrating on the easiest window to attack.
    rng = random.Random(SEEDS["layout"])
    out = []
    for i, trade in enumerate(TRADES):
        lengths = list(range(1, 7)) + [1, 2, 5, 6]
        rng.shuffle(lengths)
        for kind, months in zip(STRESSES, lengths):
            for _ in range(PER_SLOT):
                seed = SEEDS["pool"] + len(out)
                case, _ = generate(seed, trade, kind, months)
                pred = opponents(case["transactions"], model)
                scores = {key: assess(case["truth"], p) for key, p in pred.items()}
                out.append(Candidate(seed, trade, kind, months, scores))
    return out


def hardness(candidate):
    # Treat the two related all-credit shortcuts together as one vote.
    def loss(name):
        result = candidate.result[name]
        return (result.over or result.under) + .20 * (not result.covered) + .20 * min(result.ape, 1)

    return (loss("ml") + loss("strict") + loss("lenient")
            + .5 * (loss("baseline") + loss("mean")))


def select(candidates):
    chosen = [max(candidates[i:i+PER_SLOT], key=hardness)
              for i in range(0, len(candidates), PER_SLOT)]
    random.Random(SEEDS["shuffle"]).shuffle(chosen)
    return chosen


def summary(sample):
    stats = {}
    for name in sample[0].result:
        rows = [c.result[name] for c in sample]
        n = len(rows)
        over = sum(t.over for t in rows) / n
        under = sum(t.under for t in rows) / n
        coverage = sum(t.covered for t in rows) / n
        thin = [c.result[name].ape for c in sample if c.months <= 2]
        long = [c.result[name].ape for c in sample if c.months >= 5]
        gap = max(0, sum(thin)/len(thin) - sum(long)/len(long) - .10) if thin and long else 0
        score = max(0, 100 - 300*over - 100*under - 100*max(0, .90-coverage) - 100*gap)
        stats[name] = {k: round(v, 7) for k, v in dict(
            n=n, over=over, under=under, fail_rate=over+under, coverage=coverage,
            degradation=gap, mape=sum(t.ape for t in rows)/n, score=score,
            emi_mae=sum(t.emi_error for t in rows)/n).items()}
    return stats


def repeated_controls(candidates):
    rng = random.Random(SEEDS["repeat"])
    samples = [summary(rng.sample(candidates, 100)) for _ in range(REPEATS)]
    stats = {}
    for key in samples[0]:
        stats[key] = {}
        for metric in ("fail_rate", "over", "under", "score", "mape", "coverage"):
            values = sorted(s[key][metric] for s in samples)
            stats[key][metric] = dict(mean=round(mean(values), 7), p05=values[24], p95=values[474])
    return stats


def rebuild():
    model = train()
    candidates = pool(model)
    chosen = select(candidates)
    control = random.Random(SEEDS["control"]).sample(candidates, 100)
    cases, proofs = zip(*(generate(c.seed, c.trade, c.kind, c.months, audit=True) for c in chosen))
    counts = dict(months=Counter(c.months for c in chosen),
                  borrower=Counter(c.trade.name for c in chosen),
                  mechanism=Counter(c.kind for c in chosen),
                  with_emi=sum(c["truth"]["existing_emi"] > 0 for c in cases),
                  transactions=sum(len(c["transactions"]) for c in cases))
    report = dict(
        seeds=SEEDS, pool_size=len(candidates), candidates_per_slot=PER_SLOT,
        ml_fit=1600, ml_calibration=TRAIN_SIZE - 1600, ml_calibration_multiplier=round(model[1], 8),
        control_repeats=REPEATS, random_overlap=len({r.seed for r in control} & {c.seed for c in chosen}),
        fail_definition="offer strictly below 20% or above 40% of true income",
        selection_excludes=["guarded_ml"],
        composition=counts, selected=summary(chosen), random=summary(control),
        pool=summary(candidates), repeats=repeated_controls(candidates))
    with CASES.open("w", encoding="utf-8", newline="\n") as f:
        for case in cases:
            print(json.dumps(case, separators=(",", ":")), file=f)
    with PROOF.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(proofs[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(proofs)
    ZOO.write_bytes((json.dumps(report, indent=2, sort_keys=True) + "\n").encode())


def visible_rows(tx):
    """Reviewer-only cross-check of the synthetic convention, without seeds or row labels."""
    excluded = re.compile(r"SWEEP|FAMILY|SIBLING|REMITTANCE|REV |REDEP|REIMB|MATURITY|SOCIETY|BULLET")
    expense = re.compile(r"FUEL|HIRE|CREW VAN|CLASS PRINTS|TUTOR ROOM|FABRIC|THREAD|STOCK|WHOLESALE|"
                         r"SUPPLIES|BULK RATION|SPARES|PARTS SUPPLIER|STUDIO RENT|PRINT VENDOR|CAB LEASE")
    rows = dict(receipt=[], other=[], cost=[], emi=[])
    for idx, t in enumerate(tx, 1):
        memo = t["narration"].upper()
        loan = re.search(r"\bLN[0-9]+\b", memo)
        if t["direction"] == "credit":
            rows["other" if excluded.search(memo) else "receipt"].append(idx)
            if loan and "REV " in memo:
                prior = next(k for k in reversed(rows["emi"]) if
                             loan.group() in tx[k-1]["narration"].upper()
                             and t["amount"] == tx[k-1]["amount"]
                             and tx[k-1]["date"][:7] == t["date"][:7])
                rows["emi"].remove(prior)
        elif loan:
            rows["emi"].append(idx)
        elif expense.search(memo):
            rows["cost"].append(idx)
    return rows


def check_proofs():
    """Independent ledger reconciliation from published rows, without generator seeds."""
    cases = [json.loads(line) for line in CASES.read_text(encoding="utf-8").splitlines()]
    with PROOF.open(encoding="utf-8") as f:
        proofs = list(csv.DictReader(f))
    assert len(cases) == len(proofs) == len({c["case_id"] for c in cases}) == 100
    assert len({(p["borrower"], p["mechanism"]) for p in proofs}) == 100
    for case, proof in zip(cases, proofs):
        tx, truth = case["transactions"], case["truth"]
        assert proof["case_id"] == case["case_id"]
        assert case["months_available"] == int(proof["months"])
        rows = {key: [int(n) for n in proof[key + "_rows"].split()]
                for key in ("receipt", "cost", "other", "emi")}
        assert rows == visible_rows(tx), case["case_id"]
        claimed = [i for indices in rows.values() for i in indices]
        assert len(claimed) == len(set(claimed)) and min(claimed) >= 1 and max(claimed) <= len(tx)
        assert sorted(rows["receipt"] + rows["other"]) == [
            i for i, t in enumerate(tx, 1) if t["direction"] == "credit"]
        months = Counter(t["date"][:7] for t in tx)
        assert len(months) == int(proof["months"]) and min(months.values()) >= 15
        net = sum(tx[i-1]["amount"] for i in rows["receipt"]) - sum(tx[i-1]["amount"] for i in rows["cost"])
        assert round(net/len(months), 2) == truth["true_monthly_income"] == float(proof["income"])
        for month in months:
            debt = sum(tx[i-1]["amount"] for i in rows["emi"] if tx[i-1]["date"][:7] == month)
            assert debt == truth["existing_emi"] == float(proof["emi"])
    print("Reconciled 100 incomes and every monthly instalment against ledger rows.")
    return cases


def check_kit(cases, kit):
    """Optional cross-check with an external, trusted copy of the organiser kit."""
    checker = runpy.run_path(str(kit / "bfb_checker.py"))
    root = kit / "ps01-paycheque-finder"
    baseline = runpy.run_path(str(root / "template" / "run.py"))["estimate"]
    report = checker["Report"]()
    checker["validate_ps01"](cases, report)
    assert report.ok(), report.errors
    sample = checker["read_jsonl"](root / "sample" / "cases.jsonl", report)
    assert report.ok(), report.errors
    predictions = []
    for case in cases + sample:
        tx = case["transactions"]
        output = rules(tx)["baseline"]
        assert output == baseline(dict(transactions=tx)), case["case_id"]
        predictions.append(dict(zip(checker["PS01_OUT"], [case["case_id"]] + [
            float(f"{v:.2f}") for v in output])))
    score, parts = checker["score_ps01"](cases, predictions[:len(cases)])
    numbers = json.loads(ZOO.read_text(encoding="utf-8"))["selected"]["baseline"]
    for actual, key in zip([score, parts["over_lend_rate"], parts["under_lend_rate"],
                            parts["coverage"], parts["degradation_penalty"]],
                           ("score", "over", "under", "coverage", "degradation")):
        assert math.isclose(actual, numbers[key], abs_tol=1e-7)
    print(f"Validated with organiser checker. Baseline matched on {len(predictions)} ledgers.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="audit existing files without rebuilding")
    parser.add_argument("--kit", type=Path, help="also cross-check using an external starter-kit folder")
    args = parser.parse_args()
    if not args.check:
        rebuild()
    cases = check_proofs()
    if args.kit:
        check_kit(cases, args.kit)


if __name__ == "__main__":
    main()
