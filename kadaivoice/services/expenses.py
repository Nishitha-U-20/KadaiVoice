from datetime import date, datetime, timedelta

import pandas as pd

from kadaivoice import config
from kadaivoice.db.connection import get_conn
from kadaivoice.repositories import expenses as expenses_repo
from kadaivoice.services.billing import stamp

CATEGORIES = ["Rent", "Electricity", "Transport", "Salary", "Packaging", "Tea & snacks", "Repairs", "Other"]


def record_expense(category: str, amount: float, note: str = "", day: date | None = None) -> int:
    amount = round(float(amount), 2)
    if amount <= 0:
        raise ValueError("Amount must be above zero")
    if category not in CATEGORIES:
        category = "Other"
    when = None
    if day and day != config.today():
        when = datetime.combine(day, datetime.min.time()).replace(hour=12)
    with get_conn() as conn:
        return expenses_repo.add_expense(conn, category, amount, (note or "").strip(), stamp(when))


def recent(days: int = 30) -> pd.DataFrame:
    end = config.today() + timedelta(days=1)
    start = end - timedelta(days=days)
    with get_conn() as conn:
        return expenses_repo.list_between(conn, start.isoformat(), end.isoformat())


def by_category(days: int = 30) -> pd.DataFrame:
    df = recent(days)
    if df.empty:
        return pd.DataFrame(columns=["category", "amount"])
    return df.groupby("category", as_index=False)["amount"].sum().sort_values("amount", ascending=False)
