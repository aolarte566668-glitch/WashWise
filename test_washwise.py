# test_washwise.py - automated tests. Run with:  python -m unittest -v
import os
import tempfile
import unittest

import laundry
import storage


class TestValidation(unittest.TestCase):
    def test_weight_normal(self):
        self.assertEqual(laundry.check_weight("3"), 3.0)

    def test_weight_boundaries(self):
        self.assertEqual(laundry.check_weight("1"), 1.0)
        self.assertEqual(laundry.check_weight("20"), 20.0)

    def test_weight_invalid(self):
        for bad in ("abc", "", "nan", "inf", "0.5", "21", "-3"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    laundry.check_weight(bad)

    def test_name(self):
        self.assertEqual(laundry.check_name("  Ana  "), "Ana")
        with self.assertRaises(ValueError):
            laundry.check_name("   ")

    def test_service(self):
        self.assertEqual(laundry.check_service("2"), 2)
        for bad in ("0", "4", "x"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    laundry.check_service(bad)


class TestOrders(unittest.TestCase):
    def setUp(self):
        self.orders = [
            laundry.make_order(1, "Ana", 1, 3),
            laundry.make_order(2, "Cy", 2, 20),
            laundry.make_order(3, "Santos, Ana", 3, 1),
        ]

    def test_totals(self):
        self.assertEqual(self.orders[0]["total"], 120.0)
        self.assertEqual(self.orders[1]["total"], 1200.0)
        self.assertEqual(self.orders[2]["total"], 120.0)

    def test_next_id(self):
        self.assertEqual(laundry.next_id([]), 1)
        self.assertEqual(laundry.next_id(self.orders), 4)

    def test_search_ignores_case(self):
        self.assertEqual(len(laundry.search_orders(self.orders, "ANA")), 2)
        self.assertEqual(laundry.search_orders(self.orders, "zzz"), [])

    def test_update_weight_recalculates(self):
        laundry.update_weight(self.orders[0], 5)
        self.assertEqual(self.orders[0]["total"], 200.0)

    def test_mark_picked_up_twice(self):
        laundry.mark_picked_up(self.orders[0])
        self.assertEqual(self.orders[0]["status"], "Picked up")
        with self.assertRaises(ValueError):
            laundry.mark_picked_up(self.orders[0])

    def test_delete(self):
        self.assertTrue(laundry.delete_order(self.orders, 2))
        self.assertFalse(laundry.delete_order(self.orders, 99))
        self.assertEqual(len(self.orders), 2)

    def test_reports(self):
        self.assertEqual(laundry.total_sales(self.orders), 1440.0)
        self.assertEqual(laundry.sales_by_service(self.orders)["Wash & Iron"], 1200.0)
        self.assertEqual(laundry.count_by_status(self.orders)["Pending"], 3)


class TestStorage(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.folder.name, "orders.csv")

    def tearDown(self):
        self.folder.cleanup()

    def test_missing_file(self):
        self.assertEqual(storage.load_orders(self.path), ([], []))

    def test_round_trip_with_comma_in_name(self):
        orders = [laundry.make_order(1, "Santos, Ana", 1, 2)]
        storage.save_orders(orders, self.path)
        loaded, skipped = storage.load_orders(self.path)
        self.assertEqual(loaded, orders)
        self.assertEqual(skipped, [])

    def test_bad_lines_are_skipped(self):
        storage.save_orders([laundry.make_order(1, "Ana", 1, 3)], self.path)
        with open(self.path, "a", encoding="utf-8") as file:
            file.write("abc,xyz\n")
            file.write("2,Ben,Dry Clean,99,999,Pending\n")
        loaded, skipped = storage.load_orders(self.path)
        self.assertEqual(len(loaded), 1)
        self.assertEqual(len(skipped), 2)


if __name__ == "__main__":
    unittest.main()
