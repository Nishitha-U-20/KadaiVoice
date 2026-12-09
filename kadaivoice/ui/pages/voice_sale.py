import streamlit as st

from kadaivoice import config
from kadaivoice.formatting import inr
from kadaivoice.i18n import cat, explain, t, unit
from kadaivoice.nlp.lexicon import SAMPLE_COMMANDS
from kadaivoice.nlp.parser import parse_command
from kadaivoice.services import billing, expenses, inventory, udhaar
from kadaivoice.ui import components as ui


# ----------------------------------------------------------------- callbacks (run before the next render)
def _use_sample(text: str) -> None:
    st.session_state["cmd_text"] = text
    st.session_state.pop("parsed", None)


def _clear() -> None:
    st.session_state["cmd_text"] = ""
    st.session_state.pop("parsed", None)


def _understand(customers, products) -> None:
    text = st.session_state.get("cmd_text", "").strip()
    if not text:
        ui.set_flash("err", t("pick_something"))
        return
    st.session_state["parsed"] = parse_command(text, customers, products)
    st.session_state["parse_id"] = st.session_state.get("parse_id", 0) + 1


def _finish(msg: str) -> None:
    ui.set_flash("ok", msg)
    _clear()


def _save_sale(pid: int, n_items: int, raw: str) -> None:
    ss = st.session_state
    items = [{"product_id": ss[f"p_{pid}_{i}"], "qty": ss[f"q_{pid}_{i}"], "line_total": ss[f"a_{pid}_{i}"]}
             for i in range(n_items)]
    try:
        sale_id = billing.record_sale(ss[f"c_{pid}"], items, ss[f"m_{pid}"], source="command", raw_text=raw)
    except ValueError as exc:
        ui.set_flash("err", f"{t('error_prefix')}: {exc}")
        return
    _finish(t("saved_sale", v=inr(sum(i["line_total"] for i in items))))


def _save_repay(pid: int, raw: str) -> None:
    ss = st.session_state
    try:
        udhaar.record_repayment(ss[f"c_{pid}"], ss[f"a_{pid}"], note=f"Voice/text: {raw}"[:200])
    except (ValueError, TypeError) as exc:
        ui.set_flash("err", f"{t('error_prefix')}: {exc}")
        return
    _finish(t("saved_repay", v=inr(ss[f"a_{pid}"])))


def _save_expense(pid: int, raw: str) -> None:
    ss = st.session_state
    try:
        expenses.record_expense(ss[f"k_{pid}"], ss[f"a_{pid}"], ss[f"n_{pid}"])
    except ValueError as exc:
        ui.set_flash("err", f"{t('error_prefix')}: {exc}")
        return
    _finish(t("saved_exp", v=inr(ss[f"a_{pid}"])))


# ----------------------------------------------------------------- confirmation cards
def _customer_select(pid, customers, default_id, allow_none):
    ids = ([None] if allow_none else []) + [c["id"] for c in customers]
    by_id = {c["id"]: c for c in customers}
    idx = ids.index(default_id) if default_id in ids else 0
    return st.selectbox(
        t("customer"), ids, index=idx, key=f"c_{pid}",
        format_func=lambda i: t("walkin") if i is None else ui.display_name(by_id[i]),
    )


def _messages(cmd) -> None:
    for code in cmd.errors:
        st.error(explain(code), icon="⚠️")
    for code in cmd.warnings:
        st.warning(explain(code), icon="👀")


def _sale_card(cmd, pid, customers, products) -> None:
    by_id = {p["id"]: p for p in products}
    _customer_select(pid, customers, cmd.customer_id, allow_none=True)
    st.radio(t("payment"), ["cash", "upi", "udhaar"], horizontal=True, key=f"m_{pid}",
             index=["cash", "upi", "udhaar"].index(cmd.payment_mode), format_func=lambda m: t(m))
    items = cmd.items or []
    if not items:  # parser found nothing: let the owner build the line by hand
        first = products[0]
        from kadaivoice.nlp.parser import ParsedItem
        items = [ParsedItem(first["id"], first["name"], 1.0, first["unit"], first["price"], "list")]
    for i, it in enumerate(items):
        c1, c2, c3 = st.columns([3, 1.6, 1.8])
        pid_sel = c1.selectbox(t("product"), list(by_id), index=list(by_id).index(it.product_id), key=f"p_{pid}_{i}",
                               format_func=lambda x: ui.display_name(by_id[x]))
        c2.number_input(f"{t('qty')} ({unit(by_id[pid_sel]['unit'])})", min_value=0.0, step=0.5, value=float(it.qty),
                        key=f"q_{pid}_{i}", format="%g")
        c3.number_input(t("amount"), min_value=0.0, step=1.0, value=float(it.line_total), key=f"a_{pid}_{i}", format="%g")
        st.caption(t("in_stock", q=f"{by_id[pid_sel]['stock_qty']:g}", u=unit(by_id[pid_sel]["unit"])))
    total = sum(st.session_state.get(f"a_{pid}_{i}", it.line_total) for i, it in enumerate(items))
    st.markdown(f"**{t('total')}: {inr(total)}**")
    st.button(t("save_sale"), type="primary", use_container_width=True, key=f"save_{pid}",
              on_click=_save_sale, args=(pid, len(items), cmd.raw_text))


def _repay_card(cmd, pid, customers) -> None:
    cust = _customer_select(pid, customers, cmd.customer_id, allow_none=False)
    bal = {r.id: r.balance for r in udhaar.balances().itertuples()}.get(cust, 0)
    st.caption(t("balance_now", v=inr(bal)))
    st.number_input(t("amount"), min_value=0.0, step=10.0, value=float(cmd.amount or 0), key=f"a_{pid}", format="%g")
    st.button(t("save_repay"), type="primary", use_container_width=True, key=f"save_{pid}",
              on_click=_save_repay, args=(pid, cmd.raw_text))


def _expense_card(cmd, pid) -> None:
    c1, c2 = st.columns(2)
    c1.selectbox(t("category"), expenses.CATEGORIES, index=expenses.CATEGORIES.index(cmd.expense_category),
                 key=f"k_{pid}", format_func=cat)
    c2.number_input(t("amount"), min_value=0.0, step=10.0, value=float(cmd.amount or 0), key=f"a_{pid}", format="%g")
    st.text_input(t("note"), value=cmd.raw_text[:80], key=f"n_{pid}")
    st.button(t("save_exp"), type="primary", use_container_width=True, key=f"save_{pid}",
              on_click=_save_expense, args=(pid, cmd.raw_text))


def _confirm(cmd, customers, products) -> None:
    pid = st.session_state.get("parse_id", 0)
    label = {"sale": "found_sale", "repayment": "found_repay", "expense": "found_exp"}.get(cmd.intent)
    with st.container(key="confirm"):
        tone = {"sale": "green", "repayment": "indigo", "expense": "amber"}.get(cmd.intent, "red")
        ui.heading("check_save")
        if label:
            st.markdown(ui.badge(t(label), tone), unsafe_allow_html=True)
        _messages(cmd)
        if cmd.intent == "sale":
            _sale_card(cmd, pid, customers, products)
        elif cmd.intent == "repayment" and customers:
            _repay_card(cmd, pid, customers)
        elif cmd.intent == "expense":
            _expense_card(cmd, pid)


# ----------------------------------------------------------------- manual fallback
def _manual_form(customers, products) -> None:
    by_id = {p["id"]: p for p in products}
    with st.expander(t("manual_title")):
        with st.form("manual_sale", clear_on_submit=True):
            ids = [None] + [c["id"] for c in customers]
            cmap = {c["id"]: c for c in customers}
            cust = st.selectbox(t("customer"), ids, format_func=lambda i: t("walkin") if i is None else ui.display_name(cmap[i]))
            prod = st.selectbox(t("product"), list(by_id), format_func=lambda x: ui.display_name(by_id[x]))
            c1, c2 = st.columns(2)
            qty = c1.number_input(t("qty"), min_value=0.0, step=0.5, value=1.0, format="%g")
            amount = c2.number_input(t("amount"), min_value=0.0, step=1.0, value=0.0, format="%g", help=t("manual_hint"))
            mode = st.radio(t("payment"), ["cash", "upi", "udhaar"], horizontal=True, format_func=lambda m: t(m))
            if st.form_submit_button(t("save_sale"), type="primary", use_container_width=True):
                try:
                    billing.record_sale(cust, [{"product_id": prod, "qty": qty, "line_total": amount or None}], mode,
                                        source="manual")
                    ui.set_flash("ok", t("saved_sale", v=inr(amount or qty * by_id[prod]["price"])))
                    st.rerun()
                except ValueError as exc:
                    st.error(f"{t('error_prefix')}: {exc}")


def render() -> None:
    ui.heading("manual_page_title")
    ui.flash()
    st.caption(t("manual_page_note"))
    customers, products = udhaar.customers(), inventory.products_df().to_dict("records")

    st.text_area(t("command"), key="cmd_text", placeholder=t("command_ph"), height=110)
    c1, c2 = st.columns([3, 1])
    c1.button(t("understand"), type="primary", use_container_width=True, on_click=_understand, args=(customers, products))
    c2.button(t("clear"), use_container_width=True, on_click=_clear)

    cmd = st.session_state.get("parsed")
    if cmd is not None and products:
        _confirm(cmd, customers, products)

    with st.expander(t("samples")):
        for i, (text, kind) in enumerate(SAMPLE_COMMANDS):
            st.button(f"{text}", key=f"sample_{i}", help=kind, use_container_width=True, on_click=_use_sample, args=(text,))
    if products:
        _manual_form(customers, products)
