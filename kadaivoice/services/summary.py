"""Template-based daily summary. This is plain string formatting, not an AI model."""
from datetime import date, timedelta

from kadaivoice.services import dashboard, inventory
from kadaivoice.formatting import inr


def build(day: date) -> dict:
    m = dashboard.day_metrics(day)
    prev = dashboard.day_metrics(day - timedelta(days=1))
    top = dashboard.top_items(day, 3)
    low = inventory.low_stock_df()
    top_en = ", ".join(top["name"]) if not top.empty else "-"
    top_ta = ", ".join(top["name_ta"].where(top["name_ta"] != "", top["name"])) if not top.empty else "-"
    low_en = ", ".join(low["name"].head(5)) if not low.empty else "none"
    low_ta = ", ".join(low["name_ta"].where(low["name_ta"] != "", low["name"]).head(5)) if not low.empty else "இல்லை"
    diff = m["sales"] - prev["sales"]
    if prev["sales"] > 0:
        pct = diff / prev["sales"] * 100
        trend_en = f"{'up' if diff >= 0 else 'down'} {abs(pct):.0f}% vs previous day"
        trend_ta = f"முந்தைய நாளை விட {abs(pct):.0f}% {'அதிகம்' if diff >= 0 else 'குறைவு'}"
    else:
        trend_en, trend_ta = "no sales the previous day", "முந்தைய நாள் விற்பனை இல்லை"
    en = (
        f"{day:%d %b %Y}: {m['bills']} bills, sales {inr(m['sales'])} ({trend_en}). "
        f"Cash and UPI {inr(m['cash'] + m['upi'])}, udhaar given {inr(m['udhaar_given'])}, "
        f"udhaar collected {inr(m['repaid'])}. Expenses {inr(m['expenses'])}. "
        f"Profit {inr(m['profit'])}. Outstanding udhaar {inr(m['outstanding'])} from {m['debtors']} customers. "
        f"Top sellers: {top_en}. Low stock: {low_en}."
    )
    ta = (
        f"{day:%d-%m-%Y}: {m['bills']} பில்கள், விற்பனை {inr(m['sales'])} ({trend_ta}). "
        f"ரொக்கம்/UPI {inr(m['cash'] + m['upi'])}, கடன் கொடுத்தது {inr(m['udhaar_given'])}, "
        f"கடன் வசூல் {inr(m['repaid'])}. செலவு {inr(m['expenses'])}. "
        f"லாபம் {inr(m['profit'])}. மொத்த பாக்கி {inr(m['outstanding'])} ({m['debtors']} வாடிக்கையாளர்கள்). "
        f"அதிகம் விற்றவை: {top_ta}. குறைந்த இருப்பு: {low_ta}."
    )
    return {"metrics": m, "text_en": en, "text_ta": ta, "top": top,
            "sales": dashboard.sales_of_day(day), "expenses": dashboard.expenses_of_day(day)}


def csv_bytes(day: date) -> bytes:
    s = build(day)
    m = s["metrics"]
    import pandas as pd
    head = pd.DataFrame([
        ("Date", day.isoformat()), ("Bills", m["bills"]), ("Sales", m["sales"]), ("Cash", m["cash"]),
        ("UPI", m["upi"]), ("Udhaar given", m["udhaar_given"]), ("Udhaar collected", m["repaid"]),
        ("Cost of goods", m["cogs"]), ("Expenses", m["expenses"]), ("Profit", m["profit"]),
        ("Outstanding udhaar", m["outstanding"]),
    ], columns=["metric", "value"])
    return head.to_csv(index=False).encode("utf-8-sig")
