"""Decides what a spoken sentence is: something to record, a question to answer, or a control word.

Still rule-based (word lists), not AI. Questions are recognised only when the sentence has no
numbers, so "Ramesh 5 kg arisi" is always a record and "stock kaatu" is always a question.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from kadaivoice.nlp import lexicon as lx
from kadaivoice.nlp.parser import (SEP, ParsedCommand, _entities, _find_customer, _find_products, _has_word,
                                   normalize, parse_command)


@dataclass
class Intent:
    # record_sale | repayment | expense | restock | query | undo | help | add_customer | unknown
    kind: str
    parsed: ParsedCommand | None = None
    query: str | None = None  # accounts | stock_all | stock_item | udhaar_all | udhaar_customer | expenses
    customer_id: int | None = None
    product_id: int | None = None
    name: str = ""


def _new_customer_name(text: str) -> str:
    for pat in lx.NEW_CUSTOMER_PATTERNS:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if m:
            name = re.sub(r"[^\w\u0B80-\u0BFF ]", " ", m.group(1)).strip()
            return " ".join(name.split()[:3]).title() if re.match(r"[A-Za-z]", name) else " ".join(name.split()[:3])
    return ""


def interpret(text: str, customers: list[dict], products: list[dict]) -> Intent:
    tokens = normalize(text)
    words = [t for t in tokens if t != SEP]
    if not words:
        return Intent("unknown")
    plain = " ".join(tokens)

    name = _new_customer_name(text or "")
    if name:
        return Intent("add_customer", name=name)
    if len(words) <= 4 and _has_word(tokens, plain, lx.UNDO_WORDS):
        return Intent("undo")
    if len(words) <= 4 and _has_word(tokens, plain, lx.HELP_WORDS):
        return Intent("help")

    matches = _find_products(tokens, products)
    spans = set()
    for m in matches:
        spans |= set(range(m["start"], m["end"]))
    qtys, amounts, bare, used = _entities(tokens, 0, len(tokens), spans, {m["start"] for m in matches})
    has_numbers = bool(qtys or amounts or bare)

    repay = _has_word(tokens, plain, lx.REPAYMENT_WORDS) and not matches
    stock_w = _has_word(tokens, plain, lx.STOCK_WORDS)
    account_w = _has_word(tokens, plain, lx.ACCOUNT_WORDS)
    udhaar_w = _has_word(tokens, plain, lx.UDHAAR_WORDS)
    expense_w = _has_word(tokens, plain, lx.EXPENSE_STRONG)
    query_w = _has_word(tokens, plain, lx.QUERY_WORDS)

    if not has_numbers and not repay and (stock_w or account_w or udhaar_w or expense_w or query_w):
        top, by_id = _find_customer(tokens, spans | used, customers)
        cid = top[0] if len(top) == 1 else None
        if stock_w and matches:
            return Intent("query", query="stock_item", product_id=matches[0]["product"]["id"])
        if stock_w:
            return Intent("query", query="stock_all")
        if udhaar_w or cid:
            if cid:
                return Intent("query", query="udhaar_customer", customer_id=cid)
            return Intent("query", query="udhaar_all")
        if expense_w:
            return Intent("query", query="expenses")
        if matches:  # "arisi evlo irukku" -> stock of that product
            return Intent("query", query="stock_item", product_id=matches[0]["product"]["id"])
        return Intent("query", query="accounts")

    cmd = parse_command(text, customers, products)
    if cmd.intent == "sale" and cmd.items and _has_word(tokens, plain, lx.RESTOCK_WORDS):
        return Intent("restock", parsed=cmd)
    kind = {"sale": "record_sale", "repayment": "repayment", "expense": "expense"}.get(cmd.intent, "unknown")
    return Intent(kind, parsed=cmd)
