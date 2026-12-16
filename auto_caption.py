"""
Automatic Content-Based Caption & Hashtag Generator for SuperfoodsCo.

Generates human-sounding Instagram captions, alt text, and targeted hashtags
for newly added images that do not yet have a caption in queue.json:
1. If GEMINI_API_KEY is set, uses Gemini Vision REST API to read the image directly.
2. Otherwise (zero-key free default), uses Tesseract OCR (if installed) + filename
   topic rules to craft a tailored SuperfoodsCo caption and hashtags.
"""

import base64
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Optional

import requests

GEMINI_MODEL = os.getenv("GEMINI_VISION_MODEL", "gemini-2.5-flash")

TOPIC_RULES = [
    (["matcha", "egcg"], "matcha", ["#SuperfoodsCo", "#MatchaBenefits", "#CalmFocus", "#CleanEnergy", "#MatchaIndia"]),
    (["turmeric", "lakadong", "curcumin", "haldi"], "turmeric", ["#SuperfoodsCo", "#LakadongTurmeric", "#Curcumin", "#GoldenMilk", "#ImmunityBoost"]),
    (["seabuck", "omega", "vitamin_c"], "seabuck", ["#SuperfoodsCo", "#SeabuckThorn", "#Omega7", "#SkinGlow", "#ImmunityShield"]),
    (["blue_spirulina", "spirulina", "phycocyanin"], "spirulina", ["#SuperfoodsCo", "#BlueSpirulina", "#Phycocyanin", "#CleanRecovery", "#VeganNutrition"]),
    (["blue_matcha", "butterfly", "ternatin"], "blue_matcha", ["#SuperfoodsCo", "#BlueMatcha", "#ButterflyPea", "#CaffeineFreeLatte", "#CleanIngredients"]),
    (["pink_matcha", "pitaya", "dragon"], "pink_matcha", ["#SuperfoodsCo", "#PinkMatcha", "#DragonFruitPowder", "#GutHealth", "#ZeroArtificialColour"]),
    (["acai", "orac"], "acai", ["#SuperfoodsCo", "#AcaiBerry", "#AcaiPowder", "#Antioxidants", "#CleanStamina"]),
    (["ube", "yam", "philippines"], "ube", ["#SuperfoodsCo", "#UbePowder", "#PhilippinesUbe", "#RealUbe", "#GutWellness"]),
    (["sweet_potato", "purple_sweet"], "sweet_potato", ["#SuperfoodsCo", "#PurpleSweetPotato", "#NaturalFoodColour", "#HealthyBaking", "#CleanEating"]),
    (["recipe", "latte", "pancake", "bowl", "smoothie", "tea", "parfait", "lemonade", "shot"], "recipe", ["#SuperfoodsCo", "#SuperfoodRecipe", "#HealthyDrinks", "#HomeCafe", "#PlantBased"]),
    (["bundle", "cafe", "starter", "airtight", "shop"], "marketing", ["#SuperfoodsCo", "#SuperfoodsIndia", "#CleanLabel", "#PlantBased", "#WellnessShelf"]),
]


def extract_ocr_text(image_path: Path) -> str:
    """Extract on-image text using local tesseract binary if available."""
    tesseract_bin = shutil.which("tesseract")
    if not tesseract_bin:
        return ""
    try:
        proc = subprocess.run(
            [tesseract_bin, str(image_path), "stdout", "--psm", "6"],
            capture_output=True,
            text=True,
            timeout=20,
        )
        if proc.returncode == 0:
            lines = [ln.strip() for ln in proc.stdout.splitlines() if len(ln.strip()) > 2]
            return " ".join(lines)[:600]
    except Exception:
        pass
    return ""


def clean_topic_from_filename(image_path: Path) -> str:
    stem = re.sub(r"^SuperfoodsCo_Post_\d+_", "", image_path.stem)
    stem = re.sub(r"^(Recipe|Compare|Bundle)_", "", stem)
    words = re.sub(r"([a-z])([A-Z])", r"\1 \2", stem).replace("_", " ")
    return words.strip()


def generate_with_gemini(image_path: Path, api_key: str) -> Optional[dict[str, str]]:
    """Use Gemini Vision REST API to caption directly from image pixels."""
    img_b64 = base64.b64encode(image_path.read_bytes()).decode("ascii")
    prompt = (
        "You are writing an Instagram feed caption for SuperfoodsCo (100% pure plant-based "
        "superfood powders in India: Matcha, Lakadong Turmeric, Seabuck Thorn, Blue Spirulina, "
        "Blue Matcha, Pink Matcha, Acai Berry, Ube Purple Yam, Purple Sweet Potato, and Philippines Ube).\n"
        "Look closely at this post image and return JSON ONLY with keys \"caption\" and \"alt_text\".\n"
        "Rules for caption:\n"
        "- Line 1: crisp hook under 120 chars based on what is shown in the image (no greeting, no starting emoji).\n"
        "- Body: 1-2 short paragraphs referencing specific ingredients, benefits, or recipe steps visible.\n"
        "- End with ONE clear ask (e.g. Save this post, Comment RECIPE, or Explore at superfoodsco.in).\n"
        "- Finish with 5 specific hashtags on their own line (include #SuperfoodsCo, never #viral or #fyp).\n"
        "- Never use buzzwords like delve, elevate, game-changer, unlock, unleash."
    )
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
    resp = requests.post(
        url,
        params={"key": api_key},
        json={
            "contents": [{
                "parts": [
                    {"text": prompt},
                    {"inline_data": {"mime_type": "image/jpeg", "data": img_b64}},
                ]
            }],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 0.6},
        },
        timeout=45,
    )
    if not resp.ok:
        print(f"[auto_caption] Gemini API warning ({resp.status_code}): {resp.text[:200]}")
        return None
    try:
        raw_text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
        parsed = json.loads(raw_text)
        if parsed.get("caption"):
            return {
                "caption": parsed["caption"].strip(),
                "alt_text": parsed.get("alt_text", "").strip(),
            }
    except Exception as exc:
        print(f"[auto_caption] Gemini parse warning: {exc}")
    return None


def generate_with_ocr_rules(image_path: Path) -> dict[str, str]:
    """Zero-key fallback: reads text inside the image via OCR + filename topic rules."""
    topic_label = clean_topic_from_filename(image_path)
    ocr_text = extract_ocr_text(image_path)
    combined = f"{image_path.stem} {topic_label} {ocr_text}".lower()

    matched_category = "general"
    hashtags = ["#SuperfoodsCo", "#SuperfoodsIndia", "#CleanNutrition", "#PlantBased", "#RealIngredients"]
    for keywords, category, tags in TOPIC_RULES:
        if any(kw in combined for kw in keywords):
            matched_category = category
            hashtags = tags
            break

    snippet = ""
    if ocr_text:
        clean_ocr = re.sub(r"\s+", " ", ocr_text).strip()
        words = [w for w in clean_ocr.split() if len(w) <= 22]
        if len(words) >= 4:
            snippet = " ".join(words[:18]).rstrip(".,;:") + "."

    if matched_category == "recipe":
        hook = f"{topic_label} made in minutes with pure plant superfood powder."
        body = (
            f"{snippet} " if snippet else ""
        ) + "100% pure plant nutrition with zero artificial dyes or fillers, ready for your daily glass or bowl."
        cta = "Save this recipe for your next kitchen prep."
    elif matched_category == "marketing":
        hook = f"{topic_label}: clean plant nutrition built for your daily routine."
        body = (
            f"{snippet} " if snippet else ""
        ) + "Every SuperfoodsCo jar is stone-milled, gluten-free, and free from synthetic colour."
        cta = "Explore the full range at superfoodsco.in."
    else:
        hook = f"{topic_label} with 100% pure SuperfoodsCo plant powder."
        body = (
            f"{snippet} " if snippet else ""
        ) + "Single-ingredient nutrition with vibrant natural plant pigments and zero artificial additives."
        cta = "Save this post for your daily wellness routine."

    caption = f"{hook}\n\n{body}\n\n{cta}\n\n{' '.join(hashtags)}"
    alt_text = f"SuperfoodsCo Instagram graphic featuring {topic_label}."
    return {"caption": caption, "alt_text": alt_text}


def generate_caption_for_image(image_path: Path) -> dict[str, str]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if api_key:
        result = generate_with_gemini(image_path, api_key)
        if result:
            return result
    return generate_with_ocr_rules(image_path)
