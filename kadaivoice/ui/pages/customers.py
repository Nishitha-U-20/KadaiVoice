import streamlit as st

from kadaivoice.formatting import inr, inr0
from kadaivoice.i18n import t
from kadaivoice.services import udhaar
from kadaivoice.ui import components as ui


def _add_customer() -> None:
    ss = st.session_state
    try:
        udhaar.add_customer(ss.get("nc_name", ""), ss.get("nc_ta", ""), ss.get("nc_phone", ""))
    except ValueError as exc:
        ui.set_flash("err", f"{t('error_prefix')}: {exc}")
        return
    for k in ("nc_name", "nc_ta", "nc_phone"):
        ss[k] = ""
    ui.set_flash("ok", t("saved_customer"))


def _repay(cid: int) -> None:
    ss = st.session_state
    try:
        udhaar.record_repayment(cid, ss["rp_amount"], ss.get("rp_note", ""))
    except ValueError as exc:
        ui.set_flash("err", f"{t('error_prefix')}: {exc}")
        return
    ui.set_flash("ok", t("saved_repay", v=inr(ss["rp_amount"])))
    ss["rp_amount"], ss["rp_note"] = 0.0, ""


def _credit(cid: int) -> None:
    ss = st.session_state
    try:
        udhaar.add_manual_credit(cid, ss["cr_amount"], ss.get("cr_note", ""))
    except ValueError as exc:
        ui.set_flash("err", f"{t('error_prefix')}: {exc}")
        return
    ui.set_flash("ok", t("saved_credit", v=inr(ss["cr_amount"])))
    ss["cr_amount"], ss["cr_note"] = 0.0, ""


def render() -> None:
    ui.heading("ud_title")
    ui.flash()
    bal = udhaar.balances()
    dues = bal[bal["balance"] > 0]
    ui.metric_grid([
        {"icon": "📒", "tone": "red", "label": t("ud_total"), "value": inr0(dues["balance"].sum()), "sub": ""},
        {"icon": "👥", "tone": "amber", "label": t("ud_customers"), "value": str(len(dues)), "sub": ""},
    ])

    query = st.text_input(t("search"), key="cust_search", placeholder="Ramesh / ரமேஷ்")
    shown = bal
    if query.strip():
        q = query.strip().lower()
        shown = bal[bal["name"].str.lower().str.contains(q, regex=False) | bal["name_ta"].str.contains(q, regex=False)]
    ui.notebook(
        [(ui.display_name(r._asdict()), "", inr(r.balance) if r.balance > 0 else t("all_clear"), r.balance <= 0)
         for r in shown.itertuples()],
        empty_key="ud_none",
    )

    if shown.empty:
        cid = None
    else:
        by_id = {r.id: r for r in shown.itertuples()}
        ui.heading("ud_pick")
        cid = st.selectbox(t("customer"), list(by_id), label_visibility="collapsed", key="ud_customer",
                           format_func=lambda i: f"{ui.display_name(by_id[i]._asdict())}  ·  {inr(by_id[i].balance)}")
    if cid is not None:
        row = by_id[cid]
        st.markdown(f"### {ui.display_name(row._asdict())}")
        st.markdown(f"**{t('ud_balance')}: {inr(row.balance)}**" + (f"  ·  📞 {row.phone}" if row.phone else ""))
        if row.balance > 0:
            url = udhaar.whatsapp_reminder_url(row.name, row.phone, row.balance)
            if url:
                st.link_button(t("ud_remind"), url, use_container_width=True)
            else:
                st.caption(t("ud_no_phone"))
        c1, c2 = st.columns(2)
        with c1, st.container(border=True):
            st.markdown(f"**{t('ud_repay')}**")
            st.number_input(t("amount"), min_value=0.0, step=10.0, key="rp_amount", format="%g")
            st.text_input(t("note"), key="rp_note")
            st.button(t("save"), type="primary", use_container_width=True, key="rp_btn", on_click=_repay, args=(cid,))
        with c2, st.container(border=True):
            st.markdown(f"**{t('ud_credit')}**")
            st.number_input(t("amount"), min_value=0.0, step=10.0, key="cr_amount", format="%g")
            st.text_input(t("note"), key="cr_note")
            st.button(t("save"), use_container_width=True, key="cr_btn", on_click=_credit, args=(cid,))
        ui.heading("ud_history")
        hist = udhaar.ledger_for(cid)
        if hist.empty:
            st.info(t("ud_none"))
        else:
            view = hist[["created_at", "type", "amount", "note"]].copy()
            view["type"] = view["type"].map(lambda x: t(x))
            view.columns = [t("date"), t("type"), t("amount"), t("note")]
            st.dataframe(view, hide_index=True, use_container_width=True)

    with st.expander(t("ud_add_cust")):
        st.text_input(t("name"), key="nc_name")
        st.text_input(t("name_ta"), key="nc_ta")
        st.text_input(t("phone"), key="nc_phone")
        st.button(t("add"), type="primary", use_container_width=True, key="nc_btn", on_click=_add_customer)
