import unittest
import sqlite3
from shop import open_shop, queries

class ShopTests(unittest.TestCase):
    def setUp(self):
        self.db = open_shop()
        self.addCleanup(self.db.close)

    def test_receipt(self):
        self.assertEqual(self.db.execute("SELECT total FROM receipts WHERE order_id=101").fetchone(), (400,))

    def test_revenue(self):
        self.assertEqual(self.db.execute("SELECT COUNT(*), SUM(total), AVG(total) FROM receipts").fetchone(), (8,1000+1850+2450,662.50))

    def test_cancelled(self):
        self.assertIsNone(self.db.execute("SELECT * FROM sales WHERE order_id=103").fetchone())

    def test_inactive(self):
        self.assertIn(("Leela",0,0), self.db.execute(queries["Customers"]).fetchall())

    def test_rank(self):
        self.assertEqual(self.db.execute(queries["Products"]).fetchone(), (1,"Desk lamp",3,1800))

    def test_above(self):
        self.assertEqual([r[0] for r in self.db.execute(queries["Above average"])], [107,108,104])

    def test_january(self):
        db = open_shop("Jan")
        self.addCleanup(db.close)
        self.assertEqual(db.execute("SELECT COUNT(*),SUM(total) FROM receipts").fetchone(),(2,1000))

    def test_foreign_key(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO orders VALUES(200,999,'Jan','Paid')")

