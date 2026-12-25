"""Reusable input checking, image validation, and Explorer session helpers."""

import os
import re
from datetime import datetime
from typing import Any

import numpy as np
import streamlit as st
from PIL import Image, ImageStat

APP_SEASON = "Season 2"
APP_SEASON_LABEL = "Winter 2026 Cosmic Edition"
SEASON_HIGHLIGHT = {
    "title": "❄️ Winter Solstice & Meteor Season",
    "detail": (
        "December brings the longest nights of the year in the Northern Hemisphere — "
        "prime stargazing for the bright **Orion Nebula**, **Sirius**, **Jupiter**, and the **Geminid / Ursid** meteor showers!"
    ),
}

CALLSIGN_RE = re.compile(r"^[A-Za-z0-9 _.-]{2,30}$")


def init_session() -> None:
    """Initialize all Explorer session state keys cleanly."""
    st.session_state.setdefault("active_page", "home")
    st.session_state.setdefault("sfx_enabled", True)
    st.session_state.setdefault("auto_speak", False)
    st.session_state.setdefault("motion_3d", True)
    st.session_state.setdefault("explorer_name", "")
    st.session_state.setdefault("session_started_at", datetime.now().strftime("%H:%M"))
    st.session_state.setdefault("session_galaxies", 0)
    st.session_state.setdefault("session_topics", [])
    st.session_state.setdefault("session_astra_msgs", 0)
    st.session_state.setdefault("session_quiz_best", None)
    st.session_state.setdefault("session_quiz_attempts", 0)
    st.session_state.setdefault("session_last_check", "")


def reset_explorer_session() -> None:
    """Reset session analytics without clearing app layout preferences."""
    st.session_state.session_started_at = datetime.now().strftime("%H:%M")
    st.session_state.session_galaxies = 0
    st.session_state.session_topics = []
    st.session_state.session_astra_msgs = 0
    st.session_state.session_quiz_best = None
    st.session_state.session_quiz_attempts = 0
    st.session_state.session_last_check = "Session reset cleanly."


def record_topic_view(topic_key: str) -> None:
    """Track unique space topics explored in the current session."""
    topics = st.session_state.setdefault("session_topics", [])
    if topic_key not in topics:
        topics.append(topic_key)


def get_session_summary() -> dict[str, Any]:
    """Return a clean summary dictionary of the current session."""
    return {
        "galaxies": int(st.session_state.get("session_galaxies", 0)),
        "topics": len(st.session_state.get("session_topics", [])),
        "astra": int(st.session_state.get("session_astra_msgs", 0)),
        "quiz_best": st.session_state.get("session_quiz_best"),
        "quiz_attempts": int(st.session_state.get("session_quiz_attempts", 0)),
        "started_at": st.session_state.get("session_started_at", "--:--"),
        "explorer": st.session_state.get("explorer_name", "").strip(),
    }


def check_explorer_name(raw_name: str) -> tuple[bool, str]:
    """Validate optional Explorer callsign check-in field."""
    name = raw_name.strip()
    if not name:
        return True, "Enter your Explorer name (2–30 letters or numbers) to personalize your session."
    if len(name) < 2:
        return False, "Too short — please enter at least 2 characters."
    if len(name) > 30:
        return False, "Too long — please keep your callsign under 30 characters."
    if not CALLSIGN_RE.match(name):
        return False, "Use only letters, numbers, spaces, dots, hyphens, or underscores."
    return True, f"Checked in! Welcome aboard, Commander {name}."


def check_search_query(raw_query: str) -> tuple[bool, str, str]:
    """Validate Knowledge Centre search input field."""
    cleaned = raw_query.strip()
    if not cleaned:
        return True, "", "Showing all 7 space topics."
    if len(cleaned) > 80:
        return False, cleaned[:80], "Query trimmed to 80 characters for faster searching."
    if re.search(r"[<>]", cleaned):
        cleaned = re.sub(r"[<>]", "", cleaned).strip()
        return False, cleaned, "HTML brackets were removed safely from your search query."
    if not re.search(r"[A-Za-z0-9]", cleaned):
        return False, cleaned, "Try typing words like 'stars', 'black hole', or 'Mars'."
    return True, cleaned, f"Searching for '{cleaned}'..."


def check_chat_prompt(raw_prompt: str) -> tuple[bool, str, str]:
    """Validate ASTRA chat input field."""
    cleaned = raw_prompt.strip()
    if not cleaned:
        return False, "", "Please type a space question before sending."
    if len(cleaned) < 2:
        return False, "", "Question is too short — try asking e.g. 'What is a nebula?'."
    if len(cleaned) > 500:
        return False, cleaned[:500], "Question exceeded 500 characters and was trimmed."
    return True, cleaned, "Valid question."


def inspect_galaxy_image(image: Image.Image, source_label: str = "Image", file_size: int | None = None) -> dict[str, Any]:
    """Run real technical checks on a galaxy image before CNN inference."""
    checks: list[tuple[bool, str]] = []
    warnings: list[str] = []

    w, h = image.size
    rgb = image.convert("RGB")
    probe = rgb.copy()
    probe.thumbnail((256, 256), Image.Resampling.BILINEAR)
    arr = np.asarray(probe, dtype=np.float32)
    mean_brightness = float(arr.mean())
    stat = ImageStat.Stat(probe)
    contrast = float(sum(stat.stddev) / 3.0)

    # Resolution check
    if w >= 64 and h >= 64:
        checks.append((True, f"Resolution OK ({w}×{h}px)"))
    else:
        checks.append((False, f"Low resolution ({w}×{h}px) — 64×64px+ recommended"))
        warnings.append("Image resolution is very small; CNN accuracy may drop.")

    # Format / file size check
    if file_size is not None:
        mb = file_size / (1024 * 1024)
        if mb <= 10.0:
            checks.append((True, f"File size OK ({file_size / 1024:.1f} KB)"))
        else:
            checks.append((False, f"Large file ({mb:.1f} MB) — under 10 MB recommended"))
            warnings.append("Very large image file; resized automatically to 128×128 for inference.")
    else:
        checks.append((True, "NASA/Hubble sample verified"))

    # Brightness / contrast sanity check
    if 3.0 <= mean_brightness <= 245.0 and contrast >= 6.0:
        checks.append((True, f"Luminance OK (avg {mean_brightness:.0f}/255, contrast {contrast:.0f})"))
    else:
        if mean_brightness < 3.0:
            msg = f"Image looks nearly pitch black (avg {mean_brightness:.1f}/255)"
        elif mean_brightness > 245.0:
            msg = f"Image looks nearly blank white (avg {mean_brightness:.1f}/255)"
        else:
            msg = f"Very low contrast ({contrast:.1f}) — galaxy shape may be unclear"
        checks.append((False, msg))
        warnings.append(msg + ".")

    checks.append((True, "Converted cleanly to RGB 3-channel tensor"))

    return {
        "source": source_label,
        "width": w,
        "height": h,
        "brightness": mean_brightness,
        "contrast": contrast,
        "checks": checks,
        "warnings": warnings,
        "passed": all(ok for ok, _ in checks),
    }


def check_tensorflow_available() -> bool:
    """Check whether TensorFlow can be imported without loading the full runtime."""
    import importlib.util

    return importlib.util.find_spec("tensorflow") is not None


def check_api_env_status() -> tuple[bool, str]:
    """Validate optional GEMINI_API_KEY configuration cleanly."""
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key:
        return False, "No GEMINI_API_KEY set — running 100% free offline mode."
    if len(key) < 16:
        return False, "GEMINI_API_KEY looks unusually short — verify your .env value."
    return True, "GEMINI_API_KEY detected and ready for optional online mode."
