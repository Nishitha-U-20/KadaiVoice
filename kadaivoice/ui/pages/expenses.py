import streamlit as st

from kadaivoice import config
from kadaivoice.formatting import inr, inr0
from kadaivoice.i18n import cat, t
from kadaivoice.services import expenses
from kadaivoice.ui import components as ui


def _save() -> None:
    ss = st.session_state
    try:
        expenses.record_expense(ss["ex_cat"], ss["ex_amount"], ss.get("ex_note", ""), ss["ex_day"])
    except ValueError as exc:
        ui.set_flash("err", f"{t('error_prefix')}: {exc}")
        return
    ui.set_flash("ok", t("saved_exp", v=inr(ss["ex_amount"])))
    ss["ex_amount"], ss["ex_note"] = 0.0, ""


def render() -> None:
    ui.heading("ex_title")
    ui.flash()
    with st.container(border=True):
        st.markdown(f"**{t('ex_add')}**")
        a, b = st.columns(2)
        a.selectbox(t("category"), expenses.CATEGORIES, key="ex_cat", format_func=cat)
        b.number_input(t("amount"), min_value=0.0, step=10.0, key="ex_amount", format="%g")
        c, d = st.columns([2, 1])
        c.text_input(t("note"), key="ex_note")
        d.date_input(t("date"), value=config.today(), max_value=config.today(), key="ex_day")
        st.button(t("save_exp"), type="primary", use_container_width=True, key="ex_btn", on_click=_save)

    df = expenses.recent(30)
    by_cat = expenses.by_category(30)
    ui.metric_grid([{"icon": "💸", "tone": "amber", "label": t("ex_total"), "value": inr0(df["amount"].sum() if not df.empty else 0), "sub": ""}])
    if df.empty:
        st.info(t("ex_none"))
        return
    ui.heading("ex_by_cat")
    ui.notebook([(cat(r.category), "", inr(r.amount), False) for r in by_cat.itertuples()])
    ui.heading("ex_list")
    view = df[["created_at", "category", "amount", "note"]].copy()
    view["created_at"] = view["created_at"].str[:16]
    view["category"] = view["category"].map(cat)
    view.columns = [t("date"), t("category"), t("amount"), t("note")]
    st.dataframe(view, hide_index=True, use_container_width=True)
