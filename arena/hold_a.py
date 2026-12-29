"""Independent synthetic PS-01 holdouts. See hold_a.md for label definitions."""

from calendar import monthrange
from datetime import date, timedelta
from random import Random


_FIRST = "Nitin Shweta Sujit Bhumi Isha Moiz Lata Chetan Dara Mahek Arun Kavi Tanvi Ali Asha Aditi Tej Sneha Nilu Joy Varun Geeta Rahul Anu Naman".split()
_LAST = "V S T A K P D R M G B H J N Z".split()
_PURCHASES = (
    ("NANDU MART", 60, 900), ("AUTO QR", 30, 140), ("LAXMI MEDICO", 65, 620),
    ("GREEN VEG", 40, 240), ("CHAI STOP", 12, 70), ("CITY BUS PASS", 40, 260),
    ("DAIRY BOOTH", 28, 150), ("DOSA POINT", 55, 300), ("QUICK CART", 180, 850),
    ("HAIR CARE", 80, 350), ("ANAND STORES", 90, 650), ("QR PYMT", 45, 310),
)


def _person(r):
    return f"{r.choice(_FIRST)} {r.choice(_LAST)}"


def _month(serial):
    return date(serial // 12, serial % 12 + 1, 1)


def _days(first):
    return monthrange(first.year, first.month)[1]


class _Book:
    """Render synthetic bank records independently of the two income ledgers."""

    def __init__(self, r, months):
        self.r = r
        self.start = r.randrange(2024 * 12, 2026 * 12 + 12 - months + 1)
        self.first = [_month(self.start + i) for i in range(months)]
        self.stop = _month(self.start + months)
        self.rows = []
        self.style = r.randrange(4)
        self.opacity = r.choice([.03, .10, .23, .42])
        self.branch = r.choice(["MKT YARD", "LAKE RD", "SECTOR 3", "MAIN BZR", "RLY COL"])

    def add(self, day, amount, mode, party, memo="", *, credit=False):
        if day < self.first[0] or day >= self.stop:
            return
        r = self.r
        ref = str(r.randrange(10**11, 10**12))
        side = "CR" if credit else "DR"
        if mode == "CASH":
            desc = r.choice(["CDM CASH DEP", "CASH DEPOSIT", "BY CASH", "CASH AT BR"]) if credit else "CASH WDL"
            text = f"{desc} {self.branch} {ref[-5:]}"
        elif mode == "ATM":
            text = f"ATM WDL/{self.branch}/{ref[-6:]}"
        else:
            if r.random() < self.opacity:
                memo = ""
                if r.random() < .42:
                    party = ""
                elif r.random() < .5:
                    party = party[:7]
            if mode == "UPI" and party and r.random() < .32:
                alias = party.lower().replace(" ", "")
                party = alias[:3] + "***" + alias[-1:] + r.choice(["@upi", "@ybl", "@okaxis", "@ibl"])
            prefix = mode if mode != "OTHER" else "ACH"
            style = self.style if r.random() < .83 else r.randrange(4)
            text = (
                f"{prefix}/{side}/{ref}/{party}/{memo}",
                f"{prefix}-{party}-{ref[-9:]}-{memo}",
                f"{prefix} {ref} {party} {memo}",
                f"{side}:{prefix}:{party}:{memo}:{ref[-8:]}",
            )[style].rstrip("/ -:")
            if r.random() < .12:
                text = text[:r.randint(24, 37)]
            if style == 1:
                text = text.upper()
        self.rows.append(dict(date=day.isoformat(), amount=round(amount, 2),
                              direction="credit" if credit else "debit", mode=mode, narration=text))

    def household(self, level):
        r = self.r
        # Borrowing precedes observation. Include payment attempts that reverse.
        loans = []
        count = r.choices([0, 1, 2], [35, 53, 12])[0]
        for _ in range(count):
            name = r.choice(["VISTAR FIN", "UJALA CREDIT", "AKASH CAPITAL", "URJA TWO WHEELER", "LENDMITRA"])
            memo = r.choice(["EMI", "NACH", "LOAN REPAY", "ECS", "MANDATE", ""])
            mode = r.choice(["OTHER", "OTHER", "UPI", "NEFT"])
            amount = r.choice([749, 1100, 1499, 1650, 2250, 3050, 4100, 5850, 7200, 9900])
            if r.random() < .51:
                amount += r.randint(-125, 150)
            if amount + sum(t[0] for t in loans) < .48 * level:
                loans.append((amount, r.randint(3, 20), mode, name, memo))
        landlord = _person(r)
        rent = r.randrange(2200, 7600, 100) if r.random() < .48 else 0
        plan = r.choice([179, 239, 299, 349, 399, 499, 549, 699])
        fixed = r.choice([0, 0, 0, 500, 800, 1200, 2000])
        fixed_name = r.choice(["SIP MF", "RD INST", "SCHOOL FEE", "LIC PREM", "DAY CARE"])
        for first in self.first:
            def when():
                return first.replace(day=r.randint(1, _days(first)))

            for amount, due, mode, name, memo in loans:
                pay = first.replace(day=due + r.choice([-1, 0, 0, 0, 1, 2]))
                if r.random() < .045:
                    self.add(pay, amount, mode, name, memo)
                    self.add(pay, amount, mode, name, "REV", credit=True)
                    pay += timedelta(days=r.randint(1, 4))
                self.add(pay, amount, mode, name, memo)
            if rent:
                self.add(first.replace(day=r.randint(1, 8)), rent, "UPI", landlord, r.choice(["rent", "ghar", ""]))
            if fixed:
                self.add(first.replace(day=14), fixed, "OTHER", fixed_name, "AUTO")
            self.add(when(), plan, "UPI", "MOB RECHARGE")
            self.add(when(), r.randint(28_000, 188_000) / 100, r.choice(["UPI", "CARD"]), "BBPS", "ELECTRICITY")
            if r.random() < .64:
                self.add(when(), r.choice([500, 1000, 1500, 2000, 3000]), "ATM", "")
            for _ in range(r.randint(15, 33)):
                vendor, low, high = r.choice(_PURCHASES)
                self.add(when(), r.randint(low, high), r.choice(["UPI"] * 5 + ["CARD"]), vendor)
        return sum(t[0] for t in loans)

    def incidental(self):
        r = self.r
        for first in self.first:
            if r.random() < .35:
                day = first.replace(day=r.randint(1, 21))
                price = r.randint(450, 7999)
                merchant = r.choice(["METRO SHOP", "CLICK RETAIL", "RAIL TKT", "BUS BOOKING"])
                self.add(day, price, "CARD", merchant)
                self.add(day + timedelta(days=r.randint(1, 9)), price, "CARD", merchant,
                         r.choice(["REVERSAL", "RFND", "RETURN", ""]), credit=True)
            if r.random() < .24:
                amt = r.randrange(500, 7600, 500)
                self.add(first.replace(day=r.randint(1, 28)), amt, "UPI", _person(r),
                         r.choice(["family", "gift", "bhai", "expenses", ""]), credit=True)
        if r.random() < .42:
            day = r.choice(self.first).replace(day=r.randint(1, 19))
            amt = r.randrange(5_000, 46_000, 1000)
            self.add(day, amt, r.choice(["IMPS", "NEFT"]), _person(r),
                     r.choice(["SELF", "FROM SAV", "OWN AC", ""]), credit=True)
            self.add(day + timedelta(days=r.randint(0, 6)), amt, "NEFT",
                     r.choice(["FD OPEN", "TO SAVINGS", "ASSET AMC", "INVEST"]))

    def export(self, cid, income, emi):
        r = self.r
        # Statement clipping and gaps act on the whole feed, after economic activity.
        blocked = set()
        if r.random() < .42:
            last = self.stop - timedelta(days=1)
            anchor, step = r.choice([(self.first[0], 1), (last, -1)])
            blocked.update((anchor + timedelta(days=step * i)).isoformat() for i in range(r.randint(2, 8)))
        if r.random() < .48:
            anchor = r.choice(self.first).replace(day=r.randint(4, 22))
            blocked.update((anchor + timedelta(days=i)).isoformat() for i in range(r.randint(2, 6)))
        missing = r.choice([0, 0, .015, .05, .09])
        tx = [t for t in self.rows if t["date"] not in blocked and (not missing or r.random() >= missing)]
        counts = {m.isoformat()[:7]: 0 for m in self.first}
        credits = 0
        for t in tx:
            counts[t["date"][:7]] += 1
            if t["direction"] == "credit":
                credits += t["amount"]
        if min(counts.values()) < 15 or income * len(counts) > 1.5 * credits or emi > .8 * income:
            return None
        tx.sort(key=lambda t: t["date"])
        return dict(case_id=cid, months_available=len(counts), transactions=tx,
                    truth=dict(true_monthly_income=income, existing_emi=emi))


# Typical tickets per day, ticket value, input cost interval, suppliers, customer remarks.
_COUNTERS = (
    (16, 270, .71, .84, ("OM WHOLESALE", "A1 FMCG DIST"), ("kirana", "ration", "grocery")),
    (12, 175, .40, .58, ("SAGAR PROVISIONS", "SRI GAS AGENCY"), ("tiffin", "lunch", "mess")),
    (3, 520, .12, .30, ("CLOTH CENTRE", "BUTTON HOUSE"), ("stitch", "alteration", "blouse")),
    (11, 275, .58, .75, ("MKT YARD FRUIT", "MANDI TRADERS"), ("fruits", "mango", "phal")),
    (6, 350, .32, .57, ("PAPER TRADERS", "PRINT SUPPLIES"), ("xerox", "print", "cards")),
    (4, 880, .48, .72, ("RAJA SPARES", "MOTO PARTS"), ("service", "bike", "repair")),
    (7, 275, .34, .60, ("FLOWER MANDI", "GARLAND MART"), ("phool", "mala", "flowers")),
    (8, 185, .07, .19, ("CARE COSMETICS", "SALON MART"), ("cut", "salon", "shave")),
)


def _counter(book, profile):
    r = book.r
    flow, price, lower, upper, suppliers, notes = _COUNTERS[profile]
    flow *= r.uniform(.82, 1.25)
    price *= r.uniform(.83, 1.3)
    cost_rate = r.uniform(lower, upper)
    premises = r.choice([0, 0, 1500, 2200, 3150, 4000, 5200])
    closed = r.randrange(7)
    cash_chance = r.uniform(.09, .63)
    banked = r.uniform(.58, 1)
    deposit_interval = r.randint(2, 7)
    stock_interval = r.choice([2, 3, 4, 7, 9])
    vendor_channel = r.choice(["NEFT", "UPI", "UPI", "IMPS"])
    primary = r.choice(suppliers)
    regulars = [_person(r) for _ in range(8)]
    net = 0
    for first in book.first:
        if premises:
            book.add(first.replace(day=r.randint(2, 9)), premises, "UPI", "SHOP RENT", "lease")
            net -= premises
        level = r.uniform(.88, 1.1)
        if r.random() < .17:
            level *= r.choice([.65, 1.5, 1.8])
        pause = r.randrange(3, 20) if r.random() < .18 else -10
        till = outstanding = 0
        days = _days(first)
        for d in range(1, days + 1):
            day = first.replace(day=d)
            sales = 0
            if day.weekday() != closed and not pause <= d <= pause + 3:
                busy = 1.24 if day.weekday() >= 5 else 1
                purchases = max(1, round(flow * busy * level * r.uniform(.52, 1.49)))
                for _ in range(purchases):
                    ticket = max(15, 5 * round(price * r.lognormvariate(-.19, .62) / 5))
                    sales += ticket
                    if r.random() < cash_chance:
                        till += ticket
                    else:
                        payer = r.choice(regulars) if r.random() < .17 else _person(r)
                        memo = r.choice(notes) if r.random() < .21 else r.choice(["", "QR", "Pay", "UPI"])
                        book.add(day, ticket, "UPI", payer, memo, credit=True)
            cost = round(sales * min(.91, cost_rate * r.uniform(.92, 1.09)))
            net += sales - cost
            outstanding += cost
            if till and (d % deposit_interval == 0 or d == days):
                amount = 10 * int(till * banked / 10)
                if amount:
                    book.add(day, amount, "CASH", "", credit=True)
                till = 0
            if outstanding and (d % stock_interval == 0 or d == days):
                supplier = primary if r.random() < .74 else r.choice(suppliers)
                book.add(day, outstanding, vendor_channel, supplier, r.choice(["", "stock", "bill", "maal"]))
                outstanding = 0
    return round(net / len(book.first))


# Retained clients, service fee per month, number of instalments, likely payment notes.
_SERVICES = (
    ((7, 18), (950, 2400), (1,), ("tuition", "maths", "class fees")),
    ((4, 9), (2300, 4100), (1, 2), ("kaam", "cleaning", "house help")),
    ((3, 6), (3300, 7800), (1,), ("gst filing", "books", "acct fee")),
    ((2, 5), (5900, 12500), (2, 4), ("editing", "layouts", "design inv")),
    ((5, 13), (1400, 3200), (1, 2), ("coach", "fitness", "training")),
    ((2, 5), (5400, 11800), (1, 2), ("translation", "copy", "proofs")),
    ((2, 4), (5200, 11500), (2, 4), ("care duty", "shift", "attendant")),
    ((3, 6), (3200, 6200), (1, 2), ("cook", "rasoi", "kitchen")),
)


def _retainers(book, profile):
    r = book.r
    n_clients, fee_band, schedules, notes = _SERVICES[profile]
    expected = 0
    common_rate = r.randrange(*fee_band, 50)
    habits = r.choice([.03, .08, .17, .28])
    for _ in range(r.randint(*n_clients)):
        fee = 100 * round(common_rate * r.uniform(.74, 1.3) / 100)
        expected += fee
        parts = r.choice(schedules)
        payer = _person(r)
        corporate = profile in (2, 3, 5, 6) and r.random() < .71
        if corporate:
            payer += r.choice([" ASSOCIATES", " AGENCY", " MEDIA", " SERVICES", " AND CO"])
        mode = r.choice(["NEFT", "IMPS", "NEFT", "UPI"]) if corporate else r.choice(["UPI"] * 6 + ["IMPS", "CASH"])
        offset = r.randint(1, min(12, 28 // parts))
        note = r.choice(notes)
        # Up to 38 days of lag can cross two month boundaries.
        for i in range(-2, len(book.first)):
            first = _month(book.start + i)
            intensity = r.choice([.65, .8, 1.2, 1.35]) if r.random() < .22 else 1
            for j in range(parts):
                planned = first.replace(day=offset + j * (28 // parts))
                lag = r.randint(8, 28) if r.random() < habits else r.choice([0, 0, 0, 1, 2, 3])
                day = planned + timedelta(days=lag)
                memo = r.choice([note, note, "", "payment", "month", ""])
                value = round(fee * intensity / parts)
                if value >= 1700 and r.random() < .16:
                    advance = 100 * round(value * r.uniform(.3, .6) / 100)
                    book.add(day, advance, mode, payer, r.choice(["adv", "part", ""]), credit=True)
                    day += timedelta(days=r.randint(2, 10))
                    value -= advance
                book.add(day, value, mode, payer, memo, credit=True)
    # Travel reimbursements create non-fee inflows.
    for first in book.first:
        if r.random() < .33:
            day = first.replace(day=r.randint(3, 20))
            cost = r.randint(9, 80) * 100
            book.add(day, cost, "CARD", r.choice(["RAIL TICKET", "TOUR AND TRAVEL", "ROOM BOOKING"]))
            book.add(day + timedelta(days=r.randint(1, 7)), cost, "UPI", _person(r),
                     r.choice(["travel", "refund", "share", ""]), credit=True)
    return expected


def _batch(seed, n, method, styles):
    # Separate assignment, identifiers and within-case draws. Balanced shuffled
    # blocks keep both end points of the short/long comparison represented.
    rng = Random(f"{method.__name__}|{seed}")
    cases = []
    periods, profiles = [], []
    ids = set()
    for _ in range(n):
        if not periods:
            periods = rng.sample(range(1, 7), 6)
        if not profiles:
            profiles = rng.sample(range(styles), styles)
        months, profile = periods.pop(), profiles.pop()
        cid = f"{rng.getrandbits(80):020X}"
        while cid in ids:
            cid = f"{rng.getrandbits(80):020X}"
        ids.add(cid)
        r = Random(rng.getrandbits(128))
        for _attempt in range(100):
            book = _Book(r, months)
            income = method(book, profile)
            if income < 6500:
                continue
            emi = book.household(income)
            book.incidental()
            case = book.export(cid, income, emi)
            if case is not None:
                cases.append(case)
                break
        else:
            raise RuntimeError("Unable to draw a valid PS-01 statement")
    return cases


def counters(seed, n=100):
    return _batch(seed, n, _counter, len(_COUNTERS))


def retainers(seed, n=100):
    return _batch(seed, n, _retainers, len(_SERVICES))


GENERATORS = {"A1": counters, "A2": retainers}
