"""ASTRA: Advanced Space Technology and Research Assistant chat page + Checking Field."""

import html
import time

import streamlit as st

from utils.astra_engine import SUGGESTED_QUESTIONS, ask_astra
from utils.audio_fx import play_sfx
from utils.loaders import render_loader
from utils.styles import render_page_header
from utils.validators import check_chat_prompt
from utils.voice import render_voice_controls


def _handle_prompt(prompt: str, use_api: bool) -> bool:
    valid, cleaned, msg = check_chat_prompt(prompt)
    if not valid and not cleaned:
        st.session_state.astra_check_warn = msg
        return False
    if not valid and cleaned:
        st.session_state.astra_check_warn = msg
    else:
        st.session_state.astra_check_warn = ""

    st.session_state.astra_history.append({"role": "user", "content": cleaned})
    loader_slot = st.empty()
    render_loader(loader_slot, "ASTRA is thinking across the cosmos...")
    t0 = time.perf_counter()
    reply, mode = ask_astra(cleaned, use_api=use_api)
    elapsed = time.perf_counter() - t0
    loader_slot.empty()
    st.session_state.astra_history.append({
        "role": "assistant",
        "content": reply,
        "mode": mode,
        "elapsed": elapsed,
        "id": f"astra_{len(st.session_state.astra_history)}_{elapsed:.4f}",
    })
    st.session_state.session_astra_msgs = int(st.session_state.get("session_astra_msgs", 0)) + 1
    st.session_state.astra_pending_sfx = "scan"
    return True


def render(navigate=None) -> None:
    render_page_header(
        "AI Space Assistant –",
        "ASTRA",
        "Advanced Space Technology and Research Assistant — ask me anything about the cosmos!",
    )

    st.session_state.setdefault(
        "astra_history",
        [
            {
                "role": "assistant",
                "content": (
                    "Hello, Explorer! I'm **ASTRA** — your *Advanced Space Technology and Research Assistant*. 🤖✨\n\n"
                    "Click a suggested question below or type your own question about space!"
                ),
                "mode": "Offline Knowledge Base",
            }
        ],
    )

    use_api = False

    # Suggested clickable questions (use on_click callback to avoid rerun loops)
    st.caption("Suggested Questions:")
    sq_cols = st.columns(len(SUGGESTED_QUESTIONS))
    for i, (col, q) in enumerate(zip(sq_cols, SUGGESTED_QUESTIONS)):
        with col:
            st.button(
                q,
                key=f"astra_sq_{i}",
                on_click=_handle_prompt,
                args=(q, use_api),
                use_container_width=True,
            )

    # Read chat input BEFORE rendering transcript so new messages appear instantly without extra st.rerun()
    prompt = st.chat_input("Ask ASTRA anything about space...", key="astra_chat_input")
    if prompt is not None:
        _handle_prompt(prompt, use_api)

    warn = st.session_state.pop("astra_check_warn", "")
    if warn:
        st.markdown(f'<span class="check-pill-warn">⚠ {html.escape(warn)}</span>', unsafe_allow_html=True)

    sfx = st.session_state.pop("astra_pending_sfx", None)
    if sfx:
        play_sfx(sfx)

    # Bounded scrollable Liquid Glass chat viewport with auto-scroll anchor
    with st.container(height=420, border=True):
        st.markdown('<div class="astra-chat-marker"></div>', unsafe_allow_html=True)
        for msg in st.session_state.astra_history:
            avatar = "🧑‍🚀" if msg["role"] == "user" else "🤖"
            with st.chat_message(msg["role"], avatar=avatar):
                st.markdown(msg["content"])
        st.markdown(
            f'<div class="astra-chat-end" data-count="{len(st.session_state.astra_history)}"></div>',
            unsafe_allow_html=True,
        )

    # Voice controls for ASTRA's latest reply
    latest_bot = next((m for m in reversed(st.session_state.astra_history) if m["role"] == "assistant"), None)
    if latest_bot:
        render_voice_controls(
            latest_bot["content"],
            key_prefix="astra_latest",
            auto_key=latest_bot.get("id"),
        )

    if len(st.session_state.astra_history) > 1:
        def _clear_chat() -> None:
            st.session_state.astra_history = st.session_state.astra_history[:1]
        st.button("🧹  Clear Chat", key="astra_clear", on_click=_clear_chat)
