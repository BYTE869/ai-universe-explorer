"""Dedicated AI Galaxy Classifier page using real TensorFlow/Keras CNN + Checking Field."""

import html
import os
import time

import streamlit as st
from PIL import Image, UnidentifiedImageError

from model.predict import classify_galaxy, find_model_path, preload_model
from utils.audio_fx import play_sfx
from utils.knowledge_data import GALAXY_INFO
from utils.loaders import render_loader
from utils.styles import img_to_b64, pil_to_b64, render_page_header, show_image
from utils.validators import check_tensorflow_available
from utils.voice import render_voice_controls

SAMPLES = [
    ("Spiral", "assets/galaxies/spiral_m83.jpg"),
    ("Elliptical", "assets/galaxies/elliptical_smooth.jpg"),
    ("Irregular", "assets/galaxies/irregular_dwarf.jpg"),
]


def _pick_sample(lbl: str, path: str) -> None:
    st.session_state.clf_sample = (lbl, path)
    st.session_state.clf_result = None
    st.session_state.clf_upload_key += 1


def _reset_classifier() -> None:
    st.session_state.clf_sample = None
    st.session_state.clf_result = None
    st.session_state.clf_source = None
    st.session_state.clf_upload_key += 1


def _render_funfact(text: str) -> None:
    ff_uri = img_to_b64("assets/funfact_spiral.jpg")
    img_html = f'<img src="{ff_uri}" alt="galaxy">' if ff_uri else ""
    st.markdown(
        f"""
        <div class="funfact-card">
          <div>
            <div class="ff-title">⭐ Fun Fact!</div>
            <p class="ff-text">{text}</p>
          </div>
          {img_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render(navigate=None) -> None:
    render_page_header(
        "AI",
        "Galaxy Classifier",
        "Upload a galaxy image and let our AI tell you what type it is!",
    )

    model_path = find_model_path()
    tf_ready = check_tensorflow_available()

    if not model_path:
        st.markdown(
            """
            <div class="space-card" style="border-style:dashed; border-color:#a78bfa;">
              <h3>🛠️ Model Not Trained Yet (No Fake Predictions!)</h3>
              <p>
                Predictions are disabled until a genuine CNN model is saved at
                <code>model/galaxy_classifier.keras</code>.
              </p>
              <p>
                <b>Setup steps:</b><br>
                1. Place galaxy photos in <code>data/spiral/</code>, <code>data/elliptical/</code>, and <code>data/irregular/</code>.<br>
                2. Run <code>python model/train_model.py</code> in your terminal.<br>
                3. Refresh this page to start classifying!
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    st.session_state.setdefault("clf_upload_key", 0)
    st.session_state.setdefault("clf_sample", None)
    st.session_state.setdefault("clf_result", None)
    st.session_state.setdefault("clf_source", None)

    if tf_ready:
        try:
            preload_model()
        except Exception:
            pass

    col_l, col_r = st.columns([0.96, 1.24], gap="large")

    with col_l:
        with st.container(border=True):
            st.markdown(
                """
                <div class="glass-marker"></div>
                <div class="panel-head">
                  <div>
                    <div class="panel-title">☁ Upload Galaxy Image</div>
                    <p class="panel-sub">Choose an image file (JPG, PNG)</p>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            uploaded = st.file_uploader(
                "Upload galaxy photo",
                type=["jpg", "jpeg", "png"],
                label_visibility="collapsed",
                key=f"clf_uploader_{st.session_state.clf_upload_key}",
            )

            image = None
            source_id = None
            upload_error = None

            if uploaded is not None:
                st.session_state.clf_sample = None
                try:
                    image = Image.open(uploaded).convert("RGB")
                    source_id = f"up:{uploaded.name}:{uploaded.size}"
                except (UnidentifiedImageError, OSError) as exc:
                    upload_error = f"Invalid or corrupted image file: {exc}"
            elif st.session_state.clf_sample:
                _, path = st.session_state.clf_sample
                try:
                    image = Image.open(path).convert("RGB")
                    source_id = f"sample:{path}"
                except (UnidentifiedImageError, OSError) as exc:
                    upload_error = f"Could not read sample image: {exc}"

            if source_id != st.session_state.clf_source:
                st.session_state.clf_result = None
                st.session_state.clf_source = source_id

            if upload_error:
                st.error(f"❌ {upload_error}")
            elif image is not None:
                show_image(image, full_width=True)
            else:
                st.markdown(
                    '<div class="upload-placeholder">🌌 Drag & drop a galaxy photo above, or pick a NASA sample below.</div>',
                    unsafe_allow_html=True,
                )

            classify_btn = st.button(
                "🚀  Classify Galaxy",
                key="clf_submit_btn",
                type="primary",
                disabled=image is None,
                use_container_width=True,
            )

            available = [(lbl, p) for lbl, p in SAMPLES if os.path.exists(p)]
            if available:
                with st.expander("✨ Try a real NASA/Hubble sample"):
                    scols = st.columns(len(available))
                    for col, (lbl, path) in zip(scols, available):
                        with col:
                            show_image(path, full_width=True)
                            st.button(
                                lbl,
                                key=f"clf_pick_{lbl}",
                                on_click=_pick_sample,
                                args=(lbl, path),
                                use_container_width=True,
                            )

    if classify_btn and image is not None:
        loader_slot = st.empty()
        render_loader(loader_slot, "Scanning galaxy shape with CNN...")
        try:
            t0 = time.perf_counter()
            res = classify_galaxy(image)
            res["elapsed"] = time.perf_counter() - t0
            res["thumb"] = pil_to_b64(image)
            res["id"] = f"{source_id}:{res['elapsed']:.4f}"
            st.session_state.clf_result = res
            st.session_state.session_galaxies = int(st.session_state.get("session_galaxies", 0)) + 1
            play_sfx("scan")
        except ModuleNotFoundError:
            st.warning(
                "TensorFlow is not installed in the active Python environment yet. "
                "Install it with `pip install tensorflow` to run live CNN predictions. "
                "(No fake predictions are shown.)"
            )
        except Exception as exc:
            st.error(f"Could not classify image: {exc}")
        finally:
            loader_slot.empty()

    with col_r:
        res = st.session_state.clf_result
        if res:
            info = GALAXY_INFO.get(
                res["name"],
                {"short": "A distant galaxy captured in deep space.", "fact": "Over 2 trillion galaxies fill the observable universe!"},
            )
            plural = res["name"].replace("Galaxy", "Galaxies")
            st.markdown(
                f"""
                <div class="result-card">
                  <div class="res-head">
                    <span class="res-check">✓</span>
                    <span>Prediction Result</span>
                  </div>
                  <div class="res-grid">
                    <img class="res-thumb" src="{res['thumb']}" alt="{html.escape(res['name'])}">
                    <div>
                      <div class="res-class">{html.escape(res['name'])}</div>
                      <div style="font-size:1.02rem; color:#e2e8f0; font-weight:600;">
                        Confidence Score:&nbsp;
                        <span class="conf-pill">{res['confidence']:.1f}%</span>
                      </div>
                    </div>
                  </div>
                  <div class="about-box">
                    <div class="about-title">💡 About {html.escape(plural)}</div>
                    <p class="about-text">{info['short']}</p>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            _render_funfact(info["fact"])
            spoken = (
                f"Prediction complete: {res['name']} with {res['confidence']:.1f} percent confidence. "
                f"{info['short']}"
            )
            render_voice_controls(spoken, key_prefix="clf_voice", auto_key=res.get("id"))
        else:
            st.markdown(
                """
                <div class="result-card waiting">
                  <div class="res-head" style="color:#a78bfa; border-bottom-color:rgba(129,140,248,0.22);">
                    <span class="res-check" style="background:#6366f1; color:#fff;">✦</span>
                    <span>Prediction Result</span>
                  </div>
                  <div class="about-box" style="padding:1.6rem 1.2rem; text-align:center;">
                    <div class="about-title" style="color:#e9d5ff; font-size:1.06rem;">Ready to Scan the Cosmos</div>
                    <p class="about-text">
                      Upload a galaxy photo on the left (or pick a NASA/Hubble sample) and press
                      <b>🚀 Classify Galaxy</b> to view the real prediction here.
                    </p>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            _render_funfact("Our own galaxy, the Milky Way, is a barred spiral galaxy!")

    _, mid, _ = st.columns([1.2, 0.9, 1.2])
    with mid:
        st.button(
            "🔄  Classify Another Image",
            key="clf_reset",
            on_click=_reset_classifier,
            use_container_width=True,
        )
