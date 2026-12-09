"""Rule-based parser for shop commands in Tamil, English and Tanglish.

NOT AI. It normalises the text, then looks for: a customer name (fuzzy), product names/aliases,
quantities with units, rupee amounts, and intent words (sale / udhaar / repayment / expense).
It never guesses silently: anything it is unsure about becomes a warning or an error, and
nothing is saved until the owner confirms the result on screen.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from difflib import SequenceMatcher

from kadaivoice.nlp import lexicon as lx

_TAMIL_DIGITS = str.maketrans("௦௧௨௩௪௫௬௭௮௯", "0123456789")
SEP = "|"


@dataclass
class ParsedItem:
    product_id: int
    product_name: str
    qty: float
    unit: str
    line_total: float
    price_source: str  # 'spoken' (amount heard) or 'list' (catalog price x qty)


@dataclass
class ParsedCommand:
    raw_text: str
    intent: str = "unknown"  # sale | repayment | expense | unknown
    customer_id: int | None = None
    customer_name: str = ""
    items: list[ParsedItem] = field(default_factory=list)
    amount: float | None = None
    payment_mode: str = "cash"
    expense_category: str = "Other"
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors and self.intent != "unknown"


# ---------------------------------------------------------------- normalising
def normalize(text: str) -> list[str]:
    t = unicodedata.normalize("NFC", text or "").lower().translate(_TAMIL_DIGITS)
    t = t.replace("₹", " ₹ ")
    t = re.sub(r"(?<=\d),(?=\d{3}\b)", "", t)            # 1,200 -> 1200
    t = re.sub(r"(?<=\d)(?=[a-z\u0B80-\u0BFF])", " ", t)  # 2kg -> 2 kg
    t = re.sub(r"(?<=[a-z])(?=\d)", " ", t)               # rs120 -> rs 120
    t = re.sub(r"[-_]", " ", t)
    t = f" {t} "
    for s in lx.SEPARATORS:
        t = t.replace(s, f" {SEP} ")
    t = re.sub(r"[,;\n]", f" {SEP} ", t)
    t = re.sub(r"(?<!\d)\.|\.(?!\d)", " ", t)
    t = re.sub(r"[!?\"'()]", " ", t)
    return t.split()


def _is_currency(tok: str) -> bool:
    return tok in lx.CURRENCY_EXACT or tok.startswith(lx.CURRENCY_PREFIX)


def _number(tok: str):
    if re.fullmatch(r"\d+(\.\d+)?", tok):
        return float(tok), True
    if re.fullmatch(r"\d+/\d+", tok):
        a, b = tok.split("/")
        return (float(a) / float(b), True) if float(b) else None
    if tok in lx.NUMBER_WORDS:
        return float(lx.NUMBER_WORDS[tok]), False
    return None


def _has_word(tokens: list[str], text: str, words) -> bool:
    for w in words:
        if re.match(r"[a-z]", w):
            if any(tok.startswith(w) for tok in tokens):
                return True
        elif w in text:
            return True
    return False


def _similar(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b).ratio()


def _fmt(n: float) -> str:
    return f"{n:g}"


# ---------------------------------------------------------------- products
def _product_phrases(p: dict) -> list[list[str]]:
    raw = [p["name"], p.get("name_ta", "")] + [a for a in (p.get("aliases") or "").split(",")]
    out = []
    for r in raw:
        toks = normalize(r)
        if toks and toks not in out:
            out.append(toks)
    return out


def _find_products(tokens: list[str], products: list[dict]) -> list[dict]:
    """Return non-overlapping matches: {'start','end','product'} (end exclusive), longest phrase first."""
    cands = []
    for p in products:
        for phrase in _product_phrases(p):
            n = len(phrase)
            for i in range(len(tokens) - n + 1):
                window = tokens[i:i + n]
                if window == phrase:
                    cands.append((n, 2, i, p))
                elif n == 1 and re.match(r"[\u0B80-\u0BFF]", phrase[0]):
                    tok = window[0]  # Tamil inflection: அரிசிக்கு starts with அரிசி
                    if tok.startswith(phrase[0]) and len(tok) - len(phrase[0]) <= 4:
                        cands.append((n, 1, i, p))
    if not cands:  # fuzzy fallback for Latin spellings (ennai/ennei, thakali/thakkali)
        for p in products:
            for phrase in _product_phrases(p):
                if len(phrase) == 1 and len(phrase[0]) >= 5 and re.match(r"[a-z]", phrase[0]):
                    for i, tok in enumerate(tokens):
                        if len(tok) >= 5 and tok not in lx.STOPWORDS and _similar(tok, phrase[0]) >= 0.86:
                            cands.append((1, 0, i, p))
    cands.sort(key=lambda c: (-c[0], -c[1], c[2]))
    taken, out = set(), []
    for n, _q, i, p in cands:
        span = set(range(i, i + n))
        if span & taken:
            continue
        taken |= span
        out.append({"start": i, "end": i + n, "product": p})
    return sorted(out, key=lambda m: m["start"])


# ---------------------------------------------------------------- numbers
def _entities(tokens: list[str], lo: int, hi: int, blocked: frozenset | set = frozenset(), starts=frozenset()):
    """Quantities, amounts and bare numbers inside tokens[lo:hi]. Positions are global.

    `blocked` positions belong to a product name ("3 rupee chocolate") and are never read as numbers.
    A number word right before a product ("oru chocolate") counts as its quantity."""
    qtys, amounts, bare, used = [], [], [], set()
    i = lo
    while i < hi:
        if i in blocked:
            i += 1
            continue
        tok = tokens[i]
        num = _number(tok)
        if num and not num[1] and (i + 1) in starts and tok not in ("half", "arai", "ara", "அரை", "quarter", "kaal", "கால்"):
            bare.append({"val": num[0], "pos": i})
            used.add(i)
            i += 1
            continue
        nxt = tokens[i + 1] if i + 1 < hi else None
        if num:
            val, is_digit = num
            if nxt in lx.UNITS:
                qtys.append({"val": val, "unit": lx.UNITS[nxt], "pos": i})
                used |= {i, i + 1}
                i += 2
                continue
            if nxt and _is_currency(nxt):
                amounts.append({"val": val, "pos": i})
                used |= {i, i + 1}
                i += 2
                continue
            if i > lo and _is_currency(tokens[i - 1]) and is_digit:
                amounts.append({"val": val, "pos": i})
                used |= {i - 1, i}
            elif is_digit:
                bare.append({"val": val, "pos": i})
                used.add(i)
        elif tok in lx.UNITS and len(tok) >= 3 and i not in used:
            qtys.append({"val": 1.0, "unit": lx.UNITS[tok], "pos": i})  # "kilo arisi" = 1 kilo
            used.add(i)
        i += 1
    return qtys, amounts, bare, used


# ---------------------------------------------------------------- customers
def _strip_suffix(tok: str) -> list[str]:
    variants = [tok]
    for suf in lx.NAME_SUFFIXES:
        if tok.endswith(suf) and len(tok) - len(suf) >= 2:
            variants.append(tok[: -len(suf)])
    return variants


def _find_customer(tokens, consumed, customers):
    best, hits = 0.0, {}
    for idx, tok in enumerate(tokens):
        if idx in consumed or tok == SEP or tok in lx.STOPWORDS or len(tok) < 2 or _number(tok):
            continue
        if tok in lx.UNITS or _is_currency(tok):
            continue
        for var in _strip_suffix(tok):
            for c in customers:
                names = normalize(c["name"]) + normalize(c.get("name_ta", ""))
                score = max((_similar(var, nm) for nm in names), default=0.0)
                if score >= 0.8 and len(var) >= 3 or var in names:
                    hits[c["id"]] = max(hits.get(c["id"], 0), score)
                    best = max(best, score)
    top = [cid for cid, s in hits.items() if s >= best - 0.001]
    return top, {c["id"]: c for c in customers}


# ---------------------------------------------------------------- main entry
def parse_command(text: str, customers: list[dict], products: list[dict]) -> ParsedCommand:
    cmd = ParsedCommand(raw_text=text or "")
    tokens = normalize(text)
    if not [t for t in tokens if t != SEP]:
        cmd.errors.append("empty")
        return cmd
    plain = " ".join(tokens)

    # segments split on separators
    bounds, start = [], 0
    for i, t in enumerate(tokens + [SEP]):
        if t == SEP:
            if i > start:
                bounds.append((start, i))
            start = i + 1

    matches = _find_products(tokens, products)
    consumed = set()
    for m in matches:
        consumed |= set(range(m["start"], m["end"]))
    product_tokens = frozenset(consumed)

    # "Ramesh rice 120 paid" is a cash sale; a bare "paid / kudutthaar" is a udhaar payment
    repay = _has_word(tokens, plain, lx.REPAYMENT_WORDS) and (
        not matches or _has_word(tokens, plain, lx.UDHAAR_WORDS))
    strong_expense = _has_word(tokens, plain, lx.EXPENSE_STRONG)
    category = next((c for c, kws in lx.EXPENSE_CATEGORIES.items() if _has_word(tokens, plain, kws)), None)
    if repay:
        cmd.intent = "repayment"
    elif strong_expense or (category and not matches):
        cmd.intent = "expense"
    elif matches:
        cmd.intent = "sale"
    elif _has_word(tokens, plain, lx.SALE_WORDS):
        cmd.intent = "sale"
        cmd.errors.append("no_product")
    else:
        cmd.errors.append("unknown")
        return cmd

    if _has_word(tokens, plain, lx.UDHAAR_WORDS) and cmd.intent == "sale":
        cmd.payment_mode = "udhaar"
    elif _has_word(tokens, plain, lx.UPI_WORDS) and cmd.intent == "sale":
        cmd.payment_mode = "upi"

    # numbers per segment
    seg_data = []
    for lo, hi in bounds:
        qtys, amounts, bare, used = _entities(tokens, lo, hi, product_tokens, {m["start"] for m in matches})
        consumed |= used
        seg_data.append({"lo": lo, "hi": hi, "qtys": qtys, "amounts": amounts, "bare": bare})
    all_amounts = [a for s in seg_data for a in s["amounts"]]
    all_bare = [b for s in seg_data for b in s["bare"]]

    # customer (only for intents that use one)
    if cmd.intent in ("sale", "repayment"):
        top, by_id = _find_customer(tokens, consumed, customers)
        if len(top) == 1:
            cmd.customer_id = top[0]
            cmd.customer_name = by_id[top[0]]["name"]
        elif len(top) > 1:
            names = ", ".join(by_id[c]["name"] for c in top)
            cmd.warnings.append(f"more_than_one_customer:{names}")

    if cmd.intent == "sale":
        _build_sale(cmd, seg_data, matches)
    elif cmd.intent == "repayment":
        amt = (all_amounts or all_bare or [None])[0]
        if amt:
            cmd.amount = amt["val"]
        else:
            cmd.errors.append("no_amount")
        if not cmd.customer_id:
            cmd.errors.append("no_customer")
    elif cmd.intent == "expense":
        cmd.expense_category = category or "Other"
        amt = (all_amounts or all_bare or [None])[0]
        if amt:
            cmd.amount = amt["val"]
        else:
            cmd.errors.append("no_amount")
    return cmd


def _qty_distance(q: dict, m: dict) -> float:
    """How far a quantity is from a product; a quantity right before the product ("2 kg arisi") wins."""
    end = q["pos"] + 2
    if end <= m["start"]:
        return m["start"] - end
    return abs(q["pos"] - m["end"]) + 0.5


def _build_sale(cmd: ParsedCommand, seg_data: list[dict], matches: list[dict]) -> None:
    loose_total = None
    for seg in seg_data:
        in_seg = [m for m in matches if seg["lo"] <= m["start"] < seg["hi"]]
        qtys, amounts, bare = list(seg["qtys"]), list(seg["amounts"]), list(seg["bare"])
        if not in_seg:
            pick = (amounts or bare or [None])[0]
            if pick and loose_total is None:
                loose_total = pick["val"]
            continue
        if len(in_seg) > 1 and amounts and loose_total is None:
            loose_total = amounts[0]["val"]  # one total for several items: flagged, not split
        taken_q = set()
        for m in in_seg:
            p = m["product"]
            free = [q for q in qtys if q["pos"] not in taken_q]
            q = min(free, key=lambda q: _qty_distance(q, m)) if free else None
            qty, unit = 1.0, p["unit"]
            if q:
                taken_q.add(q["pos"])
                qty, unit = q["val"], q["unit"]
            else:
                # A bare number next to a product with no unit: "2 biscuit", "3 soap 90 rupees".
                countable = p["unit"] in ("piece", "packet")
                if bare and (countable or amounts or bare[0]["val"] <= 20):
                    qty = bare.pop(0)["val"]
                else:
                    cmd.warnings.append(f"qty_assumed:{p['name']}")
            if unit != p["unit"]:
                factor = lx.CONVERSIONS.get((unit, p["unit"]))
                if factor:
                    qty, unit = qty * factor, p["unit"]
                else:
                    cmd.warnings.append(f"unit_mismatch:{p['name']}:{unit}:{p['unit']}")
                    unit = p["unit"]
            total = None
            if len(in_seg) == 1:
                if amounts:
                    total = amounts[0]["val"]
                elif bare:
                    total = bare[0]["val"]
            cmd.items.append(ParsedItem(p["id"], p["name"], round(qty, 3), unit,
                                        round(total, 2) if total is not None else round(qty * p["price"], 2),
                                        "spoken" if total is not None else "list"))
    if not cmd.items:
        cmd.errors.append("no_product")
        return
    unpriced = [i for i in cmd.items if i.price_source == "list"]
    if loose_total is not None:
        if len(cmd.items) == 1 and unpriced:
            cmd.items[0].line_total, cmd.items[0].price_source = round(loose_total, 2), "spoken"
        elif unpriced:
            cmd.warnings.append(f"total_not_split:{_fmt(loose_total)}")
    cmd.amount = round(sum(i.line_total for i in cmd.items), 2)
    if cmd.payment_mode == "udhaar" and not cmd.customer_id:
        cmd.warnings.append("udhaar_needs_customer")
