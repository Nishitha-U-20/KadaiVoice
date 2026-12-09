from kadaivoice import config
from kadaivoice.i18n.labels import LABELS, translate


def mode() -> str:
    try:
        import streamlit as st
        return st.session_state.get("lang", config.DEFAULT_LANG)
    except Exception:
        return config.DEFAULT_LANG


def t(key: str, **kw) -> str:
    return translate(key, mode(), **kw)


def t_en(key: str, **kw) -> str:
    return translate(key, "en", **kw)


def explain(code: str) -> str:
    """Turn a parser code like 'qty_assumed:Sugar' into a translated sentence."""
    name, _, rest = code.partition(":")
    args = dict(zip("abc", rest.split(":"))) if rest else {}
    key = f"e_{name}" if f"e_{name}" in LABELS else f"w_{name}"
    return t(key, **args) if key in LABELS else code


def cat(name: str) -> str:
    return t(f"cat_{name}") if f"cat_{name}" in LABELS else name


def unit(u: str) -> str:
    """kg / litre read the same to everyone, so bilingual mode shows the English unit only."""
    if f"unit_{u}" not in LABELS:
        return u
    return translate(f"unit_{u}", "ta" if mode() == "ta" else "en")


__all__ = ["t", "t_en", "explain", "cat", "unit", "mode", "LABELS"]
