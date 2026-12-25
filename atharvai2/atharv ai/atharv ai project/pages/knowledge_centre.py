"""Interactive Space Knowledge Centre with 7 illustrated topics + Checking Field."""

import html
import os

import streamlit as st

from utils.knowledge_data import SPACE_TOPICS
from utils.loaders import render_loader
from utils.styles import img_to_b64, render_page_header, show_image
from utils.validators import check_search_query, record_topic_view
from utils.voice import render_voice_controls


def _clear_search() -> None:
    st.session_state.kc_search_input = ""


def _select_topic(idx: int, topic_key: str, clear_search: bool = False) -> None:
    st.session_state.kc_selected = idx
    record_topic_view(topic_key)
    if clear_search:
        st.session_state.kc_search_input = ""


def render(navigate=None) -> None:
    render_page_header(
        "Space",
        "Knowledge Centre",
        "Click any topic below to explore simple definitions, formation, facts, and real examples!",
    )

    st.session_state.setdefault("kc_selected", 0)
    st.session_state.setdefault("kc_search_input", "")

    # Search filter with Checking Field, safe HTML escaping, and real timing
    sc_l, sc_r = st.columns([4.4, 0.85], gap="small")
    with sc_l:
        raw_query = st.text_input(
            "Search Space Topics",
            placeholder="🔎 Search galaxies, black holes, fusion, Mars, exoplanets...",
            label_visibility="collapsed",
            key="kc_search_input",
        )
    with sc_r:
        st.button(
            "🧹 Clear",
            key="kc_clear_btn",
            on_click=_clear_search,
            use_container_width=True,
            disabled=not raw_query.strip(),
        )

    valid_q, query, check_msg = check_search_query(raw_query)
    if raw_query.strip():
        pill_cls = "check-pill-ok" if valid_q else "check-pill-warn"
        icon = "✓" if valid_q else "⚠"
        st.markdown(
            f'<span class="{pill_cls}">{icon} {html.escape(check_msg)}</span>',
            unsafe_allow_html=True,
        )

    loader_slot = st.empty()
    if query:
        render_loader(loader_slot, f"Searching cosmos for '{query[:24]}'...")
        q = query.lower()
        filtered = [
            (i, tp) for i, tp in enumerate(SPACE_TOPICS)
            if q in " ".join([
                tp["title"], tp["tag"], tp["definition"], tp["formation"],
                " ".join(tp["characteristics"]), " ".join(tp["facts"]), tp["examples"],
            ]).lower()
        ]
        loader_slot.empty()
    else:
        filtered = list(enumerate(SPACE_TOPICS))

    if query:
        if not filtered:
            st.info("No exact topic match found — try words like *stars*, *gravity*, *rings*, or *fusion*.")
            st.button("↺ Show All 7 Topics", key="kc_show_all_empty", on_click=_clear_search)
            return
        if st.session_state.kc_selected not in [i for i, _ in filtered]:
            st.session_state.kc_selected = filtered[0][0]

    # Interactive topic selector pills
    cols = st.columns(len(filtered))
    for col, (i, topic) in zip(cols, filtered):
        with col:
            active = st.session_state.kc_selected == i
            st.button(
                f"{topic['emoji']} {topic['title']}",
                key=f"kc_btn_{i}",
                type="primary" if active else "secondary",
                on_click=_select_topic,
                args=(i, topic["key"], False),
                use_container_width=True,
            )

    topic = SPACE_TOPICS[st.session_state.kc_selected]
    record_topic_view(topic["key"])

    # Detailed interactive view
    with st.container(border=True):
        st.markdown('<div class="glass-marker"></div>', unsafe_allow_html=True)
        c_img, c_info = st.columns([1, 1.3], gap="large")
        with c_img:
            if os.path.exists(topic["image"]):
                show_image(topic["image"], caption=topic["title"], full_width=True)
        with c_info:
            chars_html = "".join(f"<li>{c}</li>" for c in topic["characteristics"])
            facts_html = "".join(f"<li>⭐ {f}</li>" for f in topic["facts"])
            st.markdown(
                f"""
                <span class="card-tag" style="border-color:{topic['color']}; color:{topic['color']};">{topic['tag']}</span>
                <h2 style="margin:0.15rem 0 0.5rem 0; color:#f8fafc;">{topic['emoji']} {topic['title']}</h2>
                <div class="about-box" style="margin-bottom:0.7rem;">
                  <div class="about-title" style="color:#38bdf8;">📘 Simple Definition</div>
                  <p class="about-text">{topic['definition']}</p>
                </div>
                <div class="about-box" style="margin-bottom:0.7rem;">
                  <div class="about-title" style="color:#c084fc;">🔭 How It Forms / Works</div>
                  <p class="about-text">{topic['formation']}</p>
                </div>
                <div class="about-box" style="margin-bottom:0.7rem;">
                  <div class="about-title" style="color:#4ade80;">✨ Key Characteristics</div>
                  <ul class="about-text" style="padding-left:1.15rem; margin:0.2rem 0 0 0;">{chars_html}</ul>
                </div>
                <div class="about-box" style="margin-bottom:0.7rem;">
                  <div class="about-title" style="color:#fbbf24;">🌟 Interesting Facts</div>
                  <ul class="about-text" style="padding-left:1.15rem; margin:0.2rem 0 0 0;">{facts_html}</ul>
                </div>
                <p style="font-size:0.88rem; color:#cbd5f5; margin:0.2rem 0 0 0;">
                  <b style="color:#a78bfa;">Real Examples:</b> {topic['examples']}
                </p>
                """,
                unsafe_allow_html=True,
            )
            kc_speech = f"{topic['title']}. {topic['definition']} Key fact: {topic['facts'][0]}"
            render_voice_controls(
                kc_speech,
                key_prefix=f"kc_voice_{topic['key']}",
                auto_key=f"kc:{topic['key']}:{query.lower()}" if query else None,
            )

    st.markdown("### 🌌 All Space Topics")
    for row_start in range(0, len(SPACE_TOPICS), 4):
        grid = st.columns(4, gap="medium")
        for col_idx, item_idx in enumerate(range(row_start, min(row_start + 4, len(SPACE_TOPICS)))):
            item = SPACE_TOPICS[item_idx]
            with grid[col_idx]:
                with st.container(key=f"kc_topic_card_{item_idx}"):
                    t_uri = img_to_b64(item["image"]) if os.path.exists(item["image"]) else ""
                    img_html = (
                        f'<img class="kc-card-img" src="{t_uri}" alt="{html.escape(item["title"])}">'
                        if t_uri
                        else ""
                    )
                    st.markdown(
                        f'<div class="kc-card-img-wrap">{img_html}</div>'
                        f'<div class="kc-card-meta">'
                        f'<div class="kc-card-title">{item["emoji"]} {html.escape(item["title"])}</div>'
                        f'<div class="kc-card-tag">{html.escape(item["tag"])}</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
                    st.button(
                        "Read More",
                        key=f"kc_card_{item_idx}",
                        on_click=_select_topic,
                        args=(item_idx, item["key"], True),
                        use_container_width=True,
                    )
