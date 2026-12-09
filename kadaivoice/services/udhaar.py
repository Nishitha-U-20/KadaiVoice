import pandas as pd
from urllib.parse import quote

from kadaivoice.db.connection import get_conn
from kadaivoice.repositories import customers as customers_repo
from kadaivoice.repositories import ledger as ledger_repo
from kadaivoice.services.billing import stamp


def customers() -> list[dict]:
    with get_conn() as conn:
        return customers_repo.list_customers(conn)


def balances() -> pd.DataFrame:
    with get_conn() as conn:
        return ledger_repo.balances(conn)


def outstanding_total() -> float:
    df = balances()
    return round(float(df.loc[df["balance"] > 0, "balance"].sum()), 2)


def ledger_for(customer_id: int) -> pd.DataFrame:
    with get_conn() as conn:
        return ledger_repo.entries_for(conn, customer_id)


def add_customer(name: str, name_ta: str = "", phone: str = "") -> int:
    name = (name or "").strip()
    if not name:
        raise ValueError("Customer name is required")
    phone = "".join(ch for ch in (phone or "") if ch.isdigit() or ch == "+")
    with get_conn() as conn:
        return customers_repo.add_customer(conn, name, (name_ta or "").strip(), phone, stamp())


def record_repayment(customer_id: int, amount: float, note: str = "", when=None) -> int:
    amount = round(float(amount), 2)
    if amount <= 0:
        raise ValueError("Amount must be above zero")
    with get_conn() as conn:
        balance = ledger_repo.balance_of(conn, customer_id)
        if amount > balance + 0.005:
            raise ValueError(f"Payment is more than the balance of ₹{balance:g}")
        return ledger_repo.add_entry(conn, customer_id, "repayment", amount, stamp(when), note=note or "Payment received")


def add_manual_credit(customer_id: int, amount: float, note: str = "", when=None) -> int:
    """Goods given on credit without a billed sale (e.g. opening balance from the paper notebook)."""
    amount = round(float(amount), 2)
    if amount <= 0:
        raise ValueError("Amount must be above zero")
    with get_conn() as conn:
        if not customers_repo.get_customer(conn, customer_id):
            raise ValueError("Customer not found")
        return ledger_repo.add_entry(conn, customer_id, "credit", amount, stamp(when), note=note or "Credit added")


def whatsapp_reminder_url(name: str, phone: str, balance: float) -> str | None:
    digits = "".join(ch for ch in (phone or "") if ch.isdigit())
    if len(digits) < 10:
        return None
    digits = digits[-10:]
    msg = f"Vanakkam {name}, your pending balance at our shop is Rs {balance:g}. Please pay when convenient. Nandri!"
    return f"https://wa.me/91{digits}?text={quote(msg)}"
