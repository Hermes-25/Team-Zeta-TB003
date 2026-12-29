"""Synthetic PS-01 development sets. No records, generators or predictors imported."""

from calendar import monthrange
from random import Random


def _calendar(rng, months):
    start = rng.randint(0, 23 - months)
    for off in range(start, start + months):
        y, m = 2025 + off // 12, 1 + off % 12
        yield f"{y}-{m:02}", monthrange(y, m)[1]


def _post(rows, month, day, value, mode, memo):
    rows.append(dict(date=f"{month}-{day:02}", amount=round(abs(value), 2),
                     direction="credit" if value > 0 else "debit",
                     mode=mode, narration=memo))


def _case(key, months, rows, income, emi):
    rows.sort(key=lambda row: row["date"])
    return dict(case_id=key, months_available=months, transactions=rows,
                truth=dict(true_monthly_income=round(income, 2), existing_emi=emi))


# Sale description, trade input, approximate ticket, orders/day, cost fraction.
_TRADES = (
    ("phool QR", "PHOOL MANDI STOCK", 180, 11, .58),
    ("meter fare", "CNG FILLING STN", 145, 9, .25),
    ("press dhulai", "LAUNDRY SUPPLY", 205, 6, .15),
    ("mobile repair", "SPARE PARTS WHSL", 690, 3, .51),
    ("chai snacks", "DAIRY BULK SUPPLIER", 70, 23, .44),
    ("mehendi", "BEAUTY MATERIAL", 625, 2, .09),
    ("sabzi", "APMC WHOLESALE", 230, 14, .68),
    ("xerox print", "PAPER DISTRIBUTOR", 155, 10, .33),
)


def _market(r, i, key):
    m = r.choice([1, 1, 2, 2, 3, 4, 5, 6, 6])
    work, supply, ticket, demand, cost = _TRADES[i]
    margin_cost = cost * r.uniform(.8, 1.12)
    cash_share = r.uniform(.15, .92)
    scale = r.uniform(.66, 1.34)
    sweep = r.choice((2, 4, 7))
    turnaround = r.randrange(m)
    change = r.choice((.7, .85, 1.15, 1.38))
    rows, earned = [], 0
    calendar = list(_calendar(r, m))
    for idx, (month, end) in enumerate(calendar):
        flow = scale * (change if idx >= turnaround else 1)
        if month[-2:] in ("10", "11"):
            flow *= 1.26
        if month[-2:] in ("07", "08"):
            flow *= .78
        off = r.randrange(7)
        pause = r.randint(0, 6)
        stop = r.randint(2, end - 6)
        till = gross = 0
        for d in range(1, end + 1):
            if d % 7 != off and not stop <= d < stop + pause:
                orders = max(1, round(r.gammavariate(5, demand * flow / 5)))
                for _ in range(orders):
                    price = max(10, 5 * round(ticket * r.lognormvariate(-.14, .52) / 5))
                    gross += price
                    if r.random() < cash_share:
                        till += price
                    else:
                        vpa = f"xx{r.randrange(10, 100)}@sim"
                        note = r.choice([work, "Pay", "NA", "", "QR", "भुगतान"])
                        _post(rows, month, d, price, "UPI",
                              f"UPI/CR/{r.randrange(10**8)}/{vpa}/{note}")
            if d % sweep == 0 or d == end:
                if till:
                    banked = max(10, 10 * int(till * r.uniform(.84, 1) / 10))
                    _post(rows, month, d, banked, "CASH",
                          r.choice(("CDM DEP", "BY CASH", "CASH DEPOSIT BR")))
                if gross:
                    bill = max(1, round(gross * margin_cost * r.uniform(.88, 1.12)))
                    _post(rows, month, d, -bill, r.choice(("UPI", "IMPS", "CASH")),
                          r.choice([supply, supply, supply.lower(), "TRF/XXX TRADERS"]))
                    earned += gross - bill
                till = gross = 0

        if r.random() < .54:
            amt = 500 * r.randint(4, 32)
            d = r.randint(3, end - 4)
            _post(rows, month, d, -amt, "IMPS", "TO A/C ***77")
            _post(rows, month, d + r.randint(0, 4), amt, "UPI", "xx77@sim/own a/c")
        if r.random() < .32:
            _post(rows, month, 8, r.randrange(1, 15) * 1000, "NEFT",
                  r.choice(["FAMILY HELP", "SHG LOAN DISB", "gift/bhai", "FD MATURITY"]))
        for _ in range(r.randint(15, 27)):
            _post(rows, month, r.randint(1, end), -r.randrange(18, 398), "UPI",
                  r.choice(("RX MEDICO", "UPI/DR", "KIRANA", "TICKET", "DTH", "MART")))

    income = earned / m
    emi = r.choice([x for x in (0, 0, 850, 1590, 2280, 3850, 5299) if x <= income * .55])
    if emi:
        due = r.choice((3, 7, 12, 15))
        lender = r.choice(["NACH-DR/FINANCE/EMI", "ACH D LN XX13", "UPI AUTOPAY LOAN"])
        for month, _ in calendar:
            _post(rows, month, due + r.choice([0, 0, 1, 2]), -emi,
                  "UPI" if "UPI" in lender else "OTHER", lender)
    return _case(key, m, rows, income, emi)


def markets(seed, n=100):
    r = Random(f"markets/{seed}")
    cases = []
    for j in range(n):
        if j % len(_TRADES) == 0:
            order = list(range(len(_TRADES)))
            r.shuffle(order)
        cases.append(_market(r, order.pop(), f"M{r.getrandbits(48):012x}-{j}"))
    return cases


# Recurring service book. Amounts are monthly agreements per customer.
# Jobs, customer count range, price bounds, direct operating expense description.
_BOOKS = (
    ("tuition", 6, 17, 900, 2300, "STATIONERY SUPPLIES"),
    ("society cleaning", 3, 8, 1800, 4400, "CLEANING SUPPLY"),
    ("school van", 8, 16, 1700, 3400, "DIESEL PUMP"),
    ("design invoice", 1, 4, 8500, 18500, "DESIGN SOFTWARE"),
    ("site mazdoori", 1, 2, 10500, 21700, "TOOLS HIRE"),
    ("dabba", 9, 20, 2000, 3500, "BULK RATION SUPPLIER"),
    ("parcel payout", 1, 3, 8700, 17800, "PETROL"),
)


def _contracts(r, k, key, m):
    service, lo, hi, low, high, expense = _BOOKS[k]
    count = r.randint(lo, hi)
    frequency = (1, 2, 2, 1, 4, 1, 4)[k]
    rate = (.045, .1, .30, .08, .06, .45, .21)[k] * r.uniform(.7, 1.25)
    accounts = []
    for j in range(count):
        mode = r.choice(("UPI", "CASH", "UPI") if lo >= 3 else ("IMPS", "NEFT", "UPI"))
        payer = f"X{r.randrange(1000, 9999)}"
        accounts.append((mode, payer, r.randint(1, 6), 100 * r.randint(low // 100, high // 100)))
    recurring = r.choice(("NACH DR / LOAN", "ACH-EMI LN2", "SI LEND FIN", "MANDATE/EMI"))
    due = r.randint(3, 18)
    adjustment = r.choice([.68, .83, 1, 1.2, 1.4])
    shift = r.randint(1, max(1, m - 1))
    bonus_month = r.randrange(m) if r.random() < .55 else -1
    rent = r.choice([0, 1800, 2500, 3600, 4500])
    calendar = list(_calendar(r, m))
    net, rows, pending = [], [], []
    for idx, (month, end) in enumerate(calendar):
        for mode, payer, part in pending:
            _post(rows, month, 1, part, mode, f"{payer} bal prev {service}")
        pending = []
        gross = 0
        for mode, payer, due_day, price in accounts:
            multiplier = adjustment if idx >= shift else 1
            attendance = r.choice([.65, .9, 1, 1, 1, 1, 1.1])
            part = round(price * multiplier * attendance / frequency, 2)
            for cycle in range(frequency):
                gross += part
                d = due_day + cycle * (28 // frequency) + r.choice([0, 0, 1])
                if cycle == frequency - 1 and idx + 1 < m and r.random() < .13:
                    pending.append((mode, payer, part))
                    continue
                memo = r.choice([service, service.upper(), "Pmt", "fees", ""])
                if mode == "CASH":
                    memo = r.choice(["BY CASH", "CDM", f"CASH/{memo}"])
                else:
                    memo = f"{mode}-{payer}-{memo}-{r.randrange(10**6)}"
                _post(rows, month, d, part, mode, memo)
        bill = round(gross * rate * r.uniform(.88, 1.12))
        net.append(gross - bill)
        times = r.choice([1, 2, 4])
        for p in range(times):
            _post(rows, month, 2 + p * 7, -(bill // times + (p < bill % times)),
                  r.choice(["CARD", "UPI"]), expense)
        if idx == bonus_month:
            _post(rows, month, 20, 1000 * r.randint(3, 18), "IMPS",
                  r.choice(["SPECIAL BONUS", "SPECIAL INCENTIVE", "ONE OFF PROJECT"]))
        if r.random() < .65:
            d = r.randint(1, 23)
            amt = r.choice([1200, 3500, 7999, 12500, 22500])
            tag = f"{r.randrange(1000, 9999)}"
            _post(rows, month, d, -amt, "UPI", "P2M/" + tag)
            _post(rows, month, d + r.randint(0, 5), amt, "UPI", "REV/" + tag)
        if r.random() < .48:
            amount = r.randint(3, 26) * 500
            _post(rows, month, 9, amount, "UPI", "grp collection")
            _post(rows, month, 11, -amount, "IMPS", "GROUP TRF")
        if rent:
            _post(rows, month, 5, -rent, "UPI", "ROOM RENT")
        for _ in range(r.randint(13, 23)):
            _post(rows, month, r.randint(1, end), -r.randint(39, 410), "UPI",
                  r.choice(["UPI/XR", "MOBILE", "DAILY NEEDS", "METRO", "CANTEEN"]))
        _post(rows, month, r.randint(1, end), -1000, "ATM", "ATM WDL")

    # Current terms after a persistent change matter more than distant months.
    weights = [0.75 ** (m - 1 - j) for j in range(m)]
    income = sum(x * w for x, w in zip(net, weights)) / sum(weights)
    emi = 0
    for _ in range(r.choice((0, 0, 1, 1, 1, 2))):
        instalment = r.choice([699, 1325, 2400, 4100, 6750])
        if emi + instalment > .65 * income:
            continue
        for month, _ in calendar:
            _post(rows, month, due + r.randint(-1, 2), -instalment, "OTHER", recurring)
        emi += instalment
        recurring, due = "eNACH/BIKE EMI", 20
    return _case(key, m, rows, income, emi)


def contracts(seed, n=100):
    r = Random(f"contracts/{seed}")
    cases = []
    for j in range(n):
        if j % 7 == 0:
            kinds = list(range(7))
            r.shuffle(kinds)
        if j % 8 == 0:
            months = [1, 1, 2, 2, 3, 4, 5, 6]
            r.shuffle(months)
        cases.append(_contracts(r, kinds.pop(), f"C{r.getrandbits(48):012x}-{j}", months.pop()))
    return cases


GENERATORS = {"D1": markets, "D2": contracts}
