"""Estimate a monthly bill from user-supplied usage and unit prices."""

import argparse
from decimal import Decimal


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in (
        "storage-gib", "storage-per-gib", "scan-tib", "scan-per-tib",
        "compute-hours", "compute-per-hour", "egress-gib", "egress-per-gib",
    ):
        parser.add_argument(f"--{field}", type=Decimal, required=True)
    args = parser.parse_args()
    if any(not value.is_finite() or value < 0 for value in vars(args).values()):
        parser.error("usage and prices must be finite and nonnegative")
    charges = {
        "storage": args.storage_gib * args.storage_per_gib,
        "scan": args.scan_tib * args.scan_per_tib,
        "compute": args.compute_hours * args.compute_per_hour,
        "egress": args.egress_gib * args.egress_per_gib,
    }
    for category, cost in charges.items():
        print(f"{category:8} {cost:.2f}")
    print(f"{'total':8} {sum(charges.values()):.2f}")


if __name__ == "__main__":
    main()
