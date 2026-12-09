"""Small reusable HTML/Streamlit building blocks. All user data is escaped before it enters HTML."""
from html import escape

import streamlit as st

from kadaivoice import config
from kadaivoice.formatting import inr
from kadaivoice.i18n import cat, t, unit


def heading(key: str, sub: str = "") -> None:
    small = f"<small>{escape(sub)}</small>" if sub else ""
    st.markdown(f'<div class="kv-h">{escape(t(key))}{small}</div>', unsafe_allow_html=True)


def hero(example: str) -> None:
    hour = config.now().hour
    greet = t("greet_morning" if hour < 12 else "greet_afternoon" if hour < 17 else "greet_evening")
    shop = config.SHOP_NAME_TA if st.session_state.get("lang") == "ta" else config.SHOP_NAME
    date = config.now().strftime("%A, %d %B %Y")
    st.markdown(
        f"""<div class="kv-hero">
        <div class="kv-greet">{escape(greet)}</div>
        <h1>{escape(shop)}</h1>
        <div class="kv-date">{escape(date)}</div>
        <div class="kv-bubble">“{escape(example)}”<small>{escape(t('hero_say'))}</small></div>
        </div>""",
        unsafe_allow_html=True,
    )


def metric_grid(cards: list[dict]) -> None:
    html = ['<div class="kv-grid">']
    for c in cards:
        neg = " neg" if c.get("negative") else ""
        alert = " alert" if c.get("alert") else ""
        html.append(
            f'<div class="kv-card{alert}"><div class="kv-chip {c["tone"]}">{c["icon"]}</div>'
            f'<div class="lbl">{escape(c["label"])}</div><div class="val{neg}">{escape(c["value"])}</div>'
            f'<div class="sub">{escape(c.get("sub", ""))}</div></div>'
        )
    html.append("</div>")
    st.markdown("".join(html), unsafe_allow_html=True)


def notebook(rows: list[tuple[str, str, str, bool]], empty_key: str = "no_dues") -> None:
    """The udhaar book: ruled-paper rows of (name, sub-name, amount text, is_clear)."""
    if not rows:
        st.markdown(f'<div class="kv-note"><div class="kv-empty">{escape(t(empty_key))}</div></div>', unsafe_allow_html=True)
        return
    body = "".join(
        f'<div class="kv-row"><span class="who">{escape(n)}<small>{escape(s)}</small></span>'
        f'<span class="amt{" ok" if ok else ""}">{escape(a)}</span></div>'
        for n, s, a, ok in rows
    )
    st.markdown(f'<div class="kv-note">{body}</div>', unsafe_allow_html=True)


def stock_rows(df) -> None:
    if df.empty:
        st.success(t("no_low"))
        return
    html = []
    for r in df.itertuples():
        pct = 0 if r.low_stock_threshold <= 0 else min(100, r.stock_qty / (r.low_stock_threshold * 2) * 100)
        name = r.name_ta if st.session_state.get("lang") == "ta" and r.name_ta else r.name
        html.append(
            f'<div class="kv-stock"><div class="top"><span>{escape(name)}</span>'
            f'<span>{escape(t("left", q=f"{r.stock_qty:g}", u=unit(r.unit)))}</span></div>'
            f'<div class="bar"><i style="width:{max(pct, 4):.0f}%"></i></div>'
            f'<small>{escape(t("min_level", q=f"{r.low_stock_threshold:g}"))}</small></div>'
        )
    st.markdown("".join(html), unsafe_allow_html=True)


def badge(text: str, tone: str) -> str:
    return f'<span class="kv-badge {tone}">{escape(text)}</span>'


def flash() -> None:
    """Show (once) the message left by a save action."""
    msg = st.session_state.pop("flash", None)
    if msg:
        kind, text = msg
        (st.success if kind == "ok" else st.error)(text, icon="✅" if kind == "ok" else "⚠️")


def set_flash(kind: str, text: str) -> None:
    st.session_state["flash"] = (kind, text)


def display_name(row: dict) -> str:
    if st.session_state.get("lang") == "ta" and row.get("name_ta"):
        return row["name_ta"]
    return row["name"]


__all__ = ["heading", "hero", "metric_grid", "notebook", "stock_rows", "badge", "flash", "set_flash", "display_name", "inr"]
