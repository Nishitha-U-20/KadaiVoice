def list_customers(conn) -> list[dict]:
    return [dict(r) for r in conn.execute("SELECT * FROM customers ORDER BY name").fetchall()]


def get_customer(conn, customer_id: int) -> dict | None:
    row = conn.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone()
    return dict(row) if row else None


def add_customer(conn, name: str, name_ta: str, phone: str, created_at: str) -> int:
    cur = conn.execute(
        "INSERT INTO customers (name, name_ta, phone, created_at) VALUES (?,?,?,?)",
        (name, name_ta, phone, created_at),
    )
    return cur.lastrowid
