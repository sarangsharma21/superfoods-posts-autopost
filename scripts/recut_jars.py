import re
import urllib.request
from pathlib import Path
from collections import deque
from PIL import Image, ImageFilter

ROOT = Path(r"d:\Sarry antigravity\suoperfoods content")
ASSETS_DIR = ROOT / "assets"
FONTS_DIR = ASSETS_DIR / "fonts"
CUTOUTS_DIR = ASSETS_DIR / "cutouts"
BUNDLES_DIR = ASSETS_DIR / "bundles"
UPLOAD_DIR = Path(r"C:\Users\ASUS\.gemini\antigravity\brain\a6ac3e80-63a8-43bf-98df-90926bf291c7\.user_uploaded")

for d in (FONTS_DIR, CUTOUTS_DIR, BUNDLES_DIR):
    d.mkdir(parents=True, exist_ok=True)


def remove_white_bg_clean(img: Image.Image) -> Image.Image:
    """Cleanly remove white studio backdrop and outer neutral grey shadows/specks around powder mounds."""
    rgba = img.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()

    # Step 1: Flood-fill exterior neutral bright background (r,g,b >= 218 and low saturation)
    visited = [[False] * w for _ in range(h)]
    q = deque()

    def is_outer_neutral(r, g, b):
        return min(r, g, b) >= 216 and (max(r, g, b) - min(r, g, b)) <= 20

    for x in range(w):
        for y in (0, h - 1):
            r, g, b, _ = px[x, y]
            if is_outer_neutral(r, g, b):
                visited[y][x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not visited[y][x]:
                r, g, b, _ = px[x, y]
                if is_outer_neutral(r, g, b):
                    visited[y][x] = True
                    q.append((x, y))

    while q:
        cx, cy = q.popleft()
        px[cx, cy] = (0, 0, 0, 0)
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                r, g, b, _ = px[nx, ny]
                if is_outer_neutral(r, g, b):
                    visited[ny][nx] = True
                    q.append((nx, ny))

    # Step 2: Remove trapped white/light-grey background specks in the powder mound zone (bottom 45% or outer margins)
    # Keep the central silver jar cylinder intact (approx x: 29%..71%, y: 8%..76%)
    jar_x0, jar_x1 = int(w * 0.29), int(w * 0.71)
    jar_y0, jar_y1 = int(h * 0.08), int(h * 0.75)
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            in_jar_box = (jar_x0 <= x <= jar_x1) and (jar_y0 <= y <= jar_y1)
            sat = max(r, g, b) - min(r, g, b)
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            if not in_jar_box and sat <= 24 and lum >= 198:
                # Smooth fade for neutral powder-edge pixels
                if lum >= 224:
                    px[x, y] = (0, 0, 0, 0)
                else:
                    new_a = int((224 - lum) / 26 * 255)
                    px[x, y] = (r, g, b, min(a, max(0, new_a)))

    # Step 3: De-fringe pixels bordering transparent pixels
    alpha = rgba.split()[3]
    alpha = alpha.filter(ImageFilter.GaussianBlur(radius=0.45))
    rgba.putalpha(alpha)

    bbox = rgba.getbbox()
    if bbox:
        rgba = rgba.crop(bbox)
    return rgba


def make_product_cutouts():
    mapping = {
        "seabuck_thorn": "media_1797321313694_1ef74eb3.jpg",
        "philippines_ube": "media_1797321313790_14ebd091.jpg",
        "acai_berry": "media_1797321313797_065a4646.jpg",
        "lakadong_turmeric": "media_1797321313799_097bc4f3.jpg",
        "blue_matcha": "media_1797321313826_0d68a332.jpg",
        "purple_sweet_potato": "media_1797321313828_73cba303.jpg",
        "pink_matcha": "media_1797321313830_dd5abdfb.jpg",
        "blue_spirulina": "media_1797321313844_f9f2d99e.jpg",
        "ube_purple_yam": "media_1797321313856_d5a826dc.jpg",
        "matcha_premium": "media_1797321313865_0c4c160e.jpg",
    }
    for name, fname in mapping.items():
        src = UPLOAD_DIR / fname
        im = Image.open(src)
        cut = remove_white_bg_clean(im)
        cut.save(CUTOUTS_DIR / f"{name}.png")
        print(f"Clean cutout {name}.png -> {cut.size}")


if __name__ == "__main__":
    make_product_cutouts()
