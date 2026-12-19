#!/usr/bin/env python3
"""Build the Valyrian-Steel dual XCursor (24/32/48px), native SVG Hyprcursor (.hlc)
pack, and Game of Thrones cursor preview contact sheet (`assets/cursor-preview.webp`).

Designed for "Game of Thrones — Ice & Fire Edition" (`game-of-thrones`):
  - Forged dark-steel Valyrian sword/dagger pointer (`#160d0e` blood-charcoal fill,
    `#f2f4f8` honed Valyrian-steel edge, `#d9a441` Crown Gold crossguard & pommel)
  - 8-frame rotating Ice & Fire astrolabe/sun-ring wait spinner (`wait` & `progress`)
    uniting Glacial Wall Blue (`#6ca8e6`), Crown Gold (`#d9a441`), and Dragonfire
    Crimson (`#c93b3b`)
  - Full 24-shape XCursor + Hyprcursor set with 94 symlinks/aliases and strict
    file permissions (0755 dirs / 0644 files) for reliable Hyprland rendering

Requirements:
  - rsvg-convert (librsvg)
  - Pillow (`uv run --with pillow python3 cursors/build-cursors.py`)
"""

from __future__ import annotations

import math
import os
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

THEME_NAME = "Valyrian-Steel"
THEME_COMMENT = "Game of Thrones — Ice & Fire Edition — Forged dark Valyrian steel, antique gold & Ice/Fire astrolabe cursor pack for Omarchy"

# Game of Thrones — Ice & Fire Palette
BG_CHARCOAL = "#160d0e"
OBSIDIAN = "#0e090a"
SEL_CRIMSON = "#3a1a1f"
ASH_STEEL = "#2d2224"
CASTLE_STONE = "#7e7378"
WEATHERED_STEEL = "#d4d8e0"
NORTH_FROST = "#f2f4f8"
CROWN_GOLD = "#d9a441"
BRIGHT_GOLD = "#f0be59"
GLACIAL_BLUE = "#6ca8e6"
WALL_BLUE = "#4d88c4"
ICE_CYAN = "#6ec4d6"
DRAGONFIRE_RED = "#c93b3b"
BRIGHT_RED = "#e85656"
WILDFIRE_GREEN = "#66b896"
ROYAL_PLUM = "#b37ebf"

SIZES = (24, 32, 48)
FRAME_DELAY_MS = 85

OVERRIDES: dict[str, list[str]] = {
    "alias": ["3085a0e285430894940527032f8b26df", "dnd-link", "link"],
    "all-resize": ["all-scroll", "fleur", "size_all"],
    "col-resize": ["split_h"],
    "context-menu": ["dnd-ask"],
    "copy": ["1081e37283d90000800003c07f3ef6bf", "dnd-copy"],
    "crosshair": ["cross", "cross_reverse", "diamond_cross", "tcross"],
    "default": ["X_cursor", "arrow", "dnd-move", "left_ptr", "move", "top_left_arrow"],
    "ew-resize": ["e-resize", "h_double_arrow", "left_side", "right_side", "sb_h_double_arrow", "size_hor", "w-resize"],
    "grab": ["hand1", "openhand"],
    "grabbing": ["closedhand", "dnd-none"],
    "help": ["d9ce0ab605698f320427677b458ad60b", "question_arrow", "whats_this"],
    "nesw-resize": ["bottom_left_corner", "fd_double_arrow", "ne-resize", "size_bdiag", "sw-resize", "top_right_corner"],
    "not-allowed": ["03b6e0fcb3499374a867c041f52298f0", "crossed_circle", "forbidden", "no-drop"],
    "ns-resize": ["bottom_side", "n-resize", "s-resize", "sb_v_double_arrow", "size_ver", "top_side", "v_double_arrow"],
    "nwse-resize": ["bd_double_arrow", "bottom_right_corner", "nw-resize", "se-resize", "size_fdiag", "top_left_corner"],
    "pointer": ["9d800788f1b08800ae810202380a0822", "e29285e634086352946a0e7090d73106", "hand", "hand2", "pointing_hand"],
    "progress": ["08e8e1c95fe2fc01f976f1e063a24ccd", "3ecb610c1bf2410f44200f48c40d3599", "half-busy", "left_ptr_watch"],
    "row-resize": ["split_v"],
    "text": ["ibeam", "xterm"],
    "wait": ["watch"],
}

HOTSPOTS: dict[str, tuple[float, float]] = {
    "default": (3.0, 2.5),
    "pointer": (11.0, 3.0),
    "text": (16.0, 16.0),
    "vertical-text": (16.0, 16.0),
    "crosshair": (16.0, 16.0),
    "cell": (16.0, 16.0),
    "grab": (16.0, 14.0),
    "grabbing": (16.0, 15.0),
    "all-resize": (16.0, 16.0),
    "ew-resize": (16.0, 16.0),
    "ns-resize": (16.0, 16.0),
    "nwse-resize": (16.0, 16.0),
    "nesw-resize": (16.0, 16.0),
    "col-resize": (16.0, 16.0),
    "row-resize": (16.0, 16.0),
    "not-allowed": (16.0, 16.0),
    "help": (3.0, 2.5),
    "context-menu": (3.0, 2.5),
    "copy": (3.0, 2.5),
    "alias": (3.0, 2.5),
    "zoom-in": (14.0, 14.0),
    "zoom-out": (14.0, 14.0),
    "wait": (16.0, 16.0),
    "progress": (3.0, 2.5),
}


def svg_wrap(body: str) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">\n'
        "  <defs>\n"
        '    <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">\n'
        '      <feDropShadow dx="0" dy="0.9" stdDeviation="0.8" flood-color="#090506" flood-opacity="0.72"/>\n'
        "    </filter>\n"
        '    <linearGradient id="valyrianBlade" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        f'      <stop offset="0%" stop-color="{ASH_STEEL}"/>\n'
        f'      <stop offset="52%" stop-color="{BG_CHARCOAL}"/>\n'
        f'      <stop offset="100%" stop-color="{OBSIDIAN}"/>\n'
        "    </linearGradient>\n"
        '    <linearGradient id="frostEdge" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        f'      <stop offset="0%" stop-color="{NORTH_FROST}"/>\n'
        f'      <stop offset="65%" stop-color="{WEATHERED_STEEL}"/>\n'
        f'      <stop offset="100%" stop-color="{CASTLE_STONE}"/>\n'
        "    </linearGradient>\n"
        '    <linearGradient id="crownGold" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        f'      <stop offset="0%" stop-color="{BRIGHT_GOLD}"/>\n'
        f'      <stop offset="55%" stop-color="{CROWN_GOLD}"/>\n'
        '      <stop offset="100%" stop-color="#9e7226"/>\n'
        "    </linearGradient>\n"
        "  </defs>\n"
        f'  <g filter="url(#shadow)">\n{body}\n  </g>\n'
        "</svg>\n"
    )


def valyrian_dagger_pointer(scale: float = 1.0) -> str:
    """Forged dark-steel Valyrian sword/dagger pointer:
    - #160d0e deep blood-charcoal core
    - #f2f4f8 North Frost honed Valyrian-steel outer edge
    - #d9a441 Crown Gold sculpted crossguard & ruby/gold pommel stud
    """
    tf = f' transform="scale({scale:.3f})"' if scale != 1.0 else ""
    blade_pts = "3.0,2.5 5.4,24.4 10.7,19.1 15.0,28.4 18.0,27.0 13.7,17.8 21.8,16.0"
    return (
        f'    <g{tf}>\n'
        # High-contrast North Frost Valyrian steel honed outer edge
        f'      <polygon points="{blade_pts}" fill="none" stroke="{NORTH_FROST}" stroke-width="2.2" stroke-linejoin="miter" stroke-miterlimit="3"/>\n'
        # Deep forged dark-steel blade body
        f'      <polygon points="{blade_pts}" fill="url(#valyrianBlade)" stroke="{ASH_STEEL}" stroke-width="0.8" stroke-linejoin="miter" stroke-miterlimit="3"/>\n'
        # Honed Valyrian steel inner edge facet highlight
        f'      <polyline points="5.9,21.8 4.4,5.0 19.2,15.2" fill="none" stroke="url(#frostEdge)" stroke-width="1.15" stroke-linejoin="miter"/>\n'
        # Central Damascus steel fuller groove
        f'      <line x1="4.8" y1="4.8" x2="11.4" y2="15.4" stroke="{WEATHERED_STEEL}" stroke-opacity="0.78" stroke-width="0.95" stroke-linecap="round"/>\n'
        # Antique Crown Gold sculpted crossguard separating blade & grip
        f'      <line x1="8.8" y1="19.8" x2="16.2" y2="16.3" stroke="{OBSIDIAN}" stroke-width="3.0" stroke-linecap="round"/>\n'
        f'      <line x1="8.8" y1="19.8" x2="16.2" y2="16.3" stroke="url(#crownGold)" stroke-width="1.85" stroke-linecap="round"/>\n'
        f'      <circle cx="12.5" cy="18.0" r="1.45" fill="{BRIGHT_GOLD}" stroke="{OBSIDIAN}" stroke-width="0.5"/>\n'
        # Subtle gold pommel rivet at hilt base & needle tip glint
        f'      <circle cx="16.2" cy="26.8" r="1.15" fill="{CROWN_GOLD}" stroke="{OBSIDIAN}" stroke-width="0.45"/>\n'
        f'      <polygon points="3.0,2.5 5.6,4.5 4.2,5.8" fill="{NORTH_FROST}"/>\n'
        "    </g>"
    )


def astrolabe_spinner_svg(cx: float, cy: float, r: float, frame_idx: int) -> str:
    """1 of 8 frames of a rotating Ice & Fire astrolabe/sun-ring spinner:
    Glacial Blue (#6ca8e6) + Dragonfire Crimson (#c93b3b) opposing arcs rotating
    inside an antique Crown Gold (#d9a441) astrolabe sun-ring."""
    angle = frame_idx * 45.0
    r_inner = r * 0.64
    r_tick0 = r * 0.84
    r_tick1 = r * 1.12

    def arc_path(rad: float, deg0: float, deg1: float) -> str:
        a0, a1 = math.radians(deg0), math.radians(deg1)
        x0, y0 = cx + rad * math.cos(a0), cy + rad * math.sin(a0)
        x1, y1 = cx + rad * math.cos(a1), cy + rad * math.sin(a1)
        large = 1 if (deg1 - deg0) > 180 else 0
        return f"M {x0:.2f},{y0:.2f} A {rad:.2f},{rad:.2f} 0 {large},1 {x1:.2f},{y1:.2f}"

    # 4 rotating gold sun-ring compass spikes
    ticks = []
    for k in range(4):
        rad_a = math.radians(angle + k * 90.0)
        x0, y0 = cx + r_tick0 * math.cos(rad_a), cy + r_tick0 * math.sin(rad_a)
        x1, y1 = cx + r_tick1 * math.cos(rad_a), cy + r_tick1 * math.sin(rad_a)
        ticks.append(
            f'      <line x1="{x0:.2f}" y1="{y0:.2f}" x2="{x1:.2f}" y2="{y1:.2f}" '
            f'stroke="{BRIGHT_GOLD}" stroke-width="1.35" stroke-linecap="round"/>'
        )

    # Opposing Ice (Glacial Blue) & Fire (Dragonfire Crimson) orbital arcs
    ice_arc = arc_path(r, angle - 70.0, angle + 55.0)
    fire_arc = arc_path(r, angle + 110.0, angle + 235.0)
    gold_inner = arc_path(r_inner, -angle, -angle + 250.0)

    # Orbital sun & ice-star beads
    a_ice = math.radians(angle + 55.0)
    a_fire = math.radians(angle + 235.0)
    ix, iy = cx + r * math.cos(a_ice), cy + r * math.sin(a_ice)
    fx, fy = cx + r * math.cos(a_fire), cy + r * math.sin(a_fire)

    d = r * 0.28
    diamond = f"{cx:.2f},{cy - d:.2f} {cx + d:.2f},{cy:.2f} {cx:.2f},{cy + d:.2f} {cx - d:.2f},{cy:.2f}"

    return (
        "    <g>\n"
        # Dark obsidian astrolabe disc backing for crisp contrast everywhere
        f'      <circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r + 1.5:.2f}" fill="{BG_CHARCOAL}" fill-opacity="0.90" stroke="{CASTLE_STONE}" stroke-width="0.9"/>\n'
        f'      <circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="none" stroke="{CROWN_GOLD}" stroke-opacity="0.45" stroke-width="1.4"/>\n'
        + "\n".join(ticks) + "\n"
        # Rotating Ice & Fire arcs
        f'      <path d="{ice_arc}" fill="none" stroke="{GLACIAL_BLUE}" stroke-width="2.1" stroke-linecap="round"/>\n'
        f'      <path d="{fire_arc}" fill="none" stroke="{DRAGONFIRE_RED}" stroke-width="2.1" stroke-linecap="round"/>\n'
        # Counter-rotating antique Crown Gold inner astrolabe ring
        f'      <path d="{gold_inner}" fill="none" stroke="{CROWN_GOLD}" stroke-width="1.25" stroke-linecap="round"/>\n'
        # Leading beads
        f'      <circle cx="{ix:.2f}" cy="{iy:.2f}" r="1.65" fill="{NORTH_FROST}" stroke="{GLACIAL_BLUE}" stroke-width="0.6"/>\n'
        f'      <circle cx="{fx:.2f}" cy="{fy:.2f}" r="1.65" fill="{BRIGHT_GOLD}" stroke="{DRAGONFIRE_RED}" stroke-width="0.6"/>\n'
        # Central North Frost & Gold heraldic diamond core
        f'      <polygon points="{diamond}" fill="{BRIGHT_GOLD}" stroke="{NORTH_FROST}" stroke-width="0.55"/>\n'
        "    </g>"
    )


def arrow_double_svg(angle_deg: float, accent: str = CROWN_GOLD) -> str:
    return (
        f'    <g transform="rotate({angle_deg} 16 16)">\n'
        f'      <path d="M 3.5,16 L 10.5,10.5 L 10.5,13.6 L 21.5,13.6 L 21.5,10.5 L 28.5,16 L 21.5,21.5 L 21.5,18.4 L 10.5,18.4 L 10.5,21.5 Z" '
        f'fill="url(#valyrianBlade)" stroke="{NORTH_FROST}" stroke-width="1.7" stroke-linejoin="miter"/>\n'
        f'      <polygon points="16,13.8 18.2,16 16,18.2 13.8,16" fill="{accent}"/>\n'
        "    </g>"
    )


def split_resize_svg(angle_deg: float) -> str:
    return (
        f'    <g transform="rotate({angle_deg} 16 16)">\n'
        f'      <rect x="14.2" y="4.5" width="3.6" height="23" rx="0.8" fill="{BG_CHARCOAL}" stroke="{CROWN_GOLD}" stroke-width="1.35"/>\n'
        f'      <polygon points="3.5,16 11,11 11,21" fill="url(#valyrianBlade)" stroke="{NORTH_FROST}" stroke-width="1.5" stroke-linejoin="miter"/>\n'
        f'      <polygon points="28.5,16 21,11 21,21" fill="url(#valyrianBlade)" stroke="{NORTH_FROST}" stroke-width="1.5" stroke-linejoin="miter"/>\n'
        "    </g>"
    )


def badge_on_pointer(badge_body: str) -> str:
    return valyrian_dagger_pointer(0.86) + "\n" + badge_body


def build_svg_map() -> dict[str, list[str]]:
    svgs: dict[str, list[str]] = {}

    svgs["default"] = [svg_wrap(valyrian_dagger_pointer())]

    # Gauntlet / royal pointing hand
    svgs["pointer"] = [svg_wrap(
        f'    <path d="M 11,3.2 C 12.6,3.2 13.4,4.4 13.4,6 L 13.4,12.5 L 15.6,11.6 C 17,11.6 17.8,12.5 18,13.6 '
        f'L 20.1,12.9 C 21.5,12.9 22.4,13.8 22.5,15 L 24.4,14.8 C 25.6,15 26.3,16 26.3,17.4 L 25.7,22.8 '
        f'C 25.3,26.2 22.5,28.5 18.8,28.5 L 13.8,28.5 C 10.9,28.5 8.8,26.8 7.5,24.2 L 4.8,18.8 '
        f'C 4.1,17.3 4.8,15.8 6.3,15.5 C 7.5,15.3 8.4,16 9.1,17.2 L 9.1,6 C 9.1,4.4 9.7,3.2 11,3.2 Z" '
        f'fill="url(#valyrianBlade)" stroke="{NORTH_FROST}" stroke-width="1.85" stroke-linejoin="round"/>\n'
        f'    <line x1="11.2" y1="6.5" x2="11.2" y2="15.0" stroke="{BRIGHT_GOLD}" stroke-width="1.15" stroke-linecap="round"/>\n'
        f'    <line x1="12.2" y1="24.8" x2="21.2" y2="24.8" stroke="{CROWN_GOLD}" stroke-width="1.35" stroke-linecap="round"/>'
    )]

    # Valyrian steel I-beam
    svgs["text"] = [svg_wrap(
        f'    <path d="M 10.5,4.5 L 21.5,4.5 M 10.5,27.5 L 21.5,27.5 M 16,4.5 L 16,27.5" '
        f'fill="none" stroke="{OBSIDIAN}" stroke-width="4.4" stroke-linecap="square"/>\n'
        f'    <path d="M 10.5,4.5 L 21.5,4.5 M 10.5,27.5 L 21.5,27.5 M 16,4.5 L 16,27.5" '
        f'fill="none" stroke="{NORTH_FROST}" stroke-width="1.8" stroke-linecap="square"/>\n'
        f'    <line x1="13.2" y1="16" x2="18.8" y2="16" stroke="{CROWN_GOLD}" stroke-width="1.5" stroke-linecap="round"/>'
    )]

    svgs["vertical-text"] = [svg_wrap(
        f'    <g transform="rotate(90 16 16)">\n'
        f'      <path d="M 10.5,4.5 L 21.5,4.5 M 10.5,27.5 L 21.5,27.5 M 16,4.5 L 16,27.5" '
        f'fill="none" stroke="{OBSIDIAN}" stroke-width="4.4" stroke-linecap="square"/>\n'
        f'      <path d="M 10.5,4.5 L 21.5,4.5 M 10.5,27.5 L 21.5,27.5 M 16,4.5 L 16,27.5" '
        f'fill="none" stroke="{NORTH_FROST}" stroke-width="1.8" stroke-linecap="square"/>\n'
        f'      <line x1="13.2" y1="16" x2="18.8" y2="16" stroke="{CROWN_GOLD}" stroke-width="1.5" stroke-linecap="round"/>\n'
        "    </g>"
    )]

    # Astrolabe reticle crosshair
    svgs["crosshair"] = [svg_wrap(
        f'    <circle cx="16" cy="16" r="7.5" fill="none" stroke="{OBSIDIAN}" stroke-width="3.2"/>\n'
        f'    <circle cx="16" cy="16" r="7.5" fill="none" stroke="{CROWN_GOLD}" stroke-width="1.4"/>\n'
        f'    <path d="M 16,3.5 L 16,11.5 M 16,20.5 L 16,28.5 M 3.5,16 L 11.5,16 M 20.5,16 L 28.5,16" '
        f'stroke="{OBSIDIAN}" stroke-width="3.6" stroke-linecap="round"/>\n'
        f'    <path d="M 16,3.5 L 16,11.5 M 16,20.5 L 16,28.5 M 3.5,16 L 11.5,16 M 20.5,16 L 28.5,16" '
        f'stroke="{NORTH_FROST}" stroke-width="1.65" stroke-linecap="round"/>\n'
        f'    <circle cx="16" cy="16" r="1.8" fill="{GLACIAL_BLUE}"/>'
    )]

    svgs["cell"] = [svg_wrap(
        f'    <path d="M 13,4.5 H 19 V 13 H 27.5 V 19 H 19 V 27.5 H 13 V 19 H 4.5 V 13 H 13 Z" '
        f'fill="url(#valyrianBlade)" stroke="{NORTH_FROST}" stroke-width="1.7" stroke-linejoin="miter"/>\n'
        f'    <rect x="14.2" y="14.2" width="3.6" height="3.6" fill="{CROWN_GOLD}"/>'
    )]

    # Open grab gauntlet
    svgs["grab"] = [svg_wrap(
        f'    <path d="M 10,12 L 10,7.5 C 10,6.3 12.2,6.3 12.2,7.5 L 12.2,12 L 13.8,6.5 C 13.8,5.3 16.2,5.3 16.2,6.5 '
        f'L 16.2,12 L 17.8,7.2 C 17.8,6 20.2,6 20.2,7.2 L 20.2,12.5 L 21.8,9.5 C 21.8,8.4 24,8.6 24,10 L 24,19 '
        f'C 24,23.5 21,26.8 16.5,26.8 L 13.5,26.8 C 9.8,26.8 7.5,24.2 6.8,20.5 L 5.8,14.8 C 5.6,13.4 7.6,12.6 8.6,14 Z" '
        f'fill="url(#valyrianBlade)" stroke="{NORTH_FROST}" stroke-width="1.8" stroke-linejoin="round"/>\n'
        f'    <line x1="11" y1="22.8" x2="20.5" y2="22.8" stroke="{CROWN_GOLD}" stroke-width="1.35" stroke-linecap="round"/>'
    )]

    # Closed fist grabbing
    svgs["grabbing"] = [svg_wrap(
        f'    <path d="M 8.5,14.5 C 8.5,11.2 11,10 13.2,11 C 14.5,9.8 17.5,9.8 18.8,11 C 21,10.2 23.5,11.6 23.5,14.5 '
        f'L 23.5,20 C 23.5,24.2 20.5,26.8 16.2,26.8 L 13.8,26.8 C 10,26.8 8,24 8,20 Z" '
        f'fill="url(#valyrianBlade)" stroke="{NORTH_FROST}" stroke-width="1.85" stroke-linejoin="round"/>\n'
        f'    <line x1="11.5" y1="22.4" x2="20" y2="22.4" stroke="{DRAGONFIRE_RED}" stroke-width="1.45" stroke-linecap="round"/>'
    )]

    # 4-way Westeros compass rose
    svgs["all-resize"] = [svg_wrap(
        f'    <path d="M 16,3 L 20.5,8.5 H 17.8 V 14.2 H 23.5 V 11.5 L 29,16 L 23.5,20.5 V 17.8 H 17.8 V 23.5 H 20.5 '
        f'L 16,29 L 11.5,23.5 H 14.2 V 17.8 H 8.5 V 20.5 L 3,16 L 8.5,11.5 V 14.2 H 14.2 V 8.5 H 11.5 Z" '
        f'fill="url(#valyrianBlade)" stroke="{NORTH_FROST}" stroke-width="1.6" stroke-linejoin="miter"/>\n'
        f'    <polygon points="16,13.5 18.5,16 16,18.5 13.5,16" fill="{CROWN_GOLD}"/>'
    )]

    svgs["ew-resize"] = [svg_wrap(arrow_double_svg(0, GLACIAL_BLUE))]
    svgs["ns-resize"] = [svg_wrap(arrow_double_svg(90, GLACIAL_BLUE))]
    svgs["nwse-resize"] = [svg_wrap(arrow_double_svg(45, CROWN_GOLD))]
    svgs["nesw-resize"] = [svg_wrap(arrow_double_svg(-45, CROWN_GOLD))]
    svgs["col-resize"] = [svg_wrap(split_resize_svg(0))]
    svgs["row-resize"] = [svg_wrap(split_resize_svg(90))]

    # Dragonfire crimson not-allowed shield
    svgs["not-allowed"] = [svg_wrap(
        f'    <circle cx="16" cy="16" r="10.2" fill="{BG_CHARCOAL}" stroke="{NORTH_FROST}" stroke-width="1.8"/>\n'
        f'    <circle cx="16" cy="16" r="8.2" fill="none" stroke="{DRAGONFIRE_RED}" stroke-width="2.2"/>\n'
        f'    <line x1="10.2" y1="10.2" x2="21.8" y2="21.8" stroke="{BRIGHT_RED}" stroke-width="2.4" stroke-linecap="round"/>'
    )]

    # Help badge
    svgs["help"] = [svg_wrap(badge_on_pointer(
        f'    <circle cx="22.5" cy="23.5" r="6.4" fill="{BG_CHARCOAL}" stroke="{CROWN_GOLD}" stroke-width="1.6"/>\n'
        f'    <text x="22.5" y="27.2" text-anchor="middle" font-family="serif" font-weight="bold" font-size="10.5" fill="{NORTH_FROST}">?</text>'
    ))]

    # Context menu badge
    svgs["context-menu"] = [svg_wrap(badge_on_pointer(
        f'    <rect x="17" y="18.2" width="11.5" height="10.5" rx="1.5" fill="{BG_CHARCOAL}" stroke="{CROWN_GOLD}" stroke-width="1.4"/>\n'
        f'    <line x1="19.5" y1="21.2" x2="26" y2="21.2" stroke="{NORTH_FROST}" stroke-width="1.2" stroke-linecap="round"/>\n'
        f'    <line x1="19.5" y1="23.5" x2="26" y2="23.5" stroke="{GLACIAL_BLUE}" stroke-width="1.2" stroke-linecap="round"/>\n'
        f'    <line x1="19.5" y1="25.8" x2="24.5" y2="25.8" stroke="{NORTH_FROST}" stroke-width="1.2" stroke-linecap="round"/>'
    ))]

    # Copy badge
    svgs["copy"] = [svg_wrap(badge_on_pointer(
        f'    <circle cx="22.5" cy="23.5" r="6.2" fill="{BG_CHARCOAL}" stroke="{WILDFIRE_GREEN}" stroke-width="1.6"/>\n'
        f'    <path d="M 22.5,20.2 V 26.8 M 19.2,23.5 H 25.8" stroke="{NORTH_FROST}" stroke-width="1.8" stroke-linecap="round"/>'
    ))]

    # Alias / link badge
    svgs["alias"] = [svg_wrap(badge_on_pointer(
        f'    <circle cx="22.5" cy="23.5" r="6.2" fill="{BG_CHARCOAL}" stroke="{GLACIAL_BLUE}" stroke-width="1.6"/>\n'
        f'    <path d="M 19.8,25.8 C 20,22.8 21.8,21.4 25.0,21.4 M 23.0,19.6 L 25.4,21.4 L 23.0,23.2" '
        f'fill="none" stroke="{NORTH_FROST}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
    ))]

    # Zoom-in / Zoom-out
    for zname, plus in [("zoom-in", True), ("zoom-out", False)]:
        vert = f'<line x1="13.5" y1="10.4" x2="13.5" y2="16.6" stroke="{BRIGHT_GOLD}" stroke-width="1.7" stroke-linecap="round"/>' if plus else ""
        svgs[zname] = [svg_wrap(
            f'    <line x1="19.5" y1="19.5" x2="27.2" y2="27.2" stroke="{NORTH_FROST}" stroke-width="4.0" stroke-linecap="round"/>\n'
            f'    <line x1="19.5" y1="19.5" x2="27.2" y2="27.2" stroke="{CROWN_GOLD}" stroke-width="2.0" stroke-linecap="round"/>\n'
            f'    <circle cx="13.5" cy="13.5" r="8.2" fill="{BG_CHARCOAL}" stroke="{NORTH_FROST}" stroke-width="1.85"/>\n'
            f'    <circle cx="13.5" cy="13.5" r="6.6" fill="none" stroke="{CROWN_GOLD}" stroke-width="1.0"/>\n'
            f'    <line x1="10.4" y1="13.5" x2="16.6" y2="13.5" stroke="{BRIGHT_GOLD}" stroke-width="1.7" stroke-linecap="round"/>\n'
            f'    {vert}'
        )]

    # 8-frame rotating Ice & Fire astrolabe wait spinner
    svgs["wait"] = [svg_wrap(astrolabe_spinner_svg(16.0, 16.0, 10.2, i)) for i in range(8)]
    # 8-frame progress (Valyrian dagger + rotating astrolabe badge)
    svgs["progress"] = [
        svg_wrap(badge_on_pointer(astrolabe_spinner_svg(22.2, 23.2, 6.2, i)))
        for i in range(8)
    ]

    return svgs


def render_svg_to_rgba(svg_text: str, size: int, tmp_dir: Path) -> Image.Image:
    svg_path = tmp_dir / "icon.svg"
    png_path = tmp_dir / f"icon_{size}.png"
    svg_path.write_text(svg_text, encoding="utf-8")
    subprocess.run(
        ["rsvg-convert", "-w", str(size), "-h", str(size), str(svg_path), "-o", str(png_path)],
        check=True,
    )
    with Image.open(png_path) as im:
        return im.convert("RGBA")


def write_xcursor(out_path: Path, frames: list[tuple[int, int, int, int, Image.Image]]) -> None:
    """Write standard Xcursor binary file (premultiplied ARGB little-endian)."""
    ntoc = len(frames)
    toc_entries = bytearray()
    chunks = bytearray()
    cursor_pos = 16 + ntoc * 12

    for size, hx, hy, delay, img in frames:
        w, h = img.size
        rgba = img.tobytes("raw", "RGBA")
        pixels = bytearray(w * h * 4)
        for i in range(0, len(rgba), 4):
            r, g, b, a = rgba[i], rgba[i + 1], rgba[i + 2], rgba[i + 3]
            pr = (r * a + 127) // 255
            pg = (g * a + 127) // 255
            pb = (b * a + 127) // 255
            pixels[i] = pb
            pixels[i + 1] = pg
            pixels[i + 2] = pr
            pixels[i + 3] = a

        toc_entries += struct.pack("<III", 0xFFFD0002, size, cursor_pos)
        chunks += struct.pack("<9I", 36, 0xFFFD0002, size, 1, w, h, hx, hy, delay)
        chunks += pixels
        cursor_pos += 36 + len(pixels)

    header = struct.pack("<4sIII", b"Xcur", 16, 0x10000, ntoc)
    out_path.write_bytes(header + toc_entries + chunks)


def write_hlc(
    out_path: Path,
    name: str,
    svg_frames: list[str],
    hx_norm: float,
    hy_norm: float,
    overrides: list[str],
) -> None:
    """Package a native SVG Hyprcursor (.hlc) zip archive."""
    meta_lines = [
        "resize_algorithm = none",
        f"hotspot_x = {hx_norm:.4f}",
        f"hotspot_y = {hy_norm:.4f}",
    ]
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        if len(svg_frames) == 1:
            fname = f"{name}.svg"
            meta_lines.append(f"define_size = 0, {fname}")
            zf.writestr(fname, svg_frames[0])
        else:
            for idx, frame in enumerate(svg_frames):
                fname = f"{name}_{idx:02d}.svg"
                meta_lines.append(f"define_size = 0, {fname}, {FRAME_DELAY_MS}")
                zf.writestr(fname, frame)
        for ov in overrides:
            meta_lines.append(f"define_override = {ov}")
        zf.writestr("meta.hl", "\n".join(meta_lines) + "\n")


def resolve_font(pattern: str) -> str:
    return subprocess.check_output(["fc-match", "-f", "%{file}", pattern], text=True).strip()


def render_cursor_preview_sheet(svg_map: dict[str, list[str]], out_path: Path, tmp_dir: Path) -> None:
    """Render an ornate Game of Thrones (#160d0e / #d9a441 / #6ca8e6 / #c93b3b) cursor preview sheet."""
    W, H = 1600, 820
    bg = (22, 13, 14)          # #160d0e Deep Blood-Crimson Charcoal
    surf = (14, 9, 10)         # #0e090a Obsidian Dragonglass
    card_bg = (30, 18, 20)     # warm obsidian well
    sel = (58, 26, 31)         # #3a1a1f Deep Lannister Crimson
    raised = (45, 34, 36)      # #2d2224 Forged Ash-Steel
    stone = (126, 115, 120)    # #7e7378 Castle Stone
    steel = (212, 216, 224)    # #d4d8e0 Weathered Steel
    frost = (242, 244, 248)    # #f2f4f8 North Frost
    gold = (217, 164, 65)      # #d9a441 Crown Gold
    bgold = (240, 190, 89)     # #f0be59 Bright Gold
    blue = (108, 168, 230)     # #6ca8e6 Glacial Wall Blue
    red = (201, 59, 59)        # #c93b3b Dragonfire Crimson

    img = Image.new("RGBA", (W, H), (*bg, 255))
    draw = ImageDraw.Draw(img)

    # Ornate double forged-steel & antique gold frame
    draw.rectangle([14, 14, W - 14, H - 14], outline=(*stone, 185), width=2)
    draw.rectangle([22, 22, W - 22, H - 22], outline=(*gold, 205), width=1)
    for (cx, cy, dx, dy, col) in [
        (14, 14, 1, 1, gold),
        (W - 14, 14, -1, 1, gold),
        (14, H - 14, 1, -1, blue),
        (W - 14, H - 14, -1, -1, red),
    ]:
        draw.line([(cx, cy + dy * 28), (cx, cy), (cx + dx * 28, cy)], fill=(*col, 245), width=3)

    f_serif_path = resolve_font("Garamond:style=Bold")
    f_bold_path = resolve_font("JetBrainsMono Nerd Font:style=Bold")
    f_reg_path = resolve_font("JetBrainsMono Nerd Font:style=Regular")
    f_title = ImageFont.truetype(f_serif_path, 44)
    f_sub = ImageFont.truetype(f_reg_path, 14)
    f_badge = ImageFont.truetype(f_bold_path, 13)
    f_name = ImageFont.truetype(f_bold_path, 13)
    f_desc = ImageFont.truetype(f_reg_path, 11)
    f_sec = ImageFont.truetype(f_bold_path, 14)

    # Header
    draw.text((48, 34), "Valyrian-Steel", font=f_title, fill=(*frost, 255))
    draw.text((48, 86), "CUSTOM CURSOR PACK  //  GAME OF THRONES — ICE & FIRE EDITION  •  #160D0E", font=f_sub, fill=(*gold, 235))

    # Spec badge
    bx0, by0, bx1, by1 = 1020, 46, 1552, 84
    draw.rectangle([bx0, by0, bx1, by1], fill=(*surf, 255), outline=(*gold, 175), width=1)
    draw.rectangle([bx0, by0, bx0 + 4, by1], fill=(*blue, 255))
    draw.rectangle([bx1 - 4, by0, bx1, by1], fill=(*red, 255))
    draw.text((bx0 + 18, by0 + 11), "XCURSOR 24/32/48px  •  HYPRCURSOR .HLC  •  94 ALIASES", font=f_badge, fill=(*frost, 255))

    # Ice-to-Fire divider
    draw.line([(48, 114), (W // 2 - 14, 114)], fill=(*blue, 210), width=1)
    draw.line([(W // 2 + 14, 114), (W - 48, 114)], fill=(*red, 210), width=1)
    draw.polygon([(W // 2, 108), (W // 2 + 6, 114), (W // 2, 120), (W // 2 - 6, 114)], outline=(*gold, 245), fill=(*surf, 255))

    grid_items = [
        ("default", "Valyrian Dagger"),
        ("pointer", "Royal Gauntlet"),
        ("text", "Steel I-Beam"),
        ("crosshair", "Astrolabe Aim"),
        ("grab", "Open Gauntlet"),
        ("grabbing", "Closed Fist"),
        ("all-resize", "4-Way Compass"),
        ("not-allowed", "Dragonfire Ban"),
        ("ew-resize", "Resize H"),
        ("ns-resize", "Resize V"),
        ("nwse-resize", "Resize NW-SE"),
        ("nesw-resize", "Resize NE-SW"),
        ("col-resize", "Split Col"),
        ("row-resize", "Split Row"),
        ("help", "Help Crest"),
        ("progress", "Dagger + Ring"),
    ]

    cols = 8
    margin_x = 48
    gap_x = 14
    card_w = (W - 2 * margin_x - (cols - 1) * gap_x) // cols
    card_h = 178
    row_ys = [136, 330]

    for idx, (cname, cdesc) in enumerate(grid_items):
        r = idx // cols
        c = idx % cols
        x0 = margin_x + c * (card_w + gap_x)
        y0 = row_ys[r]
        x1 = x0 + card_w
        y1 = y0 + card_h

        draw.rectangle([x0, y0, x1, y1], fill=(*surf, 248), outline=(*raised, 240), width=1)
        top_accent = gold if r == 0 else (blue if c < 4 else red)
        draw.line([(x0, y0), (x1, y0)], fill=(*top_accent, 210), width=2)

        sx0, sy0, sx1, sy1 = x0 + 12, y0 + 12, x1 - 12, y0 + 122
        draw.rectangle([sx0, sy0, sx1, sy1], fill=(*card_bg, 255), outline=(*sel, 240), width=1)

        icon = render_svg_to_rgba(svg_map[cname][0], 84, tmp_dir)
        img.alpha_composite(icon, ((sx0 + sx1) // 2 - 42, (sy0 + sy1) // 2 - 42))

        tw1 = draw.textlength(cname, font=f_name)
        tw2 = draw.textlength(cdesc, font=f_desc)
        draw.text(((x0 + x1) / 2 - tw1 / 2, y0 + 132), cname, font=f_name, fill=(*frost, 255))
        draw.text(((x0 + x1) / 2 - tw2 / 2, y0 + 153), cdesc, font=f_desc, fill=(*steel, 215))

    # Bottom 8-frame rotating Ice & Fire astrolabe spinner showcase
    draw.text((48, 532), "WAIT SPINNER  //  8-FRAME ROTATING ICE & FIRE ASTROLABE SUN-RING (85ms / FRAME)", font=f_sec, fill=(*bgold, 255))

    box_x0, box_y0, box_x1, box_y1 = 48, 562, W - 48, 760
    draw.rectangle([box_x0, box_y0, box_x1, box_y1], fill=(*surf, 248), outline=(*gold, 170), width=1)
    draw.rectangle([box_x0 + 4, box_y0 + 4, box_x1 - 4, box_y1 - 4], outline=(*raised, 220), width=1)

    f_pad_x = 18
    f_gap = 14
    fw = (box_x1 - box_x0 - 2 * f_pad_x - 7 * f_gap) // 8
    for i in range(8):
        fx0 = box_x0 + f_pad_x + i * (fw + f_gap)
        fy0 = box_y0 + 16
        fx1 = fx0 + fw
        fy1 = fy0 + 116
        draw.rectangle([fx0, fy0, fx1, fy1], fill=(*card_bg, 255), outline=(*sel, 240), width=1)

        frame_img = render_svg_to_rgba(svg_map["wait"][i], 84, tmp_dir)
        img.alpha_composite(frame_img, ((fx0 + fx1) // 2 - 42, (fy0 + fy1) // 2 - 42))

        lbl = f"FRAME {i + 1:02d}"
        deg = f"{i * 45}°"
        draw.text(((fx0 + fx1) / 2 - draw.textlength(lbl, font=f_name) / 2, fy1 + 12), lbl, font=f_name, fill=(*frost, 255))
        draw.text(((fx0 + fx1) / 2 - draw.textlength(deg, font=f_desc) / 2, fy1 + 33), deg, font=f_desc, fill=(*(blue if i % 2 == 0 else red), 255))

    # Footer
    draw.text((48, 778), "PALETTE: BLOOD CHARCOAL #160D0E  •  NORTH FROST #F2F4F8  •  CROWN GOLD #D9A441  •  GLACIAL BLUE #6CA8E6  •  DRAGONFIRE #C93B3B", font=f_desc, fill=(*steel, 215))
    colophon = "built by TECHAERIS"
    draw.text((W - 48 - draw.textlength(colophon, font=f_desc), 778), colophon, font=f_desc, fill=(*stone, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out_path, format="WEBP", quality=88, method=6)


def enforce_permissions(base_dir: Path) -> None:
    os.chmod(base_dir, 0o755)
    for root, dirs, files in os.walk(base_dir):
        os.chmod(root, 0o755)
        for d in dirs:
            os.chmod(Path(root) / d, 0o755)
        for f in files:
            p = Path(root) / f
            if not p.is_symlink():
                os.chmod(p, 0o644)


def main() -> int:
    script_dir = Path(__file__).resolve().parent
    base_dir = script_dir / THEME_NAME
    xcur_dir = base_dir / "cursors"
    hcur_dir = base_dir / "hyprcursors"
    xcur_dir.mkdir(parents=True, exist_ok=True)
    hcur_dir.mkdir(parents=True, exist_ok=True)

    (base_dir / "index.theme").write_text(
        f"[Icon Theme]\nName={THEME_NAME}\nComment={THEME_COMMENT}\nInherits=Adwaita\n",
        encoding="utf-8",
    )
    (base_dir / "manifest.hl").write_text(
        f"name = {THEME_NAME}\n"
        f"description = {THEME_COMMENT}\n"
        "version = 1.0\n"
        "cursors_directory = hyprcursors\n",
        encoding="utf-8",
    )

    svg_map = build_svg_map()
    alias_count = 0

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for name, frames in svg_map.items():
            hx32, hy32 = HOTSPOTS[name]
            hx_norm = hx32 / 32.0
            hy_norm = hy32 / 32.0
            overrides = OVERRIDES.get(name, [])

            xcursor_frames: list[tuple[int, int, int, int, Image.Image]] = []
            for size in SIZES:
                hx = int(round(hx_norm * size))
                hy = int(round(hy_norm * size))
                delay = FRAME_DELAY_MS if len(frames) > 1 else 50
                for frame_svg in frames:
                    img = render_svg_to_rgba(frame_svg, size, tmp_path)
                    xcursor_frames.append((size, hx, hy, delay, img))
            write_xcursor(xcur_dir / name, xcursor_frames)

            for alias in overrides:
                link_path = xcur_dir / alias
                if link_path.exists() or link_path.is_symlink():
                    link_path.unlink()
                os.symlink(name, link_path)
                alias_count += 1

            write_hlc(hcur_dir / f"{name}.hlc", name, frames, hx_norm, hy_norm, overrides)

        preview_out = script_dir.parent / "assets" / "cursor-preview.webp"
        render_cursor_preview_sheet(svg_map, preview_out, tmp_path)
        print(f"Rendered cursor preview sheet -> {preview_out} ({preview_out.stat().st_size // 1024} KB)")

    enforce_permissions(base_dir)
    print(f"Built {len(svg_map)} XCursor binaries (24/32/48px, {alias_count} symlinks) + {len(svg_map)} SVG Hyprcursors in {base_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
