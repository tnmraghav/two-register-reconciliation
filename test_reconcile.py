"""Run with: python3 -m unittest"""
import unittest
from decimal import Decimal
from pathlib import Path

from reconcile import compare, read_register, total

HERE = Path(__file__).parent


class SampleRegisters(unittest.TestCase):
    def setUp(self):
        self.first = read_register(HERE / "purchase-register.csv")
        self.second = read_register(HERE / "comparison-register.csv")

    def test_totals_agree(self):
        self.assertEqual(total(self.first), Decimal(76000))
        self.assertEqual(total(self.second), Decimal(76000))

    def test_four_bills_still_need_review(self):
        matched, review = compare(self.first, self.second)
        self.assertEqual(sum(row[2] for row in matched), Decimal(47000))
        self.assertEqual(
            [(row[0], row[1], row[4]) for row in review],
            [
                ("B", "20", "Amounts differ"),
                ("B", "21", "Amounts differ"),
                ("C", "30", "Missing from the second register"),
                ("D", "30", "Missing from the first register"),
            ],
        )


class Duplicates(unittest.TestCase):
    def test_repeated_bill_is_not_a_match(self):
        amount = Decimal(100)
        _, review = compare({("A", "1"): [amount, amount]}, {("A", "1"): [amount]})
        self.assertEqual(review[0][4], "Bill entered more than once")


if __name__ == "__main__":
    unittest.main()
