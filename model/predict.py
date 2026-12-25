"""Real TensorFlow/Keras galaxy classification inference helper (TFLite XNNPACK fast path)."""

import json
import os
import threading
from pathlib import Path

import numpy as np
import streamlit as st
from PIL import Image

TFLITE_MODEL = "model/galaxy_classifier.tflite"
MODEL_CANDIDATES = [
    "model/galaxy_classifier.keras",
    "model/galaxy_classifier.h5",
]
CLASS_CANDIDATES = ["model/class_names.json"]
DEFAULT_CLASSES = ["elliptical", "irregular", "spiral"]

_CACHE_LOCK = threading.Lock()
_CACHE: dict[tuple[str, float], dict] = {}
_LOADING_KEY: tuple[str, float] | None = None


def _load_labels() -> list[str]:
    for lp in CLASS_CANDIDATES:
        if os.path.exists(lp):
            with open(lp, "r", encoding="utf-8") as f:
                return json.load(f)
    return DEFAULT_CLASSES


def _find_keras_path() -> str | None:
    for p in MODEL_CANDIDATES:
        if os.path.exists(p):
            return p
    return None


def find_model_path() -> str | None:
    keras_path = _find_keras_path()
    if os.path.exists(TFLITE_MODEL):
        if not keras_path or os.path.getmtime(TFLITE_MODEL) >= os.path.getmtime(keras_path):
            return TFLITE_MODEL
    return keras_path


def pretty_label(raw: str) -> str:
    key = raw.lower()
    if "spiral" in key:
        return "Spiral Galaxy"
    if "ellip" in key:
        return "Elliptical Galaxy"
    if "irreg" in key:
        return "Irregular Galaxy"
    return raw.title()


def count_dataset_images() -> dict[str, int]:
    counts = {}
    for cls in DEFAULT_CLASSES:
        folder = Path("data", cls)
        counts[cls] = len(list(folder.glob("*.jpg"))) + len(list(folder.glob("*.png"))) if folder.exists() else 0
    return counts


@st.cache_resource(show_spinner=False)
def _cached_model_bundle(model_path: str, mtime: float) -> dict:
    return _load_model_bundle_impl(model_path, mtime)


def load_model_bundle(model_path: str, mtime: float) -> dict:
    return _cached_model_bundle(model_path, mtime)


def _load_model_bundle_impl(model_path: str, mtime: float) -> dict:
    key = (model_path, mtime)
    bundle = _CACHE.get(key)
    if bundle is not None:
        return bundle

    with _CACHE_LOCK:
        bundle = _CACHE.get(key)
        if bundle is not None:
            return bundle

        import tensorflow as tf  # Lazy import so rest of app loads instantly

        labels = _load_labels()
        if model_path.endswith(".tflite"):
            interpreter = tf.lite.Interpreter(model_path=model_path)
            interpreter.allocate_tensors()
            inp = interpreter.get_input_details()[0]
            out = interpreter.get_output_details()[0]
            shape = inp["shape"]
            h = int(shape[1]) if len(shape) > 1 and shape[1] > 0 else 128
            w = int(shape[2]) if len(shape) > 2 and shape[2] > 0 else 128
            # Warm up once so the first user click is instant (~2-5 ms)
            interpreter.set_tensor(inp["index"], np.zeros((1, h, w, 3), dtype=np.float32))
            interpreter.invoke()
            bundle = {
                "kind": "tflite",
                "interpreter": interpreter,
                "inp_idx": inp["index"],
                "out_idx": out["index"],
                "lock": threading.Lock(),
                "h": h,
                "w": w,
                "labels": labels,
            }
        else:
            model = tf.keras.models.load_model(model_path, compile=False)
            shape = model.input_shape[0] if isinstance(model.input_shape, list) else model.input_shape
            h = int(shape[1] or 128) if len(shape) > 1 else 128
            w = int(shape[2] or 128) if len(shape) > 2 else 128
            # Warm up once on CPU
            model(np.zeros((1, h, w, 3), dtype=np.float32), training=False)
            bundle = {
                "kind": "keras",
                "model": model,
                "h": h,
                "w": w,
                "labels": labels,
            }

        _CACHE.clear()
        _CACHE[key] = bundle
        return bundle


def preload_model() -> None:
    """Silently warm up and cache the model in a background thread (no UI spinner or block)."""
    global _LOADING_KEY
    model_path = find_model_path()
    if not model_path:
        return
    key = (model_path, os.path.getmtime(model_path))
    if key in _CACHE or _LOADING_KEY == key:
        return
    _LOADING_KEY = key

    def _worker() -> None:
        global _LOADING_KEY
        try:
            _load_model_bundle_impl(*key)
        except Exception:
            pass
        finally:
            if _LOADING_KEY == key:
                _LOADING_KEY = None

    threading.Thread(target=_worker, name="galaxion-model-warmup", daemon=True).start()


def classify_galaxy(image: Image.Image) -> dict:
    """Run real CNN inference and return label, confidence %, and all probabilities."""
    model_path = find_model_path()
    if not model_path:
        raise FileNotFoundError("Trained model not found. Run `python model/train_model.py` first.")

    bundle = load_model_bundle(model_path, os.path.getmtime(model_path))
    resized = image.convert("RGB").resize((bundle["w"], bundle["h"]), Image.Resampling.BILINEAR)
    batch = np.expand_dims(np.asarray(resized, dtype=np.float32), axis=0)

    if bundle["kind"] == "tflite":
        with bundle["lock"]:
            interp = bundle["interpreter"]
            interp.set_tensor(bundle["inp_idx"], batch)
            interp.invoke()
            preds = interp.get_tensor(bundle["out_idx"])[0].copy()
    else:
        preds = bundle["model"](batch, training=False).numpy()[0]

    raw_labels = bundle["labels"]

    # Normalize safely only if raw logits are output
    if np.any(preds < 0) or not np.isclose(np.sum(preds), 1.0, atol=0.05):
        exp = np.exp(preds - np.max(preds))
        preds = exp / np.sum(exp)

    best_idx = int(np.argmax(preds))
    return {
        "name": pretty_label(raw_labels[best_idx]),
        "confidence": float(preds[best_idx]) * 100.0,
        "scores": [(pretty_label(lbl), float(score) * 100.0) for lbl, score in zip(raw_labels, preds)],
        "model_path": model_path,
    }
