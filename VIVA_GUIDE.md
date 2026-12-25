# 🎤 Class 9 Viva Guide — AI Universe Explorer

Simple, easy-to-remember explanations for your project presentation:

### 1. How the Sci-Fi Sound Effects Work (`utils/audio_fx.py`)
- Instead of downloading MP3 files, we use the browser's built-in **Web Audio API**.
- It creates tiny musical sound waves (`sine`, `triangle`, `sawtooth`) in real time using code.
- Audio unlocks safely on your first click, and the sidebar **SFX** toggle lets you mute/unmute anytime.

### 2. How the Voice Reader Works (`utils/voice.py`)
- We use the free **Web Speech API (`window.speechSynthesis`)** built right into modern browsers.
- It converts text from the **Galaxy Classifier**, **Knowledge Centre**, and **ASTRA** into spoken voice—100% offline with zero API keys.
- You stay in control with **Speak / Stop** buttons and the sidebar **Auto** voice toggle.

### 3. How the Real Speed Timer Works (`utils/loaders.py`)
- We use Python's high-precision clock, **`time.perf_counter()`**, right before and after an action runs.
- Subtracting start time from end time gives the exact real duration (e.g., `Analyzed in 0.24s`), shown in the glowing speed badge.
- Nothing is faked—even the tiny orbiting-planet loader runs only while the real task executes.

### 4. How the AI Galaxy Classifier Works (`model/`)
- It uses **TensorFlow/Keras** with **MobileNetV2 transfer learning** trained on real NASA/Hubble galaxy images (`data/`).
- Every prediction and confidence percentage comes straight from the saved model (`model/galaxy_classifier.keras`).
