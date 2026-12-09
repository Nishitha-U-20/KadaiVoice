import unittest

from kadaivoice.services import assistant, dashboard, inventory, udhaar
from tests.base import DBTestCase


class AssistantTests(DBTestCase):
    def say(self, text, last=None):
        return assistant.handle(text, last)

    def test_sale_is_recorded_and_replied_in_both_languages(self):
        before = dashboard.day_metrics()
        r = self.say("Ramesh-ku 2 kilo arisi 120 rupees-ku sale panninen")
        self.assertTrue(r.saved)
        self.assertIn("Recorded", r.en)
        self.assertIn("120", r.en)
        self.assertIn("பதிவு செய்தேன்", r.ta)
        self.assertIn("ரமேஷ்", r.ta)
        self.assertAlmostEqual(dashboard.day_metrics()["sales"] - before["sales"], 120)

    def test_three_rupee_chocolate(self):
        r = self.say("3 rupee chocolate 5")
        self.assertTrue(r.saved)
        self.assertEqual(r.answer["total"], 15)
        self.assertEqual(r.answer["items"][0]["qty"], 5)
        r = self.say("oru chocolate")
        self.assertTrue(r.saved)
        self.assertEqual(r.answer["total"], 3)

    def test_missing_quantity_asks_instead_of_saving(self):
        before = dashboard.day_metrics()["bills"]
        r = self.say("3 rupee chocolate")
        self.assertFalse(r.saved)
        self.assertFalse(r.ok)
        self.assertEqual(dashboard.day_metrics()["bills"], before)

    def test_udhaar_without_name_asks(self):
        r = self.say("2 kg sugar udhaar")
        self.assertFalse(r.saved)
        self.assertIn("name", r.en.lower())

    def test_accounts_question_has_figures_and_does_not_record(self):
        before = dashboard.day_metrics()["bills"]
        r = self.say("kanakku kaatu")
        self.assertEqual(r.answer["kind"], "accounts")
        self.assertIn("accounts", r.en)
        self.assertIn("கணக்கு", r.ta)
        self.assertEqual(dashboard.day_metrics()["bills"], before)
        self.assertEqual(self.say("கணக்கு காட்டு").answer["kind"], "accounts")

    def test_stock_questions(self):
        r = self.say("stock kaatu")
        self.assertEqual(r.answer["kind"], "stock_all")
        self.assertIn("ஸ்டாக்", r.ta)
        self.assertTrue(any(row["low"] for row in r.answer["rows"]))
        self.assertEqual(self.say("ஸ்டாக் காட்டு").answer["kind"], "stock_all")
        item = self.say("arisi evlo irukku")
        self.assertEqual((item.answer["kind"], item.answer["name"]), ("stock_item", "Ponni Rice"))

    def test_tanglish_stock_question_with_speech_recognition_variant(self):
        # Speech recognition may expand "evalo" into "evaluation". It must still
        # be treated as a stock question and read the live database quantity.
        expected = self.product("Ponni Rice")["stock_qty"]
        r = self.say("arisi evaluation irukku ippo")
        self.assertEqual(r.answer["kind"], "stock_item")
        self.assertEqual(r.answer["name"], "Ponni Rice")
        self.assertEqual(r.answer["qty"], expected)
        self.assertFalse(r.saved)

    def test_udhaar_questions(self):
        r = self.say("Karthik udhaar evlo")
        self.assertEqual((r.answer["kind"], r.answer["name"]), ("udhaar_customer", "Karthik"))
        self.assertEqual(self.say("udhaar kaatu").answer["kind"], "udhaar_all")

    def test_repayment_and_overpayment(self):
        meena = self.customer("Meena")["id"]
        bal = float(udhaar.balances().set_index("id").loc[meena, "balance"])
        r = self.say("Meena 100 rupees kudutthaar")
        self.assertTrue(r.saved)
        self.assertAlmostEqual(float(udhaar.balances().set_index("id").loc[meena, "balance"]), bal - 100)
        r = self.say(f"Meena {int(bal) + 5000} rupees kudutthaar")
        self.assertFalse(r.saved)

    def test_expense_then_undo_everything(self):
        m0 = dashboard.day_metrics()
        r = self.say("Rent 8000 selavu")
        self.assertTrue(r.saved)
        r = self.say("undo", r.last_action)
        self.assertIsNone(r.last_action)
        self.assertAlmostEqual(dashboard.day_metrics()["expenses"], m0["expenses"])

    def test_undo_sale_restores_stock_and_udhaar(self):
        rice0 = self.product("Ponni Rice")["stock_qty"]
        out0 = udhaar.outstanding_total()
        r = self.say("Lakshmi 3 kg arisi udhaar")
        self.assertTrue(r.saved)
        self.assertEqual(self.product("Ponni Rice")["stock_qty"], rice0 - 3)
        self.assertGreater(udhaar.outstanding_total(), out0)
        self.say("cancel", r.last_action)
        self.assertEqual(self.product("Ponni Rice")["stock_qty"], rice0)
        self.assertAlmostEqual(udhaar.outstanding_total(), out0)

    def test_undo_with_nothing_to_undo(self):
        self.assertFalse(self.say("undo").ok)

    def test_restock_adds_stock_and_can_be_undone(self):
        dal0 = self.product("Toor Dal")["stock_qty"]
        r = self.say("10 kg paruppu vandhuchu")
        self.assertEqual(r.answer["what"], "restock")
        self.assertEqual(self.product("Toor Dal")["stock_qty"], dal0 + 10)
        self.say("undo", r.last_action)
        self.assertEqual(self.product("Toor Dal")["stock_qty"], dal0)

    def test_not_enough_stock_is_refused(self):
        r = self.say("5000 kg arisi")
        self.assertFalse(r.saved)
        self.assertIn("stock", r.en.lower())

    def test_new_customer(self):
        self.say("new customer Suresh")
        self.assertIn("Suresh", [c["name"] for c in udhaar.customers()])

    def test_tamil_script_sale(self):
        r = self.say("ரமேஷ் 5 கிலோ ரைஸ் 300 ரூபாய்")
        self.assertTrue(r.saved)
        self.assertEqual(r.answer["total"], 300)

    def test_gibberish_and_empty(self):
        for text in ("blah blah", "   "):
            r = self.say(text)
            self.assertFalse(r.saved)
            self.assertFalse(r.ok)

    def test_help(self):
        self.assertEqual(self.say("help").answer["kind"], "help")

    def test_every_reply_has_both_languages(self):
        for text in ["kanakku kaatu", "stock kaatu", "Ramesh 2 kg arisi", "blah", "help", "Rent 100 selavu", "selavu evlo"]:
            r = self.say(text)
            self.assertTrue(r.en.strip() and r.ta.strip(), text)


if __name__ == "__main__":
    unittest.main()
