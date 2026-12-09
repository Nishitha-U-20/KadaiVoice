import pandas as pd

from kadaivoice.db.connection import get_conn
from kadaivoice.repositories import products as products_repo

UNITS = ["kg", "g", "litre", "ml", "packet", "piece"]


def products_df() -> pd.DataFrame:
    with get_conn() as conn:
        df = pd.DataFrame(products_repo.list_products(conn))
    if df.empty:
        return pd.DataFrame(columns=["id", "name", "name_ta", "aliases", "unit", "price", "cost_price",
                                     "stock_qty", "low_stock_threshold", "active", "low"])
    df["low"] = df["stock_qty"] <= df["low_stock_threshold"]
    return df


def low_stock_df() -> pd.DataFrame:
    df = products_df()
    return df[df["low"]].sort_values("stock_qty").reset_index(drop=True)


def stock_value_at_cost() -> float:
    df = products_df()
    return round(float((df["stock_qty"] * df["cost_price"]).sum()), 2) if not df.empty else 0.0


def add_product(name, name_ta="", aliases="", unit="kg", price=0.0, cost_price=0.0, stock_qty=0.0,
                low_stock_threshold=5.0) -> int:
    name = (name or "").strip()
    if not name:
        raise ValueError("Product name is required")
    if unit not in UNITS:
        raise ValueError("Unknown unit")
    if price < 0 or cost_price < 0 or stock_qty < 0:
        raise ValueError("Price and stock cannot be negative")
    aliases = ",".join(a.strip() for a in (aliases or "").split(",") if a.strip())
    with get_conn() as conn:
        try:
            return products_repo.add_product(conn, name, (name_ta or "").strip(), aliases, unit,
                                             float(price), float(cost_price), float(stock_qty), float(low_stock_threshold))
        except Exception as exc:
            if "UNIQUE" in str(exc):
                raise ValueError("A product with this name already exists") from None
            raise


def restock(product_id: int, qty: float) -> None:
    if qty <= 0:
        raise ValueError("Quantity must be above zero")
    with get_conn() as conn:
        products_repo.adjust_stock(conn, product_id, float(qty))


def update_prices(product_id: int, price: float, cost_price: float) -> None:
    if price < 0 or cost_price < 0:
        raise ValueError("Price cannot be negative")
    with get_conn() as conn:
        products_repo.update_prices(conn, product_id, float(price), float(cost_price))
