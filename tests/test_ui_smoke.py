"""UI smoke tests.

* With real Streamlit installed: runs app.py through streamlit.testing.v1.AppTest and visits every page.
* Without it: renders every page against a lightweight stub, which catches NameErrors, bad keys and
  logic errors in the page code (it cannot judge visual layout).
"""
import importlib.util
import sys
import unittest
from unittest.mock import MagicMock

from tests.base import DBTestCase

REAL_STREAMLIT = importlib.util.find_spec("streamlit") is not None
PAGES = ["home", "udhaar", "stock", "expenses", "summary", "manual"]


@unittest.skipUnless(REAL_STREAMLIT, "streamlit not installed")
class AppTestSmoke(DBTestCase):
    def test_every_page_renders(self):
        from streamlit.testing.v1 import AppTest
        at = AppTest.from_file("app.py", default_timeout=60).run()
        self.assertFalse(at.exception, at.exception)
        for page in PAGES:
            at.session_state["nav"] = page
            at.run()
            self.assertFalse(at.exception, f"{page}: {at.exception}")


def _install_stub():
    class SS(dict):
        __getattr__ = dict.get

        def __setattr__(self, k, v):
            self[k] = v

    class Col:
        def __init__(self, st): self._st = st
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def __getattr__(self, name): return getattr(self._st, name)

    st = MagicMock(name="streamlit")
    st.session_state = SS(lang="both", nav="home")
    st.columns.side_effect = lambda spec, **kw: [Col(st) for _ in range(spec if isinstance(spec, int) else len(spec))]
    st.selectbox.side_effect = lambda label, options, index=0, **kw: list(options)[index] if len(list(options)) else None
    st.radio.side_effect = lambda label, options, index=0, **kw: list(options)[index]
    st.number_input.side_effect = lambda label, value=0.0, **kw: value
    st.text_input.side_effect = lambda label, value="", **kw: value
    st.text_area.side_effect = lambda label, value="", **kw: st.session_state.get(kw.get("key"), value)
    st.date_input.side_effect = lambda label, value=None, **kw: value
    st.toggle.return_value = False
    st.button.return_value = False
    st.form_submit_button.return_value = False
    st.container.side_effect = lambda **kw: Col(st)
    st.expander.side_effect = lambda *a, **kw: Col(st)
    st.form.side_effect = lambda *a, **kw: Col(st)
    comp = MagicMock()
    comp.declare_component.return_value = lambda **kw: None  # the mic returns nothing in tests
    pkg = MagicMock(v1=comp)
    st.components = pkg
    mod = {"streamlit": st, "streamlit.components": pkg, "streamlit.components.v1": comp, "altair": MagicMock()}
    return st, mod


@unittest.skipIf(REAL_STREAMLIT, "real streamlit present; AppTest covers this")
class StubSmoke(DBTestCase):
    def setUp(self):
        super().setUp()
        self.st, mods = _install_stub()
        self._saved = {k: sys.modules.get(k) for k in mods}
        sys.modules.update(mods)
        for name in [m for m in sys.modules if m.startswith("kadaivoice.ui") or m.startswith("kadaivoice.voice")]:
            del sys.modules[name]

    def tearDown(self):
        for k, v in self._saved.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v
        for name in [m for m in sys.modules if m.startswith("kadaivoice.ui") or m.startswith("kadaivoice.voice")]:
            del sys.modules[name]
        super().tearDown()

    def render(self, module):
        mod = __import__(f"kadaivoice.ui.pages.{module}", fromlist=["render"])
        mod.render()

    def test_all_pages_render(self):
        for page in ["home", "voice_sale", "customers", "inventory", "expenses", "summary"]:
            for lang in ("both", "en", "ta"):
                self.st.session_state["lang"] = lang
                self.render(page)

    def test_confirmation_cards_for_each_intent(self):
        from kadaivoice.db.connection import get_conn
        from kadaivoice.nlp.parser import parse_command
        from kadaivoice.repositories import customers, products
        with get_conn() as c:
            C, P = customers.list_customers(c), products.list_products(c)
        for text in ["Ramesh-ku 2 kilo arisi 120 rupees-ku sale panninen", "Murugan 500 rupees kudutthaar udhaar",
                     "Rent 8000 selavu", "hello how are you", "2 kg arisi 1 litre ennai 250 rupees"]:
            self.st.session_state["parsed"] = parse_command(text, C, P)
            self.st.session_state["parse_id"] = self.st.session_state.get("parse_id", 0) + 1
            self.render("voice_sale")

    def test_home_shows_every_kind_of_answer_card(self):
        from kadaivoice.services import assistant
        last = None
        for text in ["Ramesh 2 kg arisi 120 rupees", "Murugan 100 rupees paid", "Rent 500 selavu", "2 kg arisi vandhuchu",
                     "kanakku kaatu", "stock kaatu", "arisi evlo irukku", "Karthik udhaar evlo", "udhaar kaatu",
                     "selavu evlo", "help", "blah blah", "undo"]:
            res = assistant.handle(text, last)
            last = res.last_action
            self.st.session_state["result"] = res
            for lang in ("both", "en", "ta"):
                self.st.session_state["lang"] = lang
                self.render("home")

    def test_home_processes_a_heard_sentence(self):
        import sys
        from kadaivoice.services import dashboard
        before = dashboard.day_metrics()["sales"]
        self.st.session_state["lang"] = "en"
        listener_mod = __import__("kadaivoice.ui.pages.home", fromlist=["x"])
        listener_mod.listener = lambda reply, speak: {"id": 111, "text": "Ramesh 2 kg arisi 120 rupees"}
        self.st.rerun.side_effect = RuntimeError("rerun")  # real Streamlit raises to restart the script
        with self.assertRaises(RuntimeError):
            listener_mod.render()
        self.assertAlmostEqual(dashboard.day_metrics()["sales"] - before, 120)
        reply = self.st.session_state["reply"]
        self.assertEqual(reply["for_id"], 111)
        self.assertIn("Recorded", reply["en"])
        self.assertIn("பதிவு", reply["ta"])
        self.st.rerun.side_effect = None
        listener_mod.render()  # same sentence id again: must NOT record twice
        self.assertAlmostEqual(dashboard.day_metrics()["sales"] - before, 120)

    def test_save_callbacks_write_to_db(self):
        from kadaivoice.services import dashboard
        before = dashboard.day_metrics()
        vs = __import__("kadaivoice.ui.pages.voice_sale", fromlist=["x"])
        rice = self.product("Ponni Rice")["id"]
        ss = self.st.session_state
        ss.update({"c_1": None, "m_1": "cash", "p_1_0": rice, "q_1_0": 2.0, "a_1_0": 120.0, "cmd_text": "x"})
        vs._save_sale(1, 1, "test command")
        self.assertEqual(ss["flash"][0], "ok")
        self.assertAlmostEqual(dashboard.day_metrics()["sales"] - before["sales"], 120)
        ss.update({"k_2": "Rent", "a_2": 500.0, "n_2": "rent"})
        vs._save_expense(2, "rent")
        self.assertAlmostEqual(dashboard.day_metrics()["expenses"] - before["expenses"], 500)
        ss.update({"c_3": self.customer("Meena")["id"], "a_3": 99999.0})
        vs._save_repay(3, "too much")
        self.assertEqual(ss["flash"][0], "err")  # more than the balance is refused


if __name__ == "__main__":
    unittest.main()
