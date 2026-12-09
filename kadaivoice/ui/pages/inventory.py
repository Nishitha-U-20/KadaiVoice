import streamlit as st

from kadaivoice.formatting import inr, inr0
from kadaivoice.i18n import t, unit
from kadaivoice.services import inventory
from kadaivoice.ui import components as ui


def _add() -> None:
    ss = st.session_state
    try:
        inventory.add_product(ss.get("np_name", ""), ss.get("np_ta", ""), ss.get("np_alias", ""), ss["np_unit"],
                              ss["np_price"], ss["np_cost"], ss["np_stock"], ss["np_alert"])
    except ValueError as exc:
        ui.set_flash("err", f"{t('error_prefix')}: {exc}")
        return
    ui.set_flash("ok", t("saved_product"))
    for k in ("np_name", "np_ta", "np_alias"):
        ss[k] = ""


def _restock(pid: int) -> None:
    try:
        inventory.restock(pid, st.session_state["rs_qty"])
    except ValueError as exc:
        ui.set_flash("err", f"{t('error_prefix')}: {exc}")
        return
    st.session_state["rs_qty"] = 0.0
    ui.set_flash("ok", t("saved_stock"))


def _prices(pid: int) -> None:
    try:
        inventory.update_prices(pid, st.session_state[f"pr_price_{pid}"], st.session_state[f"pr_cost_{pid}"])
    except ValueError as exc:
        ui.set_flash("err", f"{t('error_prefix')}: {exc}")
        return
    ui.set_flash("ok", t("saved_price"))


def render() -> None:
    ui.heading("st_title")
    ui.flash()
    df = inventory.products_df()
    low = df[df["low"]] if not df.empty else df
    ui.metric_grid([
        {"icon": "📦", "tone": "green", "label": t("st_items"), "value": str(len(df)), "sub": ""},
        {"icon": "⚠️", "tone": "red", "label": t("m_stock"), "value": str(len(low)), "sub": "", "alert": len(low) > 0},
        {"icon": "💰", "tone": "indigo", "label": t("st_value"), "value": inr0(inventory.stock_value_at_cost()), "sub": ""},
    ])
    if len(low):
        ui.heading("stock_alerts")
        ui.stock_rows(low.sort_values("stock_qty"))

    only_low = st.toggle(t("st_only_low"), key="only_low")
    view = low if only_low else df
    if not view.empty:
        table = view.assign(
            status=view["low"].map({True: "🔴 " + t("low"), False: "🟢 " + t("ok")}),
            unit_label=view["unit"].map(unit),
        )[["name", "name_ta", "stock_qty", "unit_label", "price", "cost_price", "status"]]
        table.columns = [t("product"), t("tamil_name"), t("stock"), t("unit"), t("price"), t("cost"), t("status")]
        st.dataframe(table, hide_index=True, use_container_width=True)

    if df.empty:
        st.info(t("no_low"))
    else:
        by_id = {r["id"]: r for r in df.to_dict("records")}
        pick = st.selectbox(t("product"), list(by_id), format_func=lambda i: ui.display_name(by_id[i]), key="st_pick")
        c1, c2 = st.columns(2)
        with c1, st.container(border=True):
            st.markdown(f"**{t('st_restock')}**")
            st.number_input(f"{t('qty_added')} ({unit(by_id[pick]['unit'])})", min_value=0.0, step=1.0, key="rs_qty", format="%g")
            st.button(t("save"), type="primary", use_container_width=True, key="rs_btn", on_click=_restock, args=(pick,))
        with c2, st.container(border=True):
            st.markdown(f"**{t('st_prices')}**")
            st.number_input(t("price"), min_value=0.0, step=1.0, value=float(by_id[pick]["price"]), key=f"pr_price_{pick}", format="%g")
            st.number_input(t("cost"), min_value=0.0, step=1.0, value=float(by_id[pick]["cost_price"]), key=f"pr_cost_{pick}", format="%g")
            st.button(t("save"), use_container_width=True, key="pr_btn", on_click=_prices, args=(pick,))

    with st.expander(t("st_add")):
        st.text_input(t("name"), key="np_name")
        st.text_input(t("name_ta"), key="np_ta")
        st.text_input(t("aliases"), key="np_alias", placeholder="arisi, rice")
        a, b, c = st.columns(3)
        a.selectbox(t("unit"), inventory.UNITS, key="np_unit", format_func=unit)
        b.number_input(t("price"), min_value=0.0, step=1.0, key="np_price", format="%g")
        c.number_input(t("cost"), min_value=0.0, step=1.0, key="np_cost", format="%g")
        d, e = st.columns(2)
        d.number_input(t("stock"), min_value=0.0, step=1.0, key="np_stock", format="%g")
        e.number_input(t("alert_at"), min_value=0.0, step=1.0, value=5.0, key="np_alert", format="%g")
        st.button(t("add"), type="primary", use_container_width=True, key="np_btn", on_click=_add)
