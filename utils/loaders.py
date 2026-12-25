"""Reusable space-themed CSS/SVG loader and real response speed badge."""

import html


def render_loader(slot, status_text: str = "Scanning deep space...") -> None:
    """Display an animated orbiting-planet & warp-ring loader inside a placeholder."""
    safe_text = html.escape(str(status_text))
    slot.markdown(
        f"""
        <div class="space-loader">
          <div class="warp-ring">
            <div class="orbit-dot"></div>
          </div>
          <span class="loader-text">{safe_text}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def speed_badge_html(elapsed_sec: float, verb: str = "Result") -> str:
    """Return HTML for a sleek real execution-time badge."""
    safe_verb = html.escape(str(verb))
    if elapsed_sec < 0.05:
        timing = f"{elapsed_sec * 1000:.0f} ms"
    else:
        timing = f"{elapsed_sec:.2f}s"
    return f'<span class="speed-badge">⚡ {safe_verb} in {timing}</span>'
