import pandas as pd


def add_entry(conn, customer_id, entry_type, amount, created_at, sale_id=None, note="") -> int:
    cur = conn.execute(
        "INSERT INTO ledger (customer_id, type, amount, sale_id, note, created_at) VALUES (?,?,?,?,?,?)",
        (customer_id, entry_type, amount, sale_id, note, created_at),
    )
    return cur.lastrowid


def balance_of(conn, customer_id: int) -> float:
    row = conn.execute(
        "SELECT COALESCE(SUM(CASE type WHEN 'credit' THEN amount ELSE -amount END), 0) AS b "
        "FROM ledger WHERE customer_id = ?",
        (customer_id,),
    ).fetchone()
    return round(row["b"], 2)


def balances(conn) -> pd.DataFrame:
    """Outstanding balance per customer, always derived from ledger rows."""
    return pd.read_sql_query(
        """SELECT c.id, c.name, c.name_ta, c.phone,
                  ROUND(COALESCE(SUM(CASE l.type WHEN 'credit' THEN l.amount
                                                 WHEN 'repayment' THEN -l.amount END), 0), 2) AS balance,
                  MAX(l.created_at) AS last_activity
           FROM customers c LEFT JOIN ledger l ON l.customer_id = c.id
           GROUP BY c.id ORDER BY balance DESC, c.name""",
        conn,
    )


def entries_for(conn, customer_id: int) -> pd.DataFrame:
    return pd.read_sql_query(
        "SELECT id, created_at, type, amount, note, sale_id FROM ledger WHERE customer_id = ? "
        "ORDER BY created_at DESC, id DESC",
        conn,
        params=(customer_id,),
    )


def collected_between(conn, start: str, end: str) -> float:
    row = conn.execute(
        "SELECT COALESCE(SUM(amount),0) AS s FROM ledger WHERE type='repayment' AND created_at >= ? AND created_at < ?",
        (start, end),
    ).fetchone()
    return round(row["s"], 2)


def delete_for_sale(conn, sale_id: int) -> None:
    conn.execute("DELETE FROM ledger WHERE sale_id = ?", (sale_id,))


def delete_entry(conn, entry_id: int) -> None:
    conn.execute("DELETE FROM ledger WHERE id = ?", (entry_id,))
