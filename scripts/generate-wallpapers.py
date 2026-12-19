#!/usr/bin/env python3
"""Generate all 25 native 2880x1800 (16:10) ornate heraldic WebP wallpapers for
"Game of Thrones — Ice & Fire Edition" (`game-of-thrones`) Omarchy 4.6+ theme.

Architecture:
  - Strict aspect-ratio containment: zero cropping, stretching, or distortion of
    any curated artwork (landscape 16:9 / 16:10 / 4:3 / concept art and portrait
    tapestries all preserve exact native proportions).
  - Deep blood-crimson & charcoal grunge textured stone backdrop (#160d0e with
    rich crimson #3a1216 / #52181e vignette and layered stone-grain texture),
    settling smoothly to 100% pure #160d0e along the outer 36px perimeter for
    seamless multi-monitor edge extension via scripts/adapt-wallpapers.sh.
  - Ornate forged-iron/steel (#7e7378 / #4a4245 / #d4d8e0) & antique Crown Gold
    (#d9a441 / #f0be59) double-beveled heraldic borders with sculpted SVG Bézier
    filigree corner flourishes around both the outer gallery plate and inner
    artwork window (rendered via rsvg-convert at full 2880x1800 resolution).
  - Clean side rails: subtle vertical "GAME OF THRONES // ICE & FIRE" on the
    left rail, plate number + Great House color pips (Glacial Blue #6ca8e6,
    Weathered Steel #d4d8e0, Crown Gold #d9a441, Dragonfire Crimson #c93b3b)
    on the right rail, and refined serif plate titling in the bottom gallery mat.
  - Output: crisp WebP (-quality 82, stripped EXIF/ICC metadata) plus README
    preview thumbnails and hero banner in assets/.

Usage:
  uv run --with pillow --with numpy python3 scripts/generate-wallpapers.py \
      --source-dir "$HOME/Pictures/GOT" \
      --output-dir backgrounds \
      --assets-dir assets
"""

from __future__ import annotations

import argparse
import concurrent.futures
import io
import math
import subprocess
import xml.sax.saxutils as sax
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WIDTH = 2880
HEIGHT = 1800
WEBP_QUALITY = 82

# Game of Thrones — Ice & Fire Edition Palette
BG_CHARCOAL = (22, 13, 14)          # #160d0e Deep Blood-Crimson Charcoal
CRIMSON_DARK = (58, 18, 22)         # #3a1216 Deep Blood-Crimson Vignette
CRIMSON_RICH = (82, 24, 30)         # #52181e Rich Crimson Hearth Glow
OBSIDIAN = (14, 9, 10)              # #0e090a Obsidian Dragonglass
ASH_STEEL = (45, 34, 36)            # #2d2224 Forged Ash-Steel
FORGED_DARK = (74, 66, 69)          # #4a4245 Forged Iron Shadow
CASTLE_STONE = (126, 115, 120)      # #7e7378 Castle Stone / Forged Steel
WEATHERED_STEEL = (212, 216, 224)   # #d4d8e0 Weathered Steel
NORTH_FROST = (242, 244, 248)       # #f2f4f8 North Frost
CROWN_GOLD = (217, 164, 65)         # #d9a441 Crown Gold
BRIGHT_GOLD = (240, 190, 89)        # #f0be59 Bright Crown Gold
GLACIAL_BLUE = (108, 168, 230)      # #6ca8e6 Glacial Wall Blue
DRAGONFIRE_RED = (201, 59, 59)      # #c93b3b Dragonfire Crimson
ICE_CYAN = (110, 196, 214)          # #6ec4d6 Ice Cyan

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}


@dataclass(frozen=True)
class CuratedSpec:
    match_prefix: str
    slug: str
    title: str
    subtitle: str


# Curated ordering: Hero "Song of Ice & Fire" first, followed by Great Houses,
# Iron Throne, Dragons, North / Night King, and vertical heraldic tapestries.
CURATED_CATALOG: list[CuratedSpec] = [
    CuratedSpec("126283-", "song-of-ice-and-fire", "A Song of Ice and Fire", "FIELD OF FIRE  •  ICE & EMBER REFLECTION"),
    CuratedSpec("dragon-game-of-thrones-black-background-", "iron-throne-dragon-awakens", "The Iron Throne Awakens", "VALYRIAN STEEL  •  DRAGONFIRE EYES"),
    CuratedSpec("14967-", "great-houses-of-westeros", "Great Houses of Westeros", "SEVEN KINGDOMS  •  HERALDIC BANNERS"),
    CuratedSpec("126428-", "king-in-the-north", "The King in the North", "IRON THRONE  •  HOUSE STARK"),
    CuratedSpec("125603-", "queen-of-dragons-throne", "Breaker of Chains", "IRON THRONE  •  HOUSE TARGARYEN"),
    CuratedSpec("daenerys-targaryen-emilia-clarke-", "mother-of-dragons-wings", "Wings of the Dragon", "KING'S LANDING  •  FIRE AND BLOOD"),
    CuratedSpec("14971-", "night-king-blue-flame", "Blue Flame of the North", "BEYOND THE WALL  •  VISERION"),
    CuratedSpec("126268-", "ice-and-valyrian-steel", "The Long Night", "NIGHT KING  •  WATCHER ON THE WALL"),
    CuratedSpec("wp3978139-", "drogon-field-of-fire", "Drogon Unleashed", "DRACARYS  •  THE LOOT TRAIN"),
    CuratedSpec("night-king-dragon-game-of-thrones-concept-art-", "ice-dragon-flight", "Flight Over the Frostfangs", "CONCEPT ART  •  ICE DRAGON"),
    CuratedSpec("261202-", "daenerys-and-drogon", "Fire and Blood", "DRAGONSTONE  •  MOTHER OF DRAGONS"),
    CuratedSpec("261280-", "valyria-dragon-mist", "Shadow Over Old Valyria", "THE SMOKING SEA  •  TYRION LANNISTER"),
    CuratedSpec("15040-", "three-eyed-raven-throne", "The Three-Eyed Raven", "BLADES OF THE THRONE  •  OLD GODS"),
    CuratedSpec("14998-", "winter-is-coming-direwolf", "Winter Is Coming", "HOUSE STARK  •  DIREWOLF CREST"),
    CuratedSpec("wp12084715-", "jon-snow-and-ghost", "Bastard of Winterfell", "JON SNOW & GHOST  •  THE NORTH"),
    CuratedSpec("wp2062229-", "winter-has-come-longclaw", "Longclaw of Castle Black", "NIGHT'S WATCH  •  WINTER HAS COME"),
    CuratedSpec("wp2062228-", "gaze-of-the-night-king", "Gaze of the Long Night", "WHITE WALKER  •  GLACIAL BLUE"),
    CuratedSpec("wp2802550-", "shores-of-dragonstone", "Shores of Dragonstone", "BLACKWATER BAY  •  TARGARYEN FLEET"),
    CuratedSpec("wp3978206-", "viserion-storm-of-ice", "Storm Beyond the Wall", "NIGHT KING  •  FROST TEMPEST"),
    CuratedSpec("wp3978127-", "battle-of-the-bastards", "Battle of the Bastards", "WINTERFELL  •  BANNER OF STARK"),
    CuratedSpec("15139-", "rangers-beyond-the-wall", "Rangers Beyond the Wall", "FROSTFANGS  •  DUSK PATROL"),
    CuratedSpec("wp3978142-", "four-great-sigils", "Sigils of the Realm", "LANNISTER  •  BARATHEON  •  TARGARYEN  •  STARK"),
    CuratedSpec("wp3978126-", "stark-winter-banner", "Banner of House Stark", "WINTERFELL  •  WINTER IS COMING"),
    CuratedSpec("126811-", "fellowship-of-the-north", "The Northern Expedition", "VERTICAL TAPESTRY  •  BEYOND THE WALL"),
    CuratedSpec("127002-", "realm-of-ice-and-fire", "Chronicle of Ice & Fire", "VERTICAL TAPESTRY  •  THE GREAT WAR"),
]


@dataclass(frozen=True)
class PlateJob:
    plate_num: int
    total_plates: int
    src_path: Path
    out_filename: str
    preview_filename: str
    title: str
    subtitle: str
    is_portrait: bool = False
    portrait_side: str | None = None  # "left" or "right" alternating for portrait plates


def build_jobs(source_dir: Path) -> list[PlateJob]:
    files = sorted(p for p in source_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS)
    matched: list[tuple[int, Path, str, str, str]] = []
    used: set[Path] = set()

    for idx, spec in enumerate(CURATED_CATALOG):
        for p in files:
            if p not in used and p.name.startswith(spec.match_prefix):
                matched.append((idx, p, spec.slug, spec.title, spec.subtitle))
                used.add(p)
                break

    # Include any extra uncatalogued images cleanly at the end
    extra_idx = len(CURATED_CATALOG)
    for p in files:
        if p not in used:
            slug = "".join(c if c.isalnum() else "-" for c in p.stem.lower()).strip("-")
            matched.append((extra_idx, p, slug[:42], f"Westeros Chronicle {extra_idx + 1}", "GAME OF THRONES  •  ICE & FIRE"))
            extra_idx += 1

    total = len(matched)
    jobs: list[PlateJob] = []
    portrait_counter = 0
    for num, (_, p, slug, title, subtitle) in enumerate(matched, 1):
        with Image.open(p) as im:
            sw, sh = im.size
        is_port = sh > sw
        side: str | None = None
        if is_port:
            side = "left" if (portrait_counter % 2 == 0) else "right"
            portrait_counter += 1
        jobs.append(
            PlateJob(
                plate_num=num,
                total_plates=total,
                src_path=p,
                out_filename=f"{num:02d}-{slug}.webp",
                preview_filename=f"preview-{num:02d}-{slug}.webp",
                title=title,
                subtitle=subtitle,
                is_portrait=is_port,
                portrait_side=side,
            )
        )
    return jobs


def resolve_font_path(candidates: list[str], fallback_pattern: str) -> str:
    for name in candidates:
        try:
            out = subprocess.check_output(
                ["fc-match", "-f", "%{file}\n%{family}", name],
                text=True,
                stderr=subprocess.DEVNULL,
            ).strip().splitlines()
            if len(out) >= 2 and Path(out[0]).is_file():
                base = name.split(":")[0].lower()
                if base in out[1].lower():
                    return out[0]
        except Exception:
            continue
    return subprocess.check_output(
        ["fc-match", "-f", "%{file}", fallback_pattern],
        text=True,
        stderr=subprocess.DEVNULL,
    ).strip()


class FontBank:
    def __init__(self) -> None:
        self.serif_reg = resolve_font_path(
            ["Garamond:style=Regular", "Cinzel:style=Regular", "Georgia:style=Regular", "Liberation Serif:style=Regular"],
            "serif",
        )
        self.serif_bold = resolve_font_path(
            ["Garamond:style=Bold", "Georgia:style=Bold", "Liberation Serif:style=Bold"],
            "serif:bold",
        )
        self.mono_reg = resolve_font_path(
            ["JetBrainsMono Nerd Font:style=Regular", "Adwaita Mono:style=Regular"],
            "monospace",
        )
        self.mono_bold = resolve_font_path(
            ["JetBrainsMono Nerd Font:style=Bold", "Adwaita Mono:style=Bold"],
            "monospace:bold",
        )
        self._cache: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}

    def get(self, kind: str, size: int) -> ImageFont.FreeTypeFont:
        key = (kind, size)
        if key not in self._cache:
            path = getattr(self, kind)
            self._cache[key] = ImageFont.truetype(path, size)
        return self._cache[key]


def build_grunge_crimson_backdrop() -> Image.Image:
    """Create a rich 2880x1800 deep blood-crimson & charcoal stone-grunge backdrop
    (#160d0e base with subtle #3a1216 / #52181e crimson vignette and weathered stone
    grain), fading smoothly to exact #160d0e on the outer 36px border for seamless
    multi-monitor edge extension."""
    rng = np.random.default_rng(20260406)

    # Coordinate grids normalized to [-1, 1]
    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    nx = (xx / (WIDTH - 1)) * 2.0 - 1.0
    ny = (yy / (HEIGHT - 1)) * 2.0 - 1.0

    # Radial hearth crimson glow in center + subtle diagonal ember/frost wash
    r2 = (nx * 0.85) ** 2 + (ny * 1.05) ** 2
    center_glow = np.exp(-r2 * 1.35)

    # Subtle crimson cloud blotches (upscaled multi-octave value noise -> stone grunge)
    def smooth_noise(h_small: int, w_small: int) -> np.ndarray:
        grid = rng.uniform(0.0, 1.0, (h_small, w_small)).astype(np.float32)
        im = Image.fromarray((grid * 255).astype(np.uint8), mode="L")
        im = im.resize((WIDTH, HEIGHT), Image.Resampling.BICUBIC)
        return np.asarray(im, dtype=np.float32) / 255.0

    coarse = smooth_noise(24, 38)
    medium = smooth_noise(96, 152)
    fine = smooth_noise(360, 576)
    grit = rng.normal(0.0, 1.0, (HEIGHT, WIDTH)).astype(np.float32)

    stone = coarse * 0.45 + medium * 0.35 + fine * 0.20
    # Subtle mottled crimson-charcoal variation
    crimson_mask = np.clip((center_glow * 0.72 + (stone - 0.35) * 0.48), 0.0, 1.0)
    rich_mask = np.clip((center_glow * 0.55 * (coarse * 0.8 + 0.2)), 0.0, 1.0)

    # Outer 44px smooth perimeter feather so outer 36px is 100% pure #160d0e
    edge_x = np.minimum(xx, (WIDTH - 1) - xx)
    edge_y = np.minimum(yy, (HEIGHT - 1) - yy)
    edge_dist = np.minimum(edge_x, edge_y)
    inner_mask = np.clip((edge_dist - 36.0) / 88.0, 0.0, 1.0)
    # Smoothstep
    inner_mask = inner_mask * inner_mask * (3.0 - 2.0 * inner_mask)

    base = np.zeros((HEIGHT, WIDTH, 3), dtype=np.float32)
    base[:, :, 0] = BG_CHARCOAL[0]
    base[:, :, 1] = BG_CHARCOAL[1]
    base[:, :, 2] = BG_CHARCOAL[2]

    # Blend deep blood-crimson (#3a1216) and rich crimson (#52181e) hearth texture
    for c in range(3):
        delta1 = (CRIMSON_DARK[c] - BG_CHARCOAL[c]) * crimson_mask * 0.78
        delta2 = (CRIMSON_RICH[c] - BG_CHARCOAL[c]) * rich_mask * 0.48
        # Charcoal stone grain modulation (weathered stone pits & subtle forged streaks)
        stone_delta = (stone - 0.5) * 14.0 + grit * 2.8
        base[:, :, c] = BG_CHARCOAL[c] + (delta1 + delta2 + stone_delta) * inner_mask

    arr = np.clip(np.rint(base), 0, 255).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB").convert("RGBA")


def corner_filigree_group(scale: float = 1.0) -> str:
    """Rich sculpted heraldic corner scrollwork + forged-steel beveled corner shield
    + antique gold filigree acanthus curls (authored in local [0, 170] x [0, 170]
    space, mirrored into all 4 corners)."""
    return f"""
    <g transform="scale({scale})">
      <!-- Forged iron dark backing bracket -->
      <path d="M 0,0 L 118,0 L 106,12 L 12,12 L 12,106 L 0,118 Z"
            fill="url(#forgedSteel)" stroke="#0e090a" stroke-width="1.6"/>
      <!-- Beveled steel inner highlight -->
      <path d="M 4,4 L 110,4 L 102,10 L 10,10 L 10,102 L 4,110 Z"
            fill="none" stroke="#d4d8e0" stroke-opacity="0.48" stroke-width="1.2"/>
      <!-- Antique gold corner spearhead & shield plate -->
      <path d="M 0,0 L 42,0 L 28,14 L 14,14 L 14,28 L 0,42 Z"
            fill="url(#antiqueGold)" stroke="#2d2224" stroke-width="1.2"/>
      <polygon points="18,18 32,24 24,32" fill="url(#goldBright)" stroke="#160d0e" stroke-width="0.9"/>
      <circle cx="11" cy="11" r="3.4" fill="#f0be59" stroke="#160d0e" stroke-width="1.0"/>
      <!-- Ornate horizontal gold acanthus filigree scroll -->
      <path d="M 38,14 C 54,4 74,4 88,16 C 98,24 94,36 82,36 C 72,36 68,26 76,22 C 81,19 86,23 84,28"
            fill="none" stroke="url(#antiqueGold)" stroke-width="3.2" stroke-linecap="round"/>
      <path d="M 96,12 C 114,4 134,6 148,16 C 156,22 152,31 143,29 C 136,28 136,20 142,19"
            fill="none" stroke="url(#goldBright)" stroke-width="2.2" stroke-linecap="round"/>
      <path d="M 46,24 C 66,24 88,28 118,22 C 134,19 152,14 166,14"
            fill="none" stroke="#7e7378" stroke-width="1.5" stroke-opacity="0.85" stroke-linecap="round"/>
      <!-- Ornate vertical gold acanthus filigree scroll -->
      <path d="M 14,38 C 4,54 4,74 16,88 C 24,98 36,94 36,82 C 36,72 26,68 22,76 C 19,81 23,86 28,84"
            fill="none" stroke="url(#antiqueGold)" stroke-width="3.2" stroke-linecap="round"/>
      <path d="M 12,96 C 4,114 6,134 16,148 C 22,156 31,152 29,143 C 28,136 20,136 19,142"
            fill="none" stroke="url(#goldBright)" stroke-width="2.2" stroke-linecap="round"/>
      <path d="M 24,46 C 24,66 28,88 22,118 C 19,134 14,152 14,166"
            fill="none" stroke="#7e7378" stroke-width="1.5" stroke-opacity="0.85" stroke-linecap="round"/>
      <!-- Inner diagonal heraldic fleur-de-lis / sword-tip flourish -->
      <path d="M 26,26 C 42,26 52,34 58,44 C 48,46 38,44 32,38 C 28,34 26,30 26,26 Z"
            fill="url(#antiqueGold)" fill-opacity="0.85" stroke="#160d0e" stroke-width="0.9"/>
      <path d="M 26,26 C 26,42 34,52 44,58 C 46,48 44,38 38,32 C 34,28 30,26 26,26 Z"
            fill="url(#antiqueGold)" fill-opacity="0.85" stroke="#160d0e" stroke-width="0.9"/>
      <path d="M 30,30 L 56,56" stroke="#f0be59" stroke-width="1.8" stroke-linecap="round"/>
      <polygon points="56,56 49,53 53,49" fill="#f0be59"/>
      <!-- Steel rivets -->
      <circle cx="58" cy="7" r="2.2" fill="#d4d8e0" stroke="#160d0e" stroke-width="0.8"/>
      <circle cx="94" cy="7" r="2.2" fill="#d4d8e0" stroke="#160d0e" stroke-width="0.8"/>
      <circle cx="7" cy="58" r="2.2" fill="#d4d8e0" stroke="#160d0e" stroke-width="0.8"/>
      <circle cx="7" cy="94" r="2.2" fill="#d4d8e0" stroke="#160d0e" stroke-width="0.8"/>
    </g>
    """


def top_bottom_medallion(cx: float, cy: float, flip_y: bool = False) -> str:
    """Centered heraldic forged-steel & gold astrolabe diamond medallion."""
    sy = -1 if flip_y else 1
    return f"""
    <g transform="translate({cx:.1f},{cy:.1f}) scale(1,{sy})">
      <!-- Flanking scrollwork arms -->
      <path d="M -185,0 C -140,0 -115,-12 -84,-12 C -58,-12 -46,-2 -32,0"
            fill="none" stroke="url(#antiqueGold)" stroke-width="2.4" stroke-linecap="round"/>
      <path d="M 185,0 C 140,0 115,-12 84,-12 C 58,-12 46,-2 32,0"
            fill="none" stroke="url(#antiqueGold)" stroke-width="2.4" stroke-linecap="round"/>
      <path d="M -135,2 C -112,11 -84,12 -64,4 C -54,0 -62,-7 -70,-4"
            fill="none" stroke="#7e7378" stroke-width="1.6" stroke-linecap="round"/>
      <path d="M 135,2 C 112,11 84,12 64,4 C 54,0 62,-7 70,-4"
            fill="none" stroke="#7e7378" stroke-width="1.6" stroke-linecap="round"/>
      <!-- Forged steel heraldic lozenge & gold inner diamond -->
      <polygon points="0,-16 32,0 0,16 -32,0" fill="#0e090a" stroke="url(#forgedSteel)" stroke-width="2.6"/>
      <polygon points="0,-11 22,0 0,11 -22,0" fill="#160d0e" stroke="url(#antiqueGold)" stroke-width="1.8"/>
      <polygon points="0,-5.5 10,0 0,5.5 -10,0" fill="url(#goldBright)"/>
      <circle cx="-46" cy="0" r="2.8" fill="#d9a441"/>
      <circle cx="46" cy="0" r="2.8" fill="#d9a441"/>
    </g>
    """


def render_ornate_frame_svg(
    art_x: int,
    art_y: int,
    art_w: int,
    art_h: int,
    plate_num: int,
    total_plates: int,
    is_portrait: bool,
    portrait_side: str | None = None,
    text_cx: float | None = None,
) -> Image.Image:
    """Render full 2880x1800 transparent RGBA ornate forged-steel & antique-gold
    heraldic framing overlay via rsvg-convert."""
    # Outer gallery frame perimeter (leaves 54px deep crimson-charcoal margin)
    ox0, oy0, ox1, oy1 = 56, 52, WIDTH - 56, HEIGHT - 52
    ow = ox1 - ox0
    oh = oy1 - oy0

    # Inner double-beveled frame tightly hugging the artwork
    pad = 14
    fx0, fy0 = art_x - pad, art_y - pad
    fx1, fy1 = art_x + art_w + pad, art_y + art_h + pad
    fw, fh = fx1 - fx0, fy1 - fy0

    # Portrait open-side faded astrolabe medallion + editorial hairline rule & house pips
    portrait_wings = ""
    if is_portrait and text_cx is not None:
        cy = HEIGHT / 2.0
        arc_left = "#6ca8e6"
        arc_right = "#c93b3b"
        portrait_wings = f"""
        <!-- Subtle faded astrolabe ring behind open-side editorial title block -->
        <g opacity="0.22">
          <circle cx="{text_cx:.1f}" cy="{cy:.1f}" r="310" fill="none" stroke="#d9a441" stroke-width="1.6"/>
          <circle cx="{text_cx:.1f}" cy="{cy:.1f}" r="286" fill="none" stroke="#7e7378" stroke-width="1.3" stroke-dasharray="7 9"/>
          <circle cx="{text_cx:.1f}" cy="{cy:.1f}" r="228" fill="none" stroke="#d9a441" stroke-opacity="0.72" stroke-width="1.2"/>
          <circle cx="{text_cx:.1f}" cy="{cy:.1f}" r="142" fill="none" stroke="#7e7378" stroke-opacity="0.55" stroke-width="1.1" stroke-dasharray="4 7"/>
          <!-- Opposing Ice & Fire outer astrolabe arcs -->
          <path d="M {text_cx - 332:.1f},{cy - 110:.1f} A 350,350 0 0,0 {text_cx - 332:.1f},{cy + 110:.1f}"
                fill="none" stroke="{arc_left}" stroke-width="2.2" stroke-linecap="round"/>
          <path d="M {text_cx + 332:.1f},{cy - 110:.1f} A 350,350 0 0,1 {text_cx + 332:.1f},{cy + 110:.1f}"
                fill="none" stroke="{arc_right}" stroke-width="2.2" stroke-linecap="round"/>
          <!-- Cardinal astrolabe axes -->
          <line x1="{text_cx:.1f}" y1="{cy - 365:.1f}" x2="{text_cx:.1f}" y2="{cy - 228:.1f}" stroke="#d9a441" stroke-width="1.3"/>
          <line x1="{text_cx:.1f}" y1="{cy + 228:.1f}" x2="{text_cx:.1f}" y2="{cy + 365:.1f}" stroke="#d9a441" stroke-width="1.3"/>
          <line x1="{text_cx - 385:.1f}" y1="{cy:.1f}" x2="{text_cx - 260:.1f}" y2="{cy:.1f}" stroke="#7e7378" stroke-width="1.2"/>
          <line x1="{text_cx + 260:.1f}" y1="{cy:.1f}" x2="{text_cx + 385:.1f}" y2="{cy:.1f}" stroke="#7e7378" stroke-width="1.2"/>
          <polygon points="{text_cx:.1f},{cy - 375:.1f} {text_cx + 6:.1f},{cy - 365:.1f} {text_cx:.1f},{cy - 355:.1f} {text_cx - 6:.1f},{cy - 365:.1f}"
                   fill="#d9a441"/>
          <polygon points="{text_cx:.1f},{cy + 355:.1f} {text_cx + 6:.1f},{cy + 365:.1f} {text_cx:.1f},{cy + 375:.1f} {text_cx - 6:.1f},{cy + 365:.1f}"
                   fill="#d9a441"/>
        </g>

        <!-- Antique-gold & Ice-to-Fire editorial divider rule centered in open side -->
        <g>
          <rect x="{text_cx - 330:.1f}" y="{cy + 20:.1f}" width="660" height="2.2" fill="url(#iceFireBar)"/>
          <line x1="{text_cx - 210:.1f}" y1="{cy + 27:.1f}" x2="{text_cx - 26:.1f}" y2="{cy + 27:.1f}" stroke="#d9a441" stroke-opacity="0.45" stroke-width="1.0"/>
          <line x1="{text_cx + 26:.1f}" y1="{cy + 27:.1f}" x2="{text_cx + 210:.1f}" y2="{cy + 27:.1f}" stroke="#d9a441" stroke-opacity="0.45" stroke-width="1.0"/>
          <polygon points="{text_cx:.1f},{cy + 12:.1f} {text_cx + 12:.1f},{cy + 21:.1f} {text_cx:.1f},{cy + 30:.1f} {text_cx - 12:.1f},{cy + 21:.1f}"
                   fill="#0e090a" stroke="#d9a441" stroke-width="1.8"/>
          <polygon points="{text_cx:.1f},{cy + 16:.1f} {text_cx + 5.5:.1f},{cy + 21:.1f} {text_cx:.1f},{cy + 26:.1f} {text_cx - 5.5:.1f},{cy + 21:.1f}"
                   fill="#f0be59"/>
          <!-- Subtle horizontal Great House color pips below subtitle -->
          <line x1="{text_cx - 120:.1f}" y1="{cy + 122:.1f}" x2="{text_cx - 46:.1f}" y2="{cy + 122:.1f}" stroke="#7e7378" stroke-opacity="0.55" stroke-width="1.2"/>
          <line x1="{text_cx + 46:.1f}" y1="{cy + 122:.1f}" x2="{text_cx + 120:.1f}" y2="{cy + 122:.1f}" stroke="#7e7378" stroke-opacity="0.55" stroke-width="1.2"/>
          <rect x="{text_cx - 33:.1f}" y="{cy + 117:.1f}" width="10" height="10" rx="1.5" fill="#6ca8e6" stroke="#0e090a" stroke-width="1.2"/>
          <rect x="{text_cx - 14:.1f}" y="{cy + 117:.1f}" width="10" height="10" rx="1.5" fill="#d4d8e0" stroke="#0e090a" stroke-width="1.2"/>
          <rect x="{text_cx + 5:.1f}"  y="{cy + 117:.1f}" width="10" height="10" rx="1.5" fill="#d9a441" stroke="#0e090a" stroke-width="1.2"/>
          <rect x="{text_cx + 24:.1f}" y="{cy + 117:.1f}" width="10" height="10" rx="1.5" fill="#c93b3b" stroke="#0e090a" stroke-width="1.2"/>
        </g>
        """

    bottom_divider_svg = ""
    if not is_portrait:
        bottom_divider_svg = f"""
  <!-- Subtle Ice-to-Fire divider line above bottom title plaque -->
  <rect x="{WIDTH // 2 - 420}" y="{fy1 + 36}" width="840" height="2" fill="url(#iceFireBar)"/>
  <polygon points="{WIDTH // 2},{fy1 + 31} {WIDTH // 2 + 8},{fy1 + 37} {WIDTH // 2},{fy1 + 43} {WIDTH // 2 - 8},{fy1 + 37}"
           fill="#0e090a" stroke="#d9a441" stroke-width="1.5"/>
        """

    outer_corner = corner_filigree_group(scale=1.0)
    inner_corner = corner_filigree_group(scale=0.62)

    svg = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">
  <defs>
    <linearGradient id="forgedSteel" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#9a9096"/>
      <stop offset="30%" stop-color="#6b6166"/>
      <stop offset="65%" stop-color="#4a4245"/>
      <stop offset="100%" stop-color="#7e7378"/>
    </linearGradient>
    <linearGradient id="steelBevelH" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#4a4245"/>
      <stop offset="20%" stop-color="#7e7378"/>
      <stop offset="50%" stop-color="#a8a0a5"/>
      <stop offset="80%" stop-color="#7e7378"/>
      <stop offset="100%" stop-color="#4a4245"/>
    </linearGradient>
    <linearGradient id="antiqueGold" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#f0be59"/>
      <stop offset="42%" stop-color="#d9a441"/>
      <stop offset="78%" stop-color="#9e7226"/>
      <stop offset="100%" stop-color="#d9a441"/>
    </linearGradient>
    <linearGradient id="goldBright" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fae098"/>
      <stop offset="50%" stop-color="#f0be59"/>
      <stop offset="100%" stop-color="#c48f32"/>
    </linearGradient>
    <linearGradient id="iceFireBar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#6ca8e6" stop-opacity="0.10"/>
      <stop offset="28%" stop-color="#6ca8e6" stop-opacity="0.82"/>
      <stop offset="50%" stop-color="#d9a441" stop-opacity="0.95"/>
      <stop offset="72%" stop-color="#c93b3b" stop-opacity="0.82"/>
      <stop offset="100%" stop-color="#c93b3b" stop-opacity="0.10"/>
    </linearGradient>
  </defs>

  {portrait_wings}

  <!-- OUTER ORNATE HERALDIC GALLERY BORDER (Double-Beveled Forged Iron/Steel + Antique Gold) -->
  <!-- Outer dark forged-iron base channel -->
  <rect x="{ox0}" y="{oy0}" width="{ow}" height="{oh}" fill="none" stroke="#0e090a" stroke-width="14"/>
  <!-- Outer forged steel beveled rim -->
  <rect x="{ox0}" y="{oy0}" width="{ow}" height="{oh}" fill="none" stroke="url(#forgedSteel)" stroke-width="7"/>
  <!-- Specular steel bevel lip -->
  <rect x="{ox0 + 3}" y="{oy0 + 3}" width="{ow - 6}" height="{oh - 6}" fill="none" stroke="#d4d8e0" stroke-opacity="0.32" stroke-width="1.4"/>
  <!-- Recessed dark obsidian channel -->
  <rect x="{ox0 + 11}" y="{oy0 + 11}" width="{ow - 22}" height="{oh - 22}" fill="none" stroke="#0e090a" stroke-width="6"/>
  <!-- Inner antique Crown Gold double molding -->
  <rect x="{ox0 + 16}" y="{oy0 + 16}" width="{ow - 32}" height="{oh - 32}" fill="none" stroke="url(#antiqueGold)" stroke-width="3.0"/>
  <rect x="{ox0 + 23}" y="{oy0 + 23}" width="{ow - 46}" height="{oh - 46}" fill="none" stroke="#4a4245" stroke-width="1.6"/>

  <!-- Outer 4 Ornate Filigree Corners -->
  <g transform="translate({ox0 - 2},{oy0 - 2})">{outer_corner}</g>
  <g transform="translate({ox1 + 2},{oy0 - 2}) scale(-1,1)">{outer_corner}</g>
  <g transform="translate({ox0 - 2},{oy1 + 2}) scale(1,-1)">{outer_corner}</g>
  <g transform="translate({ox1 + 2},{oy1 + 2}) scale(-1,-1)">{outer_corner}</g>

  <!-- Outer Top & Bottom Heraldic Center Medallions -->
  {top_bottom_medallion(WIDTH / 2.0, oy0 + 10, flip_y=False)}
  {top_bottom_medallion(WIDTH / 2.0, oy1 - 10, flip_y=True)}

  <!-- INNER ORNATE DOUBLE-BEVELED ARTWORK FRAME (transparent center so artwork stays 100% crisp & unaltered) -->
  <!-- Outer dark obsidian molding groove -->
  <rect x="{fx0 - 12}" y="{fy0 - 12}" width="{fw + 24}" height="{fh + 24}" fill="none" stroke="#090506" stroke-width="6"/>
  <!-- Outer forged iron/steel structural molding -->
  <rect x="{fx0 - 6}" y="{fy0 - 6}" width="{fw + 12}" height="{fh + 12}" fill="none" stroke="url(#forgedSteel)" stroke-width="8.5"/>
  <rect x="{fx0 - 9}" y="{fy0 - 9}" width="{fw + 18}" height="{fh + 18}" fill="none" stroke="#d4d8e0" stroke-opacity="0.34" stroke-width="1.4"/>
  <!-- Antique gold inlaid fillet -->
  <rect x="{fx0 + 2}" y="{fy0 + 2}" width="{fw - 4}" height="{fh - 4}" fill="none" stroke="url(#antiqueGold)" stroke-width="3.2"/>
  <!-- Inner dark steel rebate lip right against artwork -->
  <rect x="{art_x - 4}" y="{art_y - 4}" width="{art_w + 8}" height="{art_h + 8}" fill="none" stroke="#0e090a" stroke-width="6"/>
  <rect x="{art_x - 1}" y="{art_y - 1}" width="{art_w + 2}" height="{art_h + 2}" fill="none" stroke="#f0be59" stroke-opacity="0.58" stroke-width="1.4"/>

  <!-- Inner Frame 4 Ornate Filigree Corner Clasps (anchored outside the artwork perimeter) -->
  <g transform="translate({fx0 - 15},{fy0 - 15})">{inner_corner}</g>
  <g transform="translate({fx1 + 15},{fy0 - 15}) scale(-1,1)">{inner_corner}</g>
  <g transform="translate({fx0 - 15},{fy1 + 15}) scale(1,-1)">{inner_corner}</g>
  <g transform="translate({fx1 + 15},{fy1 + 15}) scale(-1,-1)">{inner_corner}</g>

  {bottom_divider_svg}

  <!-- Side Rail Structural Guide Rules (clean, understated vertical rails) -->
  <!-- Left Rail decorative top/bottom ticks -->
  <line x1="118" y1="360" x2="118" y2="590" stroke="#7e7378" stroke-opacity="0.45" stroke-width="1.4"/>
  <line x1="118" y1="1210" x2="118" y2="1440" stroke="#7e7378" stroke-opacity="0.45" stroke-width="1.4"/>
  <polygon points="118,348 122,354 118,360 114,354" fill="#d9a441" fill-opacity="0.75"/>
  <polygon points="118,1440 122,1446 118,1452 114,1446" fill="#d9a441" fill-opacity="0.75"/>

  <!-- Right Rail decorative guide rules & Great House color pips -->
  <line x1="{WIDTH - 118}" y1="360" x2="{WIDTH - 118}" y2="620" stroke="#7e7378" stroke-opacity="0.45" stroke-width="1.4"/>
  <line x1="{WIDTH - 118}" y1="1180" x2="{WIDTH - 118}" y2="1440" stroke="#7e7378" stroke-opacity="0.45" stroke-width="1.4"/>
  <polygon points="{WIDTH - 118},348 {WIDTH - 114},354 {WIDTH - 118},360 {WIDTH - 122},354" fill="#d9a441" fill-opacity="0.75"/>
  <polygon points="{WIDTH - 118},1440 {WIDTH - 114},1446 {WIDTH - 118},1452 {WIDTH - 122},1446" fill="#d9a441" fill-opacity="0.75"/>

  <!-- Great House Color Pips on Right Rail (Glacial Blue, Steel Gray, Crown Gold, Dragonfire Crimson) -->
  <g transform="translate({WIDTH - 118}, 1055)">
    <rect x="-5" y="0"  width="10" height="10" rx="1.5" fill="#6ca8e6" stroke="#0e090a" stroke-width="1.2"/>
    <rect x="-5" y="22" width="10" height="10" rx="1.5" fill="#d4d8e0" stroke="#0e090a" stroke-width="1.2"/>
    <rect x="-5" y="44" width="10" height="10" rx="1.5" fill="#d9a441" stroke="#0e090a" stroke-width="1.2"/>
    <rect x="-5" y="66" width="10" height="10" rx="1.5" fill="#c93b3b" stroke="#0e090a" stroke-width="1.2"/>
  </g>
</svg>
"""
    png_bytes = subprocess.check_output(
        ["rsvg-convert", "-w", str(WIDTH), "-h", str(HEIGHT)],
        input=svg.encode("utf-8"),
    )
    return Image.open(io.BytesIO(png_bytes)).convert("RGBA")


def draw_vertical_text(
    canvas: Image.Image,
    text: str,
    font: ImageFont.FreeTypeFont,
    color: tuple[int, int, int, int],
    cx: int,
    cy: int,
    rotate_deg: int = 90,
    letter_spacing: int = 4,
) -> None:
    """Render tracked vertical text cleanly centered at (cx, cy)."""
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    widths = [dummy.textlength(ch, font=font) for ch in text]
    total_w = int(sum(widths) + letter_spacing * max(0, len(text) - 1)) + 20
    bbox = font.getbbox("Ag")
    line_h = (bbox[3] - bbox[1]) + 20

    strip = Image.new("RGBA", (total_w, line_h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(strip)
    x = 10.0
    for ch, w in zip(text, widths):
        sd.text((x, 8), ch, font=font, fill=color)
        x += w + letter_spacing

    rot = strip.rotate(rotate_deg, expand=True, resample=Image.Resampling.BICUBIC)
    canvas.alpha_composite(rot, (cx - rot.width // 2, cy - rot.height // 2))


def draw_tracked_centered(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    color: tuple[int, int, int, int],
    cx: float,
    y: float,
    spacing: float = 0.0,
) -> None:
    if spacing == 0.0:
        w = draw.textlength(text, font=font)
        draw.text((cx - w / 2.0, y), text, font=font, fill=color)
        return
    widths = [draw.textlength(ch, font=font) for ch in text]
    total = sum(widths) + spacing * max(0, len(text) - 1)
    x = cx - total / 2.0
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=color)
        x += w + spacing


def render_single_plate(
    job: PlateJob,
    backdrop: Image.Image,
    out_dir: Path,
    assets_dir: Path,
    fonts: FontBank,
) -> tuple[PlateJob, Path, Path, int]:
    """Composite one 2880x1800 ornate heraldic WebP wallpaper + README thumbnail."""
    canvas = backdrop.copy()

    # Load curated source artwork with strict aspect-ratio containment (ZERO cropping)
    with Image.open(job.src_path) as raw:
        art = raw.convert("RGB")
        sw, sh = art.size

    is_portrait = sh > sw

    # Safe inner viewport inside the ornate outer border, keeping side rails clean
    # and title plaque spacious with zero overlap.
    text_cx: float | None = None
    if is_portrait:
        side = job.portrait_side or "left"
        max_w = 1120
        max_h = 1480
        scale = min(max_w / sw, max_h / sh)
        nw = max(1, int(round(sw * scale)))
        nh = max(1, int(round(sh * scale)))
        art_resized = art.resize((nw, nh), Image.Resampling.LANCZOS)

        # Generous vertical height matching the gallery breathing room, offset cleanly
        # to the alternating left or right third with balanced outer edge padding.
        edge_pad = 276
        if side == "left":
            art_x = edge_pad
            open_left = art_x + nw + 38
            open_right = WIDTH - 200
            text_cx = (open_left + open_right) / 2.0
        else:
            art_x = WIDTH - edge_pad - nw
            open_left = 200
            open_right = art_x - 38
            text_cx = (open_left + open_right) / 2.0
        art_y = (HEIGHT - nh) // 2
    else:
        max_w = 2400
        max_h = 1368
        scale = min(max_w / sw, max_h / sh)
        nw = max(1, int(round(sw * scale)))
        nh = max(1, int(round(sh * scale)))
        art_resized = art.resize((nw, nh), Image.Resampling.LANCZOS)

        art_x = (WIDTH - nw) // 2
        # Slightly higher vertical center so bottom gallery plaque breathes gracefully
        art_y = 132 + (max_h - nh) // 2

    # Soft cast drop shadow beneath the framed artwork
    shadow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rectangle(
        [art_x - 22, art_y - 16, art_x + nw + 22, art_y + nh + 28],
        fill=(5, 2, 3, 185),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=22))
    canvas.alpha_composite(shadow)

    # Paste artwork with zero distortion
    canvas.paste(art_resized, (art_x, art_y))

    # Composite full-res ornate forged-steel & antique gold vector filigree overlay
    frame_overlay = render_ornate_frame_svg(
        art_x,
        art_y,
        nw,
        nh,
        job.plate_num,
        job.total_plates,
        is_portrait,
        portrait_side=job.portrait_side,
        text_cx=text_cx,
    )
    canvas.alpha_composite(frame_overlay)

    # Clean side rails & title typography
    draw = ImageDraw.Draw(canvas)
    f_rail = fonts.get("mono_bold", 19)
    f_title = fonts.get("serif_bold", 46)
    f_port_title = fonts.get("serif_bold", 64)
    f_port_eyebrow = fonts.get("mono_bold", 18)
    f_port_sub = fonts.get("mono_reg", 20)
    f_sub = fonts.get("mono_reg", 17)
    f_colophon = fonts.get("mono_reg", 15)

    # Left rail: subtle vertical "GAME OF THRONES // ICE & FIRE"
    draw_vertical_text(
        canvas,
        "GAME OF THRONES // ICE & FIRE",
        f_rail,
        (*WEATHERED_STEEL, 175),
        cx=118,
        cy=HEIGHT // 2,
        rotate_deg=90,
        letter_spacing=4,
    )

    # Right rail: Plate number (above the Great House color pips)
    draw_vertical_text(
        canvas,
        f"PLATE {job.plate_num:02d} OF {job.total_plates:02d}",
        f_rail,
        (*CROWN_GOLD, 210),
        cx=WIDTH - 118,
        cy=835,
        rotate_deg=-90,
        letter_spacing=4,
    )

    if is_portrait and text_cx is not None:
        # Vertically centered editorial title & caption block in the open opposite side
        cy = HEIGHT / 2.0
        draw_tracked_centered(
            draw,
            f"GAME OF THRONES  •  PLATE {job.plate_num:02d} OF {job.total_plates:02d}",
            f_port_eyebrow,
            (*CROWN_GOLD, 230),
            cx=text_cx,
            y=cy - 134,
            spacing=3.4,
        )
        draw_tracked_centered(
            draw,
            job.title.upper(),
            f_port_title,
            (*NORTH_FROST, 250),
            cx=text_cx,
            y=cy - 80,
            spacing=5.5,
        )
        draw_tracked_centered(
            draw,
            f"PLATE {job.plate_num:02d}  //  {job.subtitle}",
            f_port_sub,
            (*BRIGHT_GOLD, 225),
            cx=text_cx,
            y=cy + 56,
            spacing=2.4,
        )
    else:
        # Bottom title plaque centered safely below the inner artwork frame
        fy1 = art_y + nh + 14
        title_y = fy1 + 54
        sub_y = title_y + 58

        draw_tracked_centered(
            draw,
            job.title.upper(),
            f_title,
            (*NORTH_FROST, 245),
            cx=WIDTH / 2.0,
            y=title_y,
            spacing=4.0,
        )
        draw_tracked_centered(
            draw,
            f"PLATE {job.plate_num:02d}  //  {job.subtitle}",
            f_sub,
            (*CROWN_GOLD, 215),
            cx=WIDTH / 2.0,
            y=sub_y,
            spacing=2.2,
        )

    # Subtle bottom-left palette signature & bottom-right Techaeris colophon
    draw.text((130, HEIGHT - 108), "#160D0E  •  #6CA8E6  •  #D9A441  •  #C93B3B", font=f_colophon, fill=(*CASTLE_STONE, 190))
    colophon = "built by TECHAERIS"
    cw = draw.textlength(colophon, font=f_colophon)
    draw.text((WIDTH - 130 - cw, HEIGHT - 108), colophon, font=f_colophon, fill=(*CASTLE_STONE, 190))

    # Save master 2880x1800 WebP (quality 82, stripped EXIF/ICC metadata)
    out_rgb = canvas.convert("RGB")
    out_path = out_dir / job.out_filename
    out_rgb.save(out_path, format="WEBP", quality=WEBP_QUALITY, method=6)

    # Save crisp 960x600 README preview thumbnail in assets/
    prev_path = assets_dir / job.preview_filename
    thumb = out_rgb.resize((960, 600), Image.Resampling.LANCZOS)
    thumb.save(prev_path, format="WEBP", quality=80, method=5)

    return job, out_path, prev_path, out_path.stat().st_size


def render_hero_banner(
    hero_wall_path: Path,
    assets_dir: Path,
    fonts: FontBank,
) -> Path:
    """Render a crisp 1600x680 README hero showcase banner."""
    W, H = 1600, 680
    with Image.open(hero_wall_path) as im:
        bg = im.convert("RGB").resize((W, int(W * 1800 / 2880)), Image.Resampling.LANCZOS)
        # Crop vertical band showing artwork + top/bottom ornate frame
        top = (bg.height - H) // 2
        hero = bg.crop((0, top, W, top + H)).convert("RGBA")

    # Atmospheric dark crimson-charcoal left-to-right scrim for crisp hero typography
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for y in range(H):
        # Soft dark vignette top & bottom
        t = abs((y / H) - 0.5) * 2.0
        alpha = int(42 + 165 * (t ** 1.65))
        od.line([(0, y), (W, y)], fill=(14, 9, 10, alpha))
    # Central dark crest strip
    od.rectangle([0, H // 2 - 118, W, H // 2 + 124], fill=(22, 13, 14, 175))
    od.line([(80, H // 2 - 118), (W - 80, H // 2 - 118)], fill=(*CROWN_GOLD, 210), width=2)
    od.line([(80, H // 2 + 124), (W - 80, H // 2 + 124)], fill=(*CROWN_GOLD, 210), width=2)
    # Double ornate frame around banner
    od.rectangle([14, 14, W - 14, H - 14], outline=(*CASTLE_STONE, 190), width=3)
    od.rectangle([22, 22, W - 22, H - 22], outline=(*CROWN_GOLD, 220), width=2)
    hero.alpha_composite(overlay)

    draw = ImageDraw.Draw(hero)
    f_eyebrow = fonts.get("mono_bold", 18)
    f_title = fonts.get("serif_bold", 78)
    f_sub = fonts.get("mono_reg", 20)

    draw_tracked_centered(draw, "OMARCHY 4.6+  •  HYPRLAND  •  GREAT HOUSES OF WESTEROS", f_eyebrow, (*GLACIAL_BLUE, 240), W / 2, H // 2 - 96, spacing=3.0)
    draw_tracked_centered(draw, "GAME OF THRONES", f_title, (*NORTH_FROST, 255), W / 2, H // 2 - 58, spacing=7.0)
    draw_tracked_centered(draw, "ICE & FIRE EDITION  //  25 ORNATE HERALDIC WALLPAPERS  •  VALYRIAN-STEEL CURSORS", f_sub, (*BRIGHT_GOLD, 245), W / 2, H // 2 + 52, spacing=2.0)

    # Swatch bar at bottom of center strip
    swatches = [GLACIAL_BLUE, ICE_CYAN, WEATHERED_STEEL, CROWN_GOLD, DRAGONFIRE_RED]
    sw_w, sw_gap = 46, 12
    start_x = W // 2 - (len(swatches) * sw_w + (len(swatches) - 1) * sw_gap) // 2
    for i, col in enumerate(swatches):
        x0 = start_x + i * (sw_w + sw_gap)
        draw.rectangle([x0, H // 2 + 94, x0 + sw_w, H // 2 + 102], fill=(*col, 255))

    out = assets_dir / "hero.webp"
    hero.convert("RGB").save(out, format="WEBP", quality=85, method=6)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate ornate Game of Thrones Omarchy wallpapers.")
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("backgrounds"))
    parser.add_argument("--assets-dir", type=Path, default=Path("assets"))
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--portrait-only", action="store_true", help="Only rebuild portrait/vertical plates, leaving landscape plates untouched")
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    args.assets_dir.mkdir(parents=True, exist_ok=True)

    jobs = build_jobs(args.source_dir)
    if not jobs:
        raise SystemExit(f"No images found in {args.source_dir}")

    if args.portrait_only:
        jobs = [j for j in jobs if j.is_portrait]
        if not jobs:
            print("No portrait wallpapers found; nothing to rebuild.")
            return 0

    print(f"Building deep blood-crimson & charcoal grunge stone backdrop ({WIDTH}x{HEIGHT})...")
    backdrop = build_grunge_crimson_backdrop()
    fonts = FontBank()

    print(f"Rendering {len(jobs)} ornate heraldic WebP wallpaper(s) with {args.workers} workers...")
    results: list[tuple[PlateJob, Path, Path, int]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = [
            pool.submit(render_single_plate, job, backdrop, args.output_dir, args.assets_dir, fonts)
            for job in jobs
        ]
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            results.append(res)
            j, out_p, _, sz = res
            side_note = f" [{j.portrait_side}]" if j.portrait_side else ""
            print(f"  [{j.plate_num:02d}/{j.total_plates:02d}]{side_note} {out_p.name} ({sz // 1024} KB) — {j.title}")

    results.sort(key=lambda r: r[0].plate_num)
    total_kb = sum(r[3] for r in results) // 1024
    if not args.portrait_only:
        hero_path = render_hero_banner(results[0][1], args.assets_dir, fonts)
        print(f"\nGenerated {len(results)} wallpapers ({total_kb / 1024:.2f} MB total) + hero banner -> {hero_path}")
    else:
        print(f"\nRebuilt {len(results)} portrait wallpapers ({total_kb} KB total); landscape wallpapers untouched.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
