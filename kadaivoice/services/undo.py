"""Reverse the last thing the assistant saved (sale, payment, expense or restock)."""
from kadaivoice.db.connection import get_conn
from kadaivoice.repositories import expenses as expenses_repo
from kadaivoice.repositories import ledger as ledger_repo
from kadaivoice.repositories import products as products_repo
from kadaivoice.repositories import sales as sales_repo


def undo(action: dict) -> None:
    """action: {'type': 'sale'|'repayment'|'expense'|'restock', 'id': int} (restock carries 'items').
    Raises ValueError when it can no longer be reversed (for example stock already sold)."""
    kind = action.get("type")
    with get_conn() as conn:
        if kind == "sale":
            for it in sales_repo.get_items(conn, action["id"]):
                products_repo.adjust_stock(conn, it["product_id"], it["qty"])
            ledger_repo.delete_for_sale(conn, action["id"])
            sales_repo.delete_sale(conn, action["id"])
        elif kind == "repayment":
            ledger_repo.delete_entry(conn, action["id"])
        elif kind == "expense":
            expenses_repo.delete_expense(conn, action["id"])
        elif kind == "restock":
            for item in action["items"]:
                products_repo.adjust_stock(conn, item["product_id"], -item["qty"])
        else:
            raise ValueError("Nothing to undo")
