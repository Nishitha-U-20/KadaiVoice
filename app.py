"""KadaiVoice: hands-free voice shop book for small kirana stores. Run: streamlit run app.py"""
import streamlit as st

st.set_page_config(page_title="KadaiVoice · கடை வாய்ஸ்", page_icon="🎙️", layout="centered", initial_sidebar_state="collapsed")

from kadaivoice import config  # noqa: E402
from kadaivoice.db.seed import bootstrap  # noqa: E402
from kadaivoice.i18n import t  # noqa: E402
from kadaivoice.ui import theme  # noqa: E402
from kadaivoice.ui.pages import customers, expenses, home, inventory, summary, voice_sale  # noqa: E402

# Screens other than Home are only reached from the menu; the mic on Home does most of the work.
PAGES = {
    "home": ("🎙️", "nav_home", home.render),
    "udhaar": ("📒", "nav_udhaar", customers.render),
    "stock": ("📦", "nav_stock", inventory.render),
    "expenses": ("💸", "nav_expenses", expenses.render),
    "summary": ("🧾", "nav_summary", summary.render),
    "manual": ("✍️", "nav_manual", voice_sale.render),
}
LANGS = {"both": "EN + தமிழ்", "en": "English", "ta": "தமிழ்"}


@st.cache_resource(show_spinner=False)
def _init() -> bool:
    bootstrap()
    return True


def _go(page: str) -> None:
    st.session_state["nav"] = page


def main() -> None:
    _init()
    st.session_state.setdefault("lang", config.DEFAULT_LANG)
    st.session_state.setdefault("nav", "home")
    theme.inject()
    page = st.session_state["nav"]

    brand, menu = st.columns([4, 2], vertical_alignment="center")
    shop = config.SHOP_NAME_TA if st.session_state["lang"] == "ta" else config.SHOP_NAME
    brand.markdown(f'<div class="kv-brand"><div class="kv-logo">🛒</div><div><b>{shop}</b><small>KadaiVoice</small></div></div>',
                   unsafe_allow_html=True)
    with menu.popover(f"☰ {t('menu')}", use_container_width=True):
        for key, (icon, label, _fn) in PAGES.items():
            st.button(f"{icon} {t(label)}", key=f"menu_{key}", on_click=_go, args=(key,), use_container_width=True,
                      type="primary" if key == page else "secondary")
        st.markdown(f"**{t('language')}**")
        st.radio("lang", list(LANGS), key="lang", horizontal=True, label_visibility="collapsed", format_func=LANGS.get)

    if page != "home":
        st.button(f"← {t('back_mic')}", key="back_home", on_click=_go, args=("home",))
    PAGES[page][2]()


main()
