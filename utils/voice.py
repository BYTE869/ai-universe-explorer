"""Reliable Web Speech API (TTS) voice reader with Chromium cancel-race fix."""

import json
import re

import streamlit as st
import streamlit.components.v1 as components


def _clean_for_speech(text: str) -> str:
    """Strip markdown, links, HTML tags, and emojis for natural speech."""
    cleaned = re.sub(r"<[^>]+>", " ", text)
    cleaned = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cleaned)
    cleaned = re.sub(r"[*_`#>]+", "", cleaned)
    cleaned = re.sub(r"[^\x00-\x7F]+", " ", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()[:700]


def _emit_voice_js(action: str, text: str = "") -> None:
    payload = json.dumps(_clean_for_speech(text)) if action == "speak" else '""'
    components.html(
        f"""<script>
        (function () {{
          try {{
            if (window.frameElement) window.frameElement.style.display = "none";
            const win = window.parent;
            const ss = win.speechSynthesis;
            if (!ss) return;
            if (win.__ASTRA_TTS_TIMER__) {{
              clearTimeout(win.__ASTRA_TTS_TIMER__);
              win.__ASTRA_TTS_TIMER__ = null;
            }}
            ss.cancel();
            if ("{action}" === "stop") return;
            const msg = {payload};
            if (!msg) return;
            // Small delay prevents Chromium/Edge from dropping speech right after cancel()
            win.__ASTRA_TTS_TIMER__ = setTimeout(() => {{
              try {{
                if (ss.paused) ss.resume();
                const u = new win.SpeechSynthesisUtterance(msg);
                const voices = ss.getVoices ? ss.getVoices() : [];
                const en = voices.find((v) => v.lang && v.lang.toLowerCase().startsWith("en"));
                if (en) u.voice = en;
                u.rate = 1.0;
                u.pitch = 1.0;
                ss.speak(u);
              }} catch (e) {{}}
            }}, 45);
          }} catch (e) {{}}
        }})();
        </script>""",
        height=0,
        width=0,
    )


def speak_text(text: str) -> None:
    """Read text aloud via the browser's built-in SpeechSynthesis API."""
    if text and text.strip():
        _emit_voice_js("speak", text)


def stop_speaking() -> None:
    """Stop any active browser voice playback immediately."""
    _emit_voice_js("stop")


def render_voice_controls(text: str, key_prefix: str, auto_key: str | None = None) -> None:
    """Render Speak / Stop buttons and optional one-shot Auto-Speak."""
    if not text.strip():
        return
    c1, c2, _ = st.columns([0.55, 0.45, 2.2])
    with c1:
        speak_clicked = st.button("🔊 Speak", key=f"{key_prefix}_speak", use_container_width=True)
    with c2:
        stop_clicked = st.button("⏹ Stop", key=f"{key_prefix}_stop", use_container_width=True)

    if stop_clicked:
        stop_speaking()
    elif speak_clicked:
        speak_text(text)
    elif auto_key and st.session_state.get("auto_speak", False):
        if st.session_state.get("last_auto_spoken") != auto_key:
            st.session_state.last_auto_spoken = auto_key
            speak_text(text)
