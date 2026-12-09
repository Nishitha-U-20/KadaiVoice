import unittest
from datetime import timedelta

from kadaivoice import config
from kadaivoice.db.connection import get_conn
from kadaivoice.formatting import inr
from kadaivoice.i18n.labels import LABELS, translate
from kadaivoice.services import billing, dashboard, expenses, inventory, summary, udhaar
from tests.base import DBTestCase


class BillingTests(DBTestCase):
    seeded = False

    def setUp(self):
        super().setUp()
        self.rice = inventory.add_product("Rice", unit="kg", price=60, cost_price=50, stock_qty=10, low_stock_threshold=3)
        self.cust = udhaar.add_customer("Ravi", phone="98400 11111")

    def stock(self):
        return self.product("Rice")["stock_qty"]

    def test_cash_sale_reduces_stock_and_saves_totals(self):
        sid = billing.record_sale(None, [{"product_id": self.rice, "qty": 2, "line_total": 120}], "cash")
        self.assertEqual(self.stock(), 8)
        with get_conn() as c:
            row = c.execute("SELECT total, cost_total FROM sales WHERE id=?", (sid,)).fetchone()
        self.assertEqual((row["total"], row["cost_total"]), (120, 100))

    def test_list_price_used_when_no_amount(self):
        billing.record_sale(None, [{"product_id": self.rice, "qty": 1.5, "line_total": None}], "cash")
        self.assertEqual(dashboard.day_metrics()["sales"], 90)

    def test_udhaar_sale_creates_ledger_credit(self):
        billing.record_sale(self.cust, [{"product_id": self.rice, "qty": 1, "line_total": 60}], "udhaar")
        self.assertEqual(udhaar.outstanding_total(), 60)

    def test_udhaar_requires_customer(self):
        with self.assertRaises(ValueError):
            billing.record_sale(None, [{"product_id": self.rice, "qty": 1, "line_total": 60}], "udhaar")

    def test_insufficient_stock_rolls_back_everything(self):
        with self.assertRaises(ValueError) as ctx:
            billing.record_sale(self.cust, [{"product_id": self.rice, "qty": 1, "line_total": 60},
                                            {"product_id": self.rice, "qty": 50, "line_total": 1}], "udhaar")
        self.assertIn("in stock", str(ctx.exception))
        self.assertEqual(self.stock(), 10)
        with get_conn() as c:
            self.assertEqual(c.execute("SELECT COUNT(*) FROM sales").fetchone()[0], 0)
            self.assertEqual(c.execute("SELECT COUNT(*) FROM ledger").fetchone()[0], 0)

    def test_rejects_bad_input(self):
        for bad in ([], [{"product_id": self.rice, "qty": 0, "line_total": 1}],
                    [{"product_id": self.rice, "qty": 1, "line_total": -5}], [{"product_id": 999, "qty": 1}]):
            with self.assertRaises(ValueError):
                billing.record_sale(None, bad, "cash")
        with self.assertRaises(ValueError):
            billing.record_sale(None, [{"product_id": self.rice, "qty": 1}], "cheque")


class UdhaarTests(DBTestCase):
    seeded = False

    def setUp(self):
        super().setUp()
        self.cid = udhaar.add_customer("Meena", "மீனா", "9840099999")

    def test_balance_is_derived_from_ledger(self):
        udhaar.add_manual_credit(self.cid, 500)
        udhaar.record_repayment(self.cid, 200)
        bal = udhaar.balances()
        self.assertEqual(float(bal.loc[bal["id"] == self.cid, "balance"].iloc[0]), 300)

    def test_cannot_repay_more_than_owed(self):
        udhaar.add_manual_credit(self.cid, 100)
        with self.assertRaises(ValueError):
            udhaar.record_repayment(self.cid, 150)

    def test_rejects_zero_and_blank(self):
        with self.assertRaises(ValueError):
            udhaar.record_repayment(self.cid, 0)
        with self.assertRaises(ValueError):
            udhaar.add_customer("   ")

    def test_whatsapp_link(self):
        url = udhaar.whatsapp_reminder_url("Meena", "98400 99999", 300)
        self.assertTrue(url.startswith("https://wa.me/919840099999?text="))
        self.assertIsNone(udhaar.whatsapp_reminder_url("X", "123", 10))


class InventoryTests(DBTestCase):
    seeded = False

    def test_low_stock_flag_and_restock(self):
        pid = inventory.add_product("Dal", unit="kg", price=160, cost_price=140, stock_qty=3, low_stock_threshold=5)
        self.assertEqual(list(inventory.low_stock_df()["name"]), ["Dal"])
        inventory.restock(pid, 10)
        self.assertTrue(inventory.low_stock_df().empty)

    def test_duplicate_and_invalid_products(self):
        inventory.add_product("Dal", price=1)
        with self.assertRaises(ValueError):
            inventory.add_product("Dal", price=1)
        with self.assertRaises(ValueError):
            inventory.add_product("", price=1)
        with self.assertRaises(ValueError):
            inventory.add_product("Bad", unit="bucket")


class DashboardAndSummaryTests(DBTestCase):
    def test_profit_definition(self):
        m = dashboard.day_metrics()
        self.assertAlmostEqual(m["profit"], m["sales"] - m["cogs"] - m["expenses"], places=2)
        self.assertAlmostEqual(m["collected"], m["cash"] + m["upi"] + m["repaid"], places=2)

    def test_new_sale_and_expense_show_up_today(self):
        before = dashboard.day_metrics()
        rice = self.product("Ponni Rice")
        billing.record_sale(None, [{"product_id": rice["id"], "qty": 1, "line_total": 100}], "cash")
        expenses.record_expense("Transport", 40, "auto")
        after = dashboard.day_metrics()
        self.assertAlmostEqual(after["sales"] - before["sales"], 100)
        self.assertAlmostEqual(after["expenses"] - before["expenses"], 40)
        self.assertEqual(after["bills"], before["bills"] + 1)

    def test_demo_data_is_realistic(self):
        self.assertEqual(len(dashboard.last_days(30)), 30)
        self.assertGreater(udhaar.outstanding_total(), 0)
        self.assertGreaterEqual(len(inventory.low_stock_df()), 3)
        with get_conn() as c:
            neg = c.execute("SELECT COUNT(*) FROM (SELECT customer_id, SUM(CASE type WHEN 'credit' THEN amount ELSE -amount END) b "
                            "FROM ledger GROUP BY customer_id) WHERE b < -0.01").fetchone()[0]
        self.assertEqual(neg, 0)

    def test_summary_text_and_csv(self):
        s = summary.build(config.today() - timedelta(days=1))
        self.assertIn("bills", s["text_en"])
        self.assertIn("பில்கள்", s["text_ta"])
        self.assertTrue(summary.csv_bytes(config.today()).startswith(b"\xef\xbb\xbf"))

    def test_expense_validation(self):
        with self.assertRaises(ValueError):
            expenses.record_expense("Rent", 0)
        expenses.record_expense("Unknown category", 10)
        self.assertEqual(expenses.recent(1).iloc[0]["category"], "Other")


class SmallUtilTests(unittest.TestCase):
    def test_inr_grouping(self):
        self.assertEqual(inr(1234567), "₹12,34,567")
        self.assertEqual(inr(950), "₹950")
        self.assertEqual(inr(1999.5), "₹1,999.50")
        self.assertEqual(inr(-250), "-₹250")

    def test_every_label_has_both_languages(self):
        for key, (en, ta) in LABELS.items():
            self.assertTrue(en.strip() and ta.strip(), key)
            self.assertEqual(en.count("{"), ta.count("{"), f"placeholder mismatch in {key}")

    def test_translate_modes(self):
        self.assertEqual(translate("nav_home", "en"), "Home")
        self.assertEqual(translate("nav_home", "ta"), "முகப்பு")
        self.assertEqual(translate("nav_home", "both"), "Home · முகப்பு")
        self.assertEqual(translate("m_bills", "en", n=3), "3 bills")


if __name__ == "__main__":
    unittest.main()
