from kadaivoice.db.connection import get_conn

SCHEMA_VERSION = 1

DDL = """
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    name_ta TEXT NOT NULL DEFAULT '',
    phone TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    name_ta TEXT NOT NULL DEFAULT '',
    aliases TEXT NOT NULL DEFAULT '',
    unit TEXT NOT NULL DEFAULT 'kg',
    price REAL NOT NULL CHECK (price >= 0),
    cost_price REAL NOT NULL DEFAULT 0 CHECK (cost_price >= 0),
    stock_qty REAL NOT NULL DEFAULT 0 CHECK (stock_qty >= 0),
    low_stock_threshold REAL NOT NULL DEFAULT 5,
    active INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER REFERENCES customers(id),
    total REAL NOT NULL CHECK (total >= 0),
    cost_total REAL NOT NULL DEFAULT 0,
    payment_mode TEXT NOT NULL CHECK (payment_mode IN ('cash','upi','udhaar')),
    source TEXT NOT NULL DEFAULT 'manual' CHECK (source IN ('command','manual','demo')),
    raw_text TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS sale_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sale_id INTEGER NOT NULL REFERENCES sales(id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products(id),
    qty REAL NOT NULL CHECK (qty > 0),
    unit_price REAL NOT NULL,
    line_total REAL NOT NULL,
    cost_total REAL NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS ledger (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    type TEXT NOT NULL CHECK (type IN ('credit','repayment')),
    amount REAL NOT NULL CHECK (amount > 0),
    sale_id INTEGER REFERENCES sales(id),
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT NOT NULL,
    amount REAL NOT NULL CHECK (amount > 0),
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_sales_created ON sales(created_at);
CREATE INDEX IF NOT EXISTS idx_expenses_created ON expenses(created_at);
CREATE INDEX IF NOT EXISTS idx_ledger_customer ON ledger(customer_id);
CREATE INDEX IF NOT EXISTS idx_items_sale ON sale_items(sale_id);
"""

DROP = """
DROP TABLE IF EXISTS sale_items; DROP TABLE IF EXISTS ledger; DROP TABLE IF EXISTS sales;
DROP TABLE IF EXISTS expenses; DROP TABLE IF EXISTS products; DROP TABLE IF EXISTS customers;
"""


def init_db(reset: bool = False) -> None:
    with get_conn() as conn:
        if reset:
            conn.executescript(DROP)
        conn.executescript(DDL)
        conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
