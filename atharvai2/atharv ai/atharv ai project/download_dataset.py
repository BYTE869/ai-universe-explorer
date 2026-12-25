"""Download a balanced, real NASA/Hubble galaxy dataset from NASA Images API."""

import os
import re
from io import BytesIO

import requests
from PIL import Image

API_URL = "https://images-api.nasa.gov/search"
OUT_DIR = "data"
IMG_SIZE = (128, 128)
TARGET_PER_CLASS = 30

CLASSES = {
    "spiral": {
        "queries": [
            "spiral galaxy hubble",
            "M51 whirlpool galaxy",
            "M31 andromeda galaxy",
            "M101 pinwheel galaxy",
            "M83 spiral galaxy",
            "NGC 1300 barred spiral",
            "NGC 4414 galaxy",
            "NGC 628 phantom galaxy",
        ],
        "must": ["spiral", "whirlpool", "andromeda", "pinwheel", "m51", "m83", "m101", "ngc 1300", "ngc 4414", "ngc 628"],
        "ban": ["elliptical", "irregular", "diagram", "chart", "infographic", "poster", "spectra", "spectrum", "graph"],
    },
    "elliptical": {
        "queries": [
            "elliptical galaxy",
            "M87 galaxy hubble",
            "M49 galaxy",
            "M60 galaxy",
            "M84 M86 galaxy",
            "M89 galaxy",
            "NGC 1132 galaxy",
            "NGC 1316 galaxy",
            "NGC 4150 galaxy",
            "ESO 325-G004",
            "NGC 2865 galaxy",
            "NGC 3610 galaxy",
            "NGC 4649 galaxy",
            "NGC 4472 galaxy",
            "NGC 4526 galaxy",
            "giant elliptical galaxy",
        ],
        "must": ["elliptical", "m87", "m49", "m60", "m84", "m86", "m89", "ngc 1132", "ngc 1316", "ngc 4150", "eso 325", "ngc 2865", "ngc 3610", "ngc 4649", "ngc 4472", "ngc 4526"],
        "ban": ["spiral", "irregular", "diagram", "chart", "infographic", "poster", "spectra", "spectrum", "graph"],
    },
    "irregular": {
        "queries": [
            "irregular galaxy",
            "irregular dwarf galaxy",
            "Large Magellanic Cloud galaxy",
            "Small Magellanic Cloud galaxy",
            "NGC 1427A galaxy",
            "NGC 1569 galaxy",
            "NGC 4449 galaxy",
            "NGC 4214 galaxy",
            "NGC 6822 galaxy",
            "IC 10 galaxy",
            "IC 1613 galaxy",
            "NGC 2366 galaxy",
            "NGC 5253 galaxy",
            "Sextans A galaxy",
            "Sextans B galaxy",
            "UGC 685 galaxy",
            "UGC 4459 galaxy",
            "NGC 7673 galaxy",
            "NGC 3109 galaxy",
        ],
        "must": ["irregular", "magellanic", "ngc 1427a", "ngc 1569", "ngc 4449", "ngc 4214", "ngc 6822", "ic 10", "ic 1613", "ngc 2366", "ngc 5253", "sextans", "ugc 685", "ugc 4459", "ngc 7673", "ngc 3109"],
        "ban": ["spiral", "elliptical", "diagram", "chart", "infographic", "poster", "spectra", "spectrum", "graph"],
    },
}


def is_clean_item(title: str, desc: str, rules: dict) -> bool:
    t = title.lower()
    blob = f"{t} {desc.lower()}"
    if not any(w in blob for w in rules["must"]):
        return False
    if any(re.search(rf"\b{re.escape(b)}\b", t) for b in rules["ban"]):
        return False
    if any(w in t for w in ["speaker", "conference", "press", "team", "logo", "portrait", "award", "map", "illustration", "artist"]):
        return False
    return True


def fetch_class(name: str, rules: dict) -> int:
    folder = os.path.join(OUT_DIR, name)
    os.makedirs(folder, exist_ok=True)
    # Count existing downloaded files so we keep what's good
    existing = [f for f in os.listdir(folder) if f.endswith(".jpg")]
    saved = len(existing)
    seen_ids = set()

    for query in rules["queries"]:
        if saved >= TARGET_PER_CLASS:
            break
        try:
            resp = requests.get(
                API_URL,
                params={"q": query, "media_type": "image", "page_size": 25},
                timeout=20,
            )
            resp.raise_for_status()
        except Exception as exc:
            print(f"[{name}] Search failed for '{query}': {exc}")
            continue

        for item in resp.json().get("collection", {}).get("items", []):
            if saved >= TARGET_PER_CLASS:
                break
            data = item.get("data", [{}])[0]
            nasa_id = data.get("nasa_id", "")
            if not nasa_id or nasa_id in seen_ids:
                continue
            if not is_clean_item(data.get("title", ""), data.get("description", ""), rules):
                continue
            links = item.get("links", [])
            thumb = next((l.get("href") for l in links if l.get("render") == "image"), None)
            if not thumb:
                continue
            try:
                img_resp = requests.get(thumb, timeout=20)
                img_resp.raise_for_status()
                img = Image.open(BytesIO(img_resp.content)).convert("RGB")
                if img.width < 120 or img.height < 120:
                    continue
                img = img.resize(IMG_SIZE, Image.Resampling.LANCZOS)
                out_path = os.path.join(folder, f"{name}_{saved + 1:02d}.jpg")
                img.save(out_path, "JPEG", quality=92)
                seen_ids.add(nasa_id)
                saved += 1
                print(f"[{name}] {saved}/{TARGET_PER_CLASS}: {data.get('title', '')[:55]}")
            except Exception:
                continue
    return saved


def main() -> None:
    print("Downloading balanced real NASA/Hubble galaxy images...")
    for cls_name, rules in CLASSES.items():
        count = fetch_class(cls_name, rules)
        print(f"Finished '{cls_name}': {count} images\n")


if __name__ == "__main__":
    main()
