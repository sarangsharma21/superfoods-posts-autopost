"""Render all 50 SuperfoodsCo Instagram posts (1080x1080) with consistent fonts & branding."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from posts_data import ALL_POSTS, PRODUCTS

ROOT = Path(r"d:\Sarry antigravity\suoperfoods content")
ASSETS_DIR = ROOT / "assets"
FONTS_DIR = ASSETS_DIR / "fonts"
CUTOUTS_DIR = ASSETS_DIR / "cutouts"
BUNDLES_DIR = ASSETS_DIR / "bundles"
RECIPES_DIR = ASSETS_DIR / "recipes"
OUT_DIR = ROOT / "superfoods posts"
TMP_HTML_DIR = ROOT / "scratch_html"

EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def file_uri(path: Path) -> str:
    return path.resolve().as_uri()


def build_fonts_css() -> str:
    css_raw = (FONTS_DIR / "fonts.css").read_text(encoding="utf-8")
    for f in FONTS_DIR.glob("*.woff2"):
        css_raw = css_raw.replace(f.name, file_uri(f))
    return css_raw


FONTS_CSS = build_fonts_css()

ICONS = {
    "brain": '<path d="M12 4.5a4 4 0 0 0-3.8 2.8A3.5 3.5 0 0 0 5 10.7c0 1.1.5 2.1 1.3 2.8A3.5 3.5 0 0 0 8.5 19.5H12V4.5Zm0 0a4 4 0 0 1 3.8 2.8A3.5 3.5 0 0 1 19 10.7c0 1.1-.5 2.1-1.3 2.8a3.5 3.5 0 0 1-2.2 6H12V4.5Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>',
    "leaf": '<path d="M20 4C11 4 5 10 5 18c0 .7.1 1.3.2 2 8-.1 14.8-6.1 14.8-16ZM5 20l8-8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    "bolt": '<path d="M13 2 4 14h7l-1 8 9-12h-7l1-8Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>',
    "shield": '<path d="M12 3 4 6.5v5.5c0 5 3.4 8.8 8 10 4.6-1.2 8-5 8-10V6.5L12 3Zm-2.5 9.5 1.8 1.8 3.7-3.8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    "heart": '<path d="M12 20.5s-7.5-4.7-7.5-10A4.3 4.3 0 0 1 8.8 6.2c1.4 0 2.6.7 3.2 1.8.6-1.1 1.8-1.8 3.2-1.8a4.3 4.3 0 0 1 4.3 4.3c0 5.3-7.5 10-7.5 10Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>',
    "drop": '<path d="M12 3.2C9.5 7 6 11 6 14.5a6 6 0 0 0 12 0C18 11 14.5 7 12 3.2Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>',
    "gut": '<path d="M9 4c-2.5 0-4 1.6-4 3.8 0 2 1.5 3.2 4 3.5h6c2 0 3.5 1.2 3.5 3.1 0 2-1.6 3.4-3.8 3.4H10c-2 0-3.2 1-3.2 2.7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    "sparkle": '<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9L12 3Zm6.5 12 .9 2.4 2.4.9-2.4.9-.9 2.4-.9-2.4-2.4-.9 2.4-.9.9-2.4Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>',
}


def svg_icon(name: str, size: int = 26) -> str:
    path = ICONS.get(name, ICONS["leaf"])
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24">{path}</svg>'


def veg_mark(size: int = 24) -> str:
    return (
        f'<span style="display:inline-flex;align-items:center;justify-content:center;'
        f'width:{size}px;height:{size}px;border:2px solid #2CA84F;border-radius:4px;background:#fff;">'
        f'<span style="width:{int(size*0.48)}px;height:{int(size*0.48)}px;border-radius:50%;background:#2CA84F;display:block;"></span>'
        f'</span>'
    )


def render_vessel_svg(vessel: str, bottom_col: str, top_col: str, accent: str) -> str:
    """Crisp editorial vector illustration of a drink glass, bowl, mug, or wellness shot."""
    if vessel == "layered_glass":
        return f"""
        <svg width="290" height="390" viewBox="0 0 290 390" fill="none">
          <defs>
            <linearGradient id="liqGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="{top_col}"/>
              <stop offset="48%" stop-color="{top_col}" stop-opacity="0.92"/>
              <stop offset="65%" stop-color="{bottom_col}" stop-opacity="0.95"/>
              <stop offset="100%" stop-color="{bottom_col}"/>
            </linearGradient>
            <clipPath id="glassClip">
              <path d="M56 76 L234 76 L216 334 Q214 352 196 352 L94 352 Q76 352 74 334 Z"/>
            </clipPath>
          </defs>
          <!-- Straw -->
          <rect x="172" y="18" width="12" height="190" rx="6" transform="rotate(11 172 18)" fill="#E9E4DA" stroke="#CFC7B8" stroke-width="2"/>
          <!-- Shadow -->
          <ellipse cx="145" cy="364" rx="88" ry="14" fill="rgba(20,30,25,0.14)"/>
          <!-- Liquid inside glass -->
          <g clip-path="url(#glassClip)">
            <rect x="40" y="112" width="210" height="250" fill="url(#liqGrad)"/>
            <!-- Swirl wave -->
            <path d="M50 220 Q110 198 150 222 T240 212 L240 360 L50 360 Z" fill="{bottom_col}" opacity="0.55"/>
            <!-- Foam cap -->
            <path d="M52 112 Q105 98 145 112 T238 110 L238 134 Q180 144 145 130 T52 132 Z" fill="#FFFFFF" opacity="0.72"/>
            <!-- Ice cubes -->
            <rect x="82" y="122" width="46" height="44" rx="10" transform="rotate(-12 105 144)" fill="#FFFFFF" fill-opacity="0.42" stroke="#FFFFFF" stroke-opacity="0.75" stroke-width="2"/>
            <rect x="148" y="130" width="48" height="46" rx="10" transform="rotate(14 172 153)" fill="#FFFFFF" fill-opacity="0.38" stroke="#FFFFFF" stroke-opacity="0.7" stroke-width="2"/>
            <rect x="110" y="168" width="42" height="40" rx="9" transform="rotate(6 131 188)" fill="#FFFFFF" fill-opacity="0.28" stroke="#FFFFFF" stroke-opacity="0.5" stroke-width="1.5"/>
          </g>
          <!-- Ribbed glass lines & rim -->
          <path d="M56 76 L234 76 L216 334 Q214 352 196 352 L94 352 Q76 352 74 334 Z" stroke="rgba(255,255,255,0.88)" stroke-width="4" fill="rgba(255,255,255,0.08)"/>
          <line x1="88" y1="86" x2="98" y2="342" stroke="rgba(255,255,255,0.38)" stroke-width="3"/>
          <line x1="125" y1="86" x2="130" y2="342" stroke="rgba(255,255,255,0.28)" stroke-width="2.5"/>
          <line x1="165" y1="86" x2="160" y2="342" stroke="rgba(255,255,255,0.28)" stroke-width="2.5"/>
          <line x1="202" y1="86" x2="192" y2="342" stroke="rgba(255,255,255,0.38)" stroke-width="3"/>
          <ellipse cx="145" cy="76" rx="89" ry="12" fill="rgba(255,255,255,0.22)" stroke="rgba(255,255,255,0.9)" stroke-width="3"/>
        </svg>"""
    if vessel == "smoothie_bowl":
        return f"""
        <svg width="330" height="310" viewBox="0 0 330 310" fill="none">
          <ellipse cx="165" cy="272" rx="115" ry="18" fill="rgba(20,30,25,0.16)"/>
          <!-- Ceramic bowl body -->
          <path d="M32 135 C32 232 90 272 165 272 C240 272 298 232 298 135 Z" fill="#FAF8F3" stroke="#E4DDD0" stroke-width="3"/>
          <!-- Smoothie fill -->
          <ellipse cx="165" cy="135" rx="128" ry="44" fill="{bottom_col}"/>
          <ellipse cx="165" cy="133" rx="118" ry="38" fill="url(#bowlGrad)"/>
          <defs>
            <radialGradient id="bowlGrad" cx="45%" cy="40%" r="60%">
              <stop offset="0%" stop-color="{top_col}"/>
              <stop offset="100%" stop-color="{bottom_col}"/>
            </radialGradient>
          </defs>
          <!-- Granola & fruit toppings -->
          <circle cx="110" cy="128" r="11" fill="#F6E3BA" stroke="#E6C98C" stroke-width="2"/>
          <circle cx="128" cy="120" r="10" fill="#F6E3BA" stroke="#E6C98C" stroke-width="2"/>
          <circle cx="148" cy="116" r="11" fill="#F6E3BA" stroke="#E6C98C" stroke-width="2"/>
          <circle cx="205" cy="125" r="8" fill="#322359"/>
          <circle cx="223" cy="133" r="7" fill="#322359"/>
          <circle cx="192" cy="139" r="7.5" fill="#322359"/>
          <circle cx="162" cy="144" r="4" fill="#FFF7E6"/>
          <circle cx="176" cy="149" r="3.5" fill="#FFF7E6"/>
          <circle cx="146" cy="150" r="3.5" fill="#FFF7E6"/>
          <path d="M180 112 Q198 100 218 112 Q204 126 180 112Z" fill="#7CB342"/>
          <!-- Bowl rim highlight -->
          <ellipse cx="165" cy="135" rx="133" ry="46" stroke="#FFFFFF" stroke-width="4" fill="none"/>
        </svg>"""
    if vessel == "warm_mug":
        return f"""
        <svg width="310" height="320" viewBox="0 0 310 320" fill="none">
          <!-- Steam -->
          <path d="M115 74 Q102 52 118 32" stroke="{accent}" stroke-opacity="0.35" stroke-width="5" stroke-linecap="round"/>
          <path d="M150 66 Q137 44 153 24" stroke="{accent}" stroke-opacity="0.45" stroke-width="5" stroke-linecap="round"/>
          <path d="M185 74 Q172 52 188 32" stroke="{accent}" stroke-opacity="0.35" stroke-width="5" stroke-linecap="round"/>
          <ellipse cx="150" cy="288" rx="95" ry="15" fill="rgba(20,30,25,0.16)"/>
          <!-- Handle -->
          <path d="M236 142 C276 142 276 226 232 226" stroke="#FAF7F0" stroke-width="18" stroke-linecap="round"/>
          <path d="M236 142 C276 142 276 226 232 226" stroke="#E0D8C8" stroke-width="3" stroke-linecap="round"/>
          <!-- Mug body -->
          <path d="M62 118 L238 118 L224 256 C221 275 204 285 150 285 C96 285 79 275 76 256 Z" fill="#FAF7F0" stroke="#E2DACB" stroke-width="3"/>
          <!-- Foam top -->
          <ellipse cx="150" cy="118" rx="88" ry="26" fill="{bottom_col}"/>
          <ellipse cx="150" cy="116" rx="80" ry="21" fill="{top_col}"/>
          <!-- Latte art heart -->
          <path d="M150 127 C150 127 132 116 132 108 A8 8 0 0 1 148 106 L150 109 L152 106 A8 8 0 0 1 168 108 C168 116 150 127 150 127 Z" fill="#FFFFFF" opacity="0.82"/>
          <ellipse cx="150" cy="118" rx="88" ry="26" stroke="#FFFFFF" stroke-width="4" fill="none"/>
        </svg>"""
    # shot_glass
    return f"""
    <svg width="260" height="310" viewBox="0 0 260 310" fill="none">
      <ellipse cx="130" cy="280" rx="76" ry="13" fill="rgba(20,30,25,0.15)"/>
      <defs>
        <linearGradient id="shotGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="{top_col}"/>
          <stop offset="100%" stop-color="{bottom_col}"/>
        </linearGradient>
        <clipPath id="shotClip">
          <path d="M68 95 L192 95 L178 262 Q176 274 162 274 L98 274 Q84 274 82 262 Z"/>
        </clipPath>
      </defs>
      <g clip-path="url(#shotClip)">
        <rect x="60" y="130" width="140" height="150" fill="url(#shotGrad)"/>
        <ellipse cx="130" cy="132" rx="60" ry="10" fill="#FFE8C2" opacity="0.65"/>
      </g>
      <path d="M68 95 L192 95 L178 262 Q176 274 162 274 L98 274 Q84 274 82 262 Z" stroke="rgba(255,255,255,0.9)" stroke-width="4" fill="rgba(255,255,255,0.08)"/>
      <ellipse cx="130" cy="95" rx="62" ry="10" fill="rgba(255,255,255,0.25)" stroke="rgba(255,255,255,0.9)" stroke-width="3"/>
    </svg>"""


def base_page(body_html: str, bg_css: str) -> str:
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
{FONTS_CSS}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: 1080px;
  height: 1080px;
  overflow: hidden;
  font-family: 'Plus Jakarta Sans', sans-serif;
  {bg_css}
}}
.canvas {{
  position: relative;
  width: 1080px;
  height: 1080px;
  padding: 46px 54px 44px 54px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}}
.h1 {{
  font-family: 'Outfit', sans-serif;
  font-weight: 900;
  line-height: 0.96;
  letter-spacing: -0.02em;
  text-transform: uppercase;
}}
.pill {{
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 8px 18px;
  border-radius: 999px;
  font-family: 'Outfit', sans-serif;
  font-weight: 700;
  font-size: 15px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}}
.topbar {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  z-index: 5;
}}
.footer {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  z-index: 5;
}}
.cta-pill {{
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 13px 26px;
  border-radius: 999px;
  font-family: 'Outfit', sans-serif;
  font-weight: 800;
  font-size: 18px;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  color: #FFFFFF;
  box-shadow: 0 10px 24px rgba(15, 30, 22, 0.16);
}}
</style>
</head>
<body>
{body_html}
</body>
</html>"""


def render_awareness_light(post: dict) -> str:
    p = PRODUCTS[post["product"]]
    logo = file_uri(CUTOUTS_DIR / "logo_green.png")
    jar = file_uri(CUTOUTS_DIR / p["cutout"])

    lines_html = ""
    for i, line in enumerate(post["h1"]):
        col = p["accent"] if i == post["accent_line"] else "#16211B"
        lines_html += f'<div style="color:{col};">{line}</div>'

    pts_html = ""
    for ic, title, desc in post["points"]:
        pts_html += f"""
        <div style="background:rgba(255,255,255,0.92);border:1.5px solid rgba(22,33,27,0.07);
                    border-radius:20px;padding:16px 20px;display:flex;align-items:flex-start;gap:15px;
                    box-shadow:0 8px 22px rgba(20,35,28,0.05);">
          <div style="width:46px;height:46px;border-radius:14px;background:{p['accent_soft']};color:{p['accent']};
                      display:flex;align-items:center;justify-content:center;flex-shrink:0;">
            {svg_icon(ic, 24)}
          </div>
          <div>
            <div style="font-family:'Outfit',sans-serif;font-weight:800;font-size:19px;color:#16211B;letter-spacing:0.01em;">{title}</div>
            <div style="font-size:16.5px;line-height:1.35;color:#47564E;margin-top:3px;font-weight:500;">{desc}</div>
          </div>
        </div>"""

    body = f"""
    <div class="canvas">
      <!-- Soft botanical tint glow -->
      <div style="position:absolute;right:-90px;top:140px;width:600px;height:600px;border-radius:50%;
                  background:radial-gradient(circle,{p['accent']}22 0%,transparent 70%);pointer-events:none;"></div>

      <div class="topbar">
        <img src="{logo}" style="height:40px;width:auto;">
        <div style="display:flex;align-items:center;gap:12px;">
          <span class="pill" style="background:#FFFFFF;color:{p['accent']};border:1.5px solid {p['accent']}33;">{post['badge']}</span>
          {veg_mark(28)}
        </div>
      </div>

      <div style="display:grid;grid-template-columns:1.14fr 0.86fr;gap:28px;align-items:center;flex:1;margin:22px 0;">
        <div style="display:flex;flex-direction:column;gap:18px;z-index:3;">
          <div class="h1" style="font-size:66px;">{lines_html}</div>
          <p style="font-size:21px;line-height:1.38;color:#3D4C44;font-weight:500;max-width:520px;">{post['sub']}</p>
          <div style="display:flex;flex-direction:column;gap:12px;margin-top:6px;">
            {pts_html}
          </div>
        </div>

        <div style="position:relative;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:640px;">
          <!-- Stone pedestal directly beneath jar & powder mound -->
          <div style="position:absolute;bottom:48px;width:360px;height:210px;border-radius:28px;
                      background:linear-gradient(180deg,#EAE3D5 0%,#D8CEBC 100%);
                      box-shadow:0 26px 44px rgba(30,25,18,0.14);border-top:2px solid #F7F4EC;"></div>
          <img src="{jar}" style="width:420px;max-height:510px;object-fit:contain;position:relative;z-index:2;
                                  margin-bottom:118px;filter:drop-shadow(0 18px 24px rgba(15,20,18,0.22));">
        </div>
      </div>

      <div class="footer">
        <div style="display:flex;align-items:center;gap:16px;">
          <div class="cta-pill" style="background:linear-gradient(135deg,#30705f 0%,{p['accent']} 100%);">
            SUPERFOODSCO.IN
          </div>
          <span style="font-family:'Outfit',sans-serif;font-weight:700;font-size:15px;letter-spacing:0.06em;color:#30705f;">
            {post['footer_note']}
          </span>
        </div>
        <span style="font-family:'Outfit',sans-serif;font-weight:700;font-size:15px;color:#55665E;">SAVE FOR LATER</span>
      </div>
    </div>"""
    return base_page(body, "background:linear-gradient(145deg,#FBF9F4 0%,#F2ECE0 100%);")


def render_awareness_dark(post: dict) -> str:
    p = PRODUCTS[post["product"]]
    logo = file_uri(CUTOUTS_DIR / "logo_white.png")
    jar = file_uri(CUTOUTS_DIR / p["cutout"])

    lines_html = ""
    for i, line in enumerate(post["h1"]):
        col = p["pop"] if i == post["accent_line"] else "#FFFFFF"
        lines_html += f'<div style="color:{col};">{line}</div>'

    pts_html = ""
    for ic, title, desc in post["points"]:
        pts_html += f"""
        <div style="display:flex;align-items:flex-start;gap:16px;">
          <div style="width:54px;height:54px;border-radius:50%;border:2px solid {p['pop']};color:{p['pop']};
                      background:rgba(255,255,255,0.06);display:flex;align-items:center;justify-content:center;flex-shrink:0;">
            {svg_icon(ic, 26)}
          </div>
          <div>
            <div style="font-family:'Outfit',sans-serif;font-weight:800;font-size:20px;color:#FFFFFF;letter-spacing:0.02em;">{title}</div>
            <div style="font-size:16.5px;line-height:1.36;color:rgba(255,255,255,0.80);margin-top:3px;">{desc}</div>
          </div>
        </div>"""

    body = f"""
    <div class="canvas" style="padding:52px 58px;">
      <!-- Inner hairline frame like Ube Culture Boost Immunity -->
      <div style="position:absolute;inset:24px;border:1.5px solid {p['pop']}66;border-radius:18px;pointer-events:none;"></div>
      <div style="position:absolute;right:40px;top:170px;width:500px;height:500px;border-radius:50%;
                  background:radial-gradient(circle,{p['pop']}2E 0%,transparent 68%);pointer-events:none;"></div>

      <div class="topbar">
        <img src="{logo}" style="height:40px;width:auto;">
        <div style="display:flex;align-items:center;gap:12px;">
          <span class="pill" style="background:rgba(255,255,255,0.12);color:{p['pop']};border:1.5px solid {p['pop']}66;">{post['badge']}</span>
          {veg_mark(28)}
        </div>
      </div>

      <div style="display:grid;grid-template-columns:1.12fr 0.88fr;gap:26px;align-items:center;flex:1;margin:18px 0;">
        <div style="display:flex;flex-direction:column;gap:20px;z-index:3;">
          <div class="h1" style="font-size:64px;">{lines_html}</div>
          <p style="font-size:20.5px;line-height:1.4;color:rgba(255,255,255,0.85);font-weight:500;max-width:500px;">{post['sub']}</p>
          <div style="display:flex;flex-direction:column;gap:20px;margin-top:8px;">
            {pts_html}
          </div>
        </div>

        <div style="position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;">
          <div style="position:absolute;bottom:22px;width:330px;height:36px;border-radius:50%;
                      background:rgba(0,0,0,0.45);filter:blur(10px);"></div>
          <img src="{jar}" style="width:420px;max-height:510px;object-fit:contain;position:relative;z-index:2;
                                  filter:drop-shadow(0 24px 36px rgba(0,0,0,0.45));">
        </div>
      </div>

      <div class="footer" style="border-top:1px solid rgba(255,255,255,0.16);padding-top:18px;">
        <span style="font-family:'Outfit',sans-serif;font-weight:800;font-size:17px;letter-spacing:0.06em;color:#FFFFFF;">
          {post['footer_note']}
        </span>
        <span style="font-family:'Outfit',sans-serif;font-weight:700;font-size:19px;color:{p['pop']};">superfoodsco.in</span>
      </div>
    </div>"""
    return base_page(body, f"background:radial-gradient(circle at 78% 48%, {p['accent']} 0%, {p['dark_bg']} 70%);")


def render_awareness_rainbow(post: dict) -> str:
    logo = file_uri(CUTOUTS_DIR / "logo_green.png")
    bundle = file_uri(BUNDLES_DIR / "bundle_8.jpg")
    colors = ["#156143", "#004EC2", "#7E1788", "#EB5E0B"]
    lines_html = ""
    for i, line in enumerate(post["h1"]):
        col = "#30705f" if i == post["accent_line"] else "#16211B"
        lines_html += f'<span style="color:{col};margin-right:14px;">{line}</span>'

    cards_html = ""
    for idx, (ic, title, desc) in enumerate(post["points"]):
        c = colors[idx % len(colors)]
        cards_html += f"""
        <div style="background:#FFFFFF;border-radius:18px;padding:16px 18px;border-left:6px solid {c};
                    box-shadow:0 8px 20px rgba(20,35,28,0.06);display:flex;align-items:center;gap:14px;">
          <div style="width:42px;height:42px;border-radius:12px;background:{c}18;color:{c};
                      display:flex;align-items:center;justify-content:center;flex-shrink:0;">{svg_icon(ic, 22)}</div>
          <div>
            <div style="font-family:'Outfit',sans-serif;font-weight:800;font-size:17px;color:{c};">{title}</div>
            <div style="font-size:15px;color:#42524A;margin-top:2px;font-weight:500;">{desc}</div>
          </div>
        </div>"""

    body = f"""
    <div class="canvas">
      <div class="topbar">
        <img src="{logo}" style="height:40px;width:auto;">
        <div style="display:flex;align-items:center;gap:12px;">
          <span class="pill" style="background:#FFFFFF;color:#30705f;border:1.5px solid #30705f33;">{post['badge']}</span>
          {veg_mark(28)}
        </div>
      </div>

      <div style="margin-top:10px;">
        <div class="h1" style="font-size:58px;line-height:1.0;">{lines_html}</div>
        <p style="font-size:20px;color:#42524A;margin-top:10px;font-weight:500;">{post['sub']}</p>
      </div>

      <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:16px 0;">
        {cards_html}
      </div>

      <div style="border-radius:22px;overflow:hidden;box-shadow:0 16px 34px rgba(18,32,24,0.12);border:3px solid #FFFFFF;background:#F7F5EE;height:405px;display:flex;align-items:center;justify-content:center;">
        <img src="{bundle}" style="width:100%;height:100%;object-fit:contain;">
      </div>

      <div class="footer" style="margin-top:14px;">
        <div class="cta-pill" style="background:#30705f;">SUPERFOODSCO.IN</div>
        <span style="font-family:'Outfit',sans-serif;font-weight:700;font-size:16px;color:#30705f;">{post['footer_note']}</span>
      </div>
    </div>"""
    return base_page(body, "background:linear-gradient(155deg,#FAF8F2 0%,#EEE8DB 100%);")


def render_mkt_bundle(post: dict) -> str:
    logo = file_uri(CUTOUTS_DIR / "logo_green.png")
    bundle = file_uri(BUNDLES_DIR / post["bundle_img"])
    accent = post["accent"]

    h1_html = f'<div style="color:#16211B;">{post["h1"][0]}</div>'
    for extra in post["h1"][1:]:
        h1_html += f'<div style="color:{accent};">{extra}</div>'

    chips_html = "".join(
        f'<span style="background:#FFFFFF;border:1.5px solid {accent}33;color:#16211B;'
        f'padding:9px 18px;border-radius:999px;font-family:\'Outfit\',sans-serif;font-weight:700;font-size:16px;">{c}</span>'
        for c in post["chips"]
    )

    body = f"""
    <div class="canvas">
      <div class="topbar">
        <img src="{logo}" style="height:42px;width:auto;">
        <div style="display:flex;align-items:center;gap:12px;">
          <span class="pill" style="background:{accent};color:#FFFFFF;">{post['badge']}</span>
          {veg_mark(28)}
        </div>
      </div>

      <div style="text-align:center;margin:14px auto 8px auto;max-width:860px;">
        <div class="h1" style="font-size:62px;line-height:0.98;">{h1_html}</div>
        <p style="font-size:21px;line-height:1.4;color:#42524A;margin-top:12px;font-weight:500;">{post['sub']}</p>
      </div>

      <div style="border-radius:26px;overflow:hidden;box-shadow:0 22px 46px rgba(20,32,25,0.15);border:4px solid #FFFFFF;height:445px;">
        <img src="{bundle}" style="width:100%;height:100%;object-fit:cover;object-position:center 60%;">
      </div>

      <div style="display:flex;justify-content:center;flex-wrap:wrap;gap:12px;margin:12px 0;">
        {chips_html}
      </div>

      <div class="footer">
        <div class="cta-pill" style="background:{accent};">{post['cta']}</div>
        <span style="font-family:'Outfit',sans-serif;font-weight:700;font-size:17px;color:#30705f;">100% PLANT BASED • GLUTEN FREE</span>
      </div>
    </div>"""
    return base_page(body, "background:linear-gradient(160deg,#FAF8F3 0%,#EFE8DA 100%);")


def render_mkt_pillars(post: dict) -> str:
    p = PRODUCTS[post["product"]]
    logo = file_uri(CUTOUTS_DIR / "logo_green.png")
    jar = file_uri(CUTOUTS_DIR / p["cutout"])
    accent = post["accent"]

    lines_html = ""
    for i, line in enumerate(post["h1"]):
        col = accent if i == post["accent_line"] else "#16211B"
        lines_html += f'<div style="color:{col};">{line}</div>'

    cards_html = ""
    for idx, (title, desc) in enumerate(post["cards"], 1):
        cards_html += f"""
        <div style="background:#FFFFFF;border-radius:20px;padding:18px 22px;box-shadow:0 10px 26px rgba(18,32,24,0.06);
                    border:1.5px solid rgba(22,33,27,0.06);display:flex;align-items:center;gap:16px;">
          <div style="width:42px;height:42px;border-radius:12px;background:{accent};color:#FFFFFF;
                      font-family:'Outfit',sans-serif;font-weight:900;font-size:20px;display:flex;align-items:center;justify-content:center;flex-shrink:0;">
            0{idx}
          </div>
          <div>
            <div style="font-family:'Outfit',sans-serif;font-weight:800;font-size:19px;color:#16211B;">{title}</div>
            <div style="font-size:16px;color:#4A5952;margin-top:2px;font-weight:500;">{desc}</div>
          </div>
        </div>"""

    body = f"""
    <div class="canvas">
      <div class="topbar">
        <img src="{logo}" style="height:40px;width:auto;">
        <div style="display:flex;align-items:center;gap:12px;">
          <span class="pill" style="background:{accent}1A;color:{accent};border:1.5px solid {accent}44;">{post['badge']}</span>
          {veg_mark(28)}
        </div>
      </div>

      <div style="display:grid;grid-template-columns:1.15fr 0.85fr;gap:28px;align-items:center;flex:1;margin:16px 0;">
        <div style="display:flex;flex-direction:column;gap:16px;">
          <div class="h1" style="font-size:64px;">{lines_html}</div>
          <p style="font-size:20px;line-height:1.38;color:#42524A;font-weight:500;">{post['sub']}</p>
          <div style="display:flex;flex-direction:column;gap:12px;margin-top:6px;">
            {cards_html}
          </div>
        </div>

        <div style="position:relative;display:flex;align-items:center;justify-content:center;">
          <div style="position:absolute;width:360px;height:360px;border-radius:50%;background:radial-gradient(circle,{accent}24 0%,transparent 70%);"></div>
          <img src="{jar}" style="width:400px;max-height:490px;object-fit:contain;position:relative;z-index:2;filter:drop-shadow(0 20px 28px rgba(15,20,18,0.22));">
        </div>
      </div>

      <div class="footer">
        <div class="cta-pill" style="background:{accent};">{post['cta']}</div>
        <span style="font-family:'Outfit',sans-serif;font-weight:700;font-size:17px;color:#30705f;">superfoodsco.in</span>
      </div>
    </div>"""
    return base_page(body, "background:linear-gradient(150deg,#FAF8F4 0%,#EFE9DC 100%);")


def render_mkt_duo(post: dict) -> str:
    lp = PRODUCTS[post["left"]]
    rp = PRODUCTS[post["right"]]
    logo = file_uri(CUTOUTS_DIR / "logo_green.png")
    l_jar = file_uri(CUTOUTS_DIR / lp["cutout"])
    r_jar = file_uri(CUTOUTS_DIR / rp["cutout"])

    h1_html = ""
    for i, line in enumerate(post["h1"]):
        col = post["accent"] if i == post["accent_line"] else "#16211B"
        h1_html += f'<span style="color:{col};margin-right:12px;">{line}</span>'

    def card_col(prod, pts, jar_uri):
        lis = "".join(
            f'<div style="display:flex;align-items:center;gap:12px;font-size:17.5px;color:#2E3B34;font-weight:600;line-height:1.3;">'
            f'<span style="width:10px;height:10px;border-radius:50%;background:{prod["accent"]};flex-shrink:0;"></span>{pt}</div>'
            for pt in pts
        )
        return f"""
        <div style="background:#FFFFFF;border-radius:26px;padding:24px;border:2px solid {prod['accent']}2E;
                    box-shadow:0 16px 34px rgba(20,30,25,0.08);display:flex;flex-direction:column;align-items:center;justify-content:space-between;text-align:center;">
          <span class="pill" style="background:{prod['accent_soft']};color:{prod['accent']};font-size:15px;padding:7px 18px;">{prod['short']} • {prod['weight']}</span>
          <img src="{jar_uri}" style="height:330px;width:auto;object-fit:contain;margin:10px 0;filter:drop-shadow(0 16px 22px rgba(15,20,18,0.20));">
          <div style="display:flex;flex-direction:column;gap:13px;width:100%;text-align:left;background:#FAF8F4;padding:18px 20px;border-radius:18px;">
            {lis}
          </div>
        </div>"""

    body = f"""
    <div class="canvas">
      <div class="topbar">
        <img src="{logo}" style="height:40px;width:auto;">
        <div style="display:flex;align-items:center;gap:12px;">
          <span class="pill" style="background:#FFFFFF;color:{post['accent']};border:1.5px solid {post['accent']}33;">{post['badge']}</span>
          {veg_mark(28)}
        </div>
      </div>

      <div style="text-align:center;margin:10px 0 6px 0;">
        <div class="h1" style="font-size:52px;line-height:1.02;">{h1_html}</div>
        <p style="font-size:19px;color:#47564E;margin-top:8px;font-weight:500;">{post['sub']}</p>
      </div>

      <div style="display:grid;grid-template-columns:1fr 1fr;gap:22px;flex:1;align-items:stretch;margin:12px 0;">
        {card_col(lp, post['left_points'], l_jar)}
        {card_col(rp, post['right_points'], r_jar)}
      </div>

      <div class="footer">
        <div class="cta-pill" style="background:{post['accent']};">{post['cta']}</div>
        <span style="font-family:'Outfit',sans-serif;font-weight:700;font-size:16px;color:#30705f;">100% PLANT BASED • NO ARTIFICIAL COLOUR</span>
      </div>
    </div>"""
    return base_page(body, "background:linear-gradient(155deg,#FAF8F3 0%,#EFE8DA 100%);")


def render_mkt_trio(post: dict) -> str:
    logo = file_uri(CUTOUTS_DIR / "logo_green.png")
    h1_html = ""
    for i, line in enumerate(post["h1"]):
        col = post["accent"] if i == post["accent_line"] else "#16211B"
        h1_html += f'<span style="color:{col};margin-right:12px;">{line}</span>'

    cols_html = ""
    for slug, (title, desc) in zip(post["products"], post["cards"]):
        prod = PRODUCTS[slug]
        jar = file_uri(CUTOUTS_DIR / prod["cutout"])
        cols_html += f"""
        <div style="background:#FFFFFF;border-radius:24px;padding:22px 16px 24px 16px;border:2px solid {prod['accent']}2B;
                    box-shadow:0 14px 30px rgba(20,30,25,0.08);display:flex;flex-direction:column;align-items:center;
                    justify-content:space-between;text-align:center;min-width:0;overflow:hidden;">
          <span class="pill" style="background:{prod['accent_soft']};color:{prod['accent']};font-size:13px;padding:5px 14px;">{prod['weight']} JAR</span>
          <img src="{jar}" style="width:100%;max-width:255px;height:260px;object-fit:contain;margin:14px 0;filter:drop-shadow(0 14px 18px rgba(15,20,18,0.18));">
          <div>
            <div style="font-family:'Outfit',sans-serif;font-weight:900;font-size:21px;color:{prod['accent']};">{title}</div>
            <div style="font-size:15.5px;line-height:1.38;color:#42524A;margin-top:6px;font-weight:500;">{desc}</div>
          </div>
        </div>"""

    body = f"""
    <div class="canvas">
      <div class="topbar">
        <img src="{logo}" style="height:40px;width:auto;">
        <div style="display:flex;align-items:center;gap:12px;">
          <span class="pill" style="background:{post['accent']}18;color:{post['accent']};border:1.5px solid {post['accent']}33;">{post['badge']}</span>
          {veg_mark(28)}
        </div>
      </div>

      <div style="text-align:center;margin:14px 0 6px 0;">
        <div class="h1" style="font-size:56px;line-height:1.0;">{h1_html}</div>
        <p style="font-size:19.5px;color:#47564E;margin-top:10px;font-weight:500;">{post['sub']}</p>
      </div>

      <div style="display:grid;grid-template-columns:repeat(3, minmax(0, 1fr));gap:18px;align-items:stretch;margin:18px 0;">
        {cols_html}
      </div>

      <div class="footer">
        <div class="cta-pill" style="background:{post['accent']};">{post['cta']}</div>
        <span style="font-family:'Outfit',sans-serif;font-weight:700;font-size:17px;color:#30705f;">superfoodsco.in</span>
      </div>
    </div>"""
    return base_page(body, "background:linear-gradient(155deg,#FAF8F3 0%,#EFE8DA 100%);")


def render_recipe_photo(post: dict) -> str:
    p = PRODUCTS[post["product"]]
    logo = file_uri(CUTOUTS_DIR / "logo_green.png")
    jar = file_uri(CUTOUTS_DIR / p["cutout"])
    photo = file_uri(RECIPES_DIR / post["photo"])

    lines_html = ""
    for i, line in enumerate(post["h1"]):
        col = p["accent"] if i == post["accent_line"] else "#16211B"
        lines_html += f'<div style="color:{col};">{line}</div>'

    steps_html = ""
    for idx, step in enumerate(post["steps"], 1):
        steps_html += f"""
        <div style="font-size:16px;line-height:1.35;color:#1D2A23;font-weight:600;">
          <span style="font-family:'Outfit',sans-serif;font-weight:900;color:{p['accent']};margin-right:6px;">0{idx} /</span>{step}
        </div>"""

    body = f"""
    <div class="canvas" style="background:none;">
      <img src="{photo}" style="position:absolute;inset:0;width:1080px;height:1080px;object-fit:cover;z-index:0;">
      <!-- Soft warm scrim on left for effortless typography contrast -->
      <div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(248,244,236,0.92) 0%,rgba(248,244,236,0.72) 44%,rgba(248,244,236,0.05) 70%);z-index:1;"></div>

      <div class="topbar">
        <img src="{logo}" style="height:40px;width:auto;">
        <div style="background:rgba(255,255,255,0.92);padding:8px 14px;border-radius:16px;display:flex;align-items:center;gap:10px;
                    box-shadow:0 8px 20px rgba(0,0,0,0.12);">
          <img src="{jar}" style="height:56px;width:auto;object-fit:contain;">
          <div style="font-family:'Outfit',sans-serif;font-weight:800;font-size:14px;color:#16211B;line-height:1.15;">
            MADE WITH<br><span style="color:{p['accent']};">{p['short'].upper()}</span>
          </div>
        </div>
      </div>

      <div style="position:relative;z-index:3;max-width:485px;display:flex;flex-direction:column;gap:16px;margin-top:8px;">
        <div>
          <span class="pill" style="background:#FFFFFF;color:{p['accent']};border:1.5px solid {p['accent']}44;">{post['badge']}</span>
        </div>
        <div class="h1" style="font-size:64px;">{lines_html}</div>
        <p style="font-size:19.5px;line-height:1.38;color:#2E3B34;font-weight:600;">{post['sub']}</p>
      </div>

      <div style="position:relative;z-index:3;display:flex;flex-direction:column;gap:18px;">
        <div style="max-width:450px;background:rgba(255,255,255,0.92);backdrop-filter:blur(8px);
                    border-top:4px solid {p['accent']};border-radius:18px;padding:18px 22px;
                    box-shadow:0 16px 34px rgba(18,28,22,0.12);display:flex;flex-direction:column;gap:9px;">
          <div style="font-family:'Outfit',sans-serif;font-weight:800;font-size:14px;letter-spacing:0.08em;color:{p['accent']};">{post['card_title']}</div>
          {steps_html}
        </div>

        <div class="footer" style="justify-content:flex-start;gap:18px;">
          <div class="cta-pill" style="background:linear-gradient(135deg,#30705f 0%,{p['accent']} 100%);">SUPERFOODSCO.IN</div>
          <span style="font-family:'Outfit',sans-serif;font-weight:800;font-size:16px;color:#16211B;letter-spacing:0.05em;">{post['cta_action']}</span>
        </div>
      </div>
    </div>"""
    return base_page(body, "background:#F5EFE4;")


def render_recipe_studio(post: dict) -> str:
    p = PRODUCTS[post["product"]]
    logo = file_uri(CUTOUTS_DIR / "logo_green.png")
    jar = file_uri(CUTOUTS_DIR / p["cutout"])
    vessel = render_vessel_svg(post["vessel"], post["liquid_bottom"], post["liquid_top"], p["accent"])

    lines_html = ""
    for i, line in enumerate(post["h1"]):
        col = p["accent"] if i == post["accent_line"] else "#16211B"
        lines_html += f'<div style="color:{col};">{line}</div>'

    steps_html = ""
    for idx, step in enumerate(post["steps"], 1):
        steps_html += f"""
        <div style="font-size:15.8px;line-height:1.34;color:#1D2A23;font-weight:600;">
          <span style="font-family:'Outfit',sans-serif;font-weight:900;color:{p['accent']};margin-right:6px;">0{idx} /</span>{step}
        </div>"""

    body = f"""
    <div class="canvas">
      <!-- Sunlit diagonal light beam & powder glow -->
      <div style="position:absolute;right:-80px;top:-80px;width:620px;height:620px;border-radius:50%;
                  background:radial-gradient(circle,{p['accent']}1E 0%,transparent 70%);pointer-events:none;"></div>

      <div class="topbar">
        <img src="{logo}" style="height:40px;width:auto;">
        <div style="display:flex;align-items:center;gap:12px;">
          <span class="pill" style="background:#FFFFFF;color:{p['accent']};border:1.5px solid {p['accent']}44;">{post['badge']}</span>
          {veg_mark(28)}
        </div>
      </div>

      <div style="display:grid;grid-template-columns:1.05fr 0.95fr;gap:22px;align-items:center;flex:1;margin:8px 0;">
        <div style="display:flex;flex-direction:column;gap:18px;z-index:3;">
          <div class="h1" style="font-size:66px;">{lines_html}</div>
          <p style="font-size:20.5px;line-height:1.38;color:#3E4D45;font-weight:500;">{post['sub']}</p>

          <div style="background:rgba(255,255,255,0.95);border-top:4px solid {p['accent']};border-radius:22px;
                      padding:22px 24px;box-shadow:0 16px 36px rgba(20,32,24,0.09);display:flex;flex-direction:column;gap:11px;margin-top:6px;">
            <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:2px;">
              <span style="font-family:'Outfit',sans-serif;font-weight:800;font-size:15px;letter-spacing:0.08em;color:{p['accent']};">{post['card_title']}</span>
              <span style="font-family:'Outfit',sans-serif;font-weight:700;font-size:13.5px;color:#5A6B62;">{post['meta']}</span>
            </div>
            {steps_html}
          </div>
        </div>

        <div style="position:relative;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:690px;">
          <!-- Travertine surface base -->
          <div style="position:absolute;bottom:48px;width:440px;height:185px;border-radius:28px;
                      background:linear-gradient(180deg,#EAE2D3 0%,#D8CEBC 100%);
                      box-shadow:0 24px 44px rgba(30,24,18,0.14);border-top:2px solid #FAF7F0;"></div>
          <!-- Illustrated drink/bowl -->
          <div style="position:relative;z-index:2;margin-bottom:108px;margin-right:105px;transform:scale(1.08);filter:drop-shadow(0 18px 26px rgba(20,25,22,0.17));">
            {vessel}
          </div>
          <!-- Real SuperfoodsCo Product Jar next to drink/bowl -->
          <img src="{jar}" style="position:absolute;right:-6px;bottom:92px;width:270px;height:270px;object-fit:contain;z-index:3;
                                  filter:drop-shadow(0 18px 24px rgba(15,20,18,0.24));">
        </div>
      </div>

      <div class="footer">
        <div style="display:flex;align-items:center;gap:16px;">
          <div class="cta-pill" style="background:linear-gradient(135deg,#30705f 0%,{p['accent']} 100%);">SUPERFOODSCO.IN</div>
          <span style="font-family:'Outfit',sans-serif;font-weight:700;font-size:16px;color:#30705f;">MAKE IT WITH {p['short'].upper()}</span>
        </div>
        <span style="font-family:'Outfit',sans-serif;font-weight:800;font-size:16px;color:#16211B;">SAVE RECIPE</span>
      </div>
    </div>"""
    return base_page(body, "background:linear-gradient(150deg,#FBF9F4 0%,#EFE8DA 100%);")


RENDERERS = {
    "awareness_light": render_awareness_light,
    "awareness_dark": render_awareness_dark,
    "awareness_rainbow": render_awareness_rainbow,
    "mkt_bundle": render_mkt_bundle,
    "mkt_pillars": render_mkt_pillars,
    "mkt_duo": render_mkt_duo,
    "mkt_trio": render_mkt_trio,
    "recipe_photo": render_recipe_photo,
    "recipe_studio": render_recipe_studio,
}


def render_one(post: dict) -> str:
    num = post["num"]
    slug = post["slug"]
    html = RENDERERS[post["template"]](post)

    html_file = TMP_HTML_DIR / f"{num:02d}_{slug}.html"
    png_file = TMP_HTML_DIR / f"{num:02d}_{slug}.png"
    jpg_file = OUT_DIR / f"SuperfoodsCo_Post_{num:02d}_{slug}.jpg"

    html_file.write_text(html, encoding="utf-8")

    with tempfile.TemporaryDirectory() as profile_dir:
        cmd = [
            EDGE_EXE,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--user-data-dir={profile_dir}",
            "--window-size=1080,1080",
            "--force-device-scale-factor=1",
            f"--screenshot={png_file}",
            file_uri(html_file),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    with Image.open(png_file) as im:
        rgb = im.convert("RGB")
        if rgb.size != (1080, 1080):
            rgb = rgb.resize((1080, 1080), Image.Resampling.LANCZOS)
        rgb.save(jpg_file, format="JPEG", quality=94, optimize=True, progressive=False)

    return jpg_file.name


def write_captions_and_queue() -> None:
    lines = [
        "# SuperfoodsCo — 50 Instagram Posts (Captions, Alt Text & Hashtags)",
        "",
        "Breakdown: **20 Health Awareness** (01–20) | **15 Marketing** (21–35) | **15 Recipes** (36–50)",
        "",
    ]
    queue = []
    for post in ALL_POSTS:
        num = post["num"]
        fname = f"SuperfoodsCo_Post_{num:02d}_{post['slug']}.jpg"
        cat = "Health Awareness" if num <= 20 else ("Marketing" if num <= 35 else "Recipe")
        full_caption = f"{post['caption']}\n\n{post['hashtags']}"
        alt_text = f"SuperfoodsCo {cat} post: {' '.join(post['h1']).title()} — {post['sub']}"

        lines.extend([
            f"## {num:02d}. [{cat}] {' '.join(post['h1']).title()}",
            f"- **File:** `{fname}`",
            f"- **Caption:** {post['caption'].replace(chr(10), ' ')}",
            f"- **Hashtags:** `{post['hashtags']}`",
            "",
        ])
        queue.append({
            "id": f"post_{num:02d}",
            "category": cat,
            "image": f"superfoods posts/{fname}",
            "caption": full_caption,
            "alt_text": alt_text,
            "status": "pending",
            "scheduled_for": "",
        })

    (OUT_DIR / "captions_and_hashtags.md").write_text("\n".join(lines), encoding="utf-8")
    (OUT_DIR / "queue.json").write_text(json.dumps(queue, indent=2, ensure_ascii=False), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample", action="store_true", help="Render 8 representative sample posts only.")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    TMP_HTML_DIR.mkdir(parents=True, exist_ok=True)

    targets = ALL_POSTS
    if args.sample:
        sample_nums = {1, 2, 20, 21, 26, 36, 39, 40, 42}
        targets = [p for p in ALL_POSTS if p["num"] in sample_nums]

    print(f"Rendering {len(targets)} posts into {OUT_DIR} ...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        for name in pool.map(render_one, targets):
            print(f"[OK] {name}")

    if not args.sample:
        write_captions_and_queue()
        print("Saved captions_and_hashtags.md and queue.json")


if __name__ == "__main__":
    main()
