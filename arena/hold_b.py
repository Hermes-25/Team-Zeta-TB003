"""Offline synthetic PS-01 holdouts. See hold_b.md for the two label contracts."""

from calendar import monthrange
from datetime import date, timedelta
from random import Random


def _month(index):
    year, zero_month = divmod(index, 12)
    return date(year, zero_month + 1, 1)


def _person(r):
    # Masked fragments only. No phone numbers, emails or routable handles.
    return r.choice(("RA", "AN", "MA", "PA", "VI", "SU", "KA", "SH", "TA",
                     "NI", "ME", "DE", "HA", "MO", "LA")) + "XX " + r.choice("AGHKLMNPRSTV")


def _split(r, amount, n):
    weights = [r.uniform(.45, 1.55) for _ in range(n)]
    parts = [int(amount * w / sum(weights)) for w in weights]
    parts[-1] += amount - sum(parts)
    return parts


class _Book:
    """The bank export observes posting dates only."""

    def __init__(self, r, start, m, compact):
        self.r = r
        self.m = m
        self.compact = compact
        self.months = [_month(start + i) for i in range(m)]
        self.first = self.months[0]
        self.last = _month(start + m) - timedelta(days=1)
        if r.random() < .35:
            self.first += timedelta(days=r.randint(1, 6))
        if r.random() < .45:
            self.last -= timedelta(days=r.randint(1, 7))
        self.width = r.choice((30, 38, 50, 65)) if compact else r.choice((38, 55, 75))
        self.entries = []

    def post(self, when, value, mode, party, note="", ref=None):
        if not self.first <= when <= self.last:
            return
        r = self.r
        ref = ref or str(r.randrange(10**11, 10**12))
        flag = "CR" if value > 0 else "DR"
        if r.random() < .27:
            note = r.choice(("", "", "NA", "PAY", "ok", "Txn"))
        if r.random() < .06:
            party = party[:3] + "XX"
        if self.compact:
            rail = mode if mode != "OTHER" else "TRF"
            fields = (rail, flag, ref, party, note)
            text = "/".join(fields).strip("/").upper()
        else:
            rail = {"CASH": "BRN", "CARD": "POS", "OTHER": "ACH"}.get(mode, mode)
            prefix = "BY " if flag == "CR" else "TO "
            sep = r.choice((" - ", " ", " ", ":"))
            text = sep.join((prefix + rail, party, note, "RRN" + ref))
            if r.random() < .32:
                text = text.lower()
        self.entries.append(dict(date=when.isoformat(), amount=round(abs(value), 2),
                                 direction="credit" if value > 0 else "debit",
                                 mode=mode, narration=text[:self.width].strip()))

    def spending(self, typical):
        """Household and other credits can recur at the same cadence as work."""
        r = self.r
        family, owner = _person(r), _person(r)
        support = r.choice((0, 0, 0, 0, 1500, 2000, 3500))
        rent = r.choice((0, 0, 0, 1800, 2400, 3000, 3500))
        sweep = r.random() < .32
        rd = r.choice((0, 0, 0, 500, 1000))
        for base in self.months:
            low = max(base, self.first)
            high = min(base.replace(day=monthrange(base.year, base.month)[1]), self.last)

            def pick():
                return low + timedelta(days=r.randint(0, (high - low).days))

            if support and r.random() < .88:
                self.post(base.replace(day=r.randint(3, 10)), support, "UPI", family,
                          r.choice(("ghar", "family", "fees", "", "home")))
            if rent:
                self.post(base.replace(day=r.randint(5, 9)), -rent, "UPI", "ROOM " + owner, "rent")
            if rd:
                self.post(base.replace(day=15), -rd, "OTHER", "RD AUTO", "SAVINGS")
            if sweep or r.random() < .12:
                amt = 500 * r.randint(3, 16)
                day = pick()
                note = r.choice(("SELF", "OWN A/C", "", "funds trf"))
                self.post(day, amt, "IMPS", owner, note)
                self.post(day + timedelta(days=r.randint(1, 6)), -amt, "UPI", owner, note)
            if r.random() < .47:
                self.post(pick(), r.randint(1, 12) * 500, "UPI", _person(r),
                          r.choice(("udhar wapas", "gift", "share", "return", "")))
            if r.random() < .31:
                amt = r.choice((250, 399, 999, 1700, 2689, 3599))
                day = pick()
                ref = str(r.randrange(10**11, 10**12))
                self.post(day, -amt, "UPI", "BAZAAR ONLINE", "order", ref)
                self.post(day + timedelta(days=r.randint(0, 3)), amt, "UPI",
                          r.choice(("REV BAZAAR", "BAZAAR ONLINE")), "refund", ref)
            if base.month % 3 == 0:
                self.post(high, r.randint(250, 12000) / 100, "OTHER", "SB INT", "QTR")
            for _ in range(r.randrange(3)):
                self.post(pick(), -500 * r.randint(1, 4), "ATM", "CASH WDL", "ATM XX")

            # Draw genuine small purchases throughout the visible interval.
            count = sum(low.isoformat() <= t["date"] <= high.isoformat() for t in self.entries)
            for _ in range(max(15 - count, r.randint(9, 25))):
                name = r.choice(("MEDICAL", "KIRANA", "TEA POINT", "BUS", "VEG MART",
                                 "MOBILE", "DAIRY", _person(r), "FAST FOOD", "GENERAL STORE"))
                value = r.choice((10, 20, 35, 40, 50, 65, 90, 120, 149, 240, 350,
                                  r.randint(10, max(50, int(.028 * typical)))))
                self.post(pick(), -value, r.choice(("UPI", "UPI", "UPI", "CARD")), name)

    def debt(self, typical):
        r = self.r
        total = 0
        for i in range(r.choices((0, 1, 2), (42, 47, 11))[0]):
            lender = r.choice(("ARU FIN", "VEGA NBFC", "NACH LN", "GRAM CREDIT", "SAHAY FIN"))
            note = r.choice(("EMI", "ECS LOAN", "INST", "MANDATE", "LN REPAY"))
            amt = round(typical * r.uniform(.055, .145 if i else .21))
            rail = r.choice(("OTHER", "OTHER", "UPI", "IMPS"))
            due = r.randint(3, 23)
            first = 0
            if r.random() < .22:
                first = r.randrange(self.m)
                self.post(self.months[first] + timedelta(days=-r.randint(9, 23)),
                          amt * r.randint(6, 14), "NEFT", lender, "LOAN DISB")
            total += amt
            for base in self.months[first:]:
                d = base.replace(day=due) + timedelta(days=r.choice((0, 0, 0, 1, 2, -1)))
                if r.random() < .065:
                    self.post(d, -amt, rail, lender, note)
                    self.post(d, amt, rail, "REV " + lender, "NACH RET")
                    d += timedelta(days=r.randint(2, 5))
                self.post(d, -amt, rail, lender, note)
        return total


# Daily receipts, typical expense share, fraction settled by one intermediary,
# typical digital ticket, largest expense payee, and intermediary.
_TRADES = (
    (1000, .25, .13, 105, "PETRO POINT", "YATRA AUTO"),
    (940, .17, .86, 125, "FUEL STN", "DAK COURIERS"),
    (1780, .51, .18, 76, "MILK SUPPLY", "QR MERCHANT"),
    (1650, .56, .10, 155, "FLOWER MANDI", "QR SETTLE"),
    (2580, .69, .19, 166, "SABZI WHOLESALE", "VYAPAR PAY"),
    (820, .14, .04, 195, "SALON SUPPLIES", "SHOPQR"),
    (760, .09, .66, 360, "TOOLS MART", "NVR WORKS"),
)


def _daily(r, start, m, kind):
    """B1. Generate a working day at a time and settle cash separately."""
    book = _Book(r, start, m, True)
    gross, cost, platform, ticket, supplier, aggregator = _TRADES[kind]
    rate = gross * r.uniform(.63, 1.51)
    cost *= r.uniform(.84, 1.11)
    active = r.uniform(.76, .98)
    typical = rate * (1 - cost) * 26 * active
    rest = r.randrange(7)
    liquid = r.uniform(.24, .66)
    banked = r.uniform(.35, .91)
    cycle = r.choice((3, 5, 7))
    regulars = [_person(r) for _ in range(r.randint(2, 6))]
    side = kind == 6 or (kind == 0 and r.random() < .32)
    net = []
    # Allow the prior month's final platform transfer to arrive after opening.
    for base in [_month(start - 1), *book.months]:
        days = monthrange(base.year, base.month)[1]
        traffic = r.triangular(.67, 1.28, 1)
        if kind in (2, 3, 4) and base.month in (10, 11):
            traffic *= 1.32
        if r.random() < .10:
            traffic *= r.choice((.66, 1.43))
        till = settlement = stock = profit = 0
        for day in range(1, days + 1):
            when = base.replace(day=day)
            if when.weekday() != rest and r.random() < active:
                takings = round(rate * traffic * r.uniform(.58, 1.42))
                materials = round(takings * cost * r.uniform(.90, 1.10))
                profit += takings - materials
                stock += materials
                via = round(takings * min(1, platform * r.uniform(.57, 1.22)))
                cash = round((takings - via) * liquid * r.uniform(.69, 1.23))
                till += cash
                settlement += via
                qr = takings - via - cash
                if qr:
                    for amount in _split(r, qr, max(1, round(qr / ticket))):
                        buyer = r.choice(regulars) if r.random() < .18 else _person(r)
                        book.post(when, amount, "UPI", buyer, r.choice(("QR", "UPI", "", "PAY")))
            if side and when.weekday() in (5, 6) and r.random() < .69:
                rides = r.randint(160, 630)
                book.post(when, rides, "IMPS", "SAVARI MOB", "ride pay")
                profit += rides
            if day % cycle == 0 or day == days:
                if settlement:
                    book.post(when + timedelta(days=r.choice((0, 0, 1, 2))), settlement,
                              "IMPS", aggregator, r.choice(("STL", "PAYOUT", "BATCH")))
                if stock:
                    book.post(when, -stock, "UPI", supplier, r.choice(("", "bill", "maal")))
                if till >= 150:
                    deposit = 50 * round(till * banked / 50)
                    book.post(when, deposit, "CASH", r.choice(("CDM", "CASH DEP", "BR CASH")), "SB")
                till = settlement = stock = 0
        if base in book.months:
            net.append(profit)
    return book, round(sum(net) / m, 2), typical


# Each contract pays a fixed fee per service month or a quote for a job.
# Recurring contracts, one-off jobs, quote range, cost share, invoicing party.
_CONTRACTS = (
    (4, 1, 2550, .04, "HOUSE KEEPING"),
    (7, 2, 1840, .06, "TUITION"),
    (1, 4, 5500, .40, "TENT HOUSE"),
    (2, 4, 3800, .24, "WORKSHOP"),
    (2, 8, 2160, .30, "GARMENTS"),
    (1, 1, 8900, .02, "SITE WORKS"),
    (1, 0, 13100, .01, "SECURITY SVCS"),
    (0, 5, 3700, .13, "FIELD SERVICE"),
)


def _invoices(r, start, m, kind):
    """B2. Accrue fees on completion, then simulate collection of receivables."""
    book = _Book(r, start, m, False)
    n_clients, jobs, quote, overhead, industry = _CONTRACTS[kind]
    fee = quote * r.uniform(.74, 1.38)
    typical = (n_clients + jobs) * fee * (1 - overhead)
    clients = []
    for _ in range(n_clients):
        name = _person(r) if kind < 2 else r.choice(("OM ", "RKS ", "NIDHI ")) + industry
        clients.append((name, 50 * round(fee * r.uniform(.72, 1.28) / 50), r.randint(3, 16)))
    mix = kind == 6 or (kind in (0, 1, 5) and r.random() < .31)
    if mix:
        typical += 3600
    routine = []
    # Include unpaid bills from before the statement and deposits for future jobs.
    for base in [_month(start - 1), *book.months, _month(start + m)]:
        invoices = []
        days = monthrange(base.year, base.month)[1]
        for client, price, due in clients:
            note = ("SALARY" if kind == 6 else
                    r.choice(("fees", "monthly", "", "kaam", "service", industry)))
            invoices.append((client, price, due, note))
        count = max(0, round(jobs * r.triangular(.33, 1.70, 1)))
        if kind == 5 and base.month in (6, 7, 8):
            count = 0
        for _ in range(count):
            price = 10 * round(fee * r.uniform(.47, 1.58) / 10)
            invoices.append((_person(r), price, r.randint(2, days - 2),
                             r.choice(("bal", "bill", "order", "service", "", industry))))

        income = 0
        for client, price, due, note in invoices:
            income += price
            large = price > 4600
            mode = r.choice(("NEFT", "IMPS", "UPI")) if large else "UPI"
            day = base.replace(day=due)
            if large and kind != 6 and r.random() < .36:
                advance = 100 * round(price * r.uniform(.22, .46) / 100)
                book.post(day - timedelta(days=r.randint(3, 14)), advance, mode, client, "advance")
                price -= advance
            delay = r.choice((-2, -1, 0, 0, 1, 1, 2, 3, 5, 8, 11))
            when = day + timedelta(days=delay)
            if kind != 6 and r.random() < .14:
                book.post(when, price, "CASH", "CASH DEPOSIT", "BR XX")
            else:
                book.post(when, price, mode, client, note)
        cost = round(income * overhead * r.uniform(.79, 1.22))
        if cost:
            names = ("STORE", "STATIONERY", "DECOR STOCK", "SPARES", "FABRIC",
                     "BUS PASS", "METRO", "FUEL")
            for value in _split(r, cost, max(1, round(cost / 3700))):
                book.post(base.replace(day=r.randint(3, days)), -value, "UPI",
                          names[kind], r.choice(("supply", "", "bill")))
        income -= cost
        if mix:
            for day in range(r.randint(3, 7), days + 1, 7):
                earning = r.randint(430, 1360)
                book.post(base.replace(day=day), earning, "IMPS", "FLASH DROP", "partner")
                income += earning
        if r.random() < .13:
            # Separately itemised travel paid on a customer's behalf.
            day = base.replace(day=r.randint(2, days - 3))
            spend = r.randrange(9, 84) * 100
            book.post(day, -spend, "CARD", "TRAVEL DESK", "booking")
            book.post(day + timedelta(days=r.randint(0, 5)), spend, "NEFT",
                      r.choice(invoices)[0], "reimb")
        if base in book.months:
            routine.append(income)
    return book, round(sum(routine) / m, 2), typical


def _draw(seed, n, build, groups):
    r = Random(f"{build.__name__}:{seed}")
    # Independently permute duration and occupation to avoid locking them together.
    durations = [i % 6 + 1 for i in range(n)]
    kinds = [i % groups for i in range(n)]
    r.shuffle(durations)
    r.shuffle(kinds)
    cases = []
    for m, kind in zip(durations, kinds):
        case_id = f"P{r.getrandbits(96):024x}"
        for _ in range(128):
            start = 2024 * 12 + r.randrange(36 - m + 1)
            book, income, typical = build(r, start, m, kind)
            if income < 4500:
                continue
            emi = book.debt(typical)
            book.spending(typical)
            credits = sum(t["amount"] for t in book.entries if t["direction"] == "credit")
            if emi > .8 * income or income * m > 1.5 * credits:
                continue
            r.shuffle(book.entries)
            book.entries.sort(key=lambda t: t["date"])
            cases.append(dict(case_id=case_id, months_available=m, transactions=book.entries,
                              truth=dict(true_monthly_income=income, existing_emi=emi)))
            break
        else:
            raise RuntimeError("Failed to sample an eligible statement")
    return cases


def b1(seed, n=100):
    return _draw(seed, n, _daily, len(_TRADES))


def b2(seed, n=100):
    return _draw(seed, n, _invoices, len(_CONTRACTS))


GENERATORS = {"B1": b1, "B2": b2}
