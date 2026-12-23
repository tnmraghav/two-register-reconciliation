"""Compare two purchase registers bill by bill.

Usage: python3 reconcile.py purchase-register.csv comparison-register.csv

Each file needs the columns supplier_code, bill_number and amount_inr.
Exits with 1 when any record needs review, so it can stop a later step.
"""
import csv
import sys
from collections import defaultdict
from decimal import Decimal, InvalidOperation

COLUMNS = ("supplier_code", "bill_number", "amount_inr")


def read_register(path):
    """Return {(supplier, bill): [amounts]}. A list keeps duplicate bills visible."""
    bills = defaultdict(list)
    with open(path, newline="", encoding="utf-8-sig") as handle:
        rows = csv.DictReader(handle)
        missing = [name for name in COLUMNS if name not in (rows.fieldnames or [])]
        if missing:
            raise ValueError(f"{path}: missing column {', '.join(missing)}")
        for line, row in enumerate(rows, start=2):
            key = ((row["supplier_code"] or "").strip(), (row["bill_number"] or "").strip())
            if not all(key):
                raise ValueError(f"{path}, line {line}: supplier or bill number is empty")
            try:
                amount = Decimal((row["amount_inr"] or "").replace(",", "").strip())
            except InvalidOperation:
                raise ValueError(f"{path}, line {line}: amount is not a number") from None
            bills[key].append(amount)
    return bills


def compare(first, second):
    """Return (matched, review). Review rows are (supplier, bill, first, second, reason)."""
    matched, review = [], []
    for key in sorted(set(first) | set(second)):
        a, b = first.get(key, []), second.get(key, [])
        if not a:
            reason = "Missing from the first register"
        elif not b:
            reason = "Missing from the second register"
        elif len(a) > 1 or len(b) > 1:
            reason = "Bill entered more than once"
        elif a != b:
            reason = "Amounts differ"
        else:
            matched.append((*key, a[0]))
            continue
        review.append((*key, a, b, reason))
    return matched, review


def total(bills):
    return sum((amount for amounts in bills.values() for amount in amounts), Decimal(0))


def show(amounts):
    return " + ".join(f"{amount:,}" for amount in amounts) or "-"


def main(paths):
    if len(paths) != 2:
        sys.exit(__doc__)
    try:
        first, second = (read_register(path) for path in paths)
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    matched, review = compare(first, second)
    print(f"Totals:   {total(first):,} and {total(second):,}")
    print(f"Matched:  {len(matched)} bills, {sum(row[2] for row in matched):,}")
    print(f"Review:   {len(review)} bills")
    if review:
        print(f"\n{'Supplier':<10}{'Bill':<8}{'First':>10}{'Second':>10}  Reason")
        for supplier, bill, a, b, reason in review:
            print(f"{supplier:<10}{bill:<8}{show(a):>10}{show(b):>10}  {reason}")
    return 1 if review else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
