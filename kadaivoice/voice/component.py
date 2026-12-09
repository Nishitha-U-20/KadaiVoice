"""Always-on microphone for the home screen.

How it works (honest version):
  * The page runs the browser's built-in speech recognition (Web Speech API) continuously and restarts it
    whenever the browser stops it, so the shopkeeper can speak at any time.
  * Every finished sentence is sent to this app (Streamlit custom component, no extra packages).
  * The app records or answers it and sends back the reply, which the browser reads aloud with the
    device's own text-to-speech voice (Tamil if the device has one, otherwise English).

Limits that come from browsers, not from this app: Chrome or Edge only; the first visit needs the
microphone permission and one tap; the tab must stay open; recognition needs internet; and the
device needs a Tamil voice installed to speak Tamil (Edge on Windows has good ones).
"""
from pathlib import Path

import streamlit.components.v1 as components

from kadaivoice.i18n import t

_listener = components.declare_component("kadai_listener", path=str(Path(__file__).parent / "frontend"))


def listener(reply: dict | None, speak: str, key: str = "listener"):
    """Render the mic. Returns {'id': int, 'text': str} when a new sentence was heard, else None."""
    ui = {
        "tap": t("mic_tap_start"), "listening": t("mic_listening_now"), "thinking": t("mic_thinking"),
        "speaking": t("mic_speaking"), "paused": t("mic_paused"), "denied": t("mic_denied"),
        "network": t("mic_network"), "unsupported": t("mic_unsupported"),
        "denied_help": t("mic_denied_help"), "unsupported_help": t("mic_unsupported_help"),
        "no_tamil_voice": t("mic_no_tamil_voice"), "unlock_help": t("mic_unlock_help"),
        "lang_ta": "தமிழ்", "lang_en": "English", "sound_on": t("sound_on"), "sound_off": t("sound_off"),
    }
    return _listener(reply=reply, speak=speak, ui=ui, key=key, default=None)
