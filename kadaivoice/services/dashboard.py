"""Numbers shown on the dashboard and summary.

Definitions (also in the README):
  sales        = all bills of the day, including udhaar (credit) bills
  gross profit = sales - cost of goods sold (cost price x qty at time of sale)
  net profit   = gross profit - expenses of the day
  collected    = cash + UPI sales + udhaar repayments received that day
"""
from datetime import date, timedelta

import pandas as pd

from kadaivoice import config
from kadaivoice.db.connection import get_conn
from kadaivoice.repositories import expenses as expenses_repo
from kadaivoice.repositories import ledger as ledger_repo
from kadaivoice.repositories import sales as sales_repo
from kadaivoice.services import inventory


def _bounds(day: date) -> tuple[str, str]:
    return day.isoformat(), (day + timedelta(days=1)).isoformat()


def day_metrics(day: date | None = None) -> dict:
    day = day or config.today()
    start, end = _bounds(day)
    with get_conn() as conn:
        s = sales_repo.totals_between(conn, start, end)
        expenses = expenses_repo.total_between(conn, start, end)
        repaid = ledger_repo.collected_between(conn, start, end)
        balances = ledger_repo.balances(conn)
    outstanding = round(float(balances.loc[balances["balance"] > 0, "balance"].sum()), 2)
    gross = round(s["sales"] - s["cogs"], 2)
    low = inventory.low_stock_df()
    return {
        "day": day, "bills": s["bills"], "sales": s["sales"], "cash": s["cash"], "upi": s["upi"],
        "udhaar_given": s["udhaar"], "cogs": s["cogs"], "gross_profit": gross, "expenses": expenses,
        "profit": round(gross - expenses, 2), "repaid": repaid,
        "collected": round(s["cash"] + s["upi"] + repaid, 2),
        "outstanding": outstanding, "debtors": int((balances["balance"] > 0).sum()),
        "low_stock_count": int(len(low)),
    }


def last_days(n: int = 7, end_day: date | None = None) -> pd.DataFrame:
    end_day = end_day or config.today()
    start_day = end_day - timedelta(days=n - 1)
    start, end = start_day.isoformat(), (end_day + timedelta(days=1)).isoformat()
    with get_conn() as conn:
        sales = sales_repo.daily_series(conn, start, end)
        exp = sales_repo.expense_daily_series(conn, start, end)
    idx = pd.date_range(start_day, end_day, freq="D").strftime("%Y-%m-%d")
    out = pd.DataFrame({"day": idx}).merge(sales, on="day", how="left").merge(exp, on="day", how="left").fillna(0.0)
    out["profit"] = out["sales"] - out["cogs"] - out["expenses"]
    out["label"] = pd.to_datetime(out["day"]).dt.strftime("%a %d")
    return out


def top_items(day: date | None = None, limit: int = 5) -> pd.DataFrame:
    start, end = _bounds(day or config.today())
    with get_conn() as conn:
        return sales_repo.top_items(conn, start, end, limit)


def sales_of_day(day: date | None = None) -> pd.DataFrame:
    start, end = _bounds(day or config.today())
    with get_conn() as conn:
        return sales_repo.list_between(conn, start, end)


def expenses_of_day(day: date | None = None) -> pd.DataFrame:
    start, end = _bounds(day or config.today())
    with get_conn() as conn:
        return expenses_repo.list_between(conn, start, end)
