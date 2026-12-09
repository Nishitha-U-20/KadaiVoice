"""Home = the microphone. Nothing else is on screen until the shopkeeper says or asks something."""
import streamlit as st

from kadaivoice import config
from kadaivoice.i18n import t
from kadaivoice.nlp.lexicon import SAY_EXAMPLES
from kadaivoice.services import assistant
from kadaivoice.ui import answer
from kadaivoice.voice.component import listener


def _process(text: str, utt_id=None) -> None:
    ss = st.session_state
    res = assistant.handle(text, ss.get("last_action"))
    _publish(res, utt_id)


def _publish(res, utt_id=None) -> None:
    ss = st.session_state
    ss["result"] = res
    ss["last_action"] = res.last_action
    ss["reply_seq"] = ss.get("reply_seq", 0) + 1
    ss["reply"] = {"id": ss["reply_seq"], "for_id": utt_id, "ta": res.ta, "en": res.en}


def _undo() -> None:
    res = assistant.undo_last(st.session_state.get("last_action"), t("undo"))
    _publish(res)


def _typed() -> None:
    text = st.session_state.get("typed_cmd", "").strip()
    st.session_state["typed_cmd"] = ""
    if text:
        _process(text)


def render() -> None:
    ss = st.session_state
    speak = "en" if ss.get("lang") == "en" else "ta"
    heard = listener(ss.get("reply"), speak)
    if heard and heard.get("id") != ss.get("last_utt"):
        ss["last_utt"] = heard["id"]
        _process(heard.get("text", ""), heard["id"])
        st.rerun()  # hand the reply back to the mic so it is spoken

    answer.render(ss.get("result"), _undo)

    if ss.get("result") is None:
        mode = ss.get("lang", config.DEFAULT_LANG)
        st.markdown(f'<div class="kv-say"><b>{t("say_title")}</b></div>', unsafe_allow_html=True)
        for en, ta in SAY_EXAMPLES:
            text = en if mode == "en" else ta if mode == "ta" else f"{en}  ·  {ta}"
            st.markdown(f'<div class="kv-bubble-sm">“{text}”</div>', unsafe_allow_html=True)

    with st.expander(t("type_instead")):
        st.text_input(t("command"), key="typed_cmd", placeholder=t("command_ph"), on_change=_typed)
