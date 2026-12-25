"""Liquid Glass theme + singleton shooting-stars video, pro header, right scroll rail & responsive layout."""

import base64
import inspect
import json
from functools import lru_cache
from io import BytesIO
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
from PIL import Image


@lru_cache(maxsize=32)
def img_to_b64(path: str) -> str:
    p = Path(path)
    if not p.exists():
        return ""
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")


def pil_to_b64(img: Image.Image) -> str:
    thumb = img.convert("RGB")
    thumb.thumbnail((512, 512), Image.Resampling.BILINEAR)
    buf = BytesIO()
    thumb.save(buf, format="JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def show_image(image, caption: str | None = None, full_width: bool = True) -> None:
    if not full_width:
        st.image(image, caption=caption)
        return
    params = inspect.signature(st.image).parameters
    if "use_container_width" in params:
        st.image(image, caption=caption, use_container_width=True)
    elif "use_column_width" in params:
        st.image(image, caption=caption, use_column_width=True)
    else:
        st.image(image, caption=caption, width="stretch")


LIQUID_GLASS_CSS = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Space+Grotesk:wght@600;700&display=swap');

  :root {
    --glass-bg: linear-gradient(155deg, rgba(255,255,255,0.085) 0%, rgba(12,15,22,0.74) 48%, rgba(7,9,14,0.82) 100%);
    --glass-border: rgba(255, 255, 255, 0.15);
    --glass-border-hi: rgba(255, 255, 255, 0.34);
    --glass-shadow: 0 12px 32px rgba(0, 0, 0, 0.65), inset 0 1px 0 rgba(255, 255, 255, 0.18);
    --ice: #e2e8f0;
    --ice-soft: #94a3b8;
    --hdr-h: 58px;
  }

  /* ── Hide Sidebar, Default Header, Menu & Footer ── */
  [data-testid="stSidebar"],
  [data-testid="stSidebarCollapsedControl"],
  [data-testid="collapsedControl"],
  header[data-testid="stHeader"],
  #MainMenu,
  footer {
    display: none !important;
    visibility: hidden !important;
    height: 0 !important;
    width: 0 !important;
  }

  /* ── Dedicated Overlay Root (sibling to React #root) ── */
  #universe-overlay-root {
    position: fixed;
    inset: 0;
    pointer-events: none !important;
    z-index: 9990;
  }
  #universe-overlay-root #sky-bg-video,
  #universe-overlay-root #xmas-snow-layer,
  #universe-overlay-root #scroll-warp-bar {
    pointer-events: none !important;
  }
  #pro-top-header,
  #sub-scroll-rail,
  #liquid-bottom-nav,
  .lg-modal.open {
    pointer-events: auto;
  }

  /* ── Theme Accents (Night / Aurora / Nebula / Christmas) ── */
  body[data-theme="aurora"] {
    --glass-border: rgba(94, 234, 212, 0.24);
    --glass-border-hi: rgba(153, 246, 228, 0.5);
    --accent-a: #5eead4;
    --accent-b: #38bdf8;
  }
  body[data-theme="nebula"] {
    --glass-border: rgba(165, 180, 252, 0.26);
    --glass-border-hi: rgba(196, 181, 253, 0.52);
    --accent-a: #c4b5fd;
    --accent-b: #f472b6;
  }
  body[data-theme="christmas"] {
    --glass-border: rgba(251, 191, 36, 0.26);
    --glass-border-hi: rgba(253, 224, 71, 0.52);
    --accent-a: #fde047;
    --accent-b: #f87171;
  }
  body[data-theme="christmas"] #pro-top-header {
    border-bottom-color: rgba(251, 191, 36, 0.28);
  }
  body[data-theme="christmas"] .pth-dot {
    background: #fde047;
    box-shadow: 0 0 0 3px rgba(248, 113, 113, 0.28), 0 0 12px rgba(253, 224, 71, 0.85);
  }
  body[data-theme="christmas"] #liquid-bottom-nav .lbn-btn.active {
    background: linear-gradient(135deg, #fef08a, #f87171);
    color: #1c1917;
  }
  body[data-theme="aurora"] #liquid-bottom-nav .lbn-btn.active {
    background: linear-gradient(135deg, #99f6e4, #7dd3fc);
    color: #042f2e;
  }
  body[data-theme="nebula"] #liquid-bottom-nav .lbn-btn.active {
    background: linear-gradient(135deg, #e9d5ff, #93c5fd);
    color: #1e1b4b;
  }

  /* ── Christmas Gentle Drifting Snow Overlay (GPU-only CSS, 0 JS loop) ── */
  #xmas-snow-layer {
    position: fixed;
    inset: 0;
    overflow: hidden;
    display: none;
    z-index: 1;
    pointer-events: none !important;
  }
  body[data-theme="christmas"]:not(.motion-off) #xmas-snow-layer { display: block; }
  .x-flake {
    position: absolute;
    top: -12px;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.88);
    box-shadow: 0 0 6px rgba(255, 255, 255, 0.55);
    animation: xSnowFall linear infinite;
    pointer-events: none !important;
  }
  @keyframes xSnowFall {
    0%   { transform: translate3d(0, -10px, 0); opacity: 0; }
    10%  { opacity: 0.9; }
    90%  { opacity: 0.75; }
    100% { transform: translate3d(28px, 106vh, 0); opacity: 0; }
  }
  @media (prefers-reduced-motion: reduce) {
    #xmas-snow-layer { display: none !important; }
    .astro-float { animation: none !important; }
  }

  /* ── Floating Background Astronauts (GPU-only CSS, 0 JS loop) ── */
  #floating-astronauts-layer {
    position: fixed;
    inset: 0;
    overflow: hidden;
    z-index: 1;
    pointer-events: none !important;
  }
  .astro-float {
    position: absolute;
    pointer-events: none !important;
    will-change: transform;
    filter: drop-shadow(0 0 18px rgba(186, 230, 253, 0.22));
    transform-origin: center center;
  }
  .astro-float svg {
    display: block;
    width: 100%;
    height: auto;
    pointer-events: none !important;
  }
  .astro-1 {
    left: clamp(6px, 2.2vw, 36px);
    top: 15%;
    width: clamp(68px, 7.6vw, 114px);
    opacity: 0.72;
    animation: astroDriftA 16s ease-in-out infinite;
  }
  .astro-2 {
    right: clamp(8px, 2.5vw, 42px);
    top: 38%;
    width: clamp(62px, 6.8vw, 102px);
    opacity: 0.64;
    animation: astroDriftB 20s ease-in-out infinite;
  }
  .astro-3 {
    left: clamp(12px, 4.5vw, 72px);
    bottom: 13%;
    width: clamp(46px, 5vw, 76px);
    opacity: 0.46;
    animation: astroDriftC 24s ease-in-out infinite;
  }
  .astro-4 {
    right: clamp(24px, 7vw, 112px);
    top: 13%;
    width: clamp(36px, 3.8vw, 56px);
    opacity: 0.36;
    animation: astroDriftD 28s ease-in-out infinite;
  }
  .astro-5 {
    right: clamp(14px, 4.2vw, 68px);
    bottom: 15%;
    width: clamp(44px, 4.8vw, 72px);
    opacity: 0.5;
    animation: astroDriftE 22s ease-in-out infinite;
  }
  body.motion-off .astro-float {
    animation-play-state: paused !important;
  }
  body[data-theme="aurora"] .astro-float {
    filter: drop-shadow(0 0 18px rgba(94, 234, 212, 0.28));
  }
  body[data-theme="nebula"] .astro-float {
    filter: drop-shadow(0 0 18px rgba(196, 181, 253, 0.28));
  }
  body[data-theme="christmas"] .astro-float {
    filter: drop-shadow(0 0 18px rgba(253, 224, 71, 0.24));
  }
  @keyframes astroDriftA {
    0%, 100% { transform: translate3d(0, 0, 0) rotate(-12deg); }
    35%      { transform: translate3d(14px, -22px, 0) rotate(-4deg); }
    70%      { transform: translate3d(-8px, -10px, 0) rotate(-19deg); }
  }
  @keyframes astroDriftB {
    0%, 100% { transform: translate3d(0, 0, 0) scaleX(-1) rotate(-10deg); }
    40%      { transform: translate3d(-16px, -26px, 0) scaleX(-1) rotate(-2deg); }
    75%      { transform: translate3d(6px, -8px, 0) scaleX(-1) rotate(-16deg); }
  }
  @keyframes astroDriftC {
    0%, 100% { transform: translate3d(0, 0, 0) rotate(14deg); }
    50%      { transform: translate3d(18px, -20px, 0) rotate(26deg); }
  }
  @keyframes astroDriftD {
    0%, 100% { transform: translate3d(0, 0, 0) scaleX(-1) rotate(18deg); }
    50%      { transform: translate3d(-20px, 18px, 0) scaleX(-1) rotate(4deg); }
  }
  @keyframes astroDriftE {
    0%, 100% { transform: translate3d(0, 0, 0) rotate(-22deg); }
    45%      { transform: translate3d(-12px, -18px, 0) rotate(-10deg); }
    80%      { transform: translate3d(10px, -6px, 0) rotate(-28deg); }
  }
  @media (max-width: 900px) {
    .astro-3, .astro-4 { display: none; }
    .astro-1, .astro-2, .astro-5 { opacity: 0.34; }
  }

  /* Theme selector cards inside modal */
  .th-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 0.55rem; margin-top: 0.25rem; }
  .th-opt {
    padding: 0.65rem 0.75rem; border-radius: 14px; text-align: left; cursor: pointer;
    border: 1px solid rgba(255,255,255,0.16); background: rgba(255,255,255,0.05);
    color: #e2e8f0; font-family: inherit; transition: border-color 0.16s ease, background 0.16s ease;
  }
  .th-opt:hover { background: rgba(255,255,255,0.12); border-color: rgba(255,255,255,0.34); }
  .th-opt.active { border-color: #ffffff; background: rgba(255,255,255,0.16); box-shadow: inset 0 1px 0 rgba(255,255,255,0.3); }
  .th-opt-name { font-size: 0.84rem; font-weight: 700; color: #fff; display: flex; align-items: center; gap: 0.4rem; }
  .th-opt-desc { font-size: 0.72rem; color: #94a3b8; margin-top: 0.14rem; }
  .th-swatch { width: 10px; height: 10px; border-radius: 50%; display: inline-block; flex-shrink: 0; }

  /* ── Invisible real-Streamlit button bridge (targets only inner container) ── */
  .st-key-nav_bridge,
  div[data-testid="stVerticalBlock"]:has(> div[data-testid="stElementContainer"] .nav-bridge-marker),
  div[data-testid="stVerticalBlock"]:has(> div[data-testid="element-container"] > div[data-testid="stMarkdown"] .nav-bridge-marker),
  div[data-testid="stVerticalBlock"]:has(> div[data-testid="element-container"] > .stMarkdown .nav-bridge-marker) {
    position: fixed !important;
    top: -9999px !important;
    left: -9999px !important;
    width: 1px !important;
    height: 1px !important;
    overflow: hidden !important;
    opacity: 0 !important;
    pointer-events: auto !important;
    margin: 0 !important;
    padding: 0 !important;
  }

  /* ── Base Pitch-Black Sky & Native Streamlit Scrolling ── */
  html, body, .stApp {
    background: #000000 !important;
    color: #f8fafc;
    font-family: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
    font-size: clamp(14px, 0.95vw, 15.5px);
    height: auto !important;
    min-height: 100vh !important;
    overflow-x: hidden !important;
    overflow-y: visible !important;
  }
  .stApp {
    background: transparent !important;
  }
  [data-testid="stAppViewContainer"],
  section[data-testid="stMain"],
  section.main {
    background: transparent !important;
    height: 100vh !important;
    overflow-y: auto !important;
    overflow-x: hidden !important;
    -webkit-overflow-scrolling: touch;
  }
  [data-testid="stMainBlockContainer"],
  .block-container {
    position: relative;
    z-index: 2;
    max-width: 1120px !important;
    margin: 0 auto !important;
    padding-top: calc(var(--hdr-h) + 1.25rem) !important;
    padding-bottom: 130px !important;
    padding-left: clamp(14px, 3vw, 40px) !important;
    padding-right: clamp(32px, 4vw, 52px) !important;
  }

  /* Minimal sleek scrollbars */
  ::-webkit-scrollbar { width: 6px; height: 6px; }
  ::-webkit-scrollbar-track { background: transparent; }
  ::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.2); border-radius: 999px; }
  ::-webkit-scrollbar-thumb:hover { background: rgba(255,255,255,0.38); }

  #sky-bg-video {
    position: fixed !important;
    inset: 0 !important;
    width: 100vw !important;
    height: 100vh !important;
    object-fit: cover !important;
    pointer-events: none !important;
    z-index: 0 !important;
    background: #000000;
  }
  body.motion-off #sky-bg-video { display: none !important; }

  /* ── Pro Web-Developer Top Header Bar ── */
  #pro-top-header {
    position: fixed;
    top: 0; left: 0; right: 0;
    height: var(--hdr-h);
    z-index: 9996;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
    padding: 0 clamp(14px, 3vw, 36px);
    background: linear-gradient(180deg, rgba(6,8,12,0.86) 0%, rgba(4,6,10,0.68) 100%);
    border-bottom: 1px solid rgba(255,255,255,0.12);
    box-shadow: 0 6px 24px rgba(0,0,0,0.48), inset 0 -1px 0 rgba(255,255,255,0.04);
  }
  .pth-brand {
    display: inline-flex; align-items: center; gap: 0.62rem;
    cursor: pointer; user-select: none; min-width: 0;
  }
  .pth-dot {
    width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0;
    background: #e2e8f0;
    box-shadow: 0 0 0 3px rgba(255,255,255,0.12), 0 0 10px rgba(255,255,255,0.7);
    animation: orbPulse 2.8s ease-in-out infinite;
  }
  @keyframes orbPulse {
    0%, 100% { opacity: 0.78; transform: scale(1); }
    50%      { opacity: 1;    transform: scale(1.2); }
  }
  .pth-name {
    font-family: 'Space Grotesk', 'Inter', system-ui, sans-serif;
    font-size: clamp(0.84rem, 1.35vw, 0.98rem);
    font-weight: 700;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    white-space: nowrap;
    background: linear-gradient(90deg, #ffffff 0%, #cbd5e1 65%, #94a3b8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
  .pth-utils { display: inline-flex; align-items: center; gap: 0.36rem; flex-shrink: 0; }
  .pth-pill {
    display: inline-flex; align-items: center; justify-content: center; gap: 0.32rem;
    height: 30px; padding: 0 0.68rem; border-radius: 999px;
    border: 1px solid rgba(255,255,255,0.15);
    background: rgba(255,255,255,0.05);
    color: #94a3b8;
    font-family: 'Inter', system-ui, sans-serif;
    font-size: 0.72rem; font-weight: 600; letter-spacing: 0.03em;
    cursor: pointer; white-space: nowrap;
    transition: background 0.18s ease, border-color 0.18s ease, color 0.18s ease;
  }
  .pth-pill:hover { background: rgba(255,255,255,0.12); border-color: rgba(255,255,255,0.34); color: #fff; }
  .pth-pill.on { background: rgba(255,255,255,0.16); border-color: rgba(255,255,255,0.42); color: #f8fafc; }
  .pth-pill.icon-only { width: 30px; padding: 0; font-size: 0.8rem; font-weight: 700; }

  /* ── Liquid Glass Pop-up Windows (Click-Safe Modals) ── */
  .lg-modal {
    position: fixed; inset: 0; z-index: 10000;
    display: none; align-items: center; justify-content: center; padding: 16px;
    background: rgba(0, 0, 0, 0.72);
    pointer-events: none;
  }
  .lg-modal.open { display: flex; pointer-events: auto; }
  .sc-card {
    width: min(420px, 94vw);
    padding: 1.25rem 1.4rem;
    border-radius: 20px;
    background: linear-gradient(155deg, rgba(24,28,38,0.96), rgba(8,10,16,0.98));
    border: 1px solid rgba(255,255,255,0.24);
    box-shadow: 0 22px 60px rgba(0,0,0,0.85), inset 0 1px 0 rgba(255,255,255,0.2);
    color: #e2e8f0;
  }
  .sc-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 0.85rem; padding-bottom: 0.5rem; border-bottom: 1px solid rgba(255,255,255,0.12); }
  .sc-title { font-family: 'Space Grotesk', sans-serif; font-size: 0.94rem; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: #fff; }
  .sc-close { border: 0; background: rgba(255,255,255,0.08); color: #cbd5e1; width: 26px; height: 26px; border-radius: 50%; cursor: pointer; font-weight: 700; }
  .sc-close:hover { background: rgba(255,255,255,0.2); color: #fff; }
  .sc-row { display: flex; justify-content: space-between; align-items: center; padding: 0.34rem 0; font-size: 0.82rem; color: #cbd5e1; }
  .sc-kbd { padding: 0.14rem 0.48rem; border-radius: 6px; font-size: 0.72rem; font-weight: 700; color: #fff; background: rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.22); }
  .sc-action-btn {
    width: 100%; margin-top: 0.85rem; padding: 0.5rem 0.9rem; border-radius: 12px;
    border: 1px solid rgba(255,255,255,0.28); background: rgba(255,255,255,0.1);
    color: #f8fafc; font-weight: 600; font-size: 0.82rem; cursor: pointer;
  }
  .sc-action-btn:hover { background: rgba(255,255,255,0.18); }
  .pth-pill svg { width: 14px; height: 14px; stroke: currentColor; fill: none; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }

  /* ── Right-Hand Floating Sub-Scroll Rail ── */
  #sub-scroll-rail {
    position: fixed;
    right: 14px;
    top: 50%;
    transform: translateY(-50%);
    z-index: 9998;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 0.36rem;
    padding: 0.45rem 0.28rem;
    border-radius: 999px;
    background: linear-gradient(180deg, rgba(255,255,255,0.1), rgba(8,10,16,0.82));
    border: 1px solid rgba(255,255,255,0.18);
    box-shadow: 0 10px 26px rgba(0,0,0,0.68), inset 0 1px 0 rgba(255,255,255,0.2);
    opacity: 0.38;
    transition: opacity 0.28s ease;
  }
  #sub-scroll-rail:hover, #sub-scroll-rail.active { opacity: 1; }
  .ssr-btn {
    width: 24px; height: 24px; border-radius: 50%;
    border: 0; background: rgba(255,255,255,0.06); color: #e2e8f0;
    font-size: 0.78rem; font-weight: 700; line-height: 1; cursor: pointer;
    display: inline-flex; align-items: center; justify-content: center;
    transition: background 0.16s ease, color 0.16s ease;
  }
  .ssr-btn:hover { background: rgba(255,255,255,0.22); color: #fff; }
  .ssr-track {
    position: relative;
    width: 4px;
    height: min(190px, 34vh);
    border-radius: 999px;
    background: rgba(255,255,255,0.14);
    cursor: pointer;
    margin: 2px 0;
  }
  .ssr-fill {
    position: absolute; top: 0; left: 0; width: 100%; height: 0%;
    border-radius: 999px;
    background: linear-gradient(180deg, #e2e8f0, #ffffff);
    pointer-events: none;
  }
  .ssr-thumb {
    position: absolute; left: 50%; top: 0%;
    width: 10px; height: 10px; border-radius: 50%;
    transform: translate(-50%, -50%);
    background: #ffffff;
    box-shadow: 0 0 8px rgba(255,255,255,0.85);
    pointer-events: none;
  }
  .ssr-dot {
    position: absolute; left: 50%;
    width: 6px; height: 6px; border-radius: 50%;
    transform: translate(-50%, -50%);
    background: rgba(255,255,255,0.42);
    border: 1px solid rgba(0,0,0,0.45);
    cursor: pointer;
    transition: transform 0.16s ease, background 0.16s ease;
  }
  .ssr-dot:hover { transform: translate(-50%, -50%) scale(1.65); background: #ffffff; }

  /* ── Buttons ── */
  [data-testid="stMain"] .stButton > button[kind="primary"] {
    background: linear-gradient(135deg, rgba(255,255,255,0.24), rgba(226,232,240,0.14)) !important;
    border: 1px solid rgba(255,255,255,0.48) !important;
    color: #ffffff !important;
    box-shadow: 0 4px 18px rgba(0,0,0,0.45), inset 0 1px 0 rgba(255,255,255,0.42) !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
  }
  [data-testid="stMain"] .stButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, rgba(255,255,255,0.32), rgba(226,232,240,0.2)) !important;
    border-color: rgba(255,255,255,0.72) !important;
  }
  [data-testid="stMain"] .stButton > button[kind="secondary"] {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid var(--glass-border) !important;
    color: #e2e8f0 !important;
    border-radius: 11px !important;
    font-weight: 600 !important;
  }
  [data-testid="stMain"] .stButton > button[kind="secondary"]:hover {
    background: rgba(255,255,255,0.12) !important;
    border-color: var(--glass-border-hi) !important;
    color: #ffffff !important;
  }

  /* ── Equal-size Space Knowledge Centre topic buttons on Home ── */
  [class*="st-key-home_tp_"] button {
    width: 100% !important;
    height: 44px !important;
    min-height: 44px !important;
    padding: 0 0.35rem !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    white-space: nowrap !important;
    overflow: hidden !important;
    text-overflow: ellipsis !important;
    font-size: 0.78rem !important;
  }
  [class*="st-key-home_tp_"] button p {
    white-space: nowrap !important;
    margin: 0 !important;
    font-size: 0.78rem !important;
    line-height: 1 !important;
  }

  /* ── Fluid Typography, Hero & Headers ── */
  .top-pill-row { display: flex; justify-content: flex-end; align-items: center; gap: 0.45rem; flex-wrap: wrap; margin-bottom: -0.6rem; }
  .top-pill, .season-badge {
    display: inline-flex; align-items: center; gap: 0.35rem;
    padding: 0.28rem 0.8rem; border-radius: 999px; font-size: clamp(0.68rem, 0.85vw, 0.75rem); font-weight: 600;
    color: #f8fafc; background: var(--glass-bg);
    border: 1px solid var(--glass-border);
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.2), 0 4px 12px rgba(0,0,0,0.45);
  }
  .home-hero {
    text-align: center; padding: 0.35rem 0 1rem; margin-bottom: 0.95rem;
    border-bottom: 1px solid transparent;
    border-image: linear-gradient(90deg, transparent, rgba(255,255,255,0.45), transparent) 1;
  }
  .home-kicker { font-size: clamp(0.95rem, 1.5vw, 1.2rem); font-weight: 600; color: #cbd5e1; margin: 0; }
  .home-title {
    font-family: 'Space Grotesk', 'Inter', system-ui, sans-serif;
    font-size: clamp(1.9rem, 4.4vw, 3.1rem); font-weight: 700; margin: 0.08rem 0 0.3rem; line-height: 1.08; color: #ffffff;
  }
  .home-title .accent, .dash-title .accent {
    background: linear-gradient(90deg, #ffffff 0%, #cbd5e1 55%, #94a3b8 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  }
  .home-tagline {
    font-family: 'Space Grotesk', 'Inter', system-ui, sans-serif;
    font-size: clamp(0.92rem, 1.35vw, 1.08rem); font-weight: 600;
    letter-spacing: 0.14em; text-transform: uppercase;
    color: #e2e8f0; margin: 0.1rem 0 0.35rem;
  }
  .home-sub, .dash-sub { font-size: clamp(0.84rem, 1.15vw, 0.96rem); font-style: italic; color: #cbd5e1; margin: 0.2rem 0 0; }
  .dash-header {
    display: flex; align-items: center; gap: 0.95rem; padding: 0.25rem 0 0.9rem; margin-bottom: 1.05rem;
    border-bottom: 1px solid transparent;
    border-image: linear-gradient(90deg, rgba(255,255,255,0.06), rgba(255,255,255,0.45), transparent) 1;
  }
  .dash-header img { width: clamp(56px, 6vw, 76px); mix-blend-mode: screen; flex-shrink: 0; }
  .dash-title {
    font-family: 'Space Grotesk', 'Inter', system-ui, sans-serif;
    font-size: clamp(1.65rem, 3.4vw, 2.45rem); font-weight: 700; margin: 0; color: #ffffff; line-height: 1.1;
  }

  /* ── Liquid Glass Cards & ASTRA Scrollable Chat Viewport ── */
  div[data-testid="stVerticalBlockBorderWrapper"]:has(.glass-marker),
  div[data-testid="stLayoutWrapper"]:has(.glass-marker),
  div[data-testid="stVerticalBlockBorderWrapper"]:has(.astra-chat-marker),
  .space-card, .season-strip, .funfact-card, .result-card {
    background: var(--glass-bg) !important;
    border: 1px solid var(--glass-border) !important;
    border-radius: 20px !important;
    box-shadow: var(--glass-shadow) !important;
    transition: border-color 0.2s ease;
  }
  div[data-testid="stVerticalBlockBorderWrapper"]:has(.glass-marker),
  div[data-testid="stLayoutWrapper"]:has(.glass-marker) { padding: 1rem 1.15rem !important; }
  div[data-testid="stVerticalBlockBorderWrapper"]:has(.astra-chat-marker) {
    padding: 0.75rem 0.95rem !important;
    max-height: min(440px, 56vh) !important;
    overflow-y: auto !important;
    scroll-behavior: smooth;
  }
  div[data-testid="stVerticalBlockBorderWrapper"]:has(.glass-marker):hover,
  div[data-testid="stLayoutWrapper"]:has(.glass-marker):hover { border-color: var(--glass-border-hi) !important; }
  .season-strip {
    display: flex; align-items: center; justify-content: space-between; gap: 0.85rem; flex-wrap: wrap;
    padding: 0.72rem 1.05rem; margin: 0.15rem 0 0.85rem; border-radius: 16px !important;
  }
  .season-strip-title { font-size: 0.86rem; font-weight: 700; color: #f8fafc; margin-bottom: 0.12rem; }
  .season-strip-text { font-size: 0.8rem; color: #cbd5e1; line-height: 1.4; }
  .panel-head {
    display: flex; align-items: center; justify-content: space-between; gap: 0.6rem; flex-wrap: wrap;
    margin-bottom: 0.55rem; padding-bottom: 0.48rem; border-bottom: 1px solid rgba(255,255,255,0.1);
  }
  .panel-title { font-size: clamp(1rem, 1.4vw, 1.15rem); font-weight: 700; color: #ffffff; margin: 0; }
  .panel-sub { font-size: 0.8rem; font-style: italic; color: var(--ice-soft); margin: 0.1rem 0 0; }
  .status-dot { font-size: 0.76rem; font-weight: 600; color: #4ade80; white-space: nowrap; }

  /* ── Result, About, Fun Fact, Previews, KPIs & Checks ── */
  .result-card { padding: 1.15rem 1.25rem; margin-bottom: 0.9rem; border-color: rgba(74,222,128,0.5) !important; }
  .result-card.waiting { border-color: var(--glass-border) !important; }
  .res-head {
    display: flex; align-items: center; gap: 0.65rem; font-size: 1.14rem; font-weight: 700;
    color: #4ade80; margin-bottom: 0.8rem; padding-bottom: 0.55rem; border-bottom: 1px solid rgba(255,255,255,0.12);
  }
  .res-check { display: inline-flex; align-items: center; justify-content: center; width: 28px; height: 28px; border-radius: 50%; background: #4ade80; color: #052e16; font-weight: 900; }
  .res-grid { display: flex; align-items: center; gap: 1rem; margin-bottom: 0.85rem; flex-wrap: wrap; }
  .res-thumb { width: 170px; height: 118px; object-fit: cover; border-radius: 12px; border: 1px solid var(--glass-border); flex-shrink: 0; }
  .res-class { font-size: clamp(1.4rem, 2.5vw, 2rem); font-weight: 800; color: #fff; margin: 0 0 0.42rem; }
  .conf-pill { display: inline-block; padding: 0.22rem 0.82rem; border-radius: 999px; font-size: 1rem; font-weight: 800; color: #052e16; background: linear-gradient(135deg, #86efac, #67e8f9); }
  .about-box { background: rgba(0,0,0,0.36); border: 1px solid rgba(255,255,255,0.12); border-radius: 13px; padding: 0.78rem 0.95rem; }
  .about-title { font-size: 0.92rem; font-weight: 700; color: #f8fafc; margin: 0 0 0.2rem; }
  .about-text { font-size: 0.87rem; color: #e2e8f0; line-height: 1.48; margin: 0; }
  .funfact-card { display: flex; align-items: center; justify-content: space-between; gap: 0.9rem; flex-wrap: wrap; padding: 0.92rem 1.15rem; margin-bottom: 0.8rem; }
  .funfact-card img { width: 128px; mix-blend-mode: screen; border-radius: 8px; flex-shrink: 0; }
  .ff-title { font-size: 0.98rem; font-weight: 800; color: #f8fafc; margin: 0 0 0.18rem; }
  .ff-text { font-size: 0.87rem; color: #e2e8f0; margin: 0; }
  .space-card { padding: 1.15rem 1.25rem; margin-bottom: 0.9rem; }
  .card-tag { display: inline-block; font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.08em; padding: 0.15rem 0.56rem; border-radius: 999px; margin-bottom: 0.42rem; border: 1px solid rgba(255,255,255,0.28); color: #e2e8f0; }
  .mini-preview-img { width: 100%; height: 128px; object-fit: cover; border-radius: 12px; border: 1px solid var(--glass-border); }
  .mini-chat-user { background: rgba(255,255,255,0.18); border: 1px solid rgba(255,255,255,0.3); color: #fff; padding: 0.42rem 0.78rem; border-radius: 12px 12px 2px 12px; font-size: 0.82rem; margin: 0.2rem 0 0.52rem auto; max-width: 82%; width: fit-content; }
  .mini-chat-bot { background: rgba(0,0,0,0.42); border: 1px solid var(--glass-border); color: #e2e8f0; padding: 0.52rem 0.78rem; border-radius: 12px 12px 12px 2px; font-size: 0.81rem; max-width: 94%; line-height: 1.42; }
  .prob-row { display: flex; justify-content: space-between; font-size: 0.81rem; color: #e2e8f0; margin: 0.26rem 0 0.1rem; }
  .prob-track { width: 100%; height: 6px; border-radius: 999px; background: rgba(255,255,255,0.12); overflow: hidden; }
  .prob-fill { height: 100%; border-radius: 999px; background: linear-gradient(90deg, #e2e8f0, #38bdf8); }
  .session-kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(110px, 1fr)); gap: 0.55rem; margin: 0.35rem 0 0.65rem; }
  .session-kpi { background: rgba(0,0,0,0.4); border: 1px solid var(--glass-border); border-radius: 13px; padding: 0.52rem 0.65rem; text-align: center; }
  .session-kpi-val { font-size: 1.16rem; font-weight: 800; color: #fff; line-height: 1.1; }
  .session-kpi-lbl { font-size: 0.7rem; color: var(--ice-soft); margin-top: 0.14rem; }
  .check-field-card { background: rgba(0,0,0,0.44); border: 1px solid var(--glass-border); border-radius: 13px; padding: 0.62rem 0.82rem; margin: 0.42rem 0 0.62rem; font-size: 0.81rem; }
  .check-item-ok { color: #4ade80; font-weight: 600; margin: 0.15rem 0; }
  .check-item-warn { color: #fde047; font-weight: 600; margin: 0.15rem 0; }
  .check-pill-ok, .check-pill-warn { display: inline-block; padding: 0.15rem 0.6rem; border-radius: 999px; font-size: 0.73rem; font-weight: 700; margin: 0.14rem 0.22rem 0.14rem 0; }
  .check-pill-ok { color: #4ade80; background: rgba(74,222,128,0.12); border: 1px solid rgba(74,222,128,0.42); }
  .check-pill-warn { color: #fde047; background: rgba(250,204,21,0.12); border: 1px solid rgba(250,204,21,0.42); }

  /* ── Uploader, Chat, Images, Loader & Speed Badge ── */
  [data-testid="stFileUploaderDropzone"] { background: rgba(0,0,0,0.42) !important; border: 1px dashed rgba(255,255,255,0.34) !important; border-radius: 14px !important; padding: 0.68rem 0.88rem !important; }
  .upload-placeholder { border: 1px dashed rgba(255,255,255,0.28); border-radius: 14px; padding: 1.8rem 1rem; text-align: center; color: #94a3b8; background: rgba(0,0,0,0.34); margin: 0.5rem 0 0.7rem; font-size: 0.88rem; }
  [data-testid="stChatMessage"] { background: rgba(255,255,255,0.06) !important; border: 1px solid var(--glass-border) !important; border-radius: 15px !important; padding: 0.68rem 0.9rem !important; margin-bottom: 0.58rem !important; }
  [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]),
  [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) { background: rgba(255,255,255,0.13) !important; border-color: rgba(255,255,255,0.28) !important; }
  [data-testid="stImage"] img { border-radius: 14px; border: 1px solid var(--glass-border); }
  @keyframes spinOrbit { to { transform: rotate(360deg); } }
  .space-loader { display: inline-flex; align-items: center; gap: 0.78rem; padding: 0.58rem 1.05rem; border-radius: 999px; background: var(--glass-bg); border: 1px solid var(--glass-border-hi); margin: 0.42rem 0; }
  .warp-ring { position: relative; width: 22px; height: 22px; border-radius: 50%; border: 2px solid rgba(255,255,255,0.2); border-top-color: #fff; animation: spinOrbit 0.8s linear infinite; }
  .orbit-dot { position: absolute; top: -3px; left: 50%; width: 5px; height: 5px; border-radius: 50%; background: #fff; transform: translateX(-50%); }
  .loader-text { font-size: 0.85rem; font-weight: 600; color: #f8fafc; }
  .speed-badge { display: inline-block; padding: 0.18rem 0.62rem; border-radius: 999px; font-size: 0.74rem; font-weight: 700; color: #e2e8f0; background: rgba(255,255,255,0.08); border: 1px solid var(--glass-border); margin: 0.22rem 0 0.4rem; }

  /* ── Top Progress Bar & Liquid Bottom Dock (5s Auto-Hide) ── */
  #scroll-warp-bar { position: fixed; top: var(--hdr-h); left: 0; height: 2px; width: 0%; z-index: 9999; background: linear-gradient(90deg, rgba(255,255,255,0.3), #fff); pointer-events: none; transition: width 0.08s linear; }
  #liquid-bottom-nav {
    position: fixed; left: 50%; bottom: 18px; z-index: 9997;
    display: flex; align-items: center; gap: 0.24rem;
    max-width: calc(100vw - 24px); overflow-x: auto; scrollbar-width: none;
    padding: 0.34rem 0.42rem; border-radius: 999px;
    background: linear-gradient(145deg, rgba(255,255,255,0.14), rgba(10,12,18,0.88) 55%);
    border: 1px solid rgba(255,255,255,0.24);
    box-shadow: 0 12px 32px rgba(0,0,0,0.75), inset 0 1px 0 rgba(255,255,255,0.28);
    transform: translate3d(-50%, 0, 0); opacity: 1;
    transition: opacity 0.36s ease, transform 0.38s cubic-bezier(0.22, 1, 0.36, 1);
  }
  #liquid-bottom-nav::-webkit-scrollbar { display: none; }
  #liquid-bottom-nav.lbn-hidden { opacity: 0; transform: translate3d(-50%, 130%, 0) scale(0.96); pointer-events: none; }
  #liquid-bottom-nav .lbn-btn {
    border: 0; background: transparent; color: #cbd5e1; font-family: inherit;
    font-size: 0.78rem; font-weight: 600; padding: 0.44rem 0.84rem; border-radius: 999px;
    cursor: pointer; white-space: nowrap; flex-shrink: 0;
    transition: color 0.18s ease, background 0.2s ease;
  }
  #liquid-bottom-nav .lbn-btn:hover { color: #fff; background: rgba(255,255,255,0.12); }
  #liquid-bottom-nav .lbn-btn.active { color: #000; background: linear-gradient(135deg, #fff, #cbd5e1); box-shadow: 0 2px 14px rgba(255,255,255,0.32); }

  /* ── Responsive Breakpoints ── */
  @media (max-width: 820px) {
    [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; gap: 0.75rem !important; }
    [data-testid="stHorizontalBlock"] > [data-testid="column"],
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
      flex: 1 1 280px !important;
      min-width: min(260px, 100%) !important;
      width: auto !important;
    }
    .pth-pill .pth-lbl { display: none; }
  }
  @media (max-width: 680px) {
    :root { --hdr-h: 52px; }
    .pth-name { letter-spacing: 0.1em; font-size: 0.78rem; }
    .block-container { padding-right: 34px !important; padding-left: 12px !important; }
    #sub-scroll-rail { right: 6px; padding: 0.32rem 0.2rem; gap: 0.26rem; }
    .ssr-btn { width: 20px; height: 20px; font-size: 0.7rem; }
    .ssr-track { width: 3px; height: min(140px, 28vh); }
    #liquid-bottom-nav { bottom: 12px; padding: 0.28rem 0.32rem; gap: 0.14rem; }
    #liquid-bottom-nav .lbn-btn { font-size: 0.7rem; padding: 0.4rem 0.58rem; }
  }

  /* ── Galaxion Homepage Layout (Preserves Existing Theme Colors & Background) ── */
  .gx-hero-wrap {
    padding: 0.15rem 0 0.1rem;
  }
  .gx-kicker {
    font-size: clamp(0.8rem, 1.05vw, 0.92rem);
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--ice-soft);
    margin: 0 0 0.15rem;
  }
  .gx-wordmark-svg {
    display: block;
    width: min(490px, 100%);
    height: auto;
    margin: 0 0 0.25rem;
    filter: drop-shadow(0 6px 26px rgba(255, 255, 255, 0.14));
  }
  .gx-tagline-row {
    display: flex;
    align-items: center;
    gap: 0.65rem;
    max-width: 475px;
    margin: 0.18rem 0 0.5rem;
  }
  .gx-tagline-line {
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.45), transparent);
  }
  .gx-tagline-text {
    font-family: 'Space Grotesk', 'Inter', system-ui, sans-serif;
    font-size: clamp(0.88rem, 1.25vw, 1.04rem);
    font-style: italic;
    font-weight: 600;
    color: #f8fafc;
    white-space: nowrap;
  }
  .gx-hero-desc {
    font-size: clamp(0.84rem, 1.08vw, 0.94rem);
    color: #cbd5e1;
    line-height: 1.48;
    max-width: 465px;
    margin: 0 0 0.85rem;
  }
  .gx-hero-visual {
    display: flex;
    align-items: center;
    justify-content: center;
    position: relative;
    padding: 0;
  }
  .gx-hero-astro-svg {
    width: min(305px, 100%);
    height: auto;
    display: block;
    filter: drop-shadow(0 12px 34px rgba(255, 255, 255, 0.14));
    animation: gxHeroFloat 9s ease-in-out infinite;
  }
  body.motion-off .gx-hero-astro-svg { animation-play-state: paused !important; }
  @keyframes gxHeroFloat {
    0%, 100% { transform: translate3d(0, 0, 0) rotate(-2deg); }
    50%      { transform: translate3d(0, -14px, 0) rotate(2deg); }
  }

  /* Clean single-border Liquid Glass panels on Home (no double-nested borders!) */
  [class*="st-key-gx_card_"],
  .st-key-gx_cosmos_band,
  .st-key-gx_checkin_bar {
    background: var(--glass-bg) !important;
    border: 1px solid var(--glass-border) !important;
    border-radius: 18px !important;
    box-shadow: var(--glass-shadow) !important;
    padding: 0.95rem 1.05rem !important;
    transition: border-color 0.2s ease, transform 0.2s ease;
  }
  [class*="st-key-gx_card_"]:hover,
  .st-key-gx_cosmos_band:hover,
  .st-key-gx_checkin_bar:hover {
    border-color: var(--glass-border-hi) !important;
  }
  [class*="st-key-gx_card_"]:hover {
    transform: translateY(-2px);
  }
  .st-key-gx_cosmos_band { padding: 0.95rem 1.2rem !important; }
  .st-key-gx_checkin_bar { padding: 0.72rem 1.15rem !important; }

  /* Pill CTA buttons on Home */
  [class*="st-key-home_go_"] button,
  .st-key-home_cta_explore button,
  .st-key-home_cta_mission button,
  .st-key-home_learn_more button {
    border-radius: 999px !important;
    height: 36px !important;
    min-height: 36px !important;
    font-size: 0.82rem !important;
    letter-spacing: 0.01em !important;
    white-space: nowrap !important;
  }

  /* 4-column Feature Cards */
  .gx-feat-body {
    display: flex;
    align-items: center;
    gap: 0.68rem;
    height: 92px;
    margin-bottom: 0.65rem;
  }
  .gx-feat-icon {
    width: 52px;
    height: 52px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 13px;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.1);
    overflow: hidden;
  }
  .gx-feat-icon img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    mix-blend-mode: screen;
    transform: scale(1.18);
  }
  .gx-feat-icon svg {
    width: 34px;
    height: 34px;
    filter: drop-shadow(0 0 10px rgba(255,255,255,0.22));
  }
  .gx-feat-meta { min-width: 0; flex: 1; }
  .gx-feat-title {
    font-family: 'Space Grotesk', 'Inter', system-ui, sans-serif;
    font-size: 0.89rem;
    font-weight: 700;
    color: #ffffff;
    line-height: 1.2;
    margin: 0 0 0.22rem;
  }
  .gx-feat-sub {
    font-size: 0.74rem;
    color: #cbd5e1;
    line-height: 1.35;
    margin: 0;
  }

  /* Explore the Cosmos middle band */
  .gx-cosmos-art {
    position: relative;
    width: 100%;
    aspect-ratio: 16 / 10;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    border-radius: 14px;
  }
  .gx-cosmos-art img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    mix-blend-mode: screen;
    -webkit-mask-image: radial-gradient(ellipse 76% 74% at 50% 50%, #000 52%, transparent 100%);
    mask-image: radial-gradient(ellipse 76% 74% at 50% 50%, #000 52%, transparent 100%);
  }
  .gx-cosmos-rings {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
  }
  .gx-cosmos-head {
    display: flex;
    align-items: center;
    gap: 0.45rem;
    font-family: 'Space Grotesk', 'Inter', system-ui, sans-serif;
    font-size: clamp(1.22rem, 2vw, 1.58rem);
    font-weight: 700;
    color: #ffffff;
    margin: 0 0 0.14rem;
    line-height: 1.15;
  }
  .gx-cosmos-head .accent {
    background: linear-gradient(90deg, #ffffff 0%, #cbd5e1 60%, #94a3b8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
  .gx-cosmos-sub {
    font-size: 0.82rem;
    font-style: italic;
    color: var(--ice-soft);
    margin: 0 0 0.9rem;
  }
  .gx-stat-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.55rem;
  }
  .gx-stat-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    padding: 0.4rem 0.2rem;
  }
  .gx-stat-icon {
    width: 34px;
    height: 34px;
    margin-bottom: 0.35rem;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.14);
  }
  .gx-stat-icon svg { width: 19px; height: 19px; }
  .gx-stat-val {
    font-family: 'Space Grotesk', 'Inter', system-ui, sans-serif;
    font-size: clamp(1.05rem, 1.55vw, 1.32rem);
    font-weight: 700;
    color: #ffffff;
    line-height: 1.12;
  }
  .gx-stat-lbl {
    font-size: 0.72rem;
    color: var(--ice-soft);
    margin-top: 0.14rem;
    white-space: nowrap;
  }
  .gx-cosmos-side {
    background: rgba(0, 0, 0, 0.34);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 14px;
    padding: 0.9rem 1rem;
    margin-bottom: 0.65rem;
  }
  .gx-cosmos-side p {
    font-size: 0.82rem;
    color: #e2e8f0;
    line-height: 1.48;
    margin: 0;
  }

  /* Bottom Explorer Check-In Strip */
  .gx-checkin-lead {
    display: flex;
    align-items: center;
    gap: 0.72rem;
  }
  .gx-checkin-badge {
    width: 38px;
    height: 38px;
    border-radius: 50%;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(255,255,255,0.1);
    border: 1px solid rgba(255,255,255,0.28);
    box-shadow: 0 0 14px rgba(255,255,255,0.12);
  }
  .gx-checkin-badge svg { width: 19px; height: 19px; }
  .gx-checkin-title {
    font-family: 'Space Grotesk', 'Inter', system-ui, sans-serif;
    font-size: 0.96rem;
    font-weight: 700;
    color: #ffffff;
    line-height: 1.2;
    margin: 0;
  }
  .gx-checkin-sub {
    font-size: 0.74rem;
    font-style: italic;
    color: var(--ice-soft);
    margin: 0.08rem 0 0;
  }
  .gx-kpi-strip {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.5rem;
  }
  .gx-kpi-cell {
    display: flex;
    align-items: center;
    gap: 0.48rem;
    padding: 0.35rem 0.45rem;
    border-left: 1px solid rgba(255,255,255,0.1);
    min-width: 0;
  }
  .gx-kpi-cell svg {
    width: 20px;
    height: 20px;
    flex-shrink: 0;
    opacity: 0.88;
  }
  .gx-kpi-lbl {
    font-size: 0.68rem;
    color: var(--ice-soft);
    line-height: 1.15;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .gx-kpi-val {
    font-family: 'Space Grotesk', 'Inter', system-ui, sans-serif;
    font-size: 0.96rem;
    font-weight: 700;
    color: #ffffff;
    line-height: 1.15;
  }
  @media (max-width: 960px) {
    .gx-stat-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .gx-kpi-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .gx-kpi-cell { border-left: 0; padding: 0.35rem 0; }
  }
  @media (prefers-reduced-motion: reduce) {
    .gx-hero-astro-svg { animation: none !important; }
  }

  /* Fixed, equal-size Space Knowledge Centre topic cards (no double borders) */
  [class*="st-key-kc_topic_card_"] {
    background: var(--glass-bg) !important;
    border: 1px solid var(--glass-border) !important;
    border-radius: 18px !important;
    box-shadow: var(--glass-shadow) !important;
    padding: 0.85rem !important;
    height: 296px !important;
    min-height: 296px !important;
    max-height: 296px !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: space-between !important;
    margin-bottom: 0.85rem !important;
    transition: border-color 0.2s ease, transform 0.2s ease;
  }
  [class*="st-key-kc_topic_card_"]:hover {
    border-color: var(--glass-border-hi) !important;
    transform: translateY(-2px);
  }
  .kc-card-img-wrap {
    width: 100%;
    height: 146px;
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid rgba(255,255,255,0.12);
    background: rgba(0,0,0,0.45);
    margin-bottom: 0.55rem;
  }
  .kc-card-img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }
  .kc-card-meta {
    height: 52px;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    overflow: hidden;
    margin-bottom: 0.35rem;
  }
  .kc-card-title {
    font-family: 'Space Grotesk', 'Inter', system-ui, sans-serif;
    font-size: 0.98rem;
    font-weight: 700;
    color: #f8fafc;
    line-height: 1.25;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    margin: 0;
  }
  .kc-card-tag {
    font-size: 0.78rem;
    color: var(--ice-soft);
    line-height: 1.3;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    margin: 0.2rem 0 0;
  }
  [class*="st-key-kc_card_"] button {
    height: 36px !important;
    min-height: 36px !important;
    border-radius: 11px !important;
    font-size: 0.84rem !important;
  }

  /* Auto-dismissing Explorer Check-In success pill (stays 3s, then smoothly fades & collapses) */
  .gx-auto-fade-a,
  .gx-auto-fade-b {
    display: inline-block;
    overflow: hidden;
    max-height: 80px;
    animation-duration: 3.55s;
    animation-timing-function: ease;
    animation-fill-mode: forwards;
  }
  .gx-auto-fade-a { animation-name: gxPillFadeA; }
  .gx-auto-fade-b { animation-name: gxPillFadeB; }
  @keyframes gxPillFadeA {
    0%, 82% { opacity: 1; max-height: 80px; margin-top: 0.35rem; transform: translateY(0); }
    100%    { opacity: 0; max-height: 0; margin-top: 0; padding-top: 0; padding-bottom: 0; border-width: 0; transform: translateY(-4px); pointer-events: none; }
  }
  @keyframes gxPillFadeB {
    0%, 82% { opacity: 1; max-height: 80px; margin-top: 0.35rem; transform: translateY(0); }
    100%    { opacity: 0; max-height: 0; margin-top: 0; padding-top: 0; padding-bottom: 0; border-width: 0; transform: translateY(-4px); pointer-events: none; }
  }

  iframe[title="streamlit.components.v1.html"],
  div[data-testid="stVerticalBlock"] > div:has(> iframe[title="streamlit.components.v1.html"]),
  div[data-testid="element-container"]:has(> iframe[title="streamlit.components.v1.html"]) {
    display: none !important;
    position: absolute !important;
    width: 0 !important;
    height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
    border: 0 !important;
    pointer-events: none !important;
  }
</style>
"""

SHELL_VER = 5

SKY_SHELL_SCRIPT = """
(function () {
  const win = window;
  const doc = document;
  const cfg = win.__UNIVERSE_SHELL_CFG__ || {};
  const SHELL_VER = 5;
  if (win.__UNIVERSE_SHELL__ && win.__UNIVERSE_SHELL__.ver === SHELL_VER && typeof win.__UNIVERSE_SHELL__.sync === "function") {
    win.__UNIVERSE_SHELL__.sync(cfg);
    return;
  }

  // Clean teardown if an older shell existed
  if (win.__UNIVERSE_SHELL_AC__) {
    try { win.__UNIVERSE_SHELL_AC__.abort(); } catch (e) {}
  }
  const ac = new AbortController();
  win.__UNIVERSE_SHELL_AC__ = ac;
  const sig = { signal: ac.signal, passive: true };

  const safe = (fn) => (...args) => { try { return fn(...args); } catch (e) {} };

  const BRIDGE_KEYS = {
    u_nav_home: "bridge_nav_home",
    u_nav_classifier: "bridge_nav_classifier",
    u_nav_knowledge: "bridge_nav_knowledge",
    u_nav_quiz: "bridge_nav_quiz",
    u_nav_astra: "bridge_nav_astra",
    u_act_sfx: "bridge_toggle_sfx",
    u_act_voice: "bridge_toggle_voice",
    u_act_sky: "bridge_toggle_sky",
    u_act_reset: "bridge_reset_session",
    u_theme_night: "bridge_theme_night",
    u_theme_aurora: "bridge_theme_aurora",
    u_theme_nebula: "bridge_theme_nebula",
    u_theme_christmas: "bridge_theme_christmas",
  };
  const clickBridge = (token) => {
    try {
      const norm = (s) => (s || "").trim().replace(/^_+|_+$/g, "");
      const target = norm(token);
      const key = BRIDGE_KEYS[target];
      if (key) {
        const byKey = doc.querySelector(`.st-key-${key} button`);
        if (byKey) { byKey.click(); return true; }
      }
      const scope = doc.querySelector(".st-key-nav_bridge") || doc;
      const btns = scope.querySelectorAll("button");
      for (const b of btns) {
        if (norm(b.textContent) === target) { b.click(); return true; }
      }
    } catch (e) {}
    return false;
  };

  const state = { ...cfg, scrollEl: null, railTimer: null, navTimer: null, navHover: false, lastChatCount: -1 };

  // Dedicated sibling roots outside React #root (NEVER mutate #root!)
  let bgRoot = doc.getElementById("universe-bg-root");
  if (!bgRoot) {
    bgRoot = doc.createElement("div");
    bgRoot.id = "universe-bg-root";
    Object.assign(bgRoot.style, { position: "fixed", inset: "0", zIndex: "0", pointerEvents: "none" });
    doc.body.prepend(bgRoot);
  }
  let uiRoot = doc.getElementById("universe-overlay-root");
  if (uiRoot) uiRoot.innerHTML = "";
  else {
    uiRoot = doc.createElement("div");
    uiRoot.id = "universe-overlay-root";
    doc.body.appendChild(uiRoot);
  }

  // 1) Singleton Night-Sky Shooting-Stars Video inside bgRoot
  let video = doc.getElementById("sky-bg-video");
  if (!video) {
    video = doc.createElement("video");
    video.id = "sky-bg-video";
    video.muted = true; video.loop = true; video.autoplay = true; video.playsInline = true;
    video.setAttribute("muted", ""); video.setAttribute("loop", "");
    video.setAttribute("autoplay", ""); video.setAttribute("playsinline", "");
    bgRoot.appendChild(video);
  }
  const syncVideo = safe(() => {
    if (!state.enabled || doc.hidden) video.pause();
    else if (video.src) video.play().catch(() => {});
  });
  if (!video.dataset.loaded) {
    video.dataset.loaded = "1";
    fetch("/app/static/night_sky.mp4")
      .then((r) => (r.ok ? r.arrayBuffer() : Promise.reject(r.status)))
      .then((buf) => {
        video.src = win.URL.createObjectURL(new win.Blob([buf], { type: "video/mp4" }));
        syncVideo();
      })
      .catch(() => { video.src = "/app/static/night_sky.mp4"; syncVideo(); });
  }

  // Lightweight Christmas gentle snow layer (GPU-only CSS, 0 JS loop)
  let snow = doc.getElementById("xmas-snow-layer");
  if (!snow) {
    snow = doc.createElement("div");
    snow.id = "xmas-snow-layer";
    let html = "";
    for (let i = 0; i < 28; i++) {
      const left = ((i * 37) % 100).toFixed(1);
      const size = (2 + (i % 4) * 1.1).toFixed(1);
      const dur = (8 + (i % 6) * 2.1).toFixed(1);
      const delay = (-(i * 0.9) % 12).toFixed(1);
      html += `<span class="x-flake" style="left:${left}%;width:${size}px;height:${size}px;animation-duration:${dur}s;animation-delay:${delay}s;"></span>`;
    }
    snow.innerHTML = html;
    bgRoot.appendChild(snow);
  }

  // Floating background astronauts layer (crisp inline SVGs, GPU-only CSS drift)
  let astros = doc.getElementById("floating-astronauts-layer");
  if (!astros) {
    astros = doc.createElement("div");
    astros.id = "floating-astronauts-layer";
    astros.setAttribute("aria-hidden", "true");
    const makeAstroSvg = (id, pose) => {
      const arms = pose === "wave"
        ? `<path d="M36 58 C24 52 17 41 18 29 C18.5 23 26 23 27 29 C28 38 33 44 41 48" fill="url(#suit-${id})" stroke="#cbd5e1" stroke-width="1.5" stroke-linecap="round"/>
           <circle cx="22.5" cy="24" r="5" fill="#94a3b8" stroke="#e2e8f0" stroke-width="1.2"/>
           <path d="M68 58 C78 66 84 76 80 86 C78 91 71 89 72 83 C73 76 69 70 63 65" fill="url(#suit-${id})" stroke="#cbd5e1" stroke-width="1.5" stroke-linecap="round"/>
           <circle cx="75.5" cy="87" r="4.8" fill="#94a3b8" stroke="#e2e8f0" stroke-width="1.2"/>`
        : `<path d="M36 59 C25 65 20 75 23 85 C25 91 32 89 31 83 C30 76 34 71 41 66" fill="url(#suit-${id})" stroke="#cbd5e1" stroke-width="1.5" stroke-linecap="round"/>
           <circle cx="27" cy="87" r="4.8" fill="#94a3b8" stroke="#e2e8f0" stroke-width="1.2"/>
           <path d="M68 56 C80 49 88 41 91 32 C93 26 86 24 83 30 C80 37 74 44 65 49" fill="url(#suit-${id})" stroke="#cbd5e1" stroke-width="1.5" stroke-linecap="round"/>
           <circle cx="88" cy="28" r="5" fill="#94a3b8" stroke="#e2e8f0" stroke-width="1.2"/>`;
      return `
        <svg viewBox="0 0 110 132" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <linearGradient id="suit-${id}" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stop-color="#f8fafc"/>
              <stop offset="55%" stop-color="#cbd5e1"/>
              <stop offset="100%" stop-color="#64748b"/>
            </linearGradient>
            <linearGradient id="visor-${id}" x1="15%" y1="10%" x2="85%" y2="90%">
              <stop offset="0%" stop-color="#e0f2fe"/>
              <stop offset="28%" stop-color="#38bdf8"/>
              <stop offset="62%" stop-color="#1e3a8a"/>
              <stop offset="100%" stop-color="#020617"/>
            </linearGradient>
            <radialGradient id="glow-${id}" cx="50%" cy="45%" r="55%">
              <stop offset="0%" stop-color="#bae6fd" stop-opacity="0.22"/>
              <stop offset="100%" stop-color="#bae6fd" stop-opacity="0"/>
            </radialGradient>
          </defs>
          <circle cx="53" cy="58" r="48" fill="url(#glow-${id})"/>
          <!-- Tether curve -->
          <path d="M22 68 C4 76 6 106 24 114" fill="none" stroke="rgba(226,232,240,0.42)" stroke-width="1.6" stroke-dasharray="3 3" stroke-linecap="round"/>
          <!-- Jetpack backpack -->
          <rect x="26" y="45" width="52" height="36" rx="10" fill="#64748b" stroke="#cbd5e1" stroke-width="1.4"/>
          <rect x="22" y="51" width="8" height="22" rx="4" fill="#94a3b8"/>
          <rect x="74" y="51" width="8" height="22" rx="4" fill="#94a3b8"/>
          <!-- Legs -->
          <path d="M42 84 C39 98 34 108 32 118 C31 124 41 126 43 119 C45 110 49 100 52 88" fill="url(#suit-${id})" stroke="#cbd5e1" stroke-width="1.5"/>
          <ellipse cx="36" cy="121" rx="7.5" ry="4.6" transform="rotate(-12 36 121)" fill="#475569" stroke="#e2e8f0" stroke-width="1.2"/>
          <path d="M62 84 C65 98 70 107 75 116 C78 122 86 118 82 111 C77 102 72 94 69 83" fill="url(#suit-${id})" stroke="#cbd5e1" stroke-width="1.5"/>
          <ellipse cx="80" cy="116" rx="7.5" ry="4.6" transform="rotate(20 80 116)" fill="#475569" stroke="#e2e8f0" stroke-width="1.2"/>
          <!-- Torso -->
          <rect x="36" y="49" width="32" height="39" rx="13" fill="url(#suit-${id})" stroke="#e2e8f0" stroke-width="1.5"/>
          <!-- Chest control pack -->
          <rect x="43" y="58" width="18" height="14" rx="4" fill="#1e293b" stroke="#cbd5e1" stroke-width="1.1"/>
          <circle cx="47.5" cy="63" r="1.8" fill="#38bdf8"/>
          <circle cx="52" cy="63" r="1.8" fill="#f87171"/>
          <circle cx="56.5" cy="63" r="1.8" fill="#4ade80"/>
          <rect x="46" y="67" width="12" height="2.4" rx="1.2" fill="#94a3b8"/>
          <!-- Arms -->
          ${arms}
          <!-- Helmet -->
          <circle cx="52" cy="31" r="21" fill="url(#suit-${id})" stroke="#f8fafc" stroke-width="1.8"/>
          <!-- Ear pods -->
          <rect x="28" y="25" width="5" height="12" rx="2.5" fill="#94a3b8" stroke="#e2e8f0" stroke-width="1"/>
          <rect x="71" y="25" width="5" height="12" rx="2.5" fill="#94a3b8" stroke="#e2e8f0" stroke-width="1"/>
          <!-- Visor -->
          <ellipse cx="52" cy="31" rx="14.5" ry="12.5" fill="url(#visor-${id})" stroke="#e2e8f0" stroke-width="1.2"/>
          <!-- Visor reflections -->
          <path d="M43 24 C47 20 53 20 57 22" fill="none" stroke="rgba(255,255,255,0.75)" stroke-width="2.4" stroke-linecap="round"/>
          <circle cx="60" cy="27" r="1.8" fill="rgba(255,255,255,0.75)"/>
          <circle cx="44.5" cy="35" r="1" fill="rgba(255,255,255,0.45)"/>
        </svg>`;
    };
    const specs = [
      ["astro-1", "wave"],
      ["astro-2", "reach"],
      ["astro-3", "reach"],
      ["astro-4", "wave"],
      ["astro-5", "wave"],
    ];
    astros.innerHTML = specs
      .map(([cls, pose], i) => `<div class="astro-float ${cls}">${makeAstroSvg(i + 1, pose)}</div>`)
      .join("");
    bgRoot.appendChild(astros);
  }

  // Crisp inline SVG icons (monochrome, executive web-dev style)
  const SVG = {
    sfx: '<svg viewBox="0 0 24 24"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M19 5a9 9 0 0 1 0 14"/></svg>',
    voice: '<svg viewBox="0 0 24 24"><rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10a7 7 0 0 0 14 0"/><line x1="12" y1="17" x2="12" y2="22"/></svg>',
    sky: '<svg viewBox="0 0 24 24"><path d="M12 3l1.9 5.6L19.5 10l-5.6 1.9L12 17.5l-1.9-5.6L4.5 10l5.6-1.4z"/></svg>',
    theme: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
    session: '<svg viewBox="0 0 24 24"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>',
  };

  // 2) Pro Web-Developer Top Header (inside uiRoot)
  const hdr = doc.createElement("header");
  hdr.id = "pro-top-header";
  hdr.innerHTML = `
    <div class="pth-brand" title="Go Home (1)">
      <span class="pth-dot"></span>
      <span class="pth-name">Galaxion</span>
    </div>
    <div class="pth-utils">
      <button type="button" class="pth-pill" id="pth-theme" title="Switch Theme (C)">${SVG.theme}<span class="pth-lbl">Theme</span></button>
      <button type="button" class="pth-pill" id="pth-sfx" title="Toggle Sound FX (M)">${SVG.sfx}<span class="pth-lbl">SFX</span></button>
      <button type="button" class="pth-pill" id="pth-voice" title="Toggle Auto-Speak (V)">${SVG.voice}<span class="pth-lbl">Voice</span></button>
      <button type="button" class="pth-pill" id="pth-sky" title="Toggle Night Sky Video (S)">${SVG.sky}<span class="pth-lbl">Sky</span></button>
      <button type="button" class="pth-pill" id="pth-session" title="Session Pop-up (I)">${SVG.session}<span class="pth-lbl">Session</span></button>
      <button type="button" class="pth-pill icon-only" id="pth-help" title="Shortcuts (?)">?</button>
    </div>
  `;
  uiRoot.appendChild(hdr);
  hdr.querySelector(".pth-brand").addEventListener("click", safe(() => clickBridge("__u_nav_home__")), { signal: ac.signal });
  hdr.querySelector("#pth-theme").addEventListener("click", safe(() => openModal("theme-modal")), { signal: ac.signal });
  hdr.querySelector("#pth-sfx").addEventListener("click", safe(() => clickBridge("__u_act_sfx__")), { signal: ac.signal });
  hdr.querySelector("#pth-voice").addEventListener("click", safe(() => clickBridge("__u_act_voice__")), { signal: ac.signal });
  hdr.querySelector("#pth-sky").addEventListener("click", safe(() => clickBridge("__u_act_sky__")), { signal: ac.signal });
  hdr.querySelector("#pth-session").addEventListener("click", safe(() => openModal("session-modal")), { signal: ac.signal });
  hdr.querySelector("#pth-help").addEventListener("click", safe(() => openModal("shortcut-modal")), { signal: ac.signal });

  // 3) Liquid Glass Pop-up Windows (Theme + Shortcuts + Session) inside uiRoot
  const themeModal = doc.createElement("div");
  themeModal.id = "theme-modal";
  themeModal.className = "lg-modal";
  themeModal.innerHTML = `
    <div class="sc-card">
      <div class="sc-head">
        <span class="sc-title">Night Sky Themes</span>
        <button type="button" class="sc-close" aria-label="Close">×</button>
      </div>
      <div class="th-grid">
        <button type="button" class="th-opt" data-theme="night">
          <div class="th-opt-name"><span class="th-swatch" style="background:#e2e8f0;"></span>Night Black</div>
          <div class="th-opt-desc">Monochrome Liquid Glass</div>
        </button>
        <button type="button" class="th-opt" data-theme="aurora">
          <div class="th-opt-name"><span class="th-swatch" style="background:#5eead4;"></span>Aurora</div>
          <div class="th-opt-desc">Polar teal & ice glass</div>
        </button>
        <button type="button" class="th-opt" data-theme="nebula">
          <div class="th-opt-name"><span class="th-swatch" style="background:#c4b5fd;"></span>Nebula</div>
          <div class="th-opt-desc">Indigo & rose highlights</div>
        </button>
        <button type="button" class="th-opt" data-theme="christmas">
          <div class="th-opt-name"><span class="th-swatch" style="background:linear-gradient(135deg,#fde047,#f87171);"></span>Christmas Sky</div>
          <div class="th-opt-desc">Snowfall & bell jingles</div>
        </button>
      </div>
      <button type="button" class="sc-action-btn" id="xmas-bell-btn">Play Sleigh-Bell Jingle</button>
    </div>
  `;
  themeModal.addEventListener("click", safe((e) => { if (e.target === themeModal) closeModals(); }), { signal: ac.signal });
  themeModal.querySelector(".sc-close").addEventListener("click", safe(() => closeModals()), { signal: ac.signal });
  themeModal.querySelectorAll(".th-opt").forEach((opt) => {
    opt.addEventListener("click", safe(() => {
      const t = opt.dataset.theme;
      closeModals();
      clickBridge(`__u_theme_${t}__`);
    }), { signal: ac.signal });
  });
  themeModal.querySelector("#xmas-bell-btn").addEventListener("click", safe(() => {
    if (win.__ASTRA_AUDIO__) win.__ASTRA_AUDIO__.play("jingle");
  }), { signal: ac.signal });
  uiRoot.appendChild(themeModal);

  const shortcutModal = doc.createElement("div");
  shortcutModal.id = "shortcut-modal";
  shortcutModal.className = "lg-modal";
  shortcutModal.innerHTML = `
    <div class="sc-card">
      <div class="sc-head">
        <span class="sc-title">Keyboard Shortcuts</span>
        <button type="button" class="sc-close" aria-label="Close">×</button>
      </div>
      <div class="sc-row"><span>Switch pages (Home → ASTRA)</span><span class="sc-kbd">1 – 5</span></div>
      <div class="sc-row"><span>Scroll to top / bottom</span><span class="sc-kbd">T / B</span></div>
      <div class="sc-row"><span>Open Theme switcher</span><span class="sc-kbd">C</span></div>
      <div class="sc-row"><span>Toggle Sound FX</span><span class="sc-kbd">M</span></div>
      <div class="sc-row"><span>Toggle Auto-Speak Voice</span><span class="sc-kbd">V</span></div>
      <div class="sc-row"><span>Toggle Shooting-Stars Sky</span><span class="sc-kbd">S</span></div>
      <div class="sc-row"><span>Session Pop-up Window</span><span class="sc-kbd">I</span></div>
      <div class="sc-row"><span>Open / close shortcuts</span><span class="sc-kbd">? / Esc</span></div>
    </div>
  `;
  shortcutModal.addEventListener("click", safe((e) => { if (e.target === shortcutModal) closeModals(); }), { signal: ac.signal });
  shortcutModal.querySelector(".sc-close").addEventListener("click", safe(() => closeModals()), { signal: ac.signal });
  uiRoot.appendChild(shortcutModal);

  const sessionModal = doc.createElement("div");
  sessionModal.id = "session-modal";
  sessionModal.className = "lg-modal";
  sessionModal.innerHTML = `
    <div class="sc-card">
      <div class="sc-head">
        <span class="sc-title">Explorer Session</span>
        <button type="button" class="sc-close" aria-label="Close">×</button>
      </div>
      <div id="session-modal-body"></div>
      <button type="button" class="sc-action-btn" id="session-reset-btn">Reset Session Stats</button>
    </div>
  `;
  sessionModal.addEventListener("click", safe((e) => { if (e.target === sessionModal) closeModals(); }), { signal: ac.signal });
  sessionModal.querySelector(".sc-close").addEventListener("click", safe(() => closeModals()), { signal: ac.signal });
  sessionModal.querySelector("#session-reset-btn").addEventListener("click", safe(() => { closeModals(); clickBridge("__u_act_reset__"); }), { signal: ac.signal });
  uiRoot.appendChild(sessionModal);

  const closeModals = safe(() => {
    themeModal.classList.remove("open");
    shortcutModal.classList.remove("open");
    sessionModal.classList.remove("open");
  });
  const openModal = safe((id) => {
    const target = doc.getElementById(id);
    if (!target) return;
    const isOpen = target.classList.contains("open");
    closeModals();
    if (!isOpen) target.classList.add("open");
  });
  const renderSessionModal = safe((s) => {
    const body = sessionModal.querySelector("#session-modal-body");
    if (!body || !s) return;
    const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;" }[c]));
    const best = s.quiz_best !== null && s.quiz_best !== undefined ? `${s.quiz_best}/16` : "—";
    const explorer = s.explorer ? esc(s.explorer) : "Guest Explorer";
    body.innerHTML = `
      <div class="sc-row"><span>Explorer</span><b>${explorer}</b></div>
      <div class="sc-row"><span>Started at</span><b>${esc(s.started_at || "--:--")}</b></div>
      <div class="sc-row"><span>Galaxies Scanned</span><b>${esc(s.galaxies ?? 0)}</b></div>
      <div class="sc-row"><span>Topics Explored</span><b>${esc(s.topics ?? 0)}/7</b></div>
      <div class="sc-row"><span>Best Quiz Score</span><b>${best}</b></div>
      <div class="sc-row"><span>ASTRA Messages</span><b>${esc(s.astra ?? 0)}</b></div>
    `;
  });

  // 4) Scroll Progress Bar & Container Helpers (inside uiRoot)
  const bar = doc.createElement("div");
  bar.id = "scroll-warp-bar";
  uiRoot.appendChild(bar);

  const getScrollEl = () => doc.querySelector('section[data-testid="stMain"]') || doc.querySelector('[data-testid="stAppViewContainer"]') || doc.documentElement;
  const getScrollInfo = () => {
    const el = getScrollEl();
    const y = Math.max(win.scrollY || 0, el ? el.scrollTop : 0);
    const max = Math.max(1, el ? el.scrollHeight - el.clientHeight : doc.documentElement.scrollHeight - doc.documentElement.clientHeight);
    return { el, y, max, pct: Math.min(100, Math.max(0, (y / max) * 100)) };
  };
  const scrollToY = safe((y) => {
    const el = getScrollEl();
    if (el && el.scrollTo) el.scrollTo({ top: y, behavior: "smooth" });
    win.scrollTo({ top: y, behavior: "smooth" });
  });

  // 5) Right-Hand Floating Sub-Scroll Rail (inside uiRoot)
  const rail = doc.createElement("aside");
  rail.id = "sub-scroll-rail";
  rail.setAttribute("aria-label", "Page scroll rail");
  rail.innerHTML = `
    <button type="button" class="ssr-btn" id="ssr-top" title="Scroll to top (T)">↑</button>
    <div class="ssr-track" id="ssr-track" title="Click or drag to scroll">
      <div class="ssr-fill" id="ssr-fill"></div>
      <div class="ssr-thumb" id="ssr-thumb"></div>
      <div id="ssr-dots"></div>
    </div>
    <button type="button" class="ssr-btn" id="ssr-bot" title="Scroll to bottom (B)">↓</button>
  `;
  uiRoot.appendChild(rail);
  rail.querySelector("#ssr-top").addEventListener("click", safe(() => scrollToY(0)), { signal: ac.signal });
  rail.querySelector("#ssr-bot").addEventListener("click", safe(() => scrollToY(getScrollInfo().max + 400)), { signal: ac.signal });

  const track = rail.querySelector("#ssr-track");
  let dragging = false;
  const scrub = safe((clientY) => {
    const r = track.getBoundingClientRect();
    const frac = Math.min(1, Math.max(0, (clientY - r.top) / (r.height || 1)));
    const info = getScrollInfo();
    if (info.el) info.el.scrollTop = frac * info.max;
    win.scrollTo(0, frac * info.max);
  });
  track.addEventListener("pointerdown", safe((e) => { dragging = true; scrub(e.clientY); }), { signal: ac.signal });
  win.addEventListener("pointermove", safe((e) => { if (dragging) { if (e.buttons === 0) dragging = false; else scrub(e.clientY); } }), sig);
  win.addEventListener("pointerup", safe(() => { dragging = false; }), sig);
  win.addEventListener("pointercancel", safe(() => { dragging = false; }), sig);

  const refreshDots = safe(() => {
    const dotsBox = rail.querySelector("#ssr-dots");
    if (!dotsBox) return;
    dotsBox.innerHTML = "";
    const el = getScrollEl();
    const max = Math.max(1, el ? el.scrollHeight : 1);
    const elTop = el ? el.getBoundingClientRect().top : 0;
    const elScroll = el ? el.scrollTop : 0;
    const targets = doc.querySelectorAll('[data-testid="stMain"] h1, [data-testid="stMain"] h2, [data-testid="stMain"] h3, [data-testid="stMain"] .panel-title');
    let added = 0;
    targets.forEach((node) => {
      if (added >= 8) return;
      const text = (node.innerText || "").trim().slice(0, 36);
      if (!text) return;
      const absY = Math.max(0, node.getBoundingClientRect().top - elTop + elScroll);
      const frac = Math.min(0.96, Math.max(0.04, absY / max));
      const dot = doc.createElement("div");
      dot.className = "ssr-dot";
      dot.style.top = `${(frac * 100).toFixed(1)}%`;
      dot.title = text;
      dot.addEventListener("click", safe((e) => { e.stopPropagation(); scrollToY(Math.max(0, absY - 76)); }));
      dotsBox.appendChild(dot);
      added++;
    });
  });

  const bumpRail = safe(() => {
    rail.classList.add("active");
    if (state.railTimer) clearTimeout(state.railTimer);
    state.railTimer = setTimeout(() => rail.classList.remove("active"), 2200);
  });

  // 6) Liquid Bottom Nav (5s Auto-Hide, inside uiRoot)
  const NAV = [
    ["home", "Home"],
    ["classifier", "Classifier"],
    ["knowledge", "Knowledge"],
    ["quiz", "Quiz"],
    ["astra", "ASTRA"],
  ];
  const lbn = doc.createElement("nav");
  lbn.id = "liquid-bottom-nav";
  lbn.setAttribute("aria-label", "Quick navigation");
  const scheduleHideNav = safe(() => {
    if (state.navTimer) clearTimeout(state.navTimer);
    if (!state.navHover) state.navTimer = setTimeout(() => { if (!state.navHover) lbn.classList.add("lbn-hidden"); }, 5000);
  });
  const showNav = safe(() => { lbn.classList.remove("lbn-hidden"); scheduleHideNav(); });
  NAV.forEach(([key, label]) => {
    const b = doc.createElement("button");
    b.type = "button"; b.className = "lbn-btn"; b.dataset.page = key; b.textContent = label;
    b.addEventListener("click", safe(() => { showNav(); closeModals(); clickBridge(`__u_nav_${key}__`); }), { signal: ac.signal });
    lbn.appendChild(b);
  });
  lbn.addEventListener("mouseenter", safe(() => { state.navHover = true; if (state.navTimer) clearTimeout(state.navTimer); showNav(); }), sig);
  lbn.addEventListener("mouseleave", safe(() => { state.navHover = false; scheduleHideNav(); }), sig);
  uiRoot.appendChild(lbn);

  // 7) Scroll Sync & ASTRA Chat Auto-Scroll
  const onScroll = safe(() => {
    const info = getScrollInfo();
    bar.style.width = `${info.pct.toFixed(1)}%`;
    const fill = rail.querySelector("#ssr-fill");
    const thumb = rail.querySelector("#ssr-thumb");
    if (fill) fill.style.height = `${info.pct.toFixed(1)}%`;
    if (thumb) thumb.style.top = `${info.pct.toFixed(1)}%`;
    bumpRail();
    showNav();
  });
  const bindScroll = safe(() => {
    const el = getScrollEl();
    if (el && el !== state.scrollEl) {
      if (state.scrollEl) state.scrollEl.removeEventListener("scroll", onScroll);
      state.scrollEl = el;
      el.addEventListener("scroll", onScroll, sig);
    }
  });
  const autoScrollChat = safe(() => {
    const marker = doc.querySelector(".astra-chat-end");
    if (!marker) { state.lastChatCount = -1; return; }
    const count = parseInt(marker.dataset.count || "0", 10);
    if (count !== state.lastChatCount) {
      state.lastChatCount = count;
      const box = marker.closest('div[data-testid="stVerticalBlockBorderWrapper"]');
      if (box) setTimeout(() => { box.scrollTop = box.scrollHeight; }, 60);
    }
  });

  doc.addEventListener("keydown", safe((e) => {
    const tag = ((e && e.target && e.target.tagName) || "").toLowerCase();
    if (e.key === "Escape") { closeModals(); return; }
    if (tag === "input" || tag === "textarea" || (e.target && e.target.isContentEditable)) return;
    if (e.key === "?") openModal("shortcut-modal");
    else if (e.key === "c" || e.key === "C") openModal("theme-modal");
    else if (e.key === "i" || e.key === "I") openModal("session-modal");
    else if (["1","2","3","4","5"].includes(e.key)) clickBridge(`__u_nav_${NAV[parseInt(e.key, 10) - 1][0]}__`);
    else if (e.key === "t" || e.key === "T") scrollToY(0);
    else if (e.key === "b" || e.key === "B") scrollToY(getScrollInfo().max + 400);
    else if (e.key === "m" || e.key === "M") clickBridge("__u_act_sfx__");
    else if (e.key === "v" || e.key === "V") clickBridge("__u_act_voice__");
    else if (e.key === "s" || e.key === "S") clickBridge("__u_act_sky__");
  }), { signal: ac.signal });

  win.addEventListener("scroll", onScroll, { signal: ac.signal, passive: true, capture: true });
  doc.addEventListener("mousemove", showNav, sig);
  doc.addEventListener("touchstart", showNav, sig);
  doc.addEventListener("visibilitychange", syncVideo, sig);

  win.__UNIVERSE_SHELL__ = {
    ver: SHELL_VER,
    openModal,
    closeModals,
    sync: safe((next) => {
      const pageChanged = next.page !== state.page;
      Object.assign(state, next);
      doc.body.dataset.theme = state.theme || "night";
      doc.body.classList.toggle("motion-off", !state.enabled);
      hdr.querySelector("#pth-sfx").classList.toggle("on", !!state.sfx);
      hdr.querySelector("#pth-voice").classList.toggle("on", !!state.voice);
      hdr.querySelector("#pth-sky").classList.toggle("on", !!state.enabled);
      hdr.querySelector("#pth-theme").classList.toggle("on", state.theme && state.theme !== "night");
      themeModal.querySelectorAll(".th-opt").forEach((o) => o.classList.toggle("active", o.dataset.theme === state.theme));
      lbn.querySelectorAll(".lbn-btn").forEach((b) => b.classList.toggle("active", b.dataset.page === state.page));
      renderSessionModal(state.summary);
      bindScroll();
      if (pageChanged) {
        const el = getScrollEl();
        if (el) el.scrollTop = 0;
        win.scrollTo(0, 0);
        bar.style.width = "0%";
        state.lastChatCount = -1;
        closeModals();
        showNav();
      }
      syncVideo();
      setTimeout(() => { refreshDots(); onScroll(); autoScrollChat(); }, 90);
    })
  };

  win.__UNIVERSE_SHELL__.sync(cfg);
  showNav();
})();
"""


def inject_theme(
    motion_3d: bool = True,
    active_page: str = "home",
    sfx_enabled: bool = True,
    auto_speak: bool = False,
    theme: str = "night",
    session_summary: dict | None = None,
) -> None:
    st.markdown(LIQUID_GLASS_CSS, unsafe_allow_html=True)
    safe_page = active_page if active_page in {"home", "classifier", "knowledge", "quiz", "astra"} else "home"
    safe_theme = theme if theme in {"night", "aurora", "nebula", "christmas"} else "night"
    cfg_json = json.dumps(
        {
            "enabled": bool(motion_3d),
            "page": safe_page,
            "sfx": bool(sfx_enabled),
            "voice": bool(auto_speak),
            "theme": safe_theme,
            "summary": session_summary or {},
        }
    ).replace("</", "<\\/")
    script_json = json.dumps(SKY_SHELL_SCRIPT).replace("</", "<\\/")
    # Execute the shell in the parent window's permanent realm so Streamlit
    # replacing this iframe on rerun never detaches navigation click listeners.
    bootstrap = (
        "<script>(function(){"
        "try{"
        "var w=window.parent,d=w.document;"
        "if(window.frameElement)window.frameElement.style.display='none';"
        f"w.__UNIVERSE_SHELL_CFG__={cfg_json};"
        f"if(!w.__UNIVERSE_SHELL__||w.__UNIVERSE_SHELL__.ver!=={SHELL_VER}){{"
        "var sc=d.createElement('script');"
        f"sc.textContent={script_json};"
        "d.head.appendChild(sc);"
        "sc.remove();"
        "}else if(typeof w.__UNIVERSE_SHELL__.sync==='function'){"
        "w.__UNIVERSE_SHELL__.sync(w.__UNIVERSE_SHELL_CFG__);"
        "}"
        "}catch(e){console.error('UniverseShell bootstrap:',e);}"
        "})();</script>"
    )
    components.html(bootstrap, height=0, width=0)


def render_page_header(first_word: str, accent_words: str, subtitle: str) -> None:
    spiral_uri = img_to_b64("assets/title_spiral.jpg")
    icon_html = f'<img src="{spiral_uri}" alt="galaxy">' if spiral_uri else ""
    st.markdown(
        f"""
        <div class="dash-header">
          {icon_html}
          <div>
            <h1 class="dash-title">{first_word} <span class="accent">{accent_words}</span></h1>
            <p class="dash-sub">{subtitle}</p>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
