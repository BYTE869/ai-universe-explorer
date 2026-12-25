"""ASTRA: Advanced Space Technology and Research Assistant (offline + optional API)."""

import json
import os
import re
import urllib.request

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

SUGGESTED_QUESTIONS = [
    "What is a black hole?",
    "How are galaxies formed?",
    "What is the Milky Way?",
    "Can humans live on Mars?",
    "What is a supernova?",
]

KNOWLEDGE_BASE = [
    (
        ["black hole", "event horizon", "singularity", "sagittarius"],
        "A **black hole** is a place in space where gravity is so strong that nothing—not even light—can escape from it! 🕳️\n\n"
        "It forms when a very massive star collapses at the end of its life. Its outer boundary is called the **event horizon**, "
        "and a supermassive black hole named **Sagittarius A*** sits safely at the center of our Milky Way.",
    ),
    (
        ["how are galaxies formed", "galaxy form", "galaxies form", "form a galaxy", "birth of galaxy"],
        "**Galaxies** began forming about **13 billion years ago**, shortly after the Big Bang! 🌌\n\n"
        "Gravity pulled enormous clouds of hydrogen gas and dark matter together. As these clouds collapsed and collided, "
        "they ignited billions of stars and spun into **spiral**, **elliptical**, or **irregular** shapes.",
    ),
    (
        ["milky way", "our galaxy", "home galaxy"],
        "The **Milky Way** is our home galaxy—a gorgeous **barred spiral galaxy** about 100,000 light-years wide! 🌀\n\n"
        "It holds over **100 billion stars** (including our Sun), billions of planets, glowing nebulae, and a central "
        "supermassive black hole. Our Solar System orbits quietly on one of its outer spiral arms.",
    ),
    (
        ["live on mars", "humans on mars", "colonize mars", "red planet", "mars habitat"],
        "Humans can't breathe or walk freely on **Mars** yet, but scientists are actively designing ways to visit and live there! 🚀\n\n"
        "Mars has **frozen water ice**, a 24.6-hour day, and sunlight—great for habitats! However, astronauts will need "
        "pressurized domes, radiation shielding, and oxygen generators because the atmosphere is thin and freezing cold.",
    ),
    (
        ["supernova", "star explode", "explosion", "star die"],
        "A **supernova** is the dramatic explosion of a massive star when it runs out of fuel. 💥\n\n"
        "For a brief time it can outshine an entire galaxy! Better yet, supernovae forge and scatter heavy elements like "
        "**iron, oxygen, and calcium**—the exact ingredients that build planets and even living things.",
    ),
    (
        ["winter solstice", "seasons", "season", "meteor shower", "geminids", "ursids"],
        "Earth's **seasons** happen because our planet's axis is tilted by **23.5°** as it orbits the Sun! ❄️☀️\n\n"
        "In **December (Winter Solstice season)**, the Northern Hemisphere tilts away from the Sun, creating long, crisp nights "
        "perfect for spotting **Orion**, **Sirius**, **Jupiter**, and the **Geminid & Ursid meteor showers**!",
    ),
    (
        ["asteroid", "comet", "meteor", "meteorite", "shooting star"],
        "Space rocks have cool nicknames depending on where they are! ☄️\n\n"
        "- **Asteroid:** rocky body orbiting the Sun (mostly between Mars and Jupiter).\n"
        "- **Comet:** icy 'dirty snowball' that grows a glowing tail near the Sun.\n"
        "- **Meteor:** a bright streak ('shooting star') burning in Earth's atmosphere; if it lands, it's a **meteorite**!",
    ),
    (
        ["isro", "chandrayaan", "aditya", "nasa", "jwst", "james webb", "hubble", "telescope"],
        "Space telescopes and missions reveal our universe up close! 🛰️\n\n"
        "- **Hubble & James Webb (JWST)** capture deep-space galaxies, nebulae, and exoplanet atmospheres.\n"
        "- **ISRO's Chandrayaan-3** made India the first country to soft-land near the Moon's south pole, and **Aditya-L1** studies our Sun!",
    ),
    (
        ["dark matter", "dark energy"],
        "Normal matter (stars, planets, and us) makes up only about **5%** of the universe! 🌌\n\n"
        "**Dark matter (~27%)** is invisible stuff whose gravity holds galaxies together, while **dark energy (~68%)** "
        "appears to be accelerating the expansion of space itself.",
    ),
    (
        ["neutron star", "pulsar", "magnetar"],
        "A **neutron star** is the ultra-dense leftover core of a massive star after a supernova explosion. 💫\n\n"
        "Just one teaspoon of neutron-star matter weighs billions of tons! Rapidly spinning ones called **pulsars** "
        "sweep beams of radiation across space like cosmic lighthouses.",
    ),
    (
        ["galaxy", "galaxies", "andromeda", "spiral", "elliptical", "irregular"],
        "A **galaxy** is a giant family of billions of stars, gas, and dust held together by gravity. 🌌\n\n"
        "- **Spiral:** flat spinning disk with bright curved arms (like our Milky Way).\n"
        "- **Elliptical:** smooth oval shape full of older reddish stars.\n"
        "- **Irregular:** no fixed shape, often bursting with young blue stars.",
    ),
    (
        ["star", "stars", "sun", "fusion", "twinkle", "constellation", "orion", "sirius"],
        "**Stars** are giant glowing spheres of hydrogen and helium gas. ⭐\n\n"
        "In their cores, **nuclear fusion** turns hydrogen into helium, releasing light and heat. "
        "Stars appear to twinkle because Earth's moving atmosphere bends their light on the way to your eyes!",
    ),
    (
        ["nebula", "nebulae", "carina", "nursery"],
        "A **nebula** is a giant glowing cloud of gas and dust in space—often called a *stellar nursery*. ☁️\n\n"
        "Gravity gathers parts of the cloud into dense clumps until new stars ignite inside! "
        "The **Orion Nebula** and JWST's **Carina Nebula** are two breathtaking examples.",
    ),
    (
        ["exoplanet", "alien planet", "other earth", "habitable", "kepler", "trappist"],
        "An **exoplanet** is a planet orbiting a star outside our Solar System. 🌍\n\n"
        "Astronomers often spot them using the **transit method**: watching for a tiny dip in a star's light when a planet "
        "passes in front. Over **5,500 exoplanets** have been confirmed so far!",
    ),
    (
        ["planet", "planets", "solar system", "jupiter", "saturn", "venus", "mercury", "neptune", "uranus"],
        "Our **Solar System** has **8 planets** orbiting the Sun: 🪐\n\n"
        "- **Inner rocky planets:** Mercury, Venus, Earth, Mars\n"
        "- **Outer gas & ice giants:** Jupiter, Saturn, Uranus, Neptune\n\n"
        "Jupiter is the biggest, Saturn has the brightest icy rings, and Venus is the hottest because of its thick clouds!",
    ),
    (
        ["moon", "lunar", "tide", "eclipse"],
        "Earth's **Moon** orbits us about every 27 days and drives ocean tides with its gravity. 🌙\n\n"
        "A **solar eclipse** happens when the Moon blocks the Sun; a **lunar eclipse** happens when Earth's shadow falls on the Moon.",
    ),
    (
        ["gravity", "orbit", "weightless"],
        "**Gravity** is the invisible pull between objects with mass—the more mass, the stronger the pull! 🪐\n\n"
        "Planets stay in **orbit** around the Sun because gravity pulls them inward while their forward motion keeps them falling smoothly around it.",
    ),
    (
        ["light year", "light-year", "speed of light", "how far", "distance in space"],
        "A **light-year** is the *distance* light travels in one year—about **9.46 trillion km**! ✨\n\n"
        "Light zips at ~300,000 km per second, so sunlight takes about **8 minutes 20 seconds** to reach Earth.",
    ),
    (
        ["big bang", "universe start", "how old is the universe", "origin of universe"],
        "Scientists estimate our universe began about **13.8 billion years ago** in the **Big Bang**—a rapid expansion of space, energy, and matter. 🌌\n\n"
        "Over millions of years, matter cooled into hydrogen atoms, forming the very first stars and galaxies!",
    ),
    (
        ["cnn", "ai", "model", "classifier", "machine learning", "mobilenet", "how do you classify"],
        "Our **AI Galaxy Classifier** uses a real **TensorFlow/Keras MobileNetV2 CNN** trained on curated **NASA/Hubble** photos! 🤖\n\n"
        "It analyzes shapes, glow, and spiral arm patterns in your image and returns real probability scores for "
        "**Spiral**, **Elliptical**, and **Irregular** galaxies.",
    ),
    (
        ["hello", "hi", "hey", "who are you", "astra", "help"],
        "Hello, Explorer! I'm **ASTRA** — your *Advanced Space Technology and Research Assistant*. 🚀\n\n"
        "Try asking me about **black holes, galaxy formation, the Milky Way, living on Mars, supernovae, seasons, "
        "asteroids/comets, ISRO/JWST, dark matter, stars, nebulae, exoplanets**, or **our AI classifier**!",
    ),
]


def _keyword_matches(keyword: str, text: str) -> bool:
    """Match whole words/phrases so 'hi' never matches 'which' and 'ai' never matches 'main'."""
    pattern = r"\b" + re.escape(keyword) + r"\b"
    return bool(re.search(pattern, text))


def _local_answer(prompt: str) -> str:
    text = prompt.lower().strip()
    best_score, best_reply = 0, None
    for keywords, reply in KNOWLEDGE_BASE:
        score = sum(len(kw.split()) * 2 if _keyword_matches(kw, text) else 0 for kw in keywords)
        if score == 0:
            # Soft word-overlap fallback for natural phrasing
            tokens = {w.strip("?.!,;:") for w in text.split() if len(w) > 3}
            kw_words = {w for kw in keywords for w in kw.split() if len(w) > 3}
            score = len(tokens & kw_words)
        if score > best_score:
            best_score, best_reply = score, reply
    if best_reply:
        return best_reply
    return (
        "I'm running in **100% offline mode** right now and don't have a specific entry for that exact question yet. 🛰️\n\n"
        "Try asking about **black holes, galaxies, the Milky Way, Mars, supernovae, seasons, asteroids/comets, "
        "ISRO/JWST, dark matter, neutron stars, light-years, eclipses, the Big Bang**, or **how our AI model works**!"
    )


def _optional_gemini_answer(prompt: str) -> tuple[str | None, str | None]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None, "Missing GEMINI_API_KEY"
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash"
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={api_key}"
    )
    payload = {
        "contents": [{
            "parts": [{
                "text": (
                    "You are ASTRA, a warm and scientifically accurate Class 9 astronomy tutor. "
                    "Answer clearly in 3-5 short sentences:\n" + prompt
                )
            }]
        }]
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        return text, None
    except Exception as exc:
        return None, str(exc)


def api_configured() -> bool:
    return bool(os.getenv("GEMINI_API_KEY", "").strip())


def ask_astra(prompt: str, use_api: bool = False) -> tuple[str, str]:
    """Return (answer_text, mode_label)."""
    if use_api and api_configured():
        online, err = _optional_gemini_answer(prompt)
        if online:
            return online, "Gemini API"
        fallback = _local_answer(prompt)
        return fallback, f"Offline Fallback (API unavailable: {err})"
    return _local_answer(prompt), "Offline Knowledge Base"
