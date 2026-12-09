"""The one card shown under the microphone: what was just recorded, or the detail that was asked for."""
from html import escape

import streamlit as st

from kadaivoice.formatting import inr, inr0
from kadaivoice.i18n import cat, t, unit
from kadaivoice.ui import components as ui


def _pick(row: dict) -> str:
    return ui.display_name(row)


def _lines(rows: list[tuple[str, str, bool]]) -> None:
    html = "".join(
        f'<div class="kv-line{" low" if low else ""}"><span>{escape(a)}</span><b>{escape(b)}</b></div>' for a, b, low in rows
    )
    st.markdown(f'<div class="kv-lines">{html}</div>', unsafe_allow_html=True)


def _title(text: str, tone: str = "green") -> None:
    st.markdown(f'<div class="kv-anstitle {tone}">{escape(text)}</div>', unsafe_allow_html=True)


def render(result, on_undo) -> None:
    """result: services.assistant.Result or None."""
    if result is None:
        return
    a = result.answer or {}
    kind = a.get("kind")
    st.markdown(f'<div class="kv-heard">“{escape(result.heard)}”</div>', unsafe_allow_html=True)
    with st.container(key="answer"):
        if kind == "message":
            st.warning(t_pair(a), icon="👂") if not result.ok else st.info(t_pair(a), icon="ℹ️")
        elif kind == "recorded":
            _recorded(a, result, on_undo)
        elif kind == "accounts":
            _accounts(a["m"])
        elif kind == "stock_all":
            _title(t("ans_stock"), "amber")
            _lines([(f"{_pick(r)}", f"{r['qty']:g} {unit(r['unit'])}" + (f"  ·  {t('low')}" if r["low"] else ""), r["low"])
                    for r in a["rows"]])
        elif kind == "stock_item":
            _title(_pick(a), "amber")
            _lines([(t("stock"), f"{a['qty']:g} {unit(a['unit'])}", a["low"]), (t("alert_at"), f"{a['alert_at']:g}", False),
                    (t("price"), inr(a["price"]), False)])
        elif kind == "udhaar_customer":
            _title(_pick(a), "red")
            _lines([(t("ud_balance"), inr(a["balance"]), a["balance"] > 0)])
            if a["rows"]:
                _lines([(f"{r['when']}  ·  {t(r['type'])}", inr(r["amount"]), False) for r in a["rows"]])
        elif kind == "udhaar_all":
            _title(t("ud_title"), "red")
            ui.notebook([(_pick(r), "", inr(r["balance"]), False) for r in a["rows"]])
        elif kind == "expenses":
            _title(t("ex_title"), "amber")
            if a["rows"]:
                _lines([(f"{cat(r['category'])}" + (f"  ·  {r['note'][:30]}" if r["note"] else ""), inr(r["amount"]), False)
                        for r in a["rows"]] + [(t("total"), inr(a["total"]), False)])
            else:
                st.info(t("ex_none"))
        elif kind == "help":
            _title(t("say_title"))
            from kadaivoice.nlp.lexicon import SAY_EXAMPLES
            _lines([(en, ta, False) for en, ta in SAY_EXAMPLES])


def _accounts(m: dict) -> None:
    _title(t("ans_accounts"))
    _lines([
        (t("m_sales"), inr(m["sales"]), False),
        (t("su_cash"), inr(m["cash"] + m["upi"]), False),
        (t("su_given"), inr(m["udhaar_given"]), False),
        (t("su_collected"), inr(m["repaid"]), False),
        (t("m_expenses"), inr(m["expenses"]), False),
        (t("m_profit"), inr(m["profit"]), m["profit"] < 0),
        (t("m_udhaar"), inr(m["outstanding"]), m["outstanding"] > 0),
    ])


def t_pair(a: dict) -> str:
    mode = st.session_state.get("lang", "both")
    return a["en"] if mode == "en" else a["ta"] if mode == "ta" else f'{a["ta"]}  \n{a["en"]}'


def _recorded(a: dict, result, on_undo) -> None:
    what = a["what"]
    label = {"sale": "found_sale", "repayment": "found_repay", "expense": "found_exp", "restock": "st_restock"}[what]
    st.markdown(f'<div class="kv-anstitle green">✅ {escape(t("ans_recorded"))} · {escape(t(label))}</div>', unsafe_allow_html=True)
    rows = []
    if what == "sale":
        who = (a["customer_ta"] if st.session_state.get("lang") == "ta" and a["customer_ta"] else a["customer"]) or t("walkin")
        rows.append((t("customer"), who, False))
        for it in a["items"]:
            nm = it["name_ta"] if st.session_state.get("lang") == "ta" and it["name_ta"] else it["name"]
            rows.append((f"{it['qty']:g} {unit(it['unit'])} {nm}" if it["unit"] != "piece" else f"{it['qty']:g} {nm}", inr(it["amount"]), False))
        rows.append((f"{t('total')} · {t(a['mode'])}", inr(a["total"]), False))
    elif what == "repayment":
        who = a["customer_ta"] if st.session_state.get("lang") == "ta" and a["customer_ta"] else a["customer"]
        rows += [(t("customer"), who, False), (t("repayment"), inr(a["amount"]), False), (t("ud_balance"), inr(a["balance"]), a["balance"] > 0)]
    elif what == "expense":
        rows += [(t("category"), cat(a["category"]), False), (t("amount"), inr(a["amount"]), False)]
    else:
        rows += [(f"{it['name']}", f"+{it['qty']:g} {unit(it['unit'])}", False) for it in a["items"]]
    _lines(rows)
    if result.last_action:
        st.button(t("undo"), key="undo_btn", on_click=on_undo, use_container_width=True)
