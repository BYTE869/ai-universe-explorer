"""Step-by-step interactive 16-question Astronomy Quiz with review & session best score."""

import os

import streamlit as st

from utils.audio_fx import play_sfx
from utils.quiz_data import QUIZ_QUESTIONS
from utils.styles import render_page_header, show_image
from utils.voice import render_voice_controls


def _submit_answer(item: dict, choice: str, correct_text: str) -> None:
    st.session_state.quiz_answered = True
    st.session_state.quiz_picked = choice
    is_ok = choice == correct_text
    st.session_state.quiz_last_correct = is_ok
    st.session_state.quiz_pending_sfx = "correct" if is_ok else "wrong"
    if is_ok:
        st.session_state.quiz_score += 1
    st.session_state.quiz_log.append({
        "q": item["q"],
        "picked": choice,
        "correct": correct_text,
        "ok": is_ok,
        "explain": item["explain"],
    })


def _advance_quiz(total: int) -> None:
    if st.session_state.quiz_idx + 1 < total:
        st.session_state.quiz_idx += 1
        st.session_state.quiz_answered = False
        st.session_state.quiz_picked = None
    else:
        st.session_state.quiz_done = True
        prev_best = st.session_state.get("session_quiz_best")
        cur = st.session_state.quiz_score
        st.session_state.session_quiz_best = cur if prev_best is None else max(prev_best, cur)
        st.session_state.session_quiz_attempts = int(st.session_state.get("session_quiz_attempts", 0)) + 1


def _reset_quiz() -> None:
    st.session_state.quiz_idx = 0
    st.session_state.quiz_score = 0
    st.session_state.quiz_answered = False
    st.session_state.quiz_last_correct = False
    st.session_state.quiz_picked = None
    st.session_state.quiz_done = False
    st.session_state.quiz_pending_sfx = None
    st.session_state.quiz_log = []
    st.session_state.quiz_round = st.session_state.get("quiz_round", 0) + 1


def render(navigate=None) -> None:
    render_page_header(
        "Astronomy",
        "Quiz",
        "Answer 16 exciting questions about the universe — no peeking before you submit!",
    )

    st.session_state.setdefault("quiz_idx", 0)
    st.session_state.setdefault("quiz_score", 0)
    st.session_state.setdefault("quiz_answered", False)
    st.session_state.setdefault("quiz_last_correct", False)
    st.session_state.setdefault("quiz_picked", None)
    st.session_state.setdefault("quiz_done", False)
    st.session_state.setdefault("quiz_round", 0)
    st.session_state.setdefault("quiz_log", [])

    total = len(QUIZ_QUESTIONS)

    if st.session_state.quiz_done:
        score = st.session_state.quiz_score
        wrong = total - score
        pct = round((score / total) * 100)
        best = st.session_state.get("session_quiz_best")
        msg = (
            "Outstanding Space Scientist! You really know the cosmos! 🌟"
            if pct >= 80
            else "Awesome job, Explorer! Review a few topics in the Knowledge Centre and aim higher! 🚀"
        )
        best_note = f"Session Best: {best}/{total}" if best is not None else ""
        st.markdown(
            f"""
            <div class="result-card">
              <div class="res-head">
                <span class="res-check">🏆</span>
                <span>Quiz Complete — Final Results</span>
              </div>
              <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(120px, 1fr)); gap:0.8rem; text-align:center; margin-bottom:1rem;">
                <div class="about-box"><div class="about-title" style="color:#a78bfa;">Total</div><div class="res-class" style="margin:0;">{score}/{total}</div></div>
                <div class="about-box"><div class="about-title" style="color:#4ade80;">Correct</div><div class="res-class" style="margin:0;">{score}</div></div>
                <div class="about-box"><div class="about-title" style="color:#fb7185;">Incorrect</div><div class="res-class" style="margin:0;">{wrong}</div></div>
                <div class="about-box"><div class="about-title" style="color:#38bdf8;">Percentage</div><div class="res-class" style="margin:0;">{pct}%</div></div>
              </div>
              <div class="about-box" style="text-align:center;">
                <p class="about-text" style="font-size:1rem;">{msg}</p>
                <p class="about-text" style="font-size:0.85rem; color:#7dd3fc; margin-top:0.35rem;">{best_note}</p>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        render_voice_controls(
            f"Quiz complete! You scored {score} out of {total}, which is {pct} percent. {msg}",
            key_prefix="quiz_done_voice",
            auto_key=f"quiz_done_{st.session_state.quiz_round}",
        )

        if st.session_state.quiz_log:
            with st.expander("📋 Review Your Answers"):
                for i, entry in enumerate(st.session_state.quiz_log, start=1):
                    icon = "✅" if entry["ok"] else "❌"
                    st.markdown(
                        f"**{i}. {entry['q']}**\n\n"
                        f"{icon} Your answer: *{entry['picked']}* • Correct: **{entry['correct']}**\n\n"
                        f"_{entry['explain']}_"
                    )
                    st.divider()

        _, mid, _ = st.columns([1.2, 0.9, 1.2])
        with mid:
            st.button(
                "🔁  Restart Quiz",
                type="primary",
                key="quiz_restart_done",
                on_click=_reset_quiz,
                use_container_width=True,
            )
        return

    idx = st.session_state.quiz_idx
    item = QUIZ_QUESTIONS[idx]
    correct_text = item["options"][item["answer"]]

    # Progress & live score bar
    top_l, top_r = st.columns([2.2, 1])
    with top_l:
        st.progress((idx + (1 if st.session_state.quiz_answered else 0)) / total)
    with top_r:
        st.markdown(
            f'<div style="text-align:right; font-weight:700; color:#e9d5ff;">'
            f'Question {idx + 1} of {total} &nbsp;•&nbsp; Score: {st.session_state.quiz_score}</div>',
            unsafe_allow_html=True,
        )

    with st.container(border=True):
        st.markdown('<div class="glass-marker"></div>', unsafe_allow_html=True)
        c_img, c_q = st.columns([0.85, 1.45], gap="large")
        with c_img:
            if item.get("image") and os.path.exists(item["image"]):
                show_image(item["image"], full_width=True)
        with c_q:
            st.markdown(f"<h3 style='color:#f8fafc; margin-top:0;'>{item['q']}</h3>", unsafe_allow_html=True)
            choice = st.radio(
                label="Select your answer",
                options=item["options"],
                index=None,
                disabled=st.session_state.quiz_answered,
                label_visibility="collapsed",
                key=f"quiz_radio_{st.session_state.quiz_round}_{idx}",
            )

            # Checking field indicator before submitting
            if not st.session_state.quiz_answered:
                if choice is None:
                    st.markdown('<span class="check-pill-warn">⚠ Pick one option to unlock Submit</span>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<span class="check-pill-ok">✓ Selected: {choice}</span>', unsafe_allow_html=True)

                st.button(
                    "🚀  Submit Answer",
                    type="primary",
                    key=f"quiz_submit_{st.session_state.quiz_round}_{idx}",
                    disabled=choice is None,
                    on_click=_submit_answer,
                    args=(item, choice, correct_text),
                )
            else:
                sfx = st.session_state.pop("quiz_pending_sfx", None)
                if sfx:
                    play_sfx(sfx)
                if st.session_state.quiz_last_correct:
                    st.success(f"🏆 **Correct Answer: {correct_text}!**\n\n{item['explain']}")
                else:
                    st.error(
                        f"❌ **Incorrect.** You picked *{st.session_state.quiz_picked}*.\n\n"
                        f"**Correct Answer: {correct_text}.** {item['explain']}"
                    )

                btn_label = "Next Question →" if idx + 1 < total else "See Final Score 🏆"
                st.button(
                    btn_label,
                    type="primary",
                    key=f"quiz_next_{st.session_state.quiz_round}_{idx}",
                    on_click=_advance_quiz,
                    args=(total,),
                )

    _, mid, _ = st.columns([1.3, 0.7, 1.3])
    with mid:
        st.button(
            "🔁  Restart Quiz",
            key="quiz_restart_mid",
            on_click=_reset_quiz,
            use_container_width=True,
        )
