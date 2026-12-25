# 🌌 AI Universe Explorer — Season 2 (Winter 2026 Cosmic Edition)

A complete, AI-powered interactive 3D space exploration web app built with **Python, Streamlit, and TensorFlow/Keras**.

---

## ✨ Season 2 Highlights
- **3D Scrolling & 3D Motions Engine:** multi-layer 3D starfield with scroll-velocity hyperspace warp streaks, 3D matrix-rotated spiral galaxy, 3D ringed planet with Z-depth sorted orbiting moon, floating parallax nebula orbs, `IntersectionObserver` 3D scroll-reveal cards, interactive 3D cursor tilt with specular glare, live `3D DEPTH` HUD + warp bar, and a sidebar **`🌀 3D Scroll & Motion`** toggle.
- **Checking Fields & Explorer Session Tracker:** live validation for Explorer callsign check-in, galaxy image integrity/resolution/contrast/size, Knowledge Centre search sanitization, Quiz selection guard + answer review, ASTRA prompt checks + API diagnostics, and real-time session stats across all modules.
- **All Previous Features Preserved:** Home 2×2 dashboard, real MobileNetV2 CNN Galaxy Classifier, 7-topic Knowledge Centre, 16-question Astronomy Quiz, ASTRA offline/optional Gemini chatbot, Web Audio API sci-fi SFX, Web Speech API Speak/Stop & Auto-Speak, and real `time.perf_counter()` speed badges.

---

## 📁 Project Structure

```text
atharv ai project/
├── app.py                     # Main entry point + glowing sidebar navigation
├── requirements.txt           # Python dependencies
├── README.md                  # Documentation & setup guide
├── .env.example               # Optional API key template (for ASTRA online mode)
├── run_app.bat                # Double-click Windows launcher
├── .streamlit/config.toml     # Deep-space dark theme & clean custom sidebar nav
│
├── pages/
│   ├── home.py                # 2×2 Home Dashboard
│   ├── galaxy_classifier.py   # Real CNN Galaxy Classifier UI
│   ├── knowledge_centre.py    # 7 interactive illustrated astronomy topics
│   ├── astronomy_quiz.py      # 16-question step-by-step quiz with scoring
│   └── astra_assistant.py     # ASTRA space chatbot (offline + optional API)
│
├── model/
│   ├── train_model.py         # MobileNetV2 transfer-learning training script
│   ├── predict.py             # Real model loader & prediction helper
│   ├── galaxy_classifier.keras# Saved real trained CNN model
│   └── class_names.json       # Class label mapping
│
├── utils/
│   ├── styles.py              # Deep-space CSS, glassmorphism, & 3D starfield
│   ├── audio_fx.py            # Web Audio API sci-fi UI sound synthesizer
│   ├── voice.py               # Web Speech API (TTS) Speak/Stop voice reader
│   ├── loaders.py             # Animated space loader & real speed badge
│   ├── knowledge_data.py      # Space Knowledge Centre & galaxy info
│   ├── quiz_data.py           # 16 Class 9 astronomy quiz questions
│   └── astra_engine.py        # Offline astronomy Q&A engine (+ optional Gemini API)
│
├── data/                      # NASA/Hubble galaxy dataset
│   ├── spiral/
│   ├── elliptical/
│   └── irregular/
│
└── assets/                    # Cosmic artwork, NASA photos, & galaxy samples
```

---

## 🚀 Launch the Website

```bash
pip install -r requirements.txt
streamlit run app.py
```

Or double-click **`run_app.bat`** on Windows. Then open **http://localhost:8501**.

---

## 🤖 AI Galaxy Classifier & Dataset

This project includes a **real TensorFlow/Keras MobileNetV2 model** saved at `model/galaxy_classifier.keras` trained on public-domain **NASA/Hubble** galaxy photos (`data/spiral`, `data/elliptical`, `data/irregular`).

- Real validation accuracy recorded in `model/metrics.json` (trained `2026-12-23 18:35`): **75.0%** (loss: `0.621`) across **77** real NASA/Hubble images (61 train / 16 val: 28 elliptical, 23 irregular, 26 spiral).
- **No fake scores:** every prediction and confidence percentage comes directly from the trained model probabilities.

### Expanding the Dataset & Retraining
Public datasets you can add into `data/spiral/`, `data/elliptical/`, and `data/irregular/`:
- **Galaxy Zoo / Kaggle Galaxy Zoo:** https://www.kaggle.com/c/galaxy-zoo-the-galaxy-challenge/data
- **Galaxy10 DECals (AstroNN):** https://astronn.readthedocs.io/en/latest/galaxy10.html
- **NASA Images API:** https://images.nasa.gov (also usable via `python download_dataset.py`)

Then retrain:
```bash
python model/train_model.py
```

---

## 💬 ASTRA (Optional Online API Mode)

**ASTRA – Advanced Space Technology and Research Assistant** works **100% free & offline** by default.

To enable optional live Gemini responses (never hardcoded):
1. Copy `.env.example` or set the environment variable:
   ```powershell
   $env:GEMINI_API_KEY="your_api_key_here"
   streamlit run app.py
   ```
2. Turn on the **Use optional Gemini API** toggle on the ASTRA page.
