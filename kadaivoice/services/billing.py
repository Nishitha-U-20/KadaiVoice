"""Sales recording. One call = one transaction: sale, items, stock, udhaar ledger all succeed or none do."""
from kadaivoice import config
from kadaivoice.db.connection import get_conn
from kadaivoice.repositories import customers as customers_repo
from kadaivoice.repositories import ledger as ledger_repo
from kadaivoice.repositories import products as products_repo
from kadaivoice.repositories import sales as sales_repo

PAYMENT_MODES = ("cash", "upi", "udhaar")
FMT = "%Y-%m-%d %H:%M:%S"


def stamp(when=None) -> str:
    return (when or config.now()).strftime(FMT)


def record_sale(customer_id, items, payment_mode, source="manual", raw_text="", when=None) -> int:
    """items: [{'product_id': int, 'qty': float, 'line_total': float | None}]. Returns the new sale id.

    Raises ValueError with a human-readable message for any invalid input or insufficient stock.
    """
    if payment_mode not in PAYMENT_MODES:
        raise ValueError("Payment mode must be cash, UPI or udhaar")
    if not items:
        raise ValueError("Add at least one item")
    if payment_mode == "udhaar" and not customer_id:
        raise ValueError("Udhaar sale needs a customer")
    ts = stamp(when)
    with get_conn() as conn:
        if customer_id and not customers_repo.get_customer(conn, customer_id):
            raise ValueError("Customer not found")
        lines, total, cost_total = [], 0.0, 0.0
        for it in items:
            product = products_repo.get_product(conn, int(it["product_id"]))
            if not product:
                raise ValueError("Product not found")
            qty = round(float(it["qty"]), 3)
            if qty <= 0:
                raise ValueError(f"Quantity for {product['name']} must be above zero")
            line_total = it.get("line_total")
            line_total = round(qty * product["price"], 2) if line_total is None else round(float(line_total), 2)
            if line_total < 0:
                raise ValueError("Amount cannot be negative")
            try:
                products_repo.adjust_stock(conn, product["id"], -qty)
            except ValueError:
                raise ValueError(
                    f"Only {product['stock_qty']:g} {product['unit']} of {product['name']} in stock"
                ) from None
            line_cost = round(qty * product["cost_price"], 2)
            lines.append((product["id"], qty, round(line_total / qty, 2), line_total, line_cost))
            total += line_total
            cost_total += line_cost
        total, cost_total = round(total, 2), round(cost_total, 2)
        sale_id = sales_repo.insert_sale(conn, customer_id or None, total, cost_total, payment_mode, source, raw_text, ts)
        for line in lines:
            sales_repo.insert_item(conn, sale_id, *line)
        if payment_mode == "udhaar" and total > 0:
            ledger_repo.add_entry(conn, customer_id, "credit", total, ts, sale_id=sale_id, note="Sale on udhaar")
        return sale_id
