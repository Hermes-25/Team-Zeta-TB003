"""Recalculate the public comparisons in SOURCES.md offline.

All inputs below are published aggregates transcribed at source precision.
This audit is separate from case generation and inference.
"""

from decimal import Decimal, ROUND_HALF_UP
from typing import NamedTuple


class Payments(NamedTuple):
    million_transactions: Decimal
    crore_rupees: Decimal

    def mean_rupees(self) -> Decimal:
        rupees = self.crore_rupees * 10_000_000
        transactions = self.million_transactions * 1_000_000
        return (rupees / transactions).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


# NPCI, UPI Ecosystem Statistics, Aug 2025. The MCC rows are subsets.
UPI = {
    "All UPI": Payments(Decimal("20008.31"), Decimal("2485472.91")),
    "Person to person": Payments(Decimal("7303.15"), Decimal("1761675.49")),
    "Person to merchant": Payments(Decimal("12705.16"), Decimal("723797.42")),
    "Groceries (5411)": Payments(Decimal("3129.40"), Decimal("68115.89")),
    "Fast food (5814)": Payments(Decimal("1263.07"), Decimal("14542.00")),
}

# National Statistics Office, Annual Report PLFS 2025, p. 23, "person" columns.
# The national figures are survey estimates, not arithmetic means of the regions.
SELF_EMPLOYED_30_DAYS = {"Rural": 12266, "Urban": 23012, "All India": 14861}  # Stmt 13
CASUAL_PER_DAY = {"Rural": 433, "Urban": 549, "All India": 453}  # Stmt 12


def main() -> None:
    p2p = UPI["Person to person"]
    p2m = UPI["Person to merchant"]
    if Payments(p2p.million_transactions + p2m.million_transactions,
                p2p.crore_rupees + p2m.crore_rupees) != UPI["All UPI"]:
        raise ValueError("Recheck NPCI entries against August 2025 totals")

    print("NPCI UPI | August 2025")
    print(f"{'Group':<20} {'Count (mn)':>12} {'Value (INR cr)':>17} {'Mean (INR)':>12}")
    for group, data in UPI.items():
        print(f"{group:<20} {data.million_transactions:>12,.2f} "
              f"{data.crore_rupees:>17,.2f} {data.mean_rupees():>12,.2f}")

    print("\nNSO PLFS | January-December 2025 | mean earnings in INR")
    print(f"{'Region':<12} {'Self-employed / 30 days':>25} {'Casual* / day':>16}")
    for region, earnings in SELF_EMPLOYED_30_DAYS.items():
        print(f"{region:<12} {earnings:>25,} {CASUAL_PER_DAY[region]:>16,}")
    print("* Excludes public works. See SOURCES.md for populations and exclusions.")


if __name__ == "__main__":
    main()
