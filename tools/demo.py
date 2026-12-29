"""Write the timed Hisaab narration, edit list and captions from frozen results.

Run from the repository root with Python 3.11:
    python -m tools.demo --out demo
No estimation, scoring, network, rendering software or third-party packages needed.
"""

import argparse
import json
from pathlib import Path
import textwrap


ROOT = Path(__file__).resolve().parents[1]
BEAT = 6


def read(name):
    return json.loads((ROOT / "report" / name).read_text(encoding="utf-8"))


def rs(n, exact=False):
    return f"₹{n:,.2f}" if exact else f"₹{n:,.0f}"


def timeline(evidence, final):
    a, b = evidence["example"], evidence["stress"]
    m = a["months"][0]
    loan = a["check"][0]
    cash = next(r[3] for r in a["rows"] if r[1] == "CASH" and r[5] > 0)
    dep = b["check"][0]
    s = final["sealed"]
    score = s["champion"]["mean"]
    weak = s["champion"]["worst"]
    base = s["base"]["mean"]
    sources = [k for k in s["champion"] if k not in ("mean", "worst")]
    total = len(sources) * 3 * 100
    own = evidence["selected"]["score"]

    # Each cue names the screen or region to record, and gives the spoken line.
    chapters = [
        ("The rider’s statement", [
            ("open", f"Open {a['id']} in English",
             f"A delivery rider received {rs(m['gross'])} in March. How much of that was pay?"),
            ("gross", "Statement breakdown, total credits",
             f"We have one month and {len(a['rows'])} transactions. A bank credit only tells us money came in."),
            ("loan", "Key rows, largest credit",
             f"Look at 18 March. One transfer of {rs(loan)} accounts for more than half the deposits."),
            ("loanText", "Zoom to GOLD LOAN in the bank description",
             "The description says GOLD LOAN. Counting it as pay could justify lending against borrowed money."),
            ("cash", "Earnings filter, delivery fees",
             f"Now look at the {rs(cash)} cash deposit. The rider earned it delivering food."),
            ("bike", "Costs filter, bike hire",
             f"Deliveries also cost money. Hiring the bike took {rs(m['costs'])} out of the rider’s earnings."),
            ("starter", "Audit, all-credit limit",
             f"The starter rule takes 30% of credits here. It allows {rs(a['naive'], True)} in monthly instalments, or EMIs."),
            ("income", "Audit, actual income and all-credit limit",
             f"The synthetic ledger says the rider earned {rs(a['truth'])}. The starter limit takes {a['naive']/a['truth']:.0%} of that."),
            ("debt", "EMIs filter, existing instalment",
             f"The rider already pays {rs(a['emi'])} a month. Rent and food still have to come out of that income."),
            ("history", "Borrower warning about March",
             "One month could be unusual or incomplete. A high estimate can leave the rider short."),
            ("band", "Show the contest’s asymmetric penalty",
             "The contest penalises a limit above 40% of income three times as heavily as one below 20%."),
        ]),
        ("Run Hisaab offline", [
            ("cliInput", "Record the interpreter and the stripped input fields",
             "We removed the answer key from all 100 synthetic statements before running Hisaab."),
            ("cliRow", "Inspect the rider’s actual input record",
             "Here is the loan in the input. Hisaab gets the bank description, date, amount and payment details."),
            ("cliRun", "Execute the standard run.py command",
             "Run the same command for every statement. It works offline with the Python standard library."),
            ("cliOutput", "Read the CSV header and the matching output row",
             "The CSV gives usual income, a lower estimate, existing instalments and a total monthly limit."),
        ]),
        ("Trace the rupees", [
            ("earned", "Earnings, payouts and cash fees",
             f"Open Earnings. The platform payouts and cash delivery fees add up to {rs(m['net'] + m['costs'])}."),
            ("excluded", "Excluded, loan received and zero income effect",
             "Switch to Excluded. The loan stays in the ledger, with a reason and zero effect on earnings."),
            ("net", "Costs, then the statement breakdown",
             f"Deduct {rs(m['costs'])} for bike hire. That leaves {rs(m['net'])} earned in March."),
            ("emi", "EMIs, instalment and zero income effect",
             "The instalment uses up borrowing room. We keep it separate from the cost of doing the work."),
        ]),
        ("Explain the limit", [
            ("stable", "Usual monthly income",
             f"With one month of evidence, a small adjustment towards a reference income gives {rs(a['stable'], True)}."),
            ("lower", "Cautious estimate and short-history warning",
             f"The short history widens our uncertainty. The cautious estimate falls to {rs(a['lower'], True)}."),
            ("cap", "Total limit in the borrower equation",
             f"We lower the share of income as uncertainty rises. Here the total limit is {rs(a['cap'], True)}."),
            ("room", "Room after existing instalments",
             f"Take away the {rs(a['emi'])} already due. That leaves {rs(a['room'], True)} a month before checking living costs."),
            ("hindi", "Change language to Hindi, borrower warning",
             "Switch to Hindi. The rider sees the same figures and a request to check another month."),
            ("audit", "Return to English and turn on Audit",
             "Audit reveals the synthetic answers after estimation. The reviewer can check both income and debt."),
            ("inside", "Compare the actual income band and total cap",
             f"The rider’s {rs(a['cap'], True)} limit sits inside the contest range of {rs(a['floor'], True)} to {rs(a['ceiling'], True)}."),
            ("alternative", "Audit, change the interpretation of the loan",
             f"If we counted that loan as work, the limit would jump to {rs(a['check'][3], True)}. One description matters."),
        ]),
        ("Measure the trade-off", [
            ("own", "Compare selected synthetic cases with the holdout design",
             f"Hisaab scored {own:.0f} out of 100 on our own cases. We designed those, so we tested fresh draws too."),
            ("mean", "Frozen evaluation, starter versus Hisaab",
             f"Across {total:,} cases from four held-out generators, Hisaab averaged {score['score']:.2f}. The starter averaged {base['score']:.2f}."),
            ("rates", "Rates above and below the band",
             f"{score['over']:.2%} of limits were too high. {score['under']:.2%} were too low, which could restrict access to credit."),
            ("weak", "Show all four source scores, emphasise the worst",
             f"Our weakest generator scored only {weak['score']:.2f}. Its limits ran high in {weak['over']:.2%} of cases."),
        ]),
        ("Ask before lending", [
            ("stress", "Select Stress-R1, a separate development case",
             "Here is a separate failure we can inspect. Stress-R1 has two months of wages and cash deposits."),
            ("repeat", "Switch from January to February, Earnings filter",
             f"Each month has a {rs(dep)} deposit marked only DEP. Hisaab counts almost all of it as pay."),
            ("miss", "Audit, compare the limit with 40% of actual income",
             f"The cash was borrowed. Our {rs(b['cap'], True)} limit exceeds the {rs(b['ceiling'])} ceiling on {rs(b['truth'])} of income."),
            ("correction", "Audit, change the January deposit alone",
             f"Excluding just the January deposit cuts the limit to {rs(b['check'][3], True)}. The second deposit still needs review."),
            ("ask", "Show the verification warning beside the failed cap and ceiling",
             f"Ask the borrower, “Where did each {rs(dep)} deposit come from?” Verify both before considering a loan."),
        ]),
    ]
    cues = []
    for chapter, shots in chapters:
        for name, shot, line in shots:
            start = len(cues) * BEAT
            width = max(35, (len(line) + 1) // 2)
            while len(textwrap.wrap(line, width)) > 2:
                width += 1
            cues.append(dict(start=start, end=start + BEAT, chapter=chapter, name=name,
                             shot=shot, line=line, caption="\n".join(textwrap.wrap(line, width))))
    return cues


def clock(t):
    return f"{t // 60:02d}:{t % 60:02d}"


def write(out):
    cues = timeline(read("evidence.json"), read("final.json"))
    out.mkdir(parents=True, exist_ok=True)
    md = [
        "# Hisaab | Paycheque Finder",
        "Team Zeta · TB-003 · PS-01",
        "## Recording guide",
        "The captioned film runs 3 minutes 36 seconds. Each cue lasts six seconds. "
        "Read the lines in the middle column if you want to record a voice track. "
        "Say rupee amounts naturally and leave a pause for the highlighted row. "
        "EMI means equated monthly instalment.",
        "The opening minute and six seconds cover the problem. The remaining two minutes "
        "and thirty seconds show the run, explanation, evaluation and a failure. The "
        "screen captures are edited for pace. All statements are synthetic.",
        "## Shot list and narration",
    ]
    srt = []
    chapter = None
    for i, cue in enumerate(cues, 1):
        a, b = clock(cue["start"]), clock(cue["end"])
        if chapter != cue["chapter"]:
            chapter = cue["chapter"]
            md.extend([f"### {chapter}", "| Time | Voiceover | Screen |\n|---|---|---|"])
        md[-1] += f"\n| {a}–{b} | {cue['line']} | {cue['shot']} |"
        srt.append(f"{i}\n00:{a},000 --> 00:{b},000\n{cue['caption']}\n")
    md.extend([
        "## Evidence",
        "The rider is in the submitted synthetic statements. Stress-R1 is a separate "
        "development example. It does not identify the cause of any held-out score.",
        "The worked examples and selected-set score come from report/evidence.json. "
        "The aggregate comparisons come from report/final.json. Each held-out source "
        "contributes three files of 100 cases. These are internal simulations. "
        "The contest range is a scoring convention and cannot establish affordability.",
    ])
    for name, body in (("Voiceover.md", "\n\n".join(md) + "\n"),
                       ("Hisaab.srt", "\n".join(srt)),
                       ("cuts.json", json.dumps(cues, ensure_ascii=False, indent=2) + "\n")):
        (out / name).write_text(body, encoding="utf-8", newline="\n")
    print(f"Wrote {len(cues)} shots, {clock(cues[-1]['end'])} total")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("demo"))
    write(parser.parse_args().out)
