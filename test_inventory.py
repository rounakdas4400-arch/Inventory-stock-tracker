import unittest
from inventory import Inventory


class TestInventory(unittest.TestCase):
    def setUp(self):
        self.store = Inventory(":memory:")
        self.pid = self.store.add_product("Pen", "Stationery", 20, 10.0, 5)

    def tearDown(self):
        self.store.close()

    def test_add_product(self):
        self.assertEqual(self.store.get(self.pid)[1], "Pen")

    def test_duplicate_name_rejected(self):
        with self.assertRaises(ValueError):
            self.store.add_product("pen", "Stationery", 1, 1, 1)

    def test_stock_in_and_out(self):
        self.store.change_stock(self.pid, 10)
        self.store.change_stock(self.pid, -25)
        self.assertEqual(self.store.get(self.pid)[3], 5)

    def test_cannot_oversell(self):
        with self.assertRaises(ValueError):
            self.store.change_stock(self.pid, -21)

    def test_low_stock(self):
        self.store.change_stock(self.pid, -16)
        self.assertEqual(len(self.store.low_stock()), 1)

    def test_total_value(self):
        self.assertEqual(self.store.total_value(), 200.0)

    def test_search(self):
        self.assertEqual(len(self.store.search("station")), 1)

    def test_delete(self):
        self.store.delete_product(self.pid)
        self.assertEqual(self.store.all_products(), [])


if __name__ == "__main__":
    unittest.main()
