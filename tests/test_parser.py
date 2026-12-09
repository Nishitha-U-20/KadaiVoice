import unittest

from kadaivoice.db.connection import get_conn
from kadaivoice.nlp.lexicon import SAMPLE_COMMANDS
from kadaivoice.nlp.parser import normalize, parse_command
from kadaivoice.repositories import customers, products
from tests.base import DBTestCase


class ParserTests(DBTestCase):
    def setUp(self):
        super().setUp()
        with get_conn() as c:
            self.C, self.P = customers.list_customers(c), products.list_products(c)

    def parse(self, text):
        return parse_command(text, self.C, self.P)

    def test_headline_tanglish_sale(self):
        r = self.parse("Ramesh-ku 2 kilo arisi 120 rupees-ku sale panninen")
        self.assertEqual(r.intent, "sale")
        self.assertEqual(r.customer_name, "Ramesh")
        self.assertEqual(len(r.items), 1)
        it = r.items[0]
        self.assertEqual((it.product_name, it.qty, it.unit, it.line_total), ("Ponni Rice", 2.0, "kg", 120.0))
        self.assertEqual(r.payment_mode, "cash")
        self.assertEqual(r.errors, [])

    def test_udhaar_sale(self):
        r = self.parse("Lakshmi 1 litre ennai 150 rupees udhaar-la kuduthen")
        self.assertEqual((r.intent, r.customer_name, r.payment_mode, r.amount), ("sale", "Lakshmi", "udhaar", 150.0))

    def test_repayment_not_confused_with_sale(self):
        r = self.parse("Murugan 500 rupees kudutthaar udhaar")
        self.assertEqual((r.intent, r.customer_name, r.amount), ("repayment", "Murugan", 500.0))

    def test_two_items_use_list_price(self):
        r = self.parse("Sold 2 kg sugar and 1 packet tea powder to Kavitha")
        self.assertEqual([(i.product_name, i.qty) for i in r.items], [("Sugar", 2.0), ("Tea Powder", 1.0)])
        self.assertEqual(r.amount, 92 + 120)
        self.assertEqual(r.customer_name, "Kavitha")

    def test_expense(self):
        r = self.parse("Rent 8000 selavu")
        self.assertEqual((r.intent, r.expense_category, r.amount), ("expense", "Rent", 8000.0))

    def test_tamil_script_sale(self):
        r = self.parse("ரமேஷுக்கு 2 கிலோ அரிசி 120 ரூபாய்க்கு விற்றேன்")
        self.assertEqual((r.intent, r.customer_name, r.amount), ("sale", "Ramesh", 120.0))
        self.assertEqual((r.items[0].product_name, r.items[0].qty), ("Ponni Rice", 2.0))

    def test_tamil_script_repayment(self):
        r = self.parse("செந்தில் 300 ரூபாய் கொடுத்தார் கடன்")
        self.assertEqual((r.intent, r.customer_name, r.amount), ("repayment", "Senthil", 300.0))

    def test_all_sample_commands_parse_cleanly(self):
        for text, _kind in SAMPLE_COMMANDS:
            r = self.parse(text)
            self.assertTrue(r.ok, f"{text!r} -> {r.errors}")

    def test_longest_alias_wins(self):
        r = self.parse("3 kg idli arisi")
        self.assertEqual(r.items[0].product_name, "Idli Rice")

    def test_unit_conversion_grams_to_kg(self):
        r = self.parse("500 gram sugar")
        self.assertEqual((r.items[0].qty, r.items[0].unit), (0.5, "kg"))

    def test_tamil_fraction_word(self):
        r = self.parse("அரை கிலோ புளி")
        self.assertEqual(r.items[0].qty, 0.5)

    def test_bare_number_next_to_countable_product_is_quantity(self):
        r = self.parse("2 biscuit")
        self.assertEqual(r.items[0].qty, 2.0)

    def test_quantity_pairs_with_following_product(self):
        r = self.parse("Ramesh 2 kg arisi 1 litre ennai")
        self.assertEqual([(i.product_name, i.qty) for i in r.items], [("Ponni Rice", 2.0), ("Sunflower Oil", 1.0)])

    def test_single_total_for_many_items_is_flagged_not_split(self):
        r = self.parse("2 kg arisi 1 litre ennai 250 rupees")
        self.assertTrue(any(w.startswith("total_not_split") for w in r.warnings))

    def test_missing_quantity_is_warned_not_silent(self):
        r = self.parse("ennai")
        self.assertTrue(any(w.startswith("qty_assumed") for w in r.warnings))

    def test_udhaar_without_customer_warns(self):
        r = self.parse("2 kg sugar udhaar")
        self.assertIn("udhaar_needs_customer", r.warnings)

    def test_repayment_without_customer_is_error(self):
        r = self.parse("500 rupees paid")
        self.assertIn("no_customer", r.errors)

    def test_nonsense_is_rejected(self):
        r = self.parse("hello how are you")
        self.assertFalse(r.ok)
        self.assertEqual(r.items, [])

    def test_empty_input(self):
        self.assertIn("empty", self.parse("   ").errors)

    def test_fuzzy_customer_spelling(self):
        self.assertEqual(self.parse("Karthick 2 kg sugar").customer_name, "Karthik")

    def test_normalize_indian_number_and_glued_units(self):
        self.assertIn("1200", normalize("Rs 1,200"))
        self.assertEqual(normalize("2kg"), ["2", "kg"])


if __name__ == "__main__":
    unittest.main()
