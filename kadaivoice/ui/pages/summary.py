from html import escape

import streamlit as st

from kadaivoice import config
from kadaivoice.formatting import inr, inr0
from kadaivoice.i18n import t
from kadaivoice.services import summary
from kadaivoice.ui import components as ui


def render() -> None:
    ui.heading("su_title")
    day = st.date_input(t("su_pick"), value=config.today(), max_value=config.today(), key="su_day")
    s = summary.build(day)
    m = s["metrics"]
    ui.metric_grid([
        {"icon": "🧾", "tone": "green", "label": t("m_sales"), "value": inr0(m["sales"]), "sub": t("m_bills", n=m["bills"])},
        {"icon": "💵", "tone": "green", "label": t("su_cash"), "value": inr0(m["cash"] + m["upi"]), "sub": ""},
        {"icon": "📒", "tone": "red", "label": t("su_given"), "value": inr0(m["udhaar_given"]), "sub": t("su_collected") + " " + inr(m["repaid"])},
        {"icon": "💸", "tone": "amber", "label": t("m_expenses"), "value": inr0(m["expenses"]), "sub": ""},
        {"icon": "📈", "tone": "indigo", "label": t("m_profit"), "value": inr0(m["profit"]),
         "sub": t("su_gross") + " " + inr(m["gross_profit"]), "negative": m["profit"] < 0},
    ])
    ui.heading("su_text")
    mode = st.session_state.get("lang", config.DEFAULT_LANG)
    texts = [s["text_en"]] if mode == "en" else [s["text_ta"]] if mode == "ta" else [s["text_en"], s["text_ta"]]
    for txt in texts:
        st.markdown(f'<div class="kv-summary">{escape(txt)}</div><div style="height:.6rem"></div>', unsafe_allow_html=True)
    st.download_button(t("su_download"), summary.csv_bytes(day), file_name=f"kadaivoice-summary-{day.isoformat()}.csv",
                       mime="text/csv", use_container_width=True)

    ui.heading("top_items")
    if not s["top"].empty:
        top = s["top"][["name", "qty", "unit", "revenue"]].copy()
        top.columns = [t("product"), t("qty"), t("unit"), t("amount")]
        st.dataframe(top, hide_index=True, use_container_width=True)
    ui.heading("su_bills")
    if s["sales"].empty:
        st.info(t("no_sales_today"))
    else:
        sales = s["sales"][["created_at", "customer", "items", "payment_mode", "total"]].copy()
        sales["created_at"] = sales["created_at"].str[11:16]
        sales["payment_mode"] = sales["payment_mode"].map(lambda x: t(x))
        sales.columns = [t("time"), t("customer"), t("product"), t("payment"), t("total")]
        st.dataframe(sales, hide_index=True, use_container_width=True)
    ui.heading("su_exp")
    if s["expenses"].empty:
        st.info(t("ex_none"))
    else:
        ex = s["expenses"][["category", "amount", "note"]].copy()
        ex.columns = [t("category"), t("amount"), t("note")]
        st.dataframe(ex, hide_index=True, use_container_width=True)
