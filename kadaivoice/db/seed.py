"""Realistic demo data for a Chennai kirana shop. Idempotent: only runs on an empty database.

Run manually:  python -m kadaivoice.db.seed --reset
"""
import random
import sys
from datetime import datetime, timedelta

from kadaivoice import config
from kadaivoice.db.connection import get_conn
from kadaivoice.db.schema import init_db

# name, name_ta, aliases, unit, price, cost, stock, low-stock threshold, popularity weight
PRODUCTS = [
    ("Ponni Rice", "பொன்னி அரிசி", "arisi,rice,ponni,ponni arisi,அரிசி,ரைஸ்", "kg", 62, 54, 120, 30, 10),
    ("Idli Rice", "இட்லி அரிசி", "idli arisi,idli rice,இட்லி அரிசி", "kg", 56, 49, 70, 25, 4),
    ("Toor Dal", "துவரம் பருப்பு", "paruppu,dal,thuvaram paruppu,toor dal,பருப்பு", "kg", 165, 148, 11, 15, 6),
    ("Sugar", "சர்க்கரை", "sugar,sakkarai,chakkarai,சர்க்கரை,சுகர்", "kg", 46, 41, 60, 20, 8),
    ("Salt", "உப்பு", "salt,uppu,உப்பு,சால்ட்", "kg", 22, 18, 40, 10, 4),
    ("Wheat Flour", "கோதுமை மாவு", "atta,wheat,maavu,wheat flour,கோதுமை", "kg", 48, 42, 35, 15, 4),
    ("Sunflower Oil", "சூரியகாந்தி எண்ணெய்", "oil,ennai,ennei,sunflower oil,எண்ணெய்,ஆயில்", "litre", 148, 134, 24, 10, 7),
    ("Gingelly Oil", "நல்லெண்ணெய்", "nallennai,gingelly,sesame oil,நல்லெண்ணெய்", "litre", 420, 385, 6, 8, 2),
    ("Tea Powder", "தேயிலைத் தூள்", "tea,tea powder,tea thool,டீ தூள்", "packet", 120, 104, 14, 10, 5),
    ("Aavin Milk", "ஆவின் பால்", "milk,paal,aavin,பால்,மில்க்", "packet", 27, 25, 30, 20, 12),
    ("Onion", "வெங்காயம்", "onion,vengayam,வெங்காயம்,ஆனியன்", "kg", 40, 32, 45, 15, 7),
    ("Tomato", "தக்காளி", "tomato,thakkali,தக்காளி,டொமாட்டோ", "kg", 30, 24, 9, 10, 7),
    ("Coconut", "தேங்காய்", "coconut,thengai,தேங்காய்", "piece", 28, 22, 5, 12, 6),
    ("Tamarind", "புளி", "tamarind,puli,புளி", "kg", 210, 185, 12, 5, 2),
    ("Bath Soap", "குளியல் சோப்பு", "soap,soappu,bath soap,சோப்பு", "piece", 38, 33, 50, 15, 3),
    ("Biscuit", "பிஸ்கட்", "biscuit,biscuits,பிஸ்கட்", "packet", 10, 8, 120, 30, 9),
    ("Chocolate 3 rupee", "சாக்லேட் 3 ரூபாய்", "3 rupee chocolate,3 rupees chocolate,3 rs chocolate,chocolate,choco,"
     "3 ரூபாய் சாக்லேட்,3 ரூபாய் சாக்லெட்,சாக்லேட்,சாக்லெட்", "piece", 3, 2.4, 200, 50, 6),
    ("Chocolate 5 rupee", "சாக்லேட் 5 ரூபாய்", "5 rupee chocolate,5 rupees chocolate,5 rs chocolate,"
     "5 ரூபாய் சாக்லேட்,5 ரூபாய் சாக்லெட்", "piece", 5, 4.1, 150, 40, 4),
]

# name, name_ta, phone (demo numbers, not real people)
CUSTOMERS = [
    ("Ramesh", "ரமேஷ்", "9840010001"), ("Lakshmi", "லட்சுமி", "9840010002"),
    ("Murugan", "முருகன்", "9840010003"), ("Kavitha", "கவிதா", "9840010004"),
    ("Selvam", "செல்வம்", "9840010005"), ("Meena", "மீனா", "9840010006"),
    ("Karthik", "கார்த்திக்", "9840010007"), ("Priya", "பிரியா", "9840010008"),
    ("Senthil", "செந்தில்", "9840010009"), ("Fatima", "பாத்திமா", "9840010010"),
]

QTY_CHOICES = {"kg": [0.5, 1, 1, 1.5, 2, 2, 3, 5], "litre": [0.5, 1, 1, 2], "packet": [1, 2, 2, 3, 5], "piece": [1, 2, 3, 4]}
F = "%Y-%m-%d %H:%M:%S"


def seed_demo(conn, days: int = 30, rng_seed: int = 42) -> None:
    rng = random.Random(rng_seed)
    now = config.now()
    today = now.date()
    created = (now - timedelta(days=days + 15)).strftime(F)
    cust_ids = [conn.execute("INSERT INTO customers (name, name_ta, phone, created_at) VALUES (?,?,?,?)",
                             (n, ta, ph, created)).lastrowid for n, ta, ph in CUSTOMERS]
    prods = []
    for name, ta, al, unit, price, cost, stock, thr, w in PRODUCTS:
        pid = conn.execute(
            "INSERT INTO products (name, name_ta, aliases, unit, price, cost_price, stock_qty, low_stock_threshold) "
            "VALUES (?,?,?,?,?,?,?,?)", (name, ta, al, unit, price, cost, stock, thr)).lastrowid
        prods.append({"id": pid, "unit": unit, "price": price, "cost": cost, "w": w})
    weights = [p["w"] for p in prods]
    balance = {c: 0.0 for c in cust_ids}

    def at(day, lo, hi):
        minute = rng.randint(lo, hi)
        return datetime.combine(day, datetime.min.time()) + timedelta(minutes=minute, seconds=rng.randint(0, 59))

    for offset in range(days - 1, -1, -1):
        day = today - timedelta(days=offset)
        n = rng.randint(24, 36) + (8 if day.weekday() >= 5 else 0)
        cur = now.hour * 60 + now.minute
        lo, hi = 390, 1290
        if offset == 0:
            hi = max(cur, 1)
            lo = min(lo, hi)
            n = max(4, round(n * min(1, cur / 1290)))
        for ts in sorted(at(day, lo, hi) for _ in range(n)):
            cust = rng.choice(cust_ids) if rng.random() < 0.45 else None
            basket = {}
            for p in rng.choices(prods, weights, k=rng.choice([1, 1, 2, 2, 3])):
                basket[p["id"]] = p
            lines = []
            for p in basket.values():
                qty = rng.choice(QTY_CHOICES[p["unit"]])
                lines.append((p, qty, round(qty * p["price"], 2), round(qty * p["cost"], 2)))
            total = round(sum(l[2] for l in lines), 2)
            cogs = round(sum(l[3] for l in lines), 2)
            if cust:
                mode = "udhaar" if rng.random() < 0.5 else rng.choice(["cash", "upi"])
            else:
                mode = "cash" if rng.random() < 0.7 else "upi"
            sid = conn.execute(
                "INSERT INTO sales (customer_id, total, cost_total, payment_mode, source, raw_text, created_at) "
                "VALUES (?,?,?,?,?,?,?)", (cust, total, cogs, mode, "demo", "", ts.strftime(F))).lastrowid
            for p, qty, lt, lc in lines:
                conn.execute("INSERT INTO sale_items (sale_id, product_id, qty, unit_price, line_total, cost_total) "
                             "VALUES (?,?,?,?,?,?)", (sid, p["id"], qty, p["price"], lt, lc))
            if mode == "udhaar":
                conn.execute("INSERT INTO ledger (customer_id, type, amount, sale_id, note, created_at) "
                             "VALUES (?,?,?,?,?,?)", (cust, "credit", total, sid, "Sale on udhaar", ts.strftime(F)))
                balance[cust] += total
        # repayments (never more than what is owed)
        for c in cust_ids:
            if balance[c] >= 300 and rng.random() < 0.3:
                amt = float(min(balance[c], rng.choice([200, 300, 500, 1000, balance[c]])))
                ts = at(day, lo, hi)
                conn.execute("INSERT INTO ledger (customer_id, type, amount, note, created_at) VALUES (?,?,?,?,?)",
                             (c, "repayment", round(amt, 2), "Payment received", ts.strftime(F)))
                balance[c] = round(balance[c] - amt, 2)
        # expenses
        exp = []
        if rng.random() < 0.7:
            exp.append(("Transport", rng.choice([60, 80, 120, 150]), "Auto for stock"))
        if rng.random() < 0.5:
            exp.append(("Tea & snacks", rng.choice([30, 40, 60]), "Tea for staff"))
        if rng.random() < 0.3:
            exp.append(("Packaging", rng.choice([100, 150, 200]), "Covers and bags"))
        if offset == days - 3:
            exp.append(("Rent", 8000, "Shop rent"))
        if offset == 14:
            exp.append(("Electricity", 1840, "EB bill"))
        if offset == 5:
            exp.append(("Salary", 6000, "Helper salary"))
        for cat, amt, note in exp:
            conn.execute("INSERT INTO expenses (category, amount, note, created_at) VALUES (?,?,?,?)",
                         (cat, amt, note, at(day, lo, hi).strftime(F)))
    # Final shelf stock (deliberately includes a few low-stock items for the demo).
    for (name, *_rest) in PRODUCTS:
        conn.execute("UPDATE products SET stock_qty = ? WHERE name = ?", (_rest[5], name))


def seed_if_empty() -> bool:
    with get_conn() as conn:
        empty = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0
        if empty:
            seed_demo(conn)
    return empty


def bootstrap() -> None:
    """Create tables and (optionally) demo data. Safe to call on every app start."""
    init_db(reset=config.RESET_DEMO)
    if config.SEED_DEMO:
        seed_if_empty()


if __name__ == "__main__":
    init_db(reset="--reset" in sys.argv)
    print("Seeded demo data." if seed_if_empty() else "Database already has data; use --reset to rebuild.")
