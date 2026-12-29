"""Build a self-contained borrower and reviewer view for synthetic PS-01 cases.

From the repository root, use python -m tools.view [cases.jsonl] [--first ID].
Open report/explain.html locally. No server, fetched fonts or external scripts.
"""

import argparse
import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import median


ROOT = Path(__file__).resolve().parents[1]


def make_record(case, analyse):
    """Pass only the statement to the exact inference path used by the CLI."""
    statement = {k: case[k] for k in ("case_id", "months_available", "transactions")}
    result = analyse(statement)
    record = {key: result[key] for key in
              ("stable", "lower", "emi", "cap", "thin", "uncertainty", "months")}
    record["id"] = case["case_id"]
    record["rows"] = [
        [r["date"], r["mode"], r["narration"], r["amount"] if
         r["direction"] == "credit" else -r["amount"], r["reason"], r["counted"]]
        for r in result["rows"]
    ]
    # Re-run inference without labels. A review prompt has a measurable value:
    # what would happen to the cap if the largest uncertain receipt changed status?
    options = [r for r in result["rows"] if r["direction"]=="credit" and
               r["reason"] not in ("earned","refund","reversal")]
    if options:
        tx = max(options,key=lambda r:r["amount"])
        alt = [dict(x) for x in statement["transactions"]]
        found = next((r for r in alt if all(tx[k]==r.get(k) for k in ("date","amount","narration","direction","mode"))),None)
        if found:
            count_as_work = tx["counted"] == 0
            found["narration"] = "weekly earnings" if count_as_work else "self transfer"
            changed = analyse(dict(statement,transactions=alt))
            record["check"] = [tx["amount"],tx["date"],count_as_work,changed["cap"]]
    return record


def benchmark(case):
    """A separate, post-decision comparison against the starter-kit policy."""
    credits = defaultdict(Decimal)
    for row in case["transactions"]:
        if row["direction"] == "credit":
            credits[row["date"][:7]] += Decimal(str(row["amount"]))
    naive = median(credits.values()) * Decimal("0.30") if credits else Decimal(0)
    truth = case.get("truth") or {}
    return [truth.get("true_monthly_income"), truth.get("existing_emi"), float(naive)]


def inline_json(data):
    # Keep arbitrary bank descriptions inert, including closing script tags.
    raw = json.dumps(data, allow_nan=False, ensure_ascii=False, separators=(",", ":"))
    return raw.replace("&", r"\u0026").replace("<", r"\u003c").replace(">", r"\u003e")


def render(cases, analyse, first=None):
    cases = list(cases)
    if not cases:
        raise ValueError("Expected at least one synthetic statement")
    if first is not None and first not in {case["case_id"] for case in cases}:
        raise ValueError(f"Unknown case ID {first!r}")
    # Keep the relative order of the other examples.
    cases.sort(key=lambda case: case["case_id"] != first)
    decisions = [make_record(case, analyse) for case in cases]
    audits = [benchmark(case) for case in cases]
    template = Path(__file__).with_suffix(".html").read_text(encoding="utf-8")
    return template.replace("/*DATA*/", inline_json([decisions, audits]), 1)


def main():
    from run import analyse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", nargs="?", type=Path, default=ROOT / "testcases/cases.jsonl")
    parser.add_argument("--first", help="Case ID to display on first load")
    parser.add_argument("--stress",action="store_true",help="Also include one outside-the-submission failure")
    parser.add_argument("--output", type=Path, default=ROOT / "report/explain.html")
    args = parser.parse_args()
    with args.cases.open(encoding="utf-8-sig") as source:
        cases=[json.loads(s) for s in source if s.strip()]
    if args.stress:
        from arena.attacks import attacks
        stress = attacks()[1]
        stress["case_id"]="Stress-R1"
        cases.insert(0,stress)
    page = render(cases, analyse, args.first)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(page, encoding="utf-8", newline="\n")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
