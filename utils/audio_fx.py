"""Lightweight singleton Web Audio API sci-fi SFX (zero external files)."""

import streamlit as st
import streamlit.components.v1 as components

_ALLOWED_SFX = {"click", "whoosh", "scan", "correct", "wrong", "jingle"}

_AUDIO_ENGINE_JS = """
<script>
(function () {
  let win, doc;
  try {
    win = window.parent;
    doc = win.document;
    if (window.frameElement) window.frameElement.style.display = "none";
  } catch (e) { return; }

  const enabled = __ENABLED__;
  const pending = "__PENDING__";

  if (!win.__ASTRA_AUDIO__) {
    win.__ASTRA_AUDIO__ = {
      ctx: null,
      enabled: enabled,
      timers: [],
      clearTimers() {
        while (this.timers.length) clearTimeout(this.timers.pop());
      },
      unlock() {
        if (!this.enabled) return;
        try {
          const AC = win.AudioContext || win.webkitAudioContext;
          if (!AC) return;
          if (!this.ctx) this.ctx = new AC();
          if (this.ctx.state === "suspended") this.ctx.resume().catch(() => {});
        } catch (e) {}
      },
      tone(freq, endFreq, dur, type, vol) {
        if (!this.enabled) return;
        this.unlock();
        if (!this.ctx || this.ctx.state !== "running") return;
        try {
          const t = this.ctx.currentTime;
          const osc = this.ctx.createOscillator();
          const gain = this.ctx.createGain();
          osc.type = type || "sine";
          osc.frequency.setValueAtTime(freq, t);
          osc.frequency.exponentialRampToValueAtTime(Math.max(40, endFreq), t + dur);
          gain.gain.setValueAtTime(0.0001, t);
          gain.gain.linearRampToValueAtTime(vol || 0.05, t + 0.012);
          gain.gain.exponentialRampToValueAtTime(0.0001, t + dur);
          osc.connect(gain);
          gain.connect(this.ctx.destination);
          osc.start(t);
          osc.stop(t + dur + 0.02);
        } catch (e) {}
      },
      later(fn, ms) {
        const id = setTimeout(() => {
          this.timers = this.timers.filter((x) => x !== id);
          if (this.enabled) fn();
        }, ms);
        this.timers.push(id);
      },
      play(kind) {
        if (!this.enabled) return;
        this.clearTimers();
        if (kind === "click") {
          this.tone(620, 420, 0.065, "triangle", 0.032);
        } else if (kind === "whoosh") {
          this.tone(180, 520, 0.2, "sine", 0.032);
          this.later(() => this.tone(520, 260, 0.14, "sine", 0.02), 85);
        } else if (kind === "scan") {
          this.tone(330, 660, 0.2, "sine", 0.04);
          this.later(() => this.tone(660, 880, 0.18, "triangle", 0.035), 130);
        } else if (kind === "correct") {
          this.tone(523.25, 523.25, 0.11, "sine", 0.05);
          this.later(() => this.tone(659.25, 659.25, 0.11, "sine", 0.05), 90);
          this.later(() => this.tone(783.99, 783.99, 0.2, "triangle", 0.055), 180);
        } else if (kind === "wrong") {
          this.tone(240, 145, 0.22, "sawtooth", 0.032);
        } else if (kind === "jingle") {
          // Soft festive sleigh-bell chime (Jingle Bells opening motif)
          const notes = [[659.25,0],[659.25,150],[659.25,300],[659.25,520],[659.25,670],[659.25,820],[659.25,1040],[783.99,1190],[523.25,1340],[587.33,1490],[659.25,1640]];
          for (const [f, ms] of notes) {
            this.later(() => {
              this.tone(f, f * 1.004, 0.22, "sine", 0.04);
              this.tone(f * 2, f * 2, 0.14, "triangle", 0.014);
            }, ms);
          }
        }
      }
    };

    doc.addEventListener("pointerdown", (e) => {
      try {
        const a = win.__ASTRA_AUDIO__;
        if (!a || !a.enabled) return;
        a.unlock();
        const t = e && e.target;
        const btn = t && typeof t.closest === "function" ? t.closest("button") : null;
        if (btn && !btn.disabled && btn.id !== "pth-sfx") a.play("click");
      } catch (err) {}
    }, { passive: true, capture: true });
  }

  const audio = win.__ASTRA_AUDIO__;
  audio.enabled = enabled;
  if (!enabled) audio.clearTimers();
  else if (pending) audio.play(pending);
})();
</script>
"""


def init_audio(enabled: bool = True) -> None:
    """Sync the singleton Web Audio engine and fire any queued SFX in one iframe."""
    pending = st.session_state.pop("_pending_sfx", "") if enabled else ""
    if not enabled:
        st.session_state.pop("_pending_sfx", None)
    safe = pending if pending in _ALLOWED_SFX else ""
    js = (
        _AUDIO_ENGINE_JS
        .replace("__ENABLED__", "true" if enabled else "false")
        .replace("__PENDING__", safe)
    )
    components.html(js, height=0, width=0)


def play_sfx(kind: str) -> None:
    """Trigger a one-shot sci-fi sound effect if SFX is enabled."""
    if not st.session_state.get("sfx_enabled", True):
        return
    safe = kind if kind in _ALLOWED_SFX else "click"
    components.html(
        f"""<script>
        try {{
          if (window.frameElement) window.frameElement.style.display = "none";
          window.parent.__ASTRA_AUDIO__ && window.parent.__ASTRA_AUDIO__.play("{safe}");
        }} catch (e) {{}}
        </script>""",
        height=0,
        width=0,
    )
