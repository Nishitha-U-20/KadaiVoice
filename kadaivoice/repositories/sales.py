import pandas as pd


def insert_sale(conn, customer_id, total, cost_total, payment_mode, source, raw_text, created_at) -> int:
    cur = conn.execute(
        """INSERT INTO sales (customer_id, total, cost_total, payment_mode, source, raw_text, created_at)
           VALUES (?,?,?,?,?,?,?)""",
        (customer_id, total, cost_total, payment_mode, source, raw_text, created_at),
    )
    return cur.lastrowid


def insert_item(conn, sale_id, product_id, qty, unit_price, line_total, cost_total) -> None:
    conn.execute(
        "INSERT INTO sale_items (sale_id, product_id, qty, unit_price, line_total, cost_total) VALUES (?,?,?,?,?,?)",
        (sale_id, product_id, qty, unit_price, line_total, cost_total),
    )


def totals_between(conn, start: str, end: str) -> dict:
    row = conn.execute(
        "SELECT COUNT(*) AS bills, COALESCE(SUM(total),0) AS sales, COALESCE(SUM(cost_total),0) AS cogs "
        "FROM sales WHERE created_at >= ? AND created_at < ?",
        (start, end),
    ).fetchone()
    modes = {r["payment_mode"]: r["s"] for r in conn.execute(
        "SELECT payment_mode, SUM(total) AS s FROM sales WHERE created_at >= ? AND created_at < ? GROUP BY payment_mode",
        (start, end),
    ).fetchall()}
    return {
        "bills": row["bills"], "sales": round(row["sales"], 2), "cogs": round(row["cogs"], 2),
        "cash": round(modes.get("cash", 0), 2), "upi": round(modes.get("upi", 0), 2),
        "udhaar": round(modes.get("udhaar", 0), 2),
    }


def daily_series(conn, start: str, end: str) -> pd.DataFrame:
    return pd.read_sql_query(
        "SELECT date(created_at) AS day, SUM(total) AS sales, SUM(cost_total) AS cogs "
        "FROM sales WHERE created_at >= ? AND created_at < ? GROUP BY day",
        conn, params=(start, end),
    )


def expense_daily_series(conn, start: str, end: str) -> pd.DataFrame:
    return pd.read_sql_query(
        "SELECT date(created_at) AS day, SUM(amount) AS expenses FROM expenses "
        "WHERE created_at >= ? AND created_at < ? GROUP BY day",
        conn, params=(start, end),
    )


def top_items(conn, start: str, end: str, limit: int = 5) -> pd.DataFrame:
    return pd.read_sql_query(
        """SELECT p.name, p.name_ta, p.unit, ROUND(SUM(i.qty), 2) AS qty, ROUND(SUM(i.line_total), 2) AS revenue
           FROM sale_items i JOIN sales s ON s.id = i.sale_id JOIN products p ON p.id = i.product_id
           WHERE s.created_at >= ? AND s.created_at < ?
           GROUP BY p.id ORDER BY revenue DESC LIMIT ?""",
        conn, params=(start, end, limit),
    )


def list_between(conn, start: str, end: str) -> pd.DataFrame:
    return pd.read_sql_query(
        """SELECT s.id, s.created_at, COALESCE(c.name, 'Walk-in') AS customer, s.payment_mode, s.total,
                  (SELECT GROUP_CONCAT(p.name || ' x' || ROUND(i.qty, 2), ', ')
                   FROM sale_items i JOIN products p ON p.id = i.product_id WHERE i.sale_id = s.id) AS items
           FROM sales s LEFT JOIN customers c ON c.id = s.customer_id
           WHERE s.created_at >= ? AND s.created_at < ?
           ORDER BY s.created_at DESC, s.id DESC""",
        conn, params=(start, end),
    )


def get_items(conn, sale_id: int) -> list[dict]:
    return [dict(r) for r in conn.execute("SELECT * FROM sale_items WHERE sale_id = ?", (sale_id,)).fetchall()]


def delete_sale(conn, sale_id: int) -> None:
    conn.execute("DELETE FROM sale_items WHERE sale_id = ?", (sale_id,))
    conn.execute("DELETE FROM sales WHERE id = ?", (sale_id,))
