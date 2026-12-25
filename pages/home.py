"""Galaxion Home Page — Layout matching reference, keeping existing colors, background & navigation."""

import html

import streamlit as st

from utils.styles import img_to_b64
from utils.validators import check_explorer_name, get_session_summary


def _go(page_key: str) -> None:
    st.session_state.page = page_key
    st.session_state.active_page = page_key
    st.session_state.pending_whoosh = True


_WORDMARK_SVG = (
    '<svg class="gx-wordmark-svg" viewBox="0 0 432 92" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Galaxion">'
    '<defs>'
    '<linearGradient id="gx-wm-grad" x1="0%" y1="0%" x2="100%" y2="0%">'
    '<stop offset="0%" stop-color="#ffffff"/>'
    '<stop offset="60%" stop-color="#e2e8f0"/>'
    '<stop offset="100%" stop-color="#94a3b8"/>'
    '</linearGradient>'
    '<linearGradient id="gx-ring-grad" x1="0%" y1="100%" x2="100%" y2="0%">'
    '<stop offset="0%" stop-color="#94a3b8" stop-opacity="0.35"/>'
    '<stop offset="50%" stop-color="#ffffff" stop-opacity="0.98"/>'
    '<stop offset="100%" stop-color="#cbd5e1" stop-opacity="0.4"/>'
    '</linearGradient>'
    '</defs>'
    '<text x="0" y="70" font-family="\'Space Grotesk\',\'Inter\',system-ui,sans-serif" font-size="76" font-weight="700" letter-spacing="4" fill="url(#gx-wm-grad)">GALAXI</text>'
    '<circle cx="314" cy="44" r="24" fill="none" stroke="url(#gx-wm-grad)" stroke-width="9"/>'
    '<ellipse cx="314" cy="44" rx="39" ry="12" transform="rotate(-32 314 44)" fill="none" stroke="url(#gx-ring-grad)" stroke-width="3.2"/>'
    '<path d="M343 16 L345.4 22.2 L351.5 24.5 L345.4 26.8 L343 33 L340.6 26.8 L334.5 24.5 L340.6 22.2 Z" fill="#ffffff"/>'
    '<text x="357" y="70" font-family="\'Space Grotesk\',\'Inter\',system-ui,sans-serif" font-size="76" font-weight="700" letter-spacing="4" fill="url(#gx-wm-grad)">N</text>'
    '</svg>'
)

_HERO_ASTRO_SVG = (
    '<svg class="gx-hero-astro-svg" viewBox="0 0 360 310" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
    '<defs>'
    '<linearGradient id="ha-suit" x1="15%" y1="0%" x2="85%" y2="100%">'
    '<stop offset="0%" stop-color="#f8fafc"/>'
    '<stop offset="52%" stop-color="#cbd5e1"/>'
    '<stop offset="100%" stop-color="#475569"/>'
    '</linearGradient>'
    '<linearGradient id="ha-visor" x1="15%" y1="10%" x2="85%" y2="90%">'
    '<stop offset="0%" stop-color="#e2e8f0"/>'
    '<stop offset="28%" stop-color="#64748b"/>'
    '<stop offset="66%" stop-color="#0f172a"/>'
    '<stop offset="100%" stop-color="#020617"/>'
    '</linearGradient>'
    '<radialGradient id="ha-halo" cx="52%" cy="46%" r="50%">'
    '<stop offset="0%" stop-color="#ffffff" stop-opacity="0.16"/>'
    '<stop offset="60%" stop-color="#cbd5e1" stop-opacity="0.06"/>'
    '<stop offset="100%" stop-color="#000000" stop-opacity="0"/>'
    '</radialGradient>'
    '</defs>'
    '<circle cx="185" cy="148" r="142" fill="url(#ha-halo)"/>'
    '<ellipse cx="185" cy="156" rx="158" ry="54" transform="rotate(-14 185 156)" fill="none" stroke="rgba(255,255,255,0.2)" stroke-width="1.2" stroke-dasharray="4 6"/>'
    '<circle cx="46" cy="116" r="11" fill="url(#ha-suit)" opacity="0.55"/>'
    '<circle cx="318" cy="110" r="24" fill="url(#ha-visor)" stroke="rgba(255,255,255,0.25)" stroke-width="1"/>'
    '<path d="M294 114 C306 104 326 100 342 106" fill="none" stroke="rgba(255,255,255,0.28)" stroke-width="1.5"/>'
    '<circle cx="72" cy="54" r="2" fill="#ffffff" opacity="0.85"/>'
    '<circle cx="274" cy="40" r="1.8" fill="#e2e8f0" opacity="0.75"/>'
    '<circle cx="332" cy="204" r="2.2" fill="#ffffff" opacity="0.8"/>'
    '<circle cx="58" cy="224" r="1.6" fill="#cbd5e1" opacity="0.65"/>'
    '<g transform="translate(30, 8) rotate(-8 155 150)">'
    '<path d="M98 192 C58 214 54 260 98 274" fill="none" stroke="rgba(226,232,240,0.42)" stroke-width="2" stroke-dasharray="4 4" stroke-linecap="round"/>'
    '<rect x="128" y="88" width="84" height="82" rx="18" fill="#475569" stroke="#cbd5e1" stroke-width="2"/>'
    '<rect x="118" y="98" width="14" height="54" rx="7" fill="#94a3b8" stroke="#e2e8f0" stroke-width="1.2"/>'
    '<rect x="208" y="98" width="14" height="54" rx="7" fill="#94a3b8" stroke="#e2e8f0" stroke-width="1.2"/>'
    '<path d="M168 186 C188 216 206 234 228 250 C240 259 252 246 240 232 C222 214 206 196 194 176" fill="url(#ha-suit)" stroke="#e2e8f0" stroke-width="2"/>'
    '<ellipse cx="240" cy="246" rx="17" ry="10.5" transform="rotate(34 240 246)" fill="#334155" stroke="#e2e8f0" stroke-width="1.6"/>'
    '<path d="M138 190 C150 226 164 252 178 272 C188 286 204 274 196 258 C184 238 174 214 166 184" fill="url(#ha-suit)" stroke="#e2e8f0" stroke-width="2"/>'
    '<ellipse cx="188" cy="272" rx="18" ry="11" transform="rotate(18 188 272)" fill="#334155" stroke="#e2e8f0" stroke-width="1.6"/>'
    '<path d="M126 108 C126 92 142 84 166 86 C192 88 206 102 204 128 L198 184 C196 198 180 206 160 202 C140 198 128 184 128 168 Z" fill="url(#ha-suit)" stroke="#f8fafc" stroke-width="2"/>'
    '<path d="M130 156 Q164 168 200 156" fill="none" stroke="#64748b" stroke-width="2.4"/>'
    '<rect x="148" y="114" width="38" height="30" rx="7" fill="#0f172a" stroke="#e2e8f0" stroke-width="1.5"/>'
    '<circle cx="158" cy="124" r="3" fill="#ffffff"/>'
    '<circle cx="167" cy="124" r="3" fill="#94a3b8"/>'
    '<circle cx="176" cy="124" r="3" fill="#e2e8f0"/>'
    '<rect x="155" y="132" width="24" height="5" rx="2.5" fill="#64748b"/>'
    '<path d="M128 122 C98 134 78 148 64 164 C55 174 68 186 78 176 C94 162 112 150 134 142" fill="url(#ha-suit)" stroke="#e2e8f0" stroke-width="2"/>'
    '<circle cx="68" cy="171" r="10.5" fill="#94a3b8" stroke="#f8fafc" stroke-width="1.6"/>'
    '<path d="M198 120 C226 112 248 106 268 102 C282 99 286 118 272 122 C250 128 228 136 202 146" fill="url(#ha-suit)" stroke="#e2e8f0" stroke-width="2"/>'
    '<ellipse cx="276" cy="111" rx="14" ry="12" transform="rotate(-14 276 111)" fill="#cbd5e1" stroke="#f8fafc" stroke-width="1.8"/>'
    '<circle cx="152" cy="70" r="46" fill="url(#ha-suit)" stroke="#f8fafc" stroke-width="2.4"/>'
    '<rect x="102" y="58" width="11" height="24" rx="5.5" fill="#94a3b8" stroke="#e2e8f0" stroke-width="1.4"/>'
    '<rect x="193" y="58" width="11" height="24" rx="5.5" fill="#94a3b8" stroke="#e2e8f0" stroke-width="1.4"/>'
    '<ellipse cx="155" cy="70" rx="32" ry="27" fill="url(#ha-visor)" stroke="#f8fafc" stroke-width="2"/>'
    '<path d="M134 55 C144 46 160 46 170 52" fill="none" stroke="rgba(255,255,255,0.82)" stroke-width="4.2" stroke-linecap="round"/>'
    '<path d="M131 66 C132 72 135 77 140 80" fill="none" stroke="rgba(255,255,255,0.34)" stroke-width="2.4" stroke-linecap="round"/>'
    '<circle cx="173" cy="60" r="3.4" fill="rgba(255,255,255,0.8)"/>'
    '</g>'
    '</svg>'
)

_ICON_BOOK = (
    '<svg viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg" fill="none">'
    '<path d="M6 12 C12 9 19 9 24 13 C29 9 36 9 42 12 L42 36 C36 33 29 33 24 37 C19 33 12 33 6 36 Z" fill="rgba(255,255,255,0.12)" stroke="#e2e8f0" stroke-width="2.2" stroke-linejoin="round"/>'
    '<line x1="24" y1="13" x2="24" y2="37" stroke="#ffffff" stroke-width="2.2"/>'
    '<path d="M11 19 L19 18 M11 25 L19 24 M29 18 L37 19 M29 24 L37 25" stroke="#cbd5e1" stroke-width="1.8" stroke-linecap="round"/>'
    '</svg>'
)

_ICON_TROPHY = (
    '<svg viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg" fill="none">'
    '<path d="M15 9 H33 V21 C33 26.5 29 30 24 30 C19 30 15 26.5 15 21 Z" fill="rgba(255,255,255,0.16)" stroke="#f8fafc" stroke-width="2.2" stroke-linejoin="round"/>'
    '<path d="M15 13 H10 C10 19 12 22 15 22 M33 13 H38 C38 19 36 22 33 22" stroke="#cbd5e1" stroke-width="2.2" stroke-linecap="round"/>'
    '<line x1="24" y1="30" x2="24" y2="36" stroke="#f8fafc" stroke-width="2.4"/>'
    '<path d="M16 39 H32" stroke="#f8fafc" stroke-width="3" stroke-linecap="round"/>'
    '</svg>'
)

_ICON_ROBOT = (
    '<svg viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg" fill="none">'
    '<line x1="24" y1="6" x2="24" y2="12" stroke="#e2e8f0" stroke-width="2.2" stroke-linecap="round"/>'
    '<circle cx="24" cy="5.5" r="2.6" fill="#ffffff"/>'
    '<rect x="11" y="12" width="26" height="19" rx="7" fill="rgba(255,255,255,0.14)" stroke="#f8fafc" stroke-width="2.2"/>'
    '<rect x="15" y="16" width="18" height="11" rx="4" fill="#0f172a" stroke="#cbd5e1" stroke-width="1.2"/>'
    '<circle cx="20" cy="21.5" r="2.2" fill="#ffffff"/>'
    '<circle cx="28" cy="21.5" r="2.2" fill="#ffffff"/>'
    '<rect x="16" y="34" width="16" height="9" rx="4" fill="rgba(255,255,255,0.1)" stroke="#cbd5e1" stroke-width="2"/>'
    '<path d="M7 20 V24 M41 20 V24" stroke="#cbd5e1" stroke-width="2.4" stroke-linecap="round"/>'
    '</svg>'
)

_STAT_GALAXY = '<svg viewBox="0 0 24 24" fill="none" stroke="#f8fafc" stroke-width="1.8"><ellipse cx="12" cy="12" rx="9" ry="4" transform="rotate(-24 12 12)"/><circle cx="12" cy="12" r="2.4" fill="#ffffff"/></svg>'
_STAT_STAR = '<svg viewBox="0 0 24 24" fill="#f8fafc"><path d="M12 2.5l2.8 5.8 6.4.9-4.6 4.5 1.1 6.3L12 17l-5.7 3 1.1-6.3-4.6-4.5 6.4-.9z"/></svg>'
_STAT_PLANET = '<svg viewBox="0 0 24 24" fill="none" stroke="#f8fafc" stroke-width="1.8"><circle cx="12" cy="12" r="5.5" fill="rgba(255,255,255,0.16)"/><ellipse cx="12" cy="12" rx="10.5" ry="3.2" transform="rotate(-22 12 12)"/></svg>'
_STAT_BH = '<svg viewBox="0 0 24 24" fill="none" stroke="#f8fafc" stroke-width="1.8"><circle cx="12" cy="12" r="4.2" fill="#000"/><ellipse cx="12" cy="12" rx="9.5" ry="3.4" transform="rotate(-18 12 12)"/><path d="M7.5 10.5 A5 5 0 0 1 16.5 10.5" stroke-opacity="0.7"/></svg>'
_STAT_CHAT = '<svg viewBox="0 0 24 24" fill="none" stroke="#f8fafc" stroke-width="1.8" stroke-linejoin="round"><path d="M4 6.5A2.5 2.5 0 0 1 6.5 4h11A2.5 2.5 0 0 1 20 6.5v7A2.5 2.5 0 0 1 17.5 16H10l-4.5 4v-4H6.5A2.5 2.5 0 0 1 4 13.5z"/></svg>'
_STAT_BOOK = '<svg viewBox="0 0 24 24" fill="none" stroke="#f8fafc" stroke-width="1.8" stroke-linejoin="round"><path d="M3 6.5c3-1.5 6-1.5 9 .5 3-2 6-2 9-.5v11.5c-3-1.5-6-1.5-9 .5-3-2-6-2-9-.5z"/><line x1="12" y1="7" x2="12" y2="18.5"/></svg>'
_STAT_CUP = '<svg viewBox="0 0 24 24" fill="none" stroke="#f8fafc" stroke-width="1.8" stroke-linecap="round"><path d="M7 4h10v6a5 5 0 0 1-10 0z"/><path d="M12 15v4M8 20h8"/></svg>'


def render(navigate=None) -> None:
    summary = get_session_summary()
    greeting_html = (
        f'<p class="gx-kicker">Welcome back, {html.escape(summary["explorer"])}</p>'
        if summary["explorer"]
        else ""
    )

    # ── 1) Hero Section (Split Left Wordmark + CTAs | Right Floating Hero Astronaut) ──
    hero_l, hero_r = st.columns([1.26, 0.84], gap="large", vertical_alignment="center")
    with hero_l:
        st.markdown(
            f'<div class="gx-hero-wrap">{greeting_html}{_WORDMARK_SVG}'
            '<div class="gx-tagline-row">'
            '<span class="gx-tagline-line"></span>'
            '<span class="gx-tagline-text">Explore Beyond Imagination.</span>'
            '<span class="gx-tagline-line"></span>'
            '</div>'
            '<p class="gx-hero-desc">'
            'Discover galaxies, learn about space, and experience the universe with the power of AI!'
            '</p></div>',
            unsafe_allow_html=True,
        )
        cta1, cta2, _ = st.columns([1.05, 1.05, 0.7], gap="small")
        with cta1:
            st.button(
                "🚀  Start Exploring →",
                key="home_cta_explore",
                type="primary",
                on_click=_go,
                args=("classifier",),
                use_container_width=True,
            )
        with cta2:
            st.button(
                "▷  Explore the Mission",
                key="home_cta_mission",
                type="secondary",
                on_click=_go,
                args=("knowledge",),
                use_container_width=True,
            )
    with hero_r:
        st.markdown(f'<div class="gx-hero-visual">{_HERO_ASTRO_SVG}</div>', unsafe_allow_html=True)

    # ── 2) 4-Column Feature Cards Row ──
    g_thumb_uri = img_to_b64("assets/galaxies/spiral_m83.jpg") or img_to_b64("assets/galaxies.jpg")
    clf_icon_html = f'<img src="{g_thumb_uri}" alt="Galaxy">' if g_thumb_uri else _STAT_GALAXY

    cards = [
        ("AI Galaxy Classifier", "know more about space", clf_icon_html, "Explore →", "classifier", "primary", "home_go_clf", "gx_card_clf"),
        ("Space Knowledge Centre", "Learn about Galaxies, Stars and more!", _ICON_BOOK, "Explore →", "knowledge", "secondary", "home_go_kc", "gx_card_kc"),
        ("Astronomy Quiz", "Test your knowledge with 16 questions", _ICON_TROPHY, "Play Quiz →", "quiz", "primary", "home_go_quiz", "gx_card_quiz"),
        ("AI Space Assistant (ASTRA)", "Ask anything about space!", _ICON_ROBOT, "Chat Now →", "astra", "secondary", "home_go_astra", "gx_card_astra"),
    ]
    fcols = st.columns(4, gap="medium")
    for col, (title, sub, icon_html, btn_label, target, kind, btn_key, card_key) in zip(fcols, cards):
        with col:
            with st.container(key=card_key):
                st.markdown(
                    f'<div class="gx-feat-body">'
                    f'<div class="gx-feat-icon">{icon_html}</div>'
                    f'<div class="gx-feat-meta">'
                    f'<div class="gx-feat-title">{html.escape(title)}</div>'
                    f'<p class="gx-feat-sub">{html.escape(sub)}</p>'
                    f'</div></div>',
                    unsafe_allow_html=True,
                )
                st.button(
                    btn_label,
                    key=btn_key,
                    type=kind,
                    on_click=_go,
                    args=(target,),
                    use_container_width=True,
                )

    # ── 3) Explore the Cosmos Band ──
    cosmos_uri = img_to_b64("assets/galaxies.jpg") or img_to_b64("assets/hero_universe.jpg")
    cosmos_img_html = f'<img src="{cosmos_uri}" alt="Spiral galaxy">' if cosmos_uri else ""
    with st.container(key="gx_cosmos_band"):
        ec_l, ec_m, ec_r = st.columns([1.05, 1.38, 0.92], gap="medium", vertical_alignment="center")
        with ec_l:
            st.markdown(
                f'<div class="gx-cosmos-art">{cosmos_img_html}'
                '<svg class="gx-cosmos-rings" viewBox="0 0 320 200" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
                '<ellipse cx="160" cy="100" rx="142" ry="62" transform="rotate(-10 160 100)" fill="none" stroke="rgba(255,255,255,0.22)" stroke-width="1"/>'
                '<ellipse cx="160" cy="100" rx="112" ry="44" transform="rotate(-10 160 100)" fill="none" stroke="rgba(255,255,255,0.16)" stroke-width="1" stroke-dasharray="3 5"/>'
                '<circle cx="52" cy="70" r="6" fill="#e2e8f0" opacity="0.8"/>'
                '<circle cx="272" cy="118" r="8" fill="#cbd5e1" opacity="0.72"/>'
                '<circle cx="224" cy="48" r="4" fill="#ffffff" opacity="0.9"/>'
                '</svg></div>',
                unsafe_allow_html=True,
            )
        with ec_m:
            st.markdown(
                f'<div>'
                f'<div class="gx-cosmos-head"><span>✦</span><span>Explore the <span class="accent">Cosmos</span></span></div>'
                f'<p class="gx-cosmos-sub">A universe of wonders awaits you...</p>'
                f'<div class="gx-stat-grid">'
                f'<div class="gx-stat-item"><div class="gx-stat-icon">{_STAT_GALAXY}</div><div class="gx-stat-val">100B+</div><div class="gx-stat-lbl">Galaxies</div></div>'
                f'<div class="gx-stat-item"><div class="gx-stat-icon">{_STAT_STAR}</div><div class="gx-stat-val">100B+</div><div class="gx-stat-lbl">Stars</div></div>'
                f'<div class="gx-stat-item"><div class="gx-stat-icon">{_STAT_PLANET}</div><div class="gx-stat-val">8+</div><div class="gx-stat-lbl">Planets</div></div>'
                f'<div class="gx-stat-item"><div class="gx-stat-icon">{_STAT_BH}</div><div class="gx-stat-val">1M+</div><div class="gx-stat-lbl">Black Holes</div></div>'
                f'</div></div>',
                unsafe_allow_html=True,
            )
        with ec_r:
            st.markdown(
                '<div class="gx-cosmos-side"><p>'
                'From distant galaxies to mysterious black holes — explore the infinite beauty of our universe with <b>Galaxion</b>.'
                '</p></div>',
                unsafe_allow_html=True,
            )
            st.button(
                "Learn More →",
                key="home_learn_more",
                type="primary",
                on_click=_go,
                args=("knowledge",),
                use_container_width=True,
            )

    # ── 4) Bottom Explorer Check-In Bar ──
    best_display = f"{summary['quiz_best']}/16" if summary["quiz_best"] is not None else "—"
    with st.container(key="gx_checkin_bar"):
        ci_l, ci_m, ci_r = st.columns([1.45, 0.88, 2.17], gap="medium", vertical_alignment="center")
        with ci_l:
            st.markdown(
                f'<div class="gx-checkin-lead">'
                f'<div class="gx-checkin-badge">{_STAT_STAR}</div>'
                f'<div><div class="gx-checkin-title">Explorer Check-In</div>'
                f'<p class="gx-checkin-sub">Track your journey through the cosmos!</p></div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        with ci_m:
            raw_name = st.text_input(
                "Explorer Callsign",
                value=st.session_state.get("explorer_name", ""),
                placeholder="Callsign (e.g. Atharv)",
                max_chars=40,
                label_visibility="collapsed",
                key="home_checkin_input",
            )
            is_valid, msg = check_explorer_name(raw_name)
            clean_name = raw_name.strip()
            if clean_name:
                if is_valid:
                    st.session_state.explorer_name = clean_name
                    if st.session_state.get("_checkin_welcomed_name", "") != clean_name:
                        st.session_state._checkin_welcomed_name = clean_name
                        flip = not bool(st.session_state.get("_checkin_fade_flip", False))
                        st.session_state._checkin_fade_flip = flip
                        fade_cls = "gx-auto-fade-a" if flip else "gx-auto-fade-b"
                        st.markdown(
                            f'<div class="check-pill-ok {fade_cls}">✓ {html.escape(msg)}</div>',
                            unsafe_allow_html=True,
                        )
                else:
                    st.session_state._checkin_welcomed_name = ""
                    st.markdown(f'<span class="check-pill-warn">⚠ {html.escape(msg)}</span>', unsafe_allow_html=True)
            else:
                st.session_state.explorer_name = ""
                st.session_state._checkin_welcomed_name = ""
        with ci_r:
            st.markdown(
                f'<div class="gx-kpi-strip">'
                f'<div class="gx-kpi-cell">{_STAT_GALAXY}<div><div class="gx-kpi-lbl">Galaxies Scanned</div><div class="gx-kpi-val">{summary["galaxies"]}</div></div></div>'
                f'<div class="gx-kpi-cell">{_STAT_BOOK}<div><div class="gx-kpi-lbl">Topics Explored</div><div class="gx-kpi-val">{summary["topics"]}/7</div></div></div>'
                f'<div class="gx-kpi-cell">{_STAT_CUP}<div><div class="gx-kpi-lbl">Best Quiz Score</div><div class="gx-kpi-val">{best_display}</div></div></div>'
                f'<div class="gx-kpi-cell">{_STAT_CHAT}<div><div class="gx-kpi-lbl">ASTRA Chats</div><div class="gx-kpi-val">{summary["astra"]}</div></div></div>'
                f'</div>',
                unsafe_allow_html=True,
            )
