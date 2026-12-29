"""Deterministic, synthetic PS-01 development probes. No case files are read.

    python -m arena.probes
    python -m arena.probes tail+curve+shrink tail+curve+shrink+verified

The JSON report distinguishes ledger errors from the policy's deliberate
adjustments to stable income. A failed invariant exits nonzero. Use --strict
to fail on a missed explicit control as well. Ambiguous scenarios are always
reported separately because their intended use cannot be inferred uniquely.
"""
import argparse
from collections import Counter
from dataclasses import dataclass
import json
import math

import run


@dataclass(frozen=True)
class Probe:
    group: str
    name: str
    case: dict
    costs: int
    emi: int
    reversed_row: str = ""
    ambiguous: bool = False


def posting(day, text, amount, mode="UPI", direction="debit"):
    return dict(date=f"2025-04-{day:02d}", amount=amount, direction=direction,
                mode=mode, narration=text)


def statement(group, name, extras, costs=0, emi=0, reversed_row="", ambiguous=False, volume="usual"):
    # Sales total INR 15,000. Ordinary outflows make every history at least
    # 15 postings long. Neither expected outcomes nor scenario names reach run.py.
    tx = [posting(d, "SHOP SALES", 2500, direction="credit") for d in (1, 5, 9, 14, 20, 27)]
    if volume != "usual":
        tx = [posting(d, "SHOP SALES" if volume == "busy" or d == 1 else "RIDER PAYOUT",
                      1000, direction="credit") for d in range(1, 30, 2)]
    tx.extend(posting(d, "HOUSEHOLD", 100 + d) for d in (2, 6, 7, 10, 18, 22, 24, 26, 29))
    tx.extend(extras)
    tx.sort(key=lambda r: r["date"])
    tx = [dict(t, narration=f"{t['mode']}/{t['narration']}/{710000+i}") for i, t in enumerate(tx)]
    case = dict(case_id="Probe", months_available=1, transactions=tx)
    return Probe(group, name, case, costs, emi, reversed_row, ambiguous)


def battery():
    for label in ("PURCHASE GROCERY", "PURCHASE DAILY MART", "PURCHASE MEDICINE",
                  "PURCHASE DMART", "PURCHASE SUPERMARKET", "PURCHASE LUNCH", "PURCHASE MOBILE RECHARGE"):
        # Explicit retail cues should survive even at a large ticket size.
        for mode, amount in (("UPI", 3000), ("CARD", 7500), ("NEFT", 7500)):
            yield statement("household", mode + " " + label, [posting(13, label, amount, mode)])
    for mode in ("UPI", "IMPS", "NEFT"):
        # The same opaque row can be a personal payment or a supplier payment.
        # Two interpretations of one observation bound what any rule can infer.
        for purpose, costs in (("personal", 0), ("supplier", 7500)):
            yield statement("ambiguous", mode + " PURCHASE as " + purpose,
                            [posting(13, "PURCHASE", 7500, mode)], costs=costs, ambiguous=True)
    for volume in ("busy", "one_tag"):
        for purpose, costs in (("personal", 0), ("supplier", 7500)):
            yield statement("ambiguous", volume + " PURCHASE as " + purpose,
                            [posting(12, "PURCHASE", 7500, "NEFT")],
                            costs=costs, ambiguous=True, volume=volume)
    for mode, label, cost in (("NEFT", "PURCHASE FURNITURE", 0), ("IMPS", "PURCHASE FRIDGE", 0),
                              ("IMPS", "DIST", 7500), ("UPI", "SUP", 7500)):
        yield statement("ambiguous", mode + " " + label, [posting(13, label, 7500, mode)],
                        costs=cost, ambiguous=True)
    for label in ("TRADE PURCHASE", "WHSLR", "WHLS", "AGRI INPUT", "RAW MAT", "FMCG STOCK"):
        for mode in ("UPI", "NEFT"):
            yield statement("business", mode + " " + label, [posting(13, label, 7500, mode)], costs=7500)
    for alias in ("REV", "REVR", "RVRSL", "TXNRET"):
        # A more recent unrelated debit has exactly the same amount. Also test
        # the opposite chronology, where the reversed payment is the instalment.
        purchase, loan = "TRADE PURCHASE 552", "EMI LN331"
        def refund(memo):
            return posting(12, alias + " " + memo, 3000, direction="credit")
        yield statement("reversal", alias + " purchase before EMI",
                        [posting(8, purchase, 3000), posting(11, loan, 3000), refund(purchase)],
                        emi=3000, reversed_row=purchase)
        yield statement("reversal", alias + " EMI before purchase with retry",
                        [posting(8, loan, 3000), posting(11, purchase, 3000), refund(loan),
                         posting(15, loan, 3000)], costs=3000, emi=3000, reversed_row=loan)
    # A reference-only refund tests whether a repeated amount is enough to
    # cancel an unrelated EMI. The decision here relies on the business number.
    yield statement("reversal", "reference only",
                    [posting(8, "FMCG STOCK 552", 3000), posting(11, "EMI LN331", 3000),
                     posting(12, "REV 552", 3000, direction="credit")],
                    emi=3000, reversed_row="FMCG STOCK 552")
    # Explicit evidence can still collide if common words outvote a reference.
    yield statement("reversal", "reference against repeated wording",
                    [posting(8, "FMCG STOCK 552", 3000), posting(11, "SHOP MATERIAL 913", 3000),
                     posting(12, "REV SHOP MATERIAL 552", 3000, direction="credit")],
                    costs=3000, reversed_row="FMCG STOCK 552", ambiguous=True)


def checks(probe, policy):
    result = run.analyse(probe.case, policy)
    values = tuple(result[k] for k in ("stable", "lower", "emi", "cap"))
    ledger = result["months"][0]
    truth = 15000 - probe.costs
    failures, issues = [], []
    if ledger["costs"] != probe.costs:
        issues.append("costs")
    if ledger["net"] != truth:
        issues.append("net")
    if values[2] != probe.emi:
        issues.append("emi")
    if probe.reversed_row:
        reversed_rows = [r["narration"].split("/")[1] for r in result["rows"] if r["reason"] == "reversal"]
        if reversed_rows != [probe.reversed_row]:
            issues.append("reversal_target")
    if not all(math.isfinite(v) and v >= 0 for v in values) or values[1] > values[0]:
        failures.append("numeric_bounds")
    rows = probe.case["transactions"]
    renumbered = [dict(t, narration=t["narration"].rsplit("/", 1)[0] + "/" + str(860000 + i))
                  for i, t in enumerate(rows)]
    for kind, change in (("case_id", dict(case_id="Other-92")),
                         ("order", dict(transactions=rows[::-1])),
                         ("references", dict(transactions=renumbered))):
        if run.estimate(dict(probe.case, **change), policy) != values:
            failures.append(kind)
    if run.analyse(probe.case, policy + "+no_costs")["months"][0]["costs"] != 0:
        failures.append("no_costs")
    cap = round(values[3], 2)
    band = "over" if cap > .40 * truth else "under" if cap < .20 * truth else "within"
    return issues, failures, band


def evaluate(policy):
    counts, misses, failures = {}, [], []
    for probe in battery():
        issues, broken, band = checks(probe, policy)
        group = "ambiguous" if probe.ambiguous else probe.group
        total = counts.setdefault(group, Counter(tests=0, ledger_misses=0, over=0, under=0, within=0))
        total["tests"] += 1
        total["ledger_misses"] += bool(issues)
        total[band] += 1
        if issues or band != "within":
            misses.append(dict(group=group, name=probe.name, issues=issues, band=band))
        if broken:
            failures.append(dict(name=probe.name, failed=broken))
    return dict(groups=counts, residual_misses=misses, invariant_failures=failures)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("policies", nargs="*", help="One or more policy strings, separated by spaces")
    parser.add_argument("--strict", action="store_true", help="Also fail on missed explicit controls")
    args = parser.parse_args()
    runner_up = "tail+curve+shrink"
    policies = args.policies or [run.CHAMPION, runner_up, runner_up + "+verified", runner_up + "+merchant"]
    results = {p: evaluate(p) for p in dict.fromkeys(policies)}
    print(json.dumps(results, indent=2, sort_keys=True))
    if any(r["invariant_failures"] or (args.strict and any(m["group"] != "ambiguous"
           for m in r["residual_misses"])) for r in results.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
