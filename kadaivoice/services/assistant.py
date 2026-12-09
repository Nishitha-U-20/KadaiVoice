"""The hands-free assistant: take what the shopkeeper said, record or answer it, and write the spoken reply.

No Streamlit here. handle() returns a Result with:
  ta / en   the sentence to speak and show, in Tamil and in English
  answer    structured data for the screen card (shown only when something was recorded or asked)
  last_action  what 'undo' would reverse (kept between turns by the caller)
"""
from __future__ import annotations

from dataclasses import dataclass, field

from kadaivoice import config
from kadaivoice.i18n.labels import LABELS
from kadaivoice.nlp.router import Intent, interpret
from kadaivoice.services import billing, dashboard, expenses, inventory, udhaar
from kadaivoice.services import undo as undo_service

# Problems that stop an automatic save: we ask instead of guessing.
BLOCKING = ("qty_assumed", "unit_mismatch", "total_not_split", "udhaar_needs_customer", "more_than_one_customer")


@dataclass
class Result:
    heard: str
    ta: str
    en: str
    answer: dict | None = None
    last_action: dict | None = None
    saved: bool = False
    ok: bool = True


def _n(x: float) -> str:
    x = float(x)
    return f"{x:g}" if abs(x - round(x)) > 0.004 else str(int(round(x)))


def _money(x: float) -> str:
    """Whole rupees: easier to hear and to read aloud."""
    return str(int(round(float(x))))


def _unit(u: str, lang: str) -> str:
    return LABELS[f"unit_{u}"][1 if lang == "ta" else 0] if f"unit_{u}" in LABELS else u


def _pname(p: dict, lang: str) -> str:
    return (p.get("name_ta") or p["name"]) if lang == "ta" else p["name"]


def _cname(c: dict, lang: str) -> str:
    return (c.get("name_ta") or c["name"]) if lang == "ta" else c["name"]


def _item_phrase(it, product: dict, lang: str) -> str:
    if it.unit == "piece":
        return f"{_n(it.qty)} {_pname(product, lang)}"
    return f"{_n(it.qty)} {_unit(it.unit, lang)} {_pname(product, lang)}"


def _say(heard, ta, en, answer=None, last=None, ok=True, saved=False) -> Result:
    return Result(heard, ta, en, answer, last, saved, ok)


def _ask(heard, ta, en, last) -> Result:
    return _say(heard, ta, en, {"kind": "message", "ta": ta, "en": en}, last, ok=False)


def handle(text: str, last_action: dict | None = None) -> Result:
    text = (text or "").strip()
    customers = udhaar.customers()
    products = inventory.products_df().to_dict("records")
    by_pid = {p["id"]: p for p in products}
    by_cid = {c["id"]: c for c in customers}
    intent = interpret(text, customers, products)
    kind = intent.kind

    if kind == "unknown":
        return _ask(text, "புரியவில்லை. மீண்டும் சொல்லுங்கள்.", "Sorry, I did not understand. Please say it again.", last_action)
    if kind == "help":
        ta = "நீங்கள் இப்படி சொல்லலாம்: ரமேஷ் 5 கிலோ அரிசி 300 ரூபாய். கணக்கு காட்டு. ஸ்டாக் காட்டு. கார்த்திக் கடன் எவ்வளவு."
        en = "You can say: Ramesh 5 kg rice 300 rupees. Show accounts. Show stock. How much does Karthik owe."
        return _say(text, ta, en, {"kind": "help"}, last_action)
    if kind == "undo":
        return undo_last(last_action, text)
    if kind == "add_customer":
        return _add_customer(text, intent, last_action)
    if kind == "query":
        return _query(text, intent, by_pid, by_cid, last_action)
    return _record(text, intent, by_pid, by_cid, last_action)


# ------------------------------------------------------------------ undo
def undo_last(last_action: dict | None, heard: str = "") -> Result:
    if not last_action:
        return _ask(heard, "ரத்து செய்ய எதுவும் இல்லை.", "There is nothing to undo.", None)
    try:
        undo_service.undo(last_action)
    except ValueError:
        return _ask(heard, "இதை ரத்து செய்ய முடியவில்லை.", "I could not undo that.", None)
    return _say(heard, "ரத்து செய்துவிட்டேன்.", "Done, I have undone it.",
                {"kind": "message", "ta": "ரத்து செய்யப்பட்டது.", "en": "Undone."}, None)


# ------------------------------------------------------------------ customers
def _add_customer(text, intent, last_action) -> Result:
    try:
        udhaar.add_customer(intent.name, intent.name if not intent.name.isascii() else "")
    except ValueError:
        return _ask(text, "பெயர் புரியவில்லை.", "I did not catch the name.", last_action)
    return _say(text, f"புதிய வாடிக்கையாளர் {intent.name} சேர்த்தேன்.", f"Added new customer {intent.name}.",
                {"kind": "message", "ta": f"வாடிக்கையாளர் சேர்க்கப்பட்டார்: {intent.name}",
                 "en": f"Customer added: {intent.name}"}, last_action)


# ------------------------------------------------------------------ recording
def _record(text, intent: Intent, by_pid, by_cid, last_action) -> Result:
    cmd = intent.parsed
    blocking = [w for w in cmd.warnings if w.split(":")[0] in BLOCKING]

    if intent.kind in ("record_sale", "restock"):
        if "no_product" in cmd.errors or not cmd.items:
            return _ask(text, "எந்த பொருள் என்று புரியவில்லை. மீண்டும் சொல்லுங்கள்.",
                        "I could not find the product. Please say it again.", last_action)
        for w in blocking:
            name, _, rest = w.partition(":")
            first = rest.split(":")[0] if rest else ""
            if name == "qty_assumed":
                return _ask(text, f"{first} எவ்வளவு? அளவு சொல்லுங்கள்.", f"How much {first}? Please say the quantity.", last_action)
            if name == "udhaar_needs_customer":
                return _ask(text, "யாருக்கு கடன்? பெயர் சொல்லுங்கள்.", "Udhaar for whom? Please say the name.", last_action)
            if name == "more_than_one_customer":
                return _ask(text, f"பல பேர் பொருந்துகிறார்கள்: {rest}. முழு பெயர் சொல்லுங்கள்.",
                            f"More than one customer matches: {rest}. Please say the full name.", last_action)
            if name == "total_not_split":
                return _ask(text, "ஒவ்வொரு பொருளுக்கும் தொகையை தனியாக சொல்லுங்கள்.",
                            "Please say the amount for each item separately.", last_action)
            return _ask(text, "அளவை சரியாக சொல்லுங்கள்.", "Please say the quantity clearly.", last_action)
        return _restock(text, cmd, by_pid, last_action) if intent.kind == "restock" else _sale(text, cmd, by_pid, by_cid, last_action)

    if intent.kind == "repayment":
        if "no_customer" in cmd.errors:
            return _ask(text, "யார் பணம் கொடுத்தார்? பெயர் சொல்லுங்கள்.", "Who paid? Please say the name.", last_action)
        if "no_amount" in cmd.errors:
            return _ask(text, "எவ்வளவு தொகை? சொல்லுங்கள்.", "How much? Please say the amount.", last_action)
        cust = by_cid[cmd.customer_id]
        try:
            entry = udhaar.record_repayment(cust["id"], cmd.amount, note=f"Voice: {text}"[:200])
        except ValueError:
            bal = _balance(cust["id"])
            return _ask(text, f"{_cname(cust, 'ta')} பாக்கி {_money(bal)} ரூபாய் மட்டுமே.",
                        f"{_cname(cust, 'en')} owes only {_money(bal)} rupees.", last_action)
        left = _balance(cust["id"])
        ta = f"{_cname(cust, 'ta')}, {_money(cmd.amount)} ரூபாய் வசூல் பதிவு செய்தேன். மீதம் {_money(left)} ரூபாய்."
        en = f"Recorded {_money(cmd.amount)} rupees from {_cname(cust, 'en')}. Balance left {_money(left)} rupees."
        ans = {"kind": "recorded", "what": "repayment", "customer": cust["name"], "customer_ta": cust.get("name_ta", ""),
               "amount": cmd.amount, "balance": left}
        return _say(text, ta, en, ans, {"type": "repayment", "id": entry}, saved=True)

    if intent.kind == "expense":
        if "no_amount" in cmd.errors:
            return _ask(text, "எவ்வளவு செலவு? தொகை சொல்லுங்கள்.", "How much was the expense? Please say the amount.", last_action)
        eid = expenses.record_expense(cmd.expense_category, cmd.amount, text[:120])
        cat_ta = LABELS.get(f"cat_{cmd.expense_category}", (cmd.expense_category,) * 2)[1]
        ta = f"செலவு பதிவு செய்தேன். {cat_ta}, {_money(cmd.amount)} ரூபாய்."
        en = f"Recorded expense. {cmd.expense_category}, {_money(cmd.amount)} rupees."
        ans = {"kind": "recorded", "what": "expense", "category": cmd.expense_category, "amount": cmd.amount}
        return _say(text, ta, en, ans, {"type": "expense", "id": eid}, saved=True)

    return _ask(text, "புரியவில்லை. மீண்டும் சொல்லுங்கள்.", "Sorry, I did not understand. Please say it again.", last_action)


def _balance(customer_id: int) -> float:
    df = udhaar.balances()
    return float(df.loc[df["id"] == customer_id, "balance"].iloc[0])


def _sale(text, cmd, by_pid, by_cid, last_action) -> Result:
    need: dict[int, float] = {}
    for it in cmd.items:
        need[it.product_id] = need.get(it.product_id, 0) + it.qty
    for pid, qty in need.items():
        p = by_pid[pid]
        if qty > p["stock_qty"] + 1e-9:
            return _ask(text, f"{_pname(p, 'ta')} ஸ்டாக் போதாது. {_n(p['stock_qty'])} {_unit(p['unit'], 'ta')} மட்டுமே இருக்கு.",
                        f"Not enough {p['name']}. Only {_n(p['stock_qty'])} {_unit(p['unit'], 'en')} in stock.", last_action)
    cust = by_cid.get(cmd.customer_id)
    try:
        sid = billing.record_sale(cmd.customer_id, [{"product_id": i.product_id, "qty": i.qty, "line_total": i.line_total}
                                                    for i in cmd.items], cmd.payment_mode, source="command", raw_text=text)
    except ValueError as exc:
        return _ask(text, "சேமிக்க முடியவில்லை.", f"Could not save: {exc}", last_action)
    ta_items = ", ".join(_item_phrase(i, by_pid[i.product_id], "ta") for i in cmd.items)
    en_items = ", ".join(_item_phrase(i, by_pid[i.product_id], "en") for i in cmd.items)
    who_ta = f"{_cname(cust, 'ta')}, " if cust else ""
    who_en = f" for {_cname(cust, 'en')}" if cust else ""
    mode_ta = {"cash": "", "upi": " UPI மூலம்.", "udhaar": " கடனில் எழுதினேன்."}[cmd.payment_mode]
    mode_en = {"cash": "", "upi": " Paid by UPI.", "udhaar": " Written on udhaar."}[cmd.payment_mode]
    ta = f"பதிவு செய்தேன். {who_ta}{ta_items}, {_money(cmd.amount)} ரூபாய்.{mode_ta}"
    en = f"Recorded. {en_items}{who_en}, {_money(cmd.amount)} rupees.{mode_en}"
    ans = {"kind": "recorded", "what": "sale", "customer": cust["name"] if cust else "",
           "customer_ta": cust.get("name_ta", "") if cust else "", "mode": cmd.payment_mode, "total": cmd.amount,
           "items": [{"name": by_pid[i.product_id]["name"], "name_ta": by_pid[i.product_id].get("name_ta", ""),
                      "qty": i.qty, "unit": i.unit, "amount": i.line_total} for i in cmd.items]}
    return _say(text, ta, en, ans, {"type": "sale", "id": sid}, saved=True)


def _restock(text, cmd, by_pid, last_action) -> Result:
    done = []
    for it in cmd.items:
        inventory.restock(it.product_id, it.qty)
        done.append({"product_id": it.product_id, "qty": it.qty})
    ta_items = ", ".join(_item_phrase(i, by_pid[i.product_id], "ta") for i in cmd.items)
    en_items = ", ".join(_item_phrase(i, by_pid[i.product_id], "en") for i in cmd.items)
    ans = {"kind": "recorded", "what": "restock",
           "items": [{"name": by_pid[i.product_id]["name"], "name_ta": by_pid[i.product_id].get("name_ta", ""),
                      "qty": i.qty, "unit": i.unit, "amount": None} for i in cmd.items]}
    return _say(text, f"சரக்கு சேர்த்தேன்: {ta_items}.", f"Stock added: {en_items}.", ans,
                {"type": "restock", "items": done}, saved=True)


# ------------------------------------------------------------------ questions
def _query(text, intent: Intent, by_pid, by_cid, last_action) -> Result:
    q = intent.query
    if q == "accounts":
        m = dashboard.day_metrics()
        ta = (f"இது உங்களுடைய இன்றைய கணக்கு. விற்பனை {_money(m['sales'])} ரூபாய். செலவு {_money(m['expenses'])} ரூபாய். "
              f"லாபம் {_money(m['profit'])} ரூபாய். வர வேண்டிய கடன் {_money(m['outstanding'])} ரூபாய்.")
        en = (f"Here are today's accounts. Sales {_money(m['sales'])} rupees. Expenses {_money(m['expenses'])} rupees. "
              f"Profit {_money(m['profit'])} rupees. Udhaar to collect {_money(m['outstanding'])} rupees.")
        return _say(text, ta, en, {"kind": "accounts", "m": {k: v for k, v in m.items() if k != "day"}}, last_action)

    if q == "stock_all":
        df = inventory.products_df().sort_values(["low", "name"], ascending=[False, True])
        low = df[df["low"]]
        rows = [{"name": r.name, "name_ta": r.name_ta, "qty": r.stock_qty, "unit": r.unit, "low": bool(r.low)}
                for r in df.itertuples()]
        if low.empty:
            ta_low, en_low = "எல்லாம் போதுமான அளவு இருக்கு.", "Everything is well stocked."
        else:
            names_ta = ", ".join(_pname(p, "ta") for p in low.to_dict("records")[:5])
            names_en = ", ".join(low["name"].head(5))
            ta_low = f"{len(low)} பொருட்கள் குறைவாக உள்ளன: {names_ta}."
            en_low = f"{len(low)} items are low: {names_en}."
        return _say(text, f"இதுதான் இப்போது இருக்கிற ஸ்டாக். மொத்தம் {len(df)} பொருட்கள். {ta_low}",
                    f"This is your stock now. {len(df)} items in total. {en_low}",
                    {"kind": "stock_all", "rows": rows}, last_action)

    if q == "stock_item":
        p = by_pid[intent.product_id]
        low = p["stock_qty"] <= p["low_stock_threshold"]
        ta = f"{_pname(p, 'ta')} {_n(p['stock_qty'])} {_unit(p['unit'], 'ta')} இருக்கு." + (" குறைவாக உள்ளது." if low else "")
        en = f"{p['name']}: {_n(p['stock_qty'])} {_unit(p['unit'], 'en')} in stock." + (" That is low." if low else "")
        return _say(text, ta, en, {"kind": "stock_item", "name": p["name"], "name_ta": p.get("name_ta", ""),
                                   "qty": p["stock_qty"], "unit": p["unit"], "low": low,
                                   "alert_at": p["low_stock_threshold"], "price": p["price"]}, last_action)

    if q == "udhaar_customer":
        c = by_cid[intent.customer_id]
        bal = _balance(c["id"])
        hist = udhaar.ledger_for(c["id"]).head(6)
        rows = [{"when": r.created_at[:16], "type": r.type, "amount": r.amount} for r in hist.itertuples()]
        ta = f"{_cname(c, 'ta')} பாக்கி {_money(bal)} ரூபாய்." if bal > 0 else f"{_cname(c, 'ta')} பாக்கி எதுவும் இல்லை."
        en = f"{_cname(c, 'en')} owes {_money(bal)} rupees." if bal > 0 else f"{_cname(c, 'en')} owes nothing."
        return _say(text, ta, en, {"kind": "udhaar_customer", "name": c["name"], "name_ta": c.get("name_ta", ""),
                                   "balance": bal, "rows": rows}, last_action)

    if q == "udhaar_all":
        df = udhaar.balances()
        df = df[df["balance"] > 0]
        rows = [{"name": r.name, "name_ta": r.name_ta, "balance": r.balance} for r in df.itertuples()]
        if not rows:
            return _say(text, "யாரிடமும் பாக்கி இல்லை.", "Nobody owes anything.", {"kind": "udhaar_all", "rows": []}, last_action)
        top = rows[:3]
        ta = (f"வர வேண்டிய மொத்த கடன் {_money(df['balance'].sum())} ரூபாய். அதிகம்: "
              + ", ".join(f"{(r['name_ta'] or r['name'])} {_money(r['balance'])}" for r in top) + ".")
        en = (f"Total udhaar to collect is {_money(df['balance'].sum())} rupees. Highest: "
              + ", ".join(f"{r['name']} {_money(r['balance'])}" for r in top) + ".")
        return _say(text, ta, en, {"kind": "udhaar_all", "rows": rows}, last_action)

    if q == "expenses":
        df = dashboard.expenses_of_day()
        total = float(df["amount"].sum()) if not df.empty else 0.0
        rows = [{"category": r.category, "amount": r.amount, "note": r.note} for r in df.itertuples()]
        ta = f"இன்றைய செலவு {_money(total)} ரூபாய்." if rows else "இன்று செலவு எதுவும் இல்லை."
        en = f"Today's expenses are {_money(total)} rupees." if rows else "No expenses today."
        return _say(text, ta, en, {"kind": "expenses", "rows": rows, "total": total}, last_action)

    return _ask(text, "புரியவில்லை. மீண்டும் சொல்லுங்கள்.", "Sorry, I did not understand. Please say it again.", last_action)
