import re


def inr(x) -> str:
    """Indian digit grouping: 1234567 -> ₹12,34,567. Shows paise only when present."""
    x = float(x or 0)
    neg = x < 0
    whole, dec = f"{abs(x):.2f}".split(".")
    head, tail = whole[:-3], whole[-3:]
    if head:
        head = re.sub(r"(\d)(?=(\d\d)+$)", r"\1,", head)
        whole = f"{head},{tail}"
    dec = "" if dec == "00" else f".{dec}"
    return f"{'-' if neg else ''}₹{whole}{dec}"


def inr0(x) -> str:
    """Whole rupees, for compact cards."""
    return inr(round(float(x or 0)))
