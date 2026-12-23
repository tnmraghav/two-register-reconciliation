# Two-register reconciliation

Two registers can show the same total and still disagree on individual bills. This exercise uses fictional records to show how, and a short script finds the differences. It goes with the reconciliation exercise on [raghavmittal.com](https://raghavmittal.com/).

## Try it by eye first

Open [purchase-register.csv](purchase-register.csv) and [comparison-register.csv](comparison-register.csv). Both add up to ₹76,000. Which bills would you hold before approving?

## Then run the script

It needs Python 3 and nothing else.

```bash
python3 reconcile.py purchase-register.csv comparison-register.csv
```

<details>
<summary>Show the answer</summary>

```text
Totals:   76,000 and 76,000
Matched:  4 bills, 47,000
Review:   4 bills

Supplier  Bill         First    Second  Reason
B         20           8,000    12,000  Amounts differ
B         21          12,000     8,000  Amounts differ
C         30           9,000         -  Missing from the second register
D         30               -     9,000  Missing from the first register
```

Supplier B's two amounts are swapped, so the total hides both errors. Suppliers C and D share a bill number and an amount, but they are different suppliers. Matching on the bill number alone would pass them.

</details>

## How it matches

- A bill is identified by supplier code **and** bill number together.
- A bill entered more than once is sent for review, never matched automatically.
- The script changes nothing. It lists what a person should check against the original invoices.
- It exits with 1 when anything needs review, so it can stop a later step in an automated process.

To use your own files, keep the three column names: `supplier_code`, `bill_number` and `amount_inr`.

## Tests

```bash
python3 -m unittest
```

Made by Raghav Mittal, who works on [accounting automation](https://raghavmittal.com/about) for finance teams.
