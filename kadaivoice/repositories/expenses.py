import pandas as pd


def add_expense(conn, category, amount, note, created_at) -> int:
    cur = conn.execute(
        "INSERT INTO expenses (category, amount, note, created_at) VALUES (?,?,?,?)",
        (category, amount, note, created_at),
    )
    return cur.lastrowid


def total_between(conn, start: str, end: str) -> float:
    row = conn.execute(
        "SELECT COALESCE(SUM(amount),0) AS s FROM expenses WHERE created_at >= ? AND created_at < ?", (start, end)
    ).fetchone()
    return round(row["s"], 2)


def list_between(conn, start: str, end: str) -> pd.DataFrame:
    return pd.read_sql_query(
        "SELECT id, created_at, category, amount, note FROM expenses "
        "WHERE created_at >= ? AND created_at < ? ORDER BY created_at DESC, id DESC",
        conn,
        params=(start, end),
    )


def delete_expense(conn, expense_id: int) -> None:
    conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
