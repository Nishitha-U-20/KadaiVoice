"""All SQL for products. Repositories take an open connection and never commit."""


def list_products(conn, active_only: bool = True) -> list[dict]:
    sql = "SELECT * FROM products" + (" WHERE active = 1" if active_only else "") + " ORDER BY name"
    return [dict(r) for r in conn.execute(sql).fetchall()]


def get_product(conn, product_id: int) -> dict | None:
    row = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    return dict(row) if row else None


def add_product(conn, name, name_ta, aliases, unit, price, cost_price, stock_qty, low_stock_threshold) -> int:
    cur = conn.execute(
        """INSERT INTO products (name, name_ta, aliases, unit, price, cost_price, stock_qty, low_stock_threshold)
           VALUES (?,?,?,?,?,?,?,?)""",
        (name, name_ta, aliases, unit, price, cost_price, stock_qty, low_stock_threshold),
    )
    return cur.lastrowid


def adjust_stock(conn, product_id: int, delta: float) -> None:
    cur = conn.execute(
        "UPDATE products SET stock_qty = ROUND(stock_qty + ?, 3) WHERE id = ? AND stock_qty + ? >= -0.000001",
        (delta, product_id, delta),
    )
    if cur.rowcount == 0:
        raise ValueError("Not enough stock")


def update_prices(conn, product_id: int, price: float, cost_price: float) -> None:
    conn.execute("UPDATE products SET price = ?, cost_price = ? WHERE id = ?", (price, cost_price, product_id))
