"""Entry point for AI UNIVERSE EXPLORER — Sidebar-Free Shell, Themes & Single Source of Truth."""

import streamlit as st

from pages import astra_assistant, astronomy_quiz, galaxy_classifier, home, knowledge_centre
from utils.audio_fx import init_audio
from utils.styles import inject_theme
from utils.validators import get_session_summary, init_session, reset_explorer_session

st.set_page_config(
    page_title="Galaxion",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="collapsed",
)

init_session()
st.session_state.setdefault("page", st.session_state.get("active_page", "home"))
st.session_state.setdefault("theme", "night")

NAV_KEYS = ("home", "classifier", "knowledge", "quiz", "astra")
THEME_KEYS = ("night", "aurora", "nebula", "christmas")


def _nav_to(page_key: str) -> None:
    if page_key in NAV_KEYS and st.session_state.page != page_key:
        st.session_state.page = page_key
        st.session_state.active_page = page_key
        st.session_state.pending_whoosh = True


def navigate(page_key: str) -> None:
    _nav_to(page_key)


def _flip_toggle(key: str) -> None:
    st.session_state[key] = not bool(st.session_state.get(key, False))


def _set_theme(theme_key: str) -> None:
    if theme_key not in THEME_KEYS:
        return
    prev = st.session_state.get("theme", "night")
    st.session_state.theme = theme_key
    if theme_key == "christmas" and prev != "christmas":
        st.session_state._pending_sfx = "jingle"
    elif prev != theme_key:
        st.session_state._pending_sfx = "whoosh"


def _render_nav_bridge() -> None:
    """Off-screen real Streamlit button bridge for header, theme switcher & bottom dock."""
    with st.container(key="nav_bridge"):
        st.markdown('<div class="nav-bridge-marker"></div>', unsafe_allow_html=True)
        cols = st.columns(13)
        for col, key in zip(cols[:5], NAV_KEYS):
            with col:
                st.button(f"u_nav_{key}", key=f"bridge_nav_{key}", on_click=_nav_to, args=(key,))
        with cols[5]:
            st.button("u_act_sfx", key="bridge_toggle_sfx", on_click=_flip_toggle, args=("sfx_enabled",))
        with cols[6]:
            st.button("u_act_voice", key="bridge_toggle_voice", on_click=_flip_toggle, args=("auto_speak",))
        with cols[7]:
            st.button("u_act_sky", key="bridge_toggle_sky", on_click=_flip_toggle, args=("motion_3d",))
        with cols[8]:
            st.button("u_act_reset", key="bridge_reset_session", on_click=reset_explorer_session)
        for col, tkey in zip(cols[9:13], THEME_KEYS):
            with col:
                st.button(f"u_theme_{tkey}", key=f"bridge_theme_{tkey}", on_click=_set_theme, args=(tkey,))


def main() -> None:
    _render_nav_bridge()

    page = st.session_state.get("page", "home")
    st.session_state.active_page = page
    theme = st.session_state.get("theme", "night")
    sfx = bool(st.session_state.get("sfx_enabled", True))
    auto_speak = bool(st.session_state.get("auto_speak", False))
    motion_3d = bool(st.session_state.get("motion_3d", True))

    if st.session_state.pop("pending_whoosh", False):
        st.session_state._pending_sfx = "whoosh"
    init_audio(enabled=sfx)
    inject_theme(
        motion_3d=motion_3d,
        active_page=page,
        sfx_enabled=sfx,
        auto_speak=auto_speak,
        theme=theme,
        session_summary=get_session_summary(),
    )

    if page == "home":
        home.render(navigate)
    elif page == "classifier":
        galaxy_classifier.render(navigate)
    elif page == "knowledge":
        knowledge_centre.render(navigate)
    elif page == "quiz":
        astronomy_quiz.render(navigate)
    else:
        astra_assistant.render(navigate)


if __name__ == "__main__":
    main()
