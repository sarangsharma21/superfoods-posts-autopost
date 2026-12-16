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


def download_fonts():
    """Download Outfit and Plus Jakarta Sans woff2/ttf fonts locally for deterministic Edge rendering."""
    css_url = (
        "https://fonts.googleapis.com/css2?"
        "family=Outfit:wght@500;600;700;800;900&"
        "family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap"
    )
    req = urllib.request.Request(
        css_url,
        headers={
            # Modern UA returns woff2, which Edge supports natively from local file://
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
        },
    )
    css_text = urllib.request.urlopen(req, timeout=15).read().decode("utf-8")
    urls = re.findall(r"url\((https://[^)]+\.woff2)\)", css_text)
    local_css = css_text
    for idx, u in enumerate(sorted(set(urls))):
        fname = f"font_{idx:02d}.woff2"
        fpath = FONTS_DIR / fname
        if not fpath.exists():
            data = urllib.request.urlopen(u, timeout=15).read()
            fpath.write_bytes(data)
        local_css = local_css.replace(u, fname)
    (FONTS_DIR / "fonts.css").write_text(local_css, encoding="utf-8")
    print(f"Downloaded {len(set(urls))} font files -> {FONTS_DIR / 'fonts.css'}")


def remove_white_bg_floodfill(img: Image.Image, threshold: int = 242, feather: int = 1) -> Image.Image:
    """Flood-fill remove exterior near-white background while keeping interior whites (like 'SUPERFOODS' text)."""
    rgba = img.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()
    visited = [[False] * w for _ in range(h)]
    q = deque()

    def is_bg(r, g, b):
        return r >= threshold and g >= threshold and b >= threshold

    # Seed from all 4 borders
    for x in range(w):
        for y in (0, h - 1):
            r, g, b, _ = px[x, y]
            if is_bg(r, g, b):
                visited[y][x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not visited[y][x]:
                r, g, b, _ = px[x, y]
                if is_bg(r, g, b):
                    visited[y][x] = True
                    q.append((x, y))

    while q:
        cx, cy = q.popleft()
        px[cx, cy] = (255, 255, 255, 0)
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                r, g, b, _ = px[nx, ny]
                if is_bg(r, g, b):
                    visited[ny][nx] = True
                    q.append((nx, ny))

    # Soften anti-aliased edge pixels touching transparent pixels
    alpha = rgba.split()[3]
    if feather > 0:
        alpha = alpha.filter(ImageFilter.GaussianBlur(radius=0.6))
    rgba.putalpha(alpha)
    bbox = rgba.getbbox()
    if bbox:
        rgba = rgba.crop(bbox)
    return rgba


def make_logo_cutouts():
    logo_src = UPLOAD_DIR / "media_1797321320382_446a844d.jpg"
    im = Image.open(logo_src).convert("RGBA")
    px = im.load()
    w, h = im.size
    # Logo is dark green (#30705f) on pure white (#ffffff)
    green_im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    white_im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gpx = green_im.load()
    wpx = white_im.load()
    for y in range(h):
        for x in range(w):
            r, g, b, _ = px[x, y]
            # Luminance-based alpha for crisp anti-aliased logo
            lum = (0.299 * r + 0.587 * g + 0.114 * b)
            # Brand green luminance is ~90, white is 255
            alpha = int(max(0, min(255, (250 - lum) * (255 / 155))))
            if alpha > 8:
                gpx[x, y] = (48, 112, 95, alpha)  # exact #30705f
                wpx[x, y] = (255, 255, 255, alpha)
    bbox = green_im.getbbox()
    if bbox:
        pad = 6
        box = (max(0, bbox[0] - pad), max(0, bbox[1] - pad), min(w, bbox[2] + pad), min(h, bbox[3] + pad))
        green_im = green_im.crop(box)
        white_im = white_im.crop(box)
    green_im.save(CUTOUTS_DIR / "logo_green.png")
    white_im.save(CUTOUTS_DIR / "logo_white.png")
    print("Saved logo_green.png and logo_white.png:", green_im.size)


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
        cut = remove_white_bg_floodfill(im, threshold=242)
        cut.save(CUTOUTS_DIR / f"{name}.png")
        print(f"Cutout {name}.png -> {cut.size}")

    # Copy bundle banners cleanly
    for bname, fname in [
        ("bundle_6.jpg", "media_1797321313867_58f97255.jpg"),
        ("bundle_8.jpg", "media_1797321313868_bdc922b2.jpg"),
    ]:
        Image.open(UPLOAD_DIR / fname).save(BUNDLES_DIR / bname, quality=95)
        print(f"Saved {bname}")


if __name__ == "__main__":
    download_fonts()
    make_logo_cutouts()
    make_product_cutouts()
