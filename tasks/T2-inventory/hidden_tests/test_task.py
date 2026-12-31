import unittest

from inventory.ledger import can_reorder
from inventory.report import low_stock


class LedgerTests(unittest.TestCase):
    def test_boundary_equal_is_not_reorderable(self):
        self.assertFalse(can_reorder(5, 5))

    def test_below_threshold_is_reorderable(self):
        self.assertTrue(can_reorder(4, 5))


class ReportRegressionTests(unittest.TestCase):
    def test_low_stock_returns_sorted_names(self):
        items = [
            {"name": "bolt", "stock": 2},
            {"name": "nut", "stock": 9},
            {"name": "washer", "stock": 1},
        ]
        self.assertEqual(low_stock(items, 5), ["bolt", "washer"])

    def test_boundary_agreement_with_ledger(self):
        items = [{"name": "pin", "stock": 5}]
        self.assertEqual(low_stock(items, 5), [])
        self.assertFalse(can_reorder(5, 5))


if __name__ == "__main__":
    unittest.main()
