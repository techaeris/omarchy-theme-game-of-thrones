<div align="center">

<img src="assets/hero.webp" alt="Game of Thrones — Ice & Fire Edition Theme for Omarchy 4.6+ Hero Banner" width="100%" />

# Game of Thrones — Ice & Fire Edition for Omarchy

**A deep blood-crimson charcoal, forged steel & antique gold Westeros theme for Omarchy 4.6+, Arch Linux & Hyprland**

[![Omarchy 4.6+](https://img.shields.io/badge/Omarchy-4.6%2B-d9a441?style=for-the-badge&labelColor=160d0e)](https://omarchy.org/)
[![Mode: Dark](https://img.shields.io/badge/Mode-Dark-f2f4f8?style=for-the-badge&labelColor=160d0e)](#color-palette--ice--fire--great-houses)
[![Hyprland](https://img.shields.io/badge/Hyprland-Ice%20%26%20Fire-6ca8e6?style=for-the-badge&labelColor=160d0e)](https://hyprland.org/)
[![Strata](https://img.shields.io/badge/Strata%20%26%20Flea-Quattro%20Sync-6ec4d6?style=for-the-badge&labelColor=160d0e)](#what-is-themed)
[![License: MIT](https://img.shields.io/badge/License-MIT-4c9678?style=for-the-badge&labelColor=160d0e)](LICENSE)
[![More Themes](https://img.shields.io/badge/Techaeris-Omarchy%20Themes-c93b3b?style=for-the-badge&labelColor=160d0e)](https://techaeris.com/omarchy-themes-github/)

<br />

### Quick One-Line Install (Omarchy 4.6+)

```bash
omarchy-theme-install https://github.com/techaeris/omarchy-theme-game-of-thrones
```

</div>

---

## Overview

**Game of Thrones — Ice & Fire Edition** (`game-of-thrones`) brings the forged iron, antique gold, glacial ice, and dragonfire of Westeros to **Omarchy 4.6+**. Anchored on **Deep Blood-Crimson Charcoal** (`#160d0e`) and **Obsidian Dragonglass** (`#0e090a`) surfaces with **Weathered Steel** (`#d4d8e0`) and **North Frost** (`#f2f4f8`) typography, the palette pairs Great House accents—**Glacial Wall Blue** (`#4d88c4` / `#6ca8e6`), **Crown Gold** (`#d9a441` / `#f0be59`), **Dragonfire Crimson** (`#c93b3b` / `#e85656`), **Ice Cyan** (`#4ea3b5` / `#6ec4d6`), **Wildfire Emerald** (`#4c9678` / `#66b896`), and **Royal Plum** (`#94639e` / `#b37ebf`)—and is contrast-validated via `omarchy agent look theme` (`problems: none`).

Built natively on Omarchy 4.6's `colors.toml` template engine—shipping **zero `.lua` or terminal config overrides**—so both `omarchy-theme-install` and `./install.sh` apply cleanly without dropped files.

### What Is Themed

- **Omarchy 4.6 Native Palette ([`colors.toml`](colors.toml)):** Drives Hyprland `45deg` Ice-to-Fire active window borders (`#6ca8e6` → `#d9a441` → `#c93b3b`), inactive borders (`#2d2224`), **Ghostty**, **Alacritty**, **Foot**, **Kitty**, **Neovim**, **Helix**, **VS Code**, **Qt**, **Obsidian**, **fcitx5**, and RGB keyboard backlighting directly via Omarchy's template engine.
- **Omarchy 4.6 Shell & Waybar ([`shell.toml`](shell.toml), [`waybar.css`](waybar.css)):** Skins the bar, launcher, Omarchy menu, notifications, OSD, polkit prompts, background picker, and lockscreen with Deep Blood-Crimson Charcoal, Obsidian Dragonglass, Deep Lannister Crimson selection (`#3a1a1f`), and Ice-to-Fire border gradients.
- **System Monitors, Browsers & Icons ([`btop.theme`](btop.theme), [`chromium.theme`](chromium.theme), [`icons.theme`](icons.theme)):** Glacial Blue → Crown Gold → Dragonfire Crimson telemetry graphs for `btop`, matching Chromium/Helium browser chrome (`22,13,14`), and `Yaru-red` icon tinting.
- **GTK 3 & GTK 4 ([`gtk.css`](gtk.css) + [`hooks/60-gtk-css-sync`](hooks/60-gtk-css-sync)):** Cohesive `#160d0e` views, `#0e090a` sidebars & headerbars, `#3a1a1f` selection highlights, and Crown Gold / Dragonfire accents across GTK 3 & GTK 4 applications.
- **File Managers (Strata & Flea):** Live **Omarchy Quattro** theme sync for both **Strata** and **Flea**, plus a standalone [`strata.toml`](strata.toml) custom palette for Strata's theme library.
- **25 Native `2880x1800` Ornate Heraldic WebP Wallpapers (23 Landscape + 2 Alternating Editorial Portrait Tapestries, 0% Distortion, Stripped Metadata):** Strict aspect-ratio containment over a deep blood-crimson & charcoal stone-grunge backdrop (`#160d0e` / `#3a1216` / `#52181e`), framed in double-beveled forged iron/steel (`#7e7378` / `#4a4245`) and antique gold (`#d9a441`) filigree corner flourishes with clean side rails (`GAME OF THRONES // ICE & FIRE` + Plate Number & Great House color pips), alternating left/right editorial portrait layouts for Plates 24 & 25, and seamless multi-monitor edge extension via [`scripts/adapt-wallpapers.sh`](scripts/adapt-wallpapers.sh).
- **Custom Cursor Pack ([`cursors/Valyrian-Steel/`](cursors/Valyrian-Steel/)):** Dual multi-size XCursor (`24`, `32`, `48` px, 94 entries/symlinks) + native SVG Hyprcursor (`24` `.hlc` archives) featuring a forged dark-steel Valyrian dagger pointer (`#160d0e` / `#f2f4f8` / `#d9a441`) and an **8-frame rotating Ice & Fire astrolabe sun-ring wait spinner**.
- **Fastfetch Layout ([`fastfetch/`](fastfetch/)):** Minimalist Iron Throne & Astrolabe Ring ASCII emblem ([`fastfetch/game-of-thrones.txt`](fastfetch/game-of-thrones.txt)) and themed [`fastfetch/config.jsonc`](fastfetch/config.jsonc).
- **2 Lockscreen Explorer QML Presets ([`lock-designs/WesterosCenter.qml`](lock-designs/WesterosCenter.qml) & [`lock-designs/WesterosSide.qml`](lock-designs/WesterosSide.qml)):** Centered North Frost astrolabe plaque (`WesterosCenter.qml`) and asymmetric Night's Watch / Great House left-rail HUD (`WesterosSide.qml`).
- **Custom ASCII Screensaver ([`screensaver/game-of-thrones.txt`](screensaver/game-of-thrones.txt)):** UTF-8 block-art Iron Throne silhouette paired with a tracked-out `GAME OF THRONES` wordmark (`68×20`) engineered for `omarchy-screensaver` / `tte` so it never wraps in a fullscreen terminal.

---

## Desktop Showcase

<div align="center">
  <img src="preview.png" alt="Game of Thrones — Ice & Fire Edition Desktop Showcase" width="100%" />
  <br />
  <em>Omarchy 4.6 desktop featuring Plate 01 (<code>01-song-of-ice-and-fire.webp</code>), Ice-to-Fire 45° active window border, themed shell bar, Game of Thrones fastfetch layout, and Great Houses ANSI palette</em>
</div>

---

## Color Palette — Ice & Fire / Great Houses

All foreground and semantic accent colors are contrast-validated on **Deep Blood-Crimson Charcoal** (`#160d0e`) via `omarchy agent look theme` (`problems: none`). Primary text exceeds WCAG AAA (`13.39:1` / `17.37:1`), and every semantic accent meets WCAG readability guidelines.

| Role | Name | Hex | Contrast on `#160d0e` |
| :--- | :--- | :---: | :---: |
| Background (`color0`) | Deep Blood-Crimson Charcoal | `#160d0e` | — |
| Dark / Secondary Surface | Obsidian Dragonglass | `#0e090a` | — |
| Raised Surface (`color8`) | Forged Ash-Steel | `#2d2224` | — |
| Selection Background | Deep Lannister Crimson | `#3a1a1f` | `10.91:1` (fg on sel) |
| Foreground (`color7`) | Weathered Steel | `#d4d8e0` | `13.39:1` (AAA) |
| Bright Foreground (`color15`) | North Frost | `#f2f4f8` | `17.37:1` (AAA) |
| Muted / Dark Foreground | Castle Stone | `#7e7378` | `4.20:1` (AA-Large) |
| Red (`color1` / `color9`) | Dragonfire Crimson | `#c93b3b` / `#e85656` | `3.80:1` / `5.37:1` |
| Blue (`color4` / `color12`) | Glacial Wall Blue / House Stark | `#4d88c4` / `#6ca8e6` | `5.13:1` / `7.63:1` (AAA) |
| Yellow / Gold (`color3` / `color11`) | Crown Gold | `#d9a441` / `#f0be59` | `8.50:1` / `11.12:1` (AAA) |
| Cyan (`color6` / `color14`) | Ice Cyan | `#4ea3b5` / `#6ec4d6` | `6.58:1` / `9.59:1` (AAA) |
| Green (`color2` / `color10`) | Wildfire Emerald | `#4c9678` / `#66b896` | `5.41:1` / `8.07:1` (AAA) |
| Magenta (`color5` / `color13`) | Royal Plum | `#94639e` / `#b37ebf` | `4.13:1` / `6.06:1` (AA+) |
| Hyprland Active Border | Ice-to-Fire Gradient (`45deg`) | `#6ca8e6` → `#d9a441` → `#c93b3b` | — |

---

## Wallpaper Collection (`2880x1800` Ornate Heraldic WebP • 23 Landscape + 2 Portrait Plates)

All **25 curated wallpapers** in [`backgrounds/`](backgrounds/) (**23 landscape plates** + **2 alternating left/right editorial portrait tapestries**) are rendered at native `2880x1800` (16:10) as crisp WebP (`-quality 82`, stripped metadata) with strict aspect-ratio containment (zero cropping or stretching) over a deep blood-crimson & charcoal stone-grunge backdrop (`#160d0e`), double-beveled forged iron/steel & antique gold filigree corner flourishes, clean vertical rails, and pure `#160d0e` outer perimeter edges for seamless multi-monitor adaptation.

<div align="center">

#### Hero Plate 01 — *A Song of Ice and Fire*

[![Plate 01 A Song of Ice and Fire](assets/preview-01-song-of-ice-and-fire.webp)](backgrounds/01-song-of-ice-and-fire.webp)

</div>

| `PLATE 02 // The Iron Throne Awakens` | `PLATE 03 // Great Houses of Westeros` | `PLATE 04 // The King in the North` |
| :---: | :---: | :---: |
| [![Plate 02](assets/preview-02-iron-throne-dragon-awakens.webp)](backgrounds/02-iron-throne-dragon-awakens.webp) | [![Plate 03](assets/preview-03-great-houses-of-westeros.webp)](backgrounds/03-great-houses-of-westeros.webp) | [![Plate 04](assets/preview-04-king-in-the-north.webp)](backgrounds/04-king-in-the-north.webp) |

| `PLATE 05 // Breaker of Chains` | `PLATE 06 // Wings of the Dragon` | `PLATE 07 // Blue Flame of the North` |
| :---: | :---: | :---: |
| [![Plate 05](assets/preview-05-queen-of-dragons-throne.webp)](backgrounds/05-queen-of-dragons-throne.webp) | [![Plate 06](assets/preview-06-mother-of-dragons-wings.webp)](backgrounds/06-mother-of-dragons-wings.webp) | [![Plate 07](assets/preview-07-night-king-blue-flame.webp)](backgrounds/07-night-king-blue-flame.webp) |

| `PLATE 08 // The Long Night` | `PLATE 09 // Drogon Unleashed` | `PLATE 10 // Flight Over the Frostfangs` |
| :---: | :---: | :---: |
| [![Plate 08](assets/preview-08-ice-and-valyrian-steel.webp)](backgrounds/08-ice-and-valyrian-steel.webp) | [![Plate 09](assets/preview-09-drogon-field-of-fire.webp)](backgrounds/09-drogon-field-of-fire.webp) | [![Plate 10](assets/preview-10-ice-dragon-flight.webp)](backgrounds/10-ice-dragon-flight.webp) |

| `PLATE 11 // Fire and Blood` | `PLATE 12 // Shadow Over Old Valyria` | `PLATE 13 // The Three-Eyed Raven` |
| :---: | :---: | :---: |
| [![Plate 11](assets/preview-11-daenerys-and-drogon.webp)](backgrounds/11-daenerys-and-drogon.webp) | [![Plate 12](assets/preview-12-valyria-dragon-mist.webp)](backgrounds/12-valyria-dragon-mist.webp) | [![Plate 13](assets/preview-13-three-eyed-raven-throne.webp)](backgrounds/13-three-eyed-raven-throne.webp) |

| `PLATE 14 // Winter Is Coming` | `PLATE 15 // Bastard of Winterfell` | `PLATE 16 // Longclaw of Castle Black` |
| :---: | :---: | :---: |
| [![Plate 14](assets/preview-14-winter-is-coming-direwolf.webp)](backgrounds/14-winter-is-coming-direwolf.webp) | [![Plate 15](assets/preview-15-jon-snow-and-ghost.webp)](backgrounds/15-jon-snow-and-ghost.webp) | [![Plate 16](assets/preview-16-winter-has-come-longclaw.webp)](backgrounds/16-winter-has-come-longclaw.webp) |

| `PLATE 17 // Gaze of the Long Night` | `PLATE 18 // Shores of Dragonstone` | `PLATE 19 // Storm Beyond the Wall` |
| :---: | :---: | :---: |
| [![Plate 17](assets/preview-17-gaze-of-the-night-king.webp)](backgrounds/17-gaze-of-the-night-king.webp) | [![Plate 18](assets/preview-18-shores-of-dragonstone.webp)](backgrounds/18-shores-of-dragonstone.webp) | [![Plate 19](assets/preview-19-viserion-storm-of-ice.webp)](backgrounds/19-viserion-storm-of-ice.webp) |

| `PLATE 20 // Battle of the Bastards` | `PLATE 21 // Rangers Beyond the Wall` | `PLATE 22 // Sigils of the Realm` |
| :---: | :---: | :---: |
| [![Plate 20](assets/preview-20-battle-of-the-bastards.webp)](backgrounds/20-battle-of-the-bastards.webp) | [![Plate 21](assets/preview-21-rangers-beyond-the-wall.webp)](backgrounds/21-rangers-beyond-the-wall.webp) | [![Plate 22](assets/preview-22-four-great-sigils.webp)](backgrounds/22-four-great-sigils.webp) |

<div align="center">

| `PLATE 23 // Banner of House Stark` |
| :---: |
| [![Plate 23](assets/preview-23-stark-winter-banner.webp)](backgrounds/23-stark-winter-banner.webp) |

</div>

#### Alternating Editorial Portrait Tapestries (Left / Right Composition)

| `PLATE 24 // The Northern Expedition` *(Left-Aligned)* | `PLATE 25 // Chronicle of Ice & Fire` *(Right-Aligned)* |
| :---: | :---: |
| [![Plate 24](assets/preview-24-fellowship-of-the-north.webp)](backgrounds/24-fellowship-of-the-north.webp) | [![Plate 25](assets/preview-25-realm-of-ice-and-fire.webp)](backgrounds/25-realm-of-ice-and-fire.webp) |

See [`CREDITS.md`](CREDITS.md) for the complete plate index and artwork attribution.

---

## Custom Cursor Pack — `Valyrian-Steel`

<div align="center">
  <img src="assets/cursor-preview.webp" alt="Valyrian-Steel Custom Cursor Pack Preview" width="100%" />
</div>

The bundled **`Valyrian-Steel`** cursor pack ships both **multi-size XCursor** (`24`, `32`, `48` px, 94 entries & symlinks) and **native SVG Hyprcursor** (`.hlc`) archives with `index.theme` and `manifest.hl` metadata:
- **Pointer (`default` / `left_ptr`):** Forged dark-steel Valyrian dagger (`#160d0e` blade core, `#f2f4f8` North Frost honed edge, `#d9a441` Crown Gold crossguard & pommel).
- **Animated Wait Spinner (`wait` / `progress`):** 8-frame rotating Ice & Fire astrolabe sun-ring (`#6ca8e6` Glacial Blue, `#d9a441` Crown Gold, and `#c93b3b` Dragonfire Crimson).

```bash
mkdir -p ~/.local/share/icons ~/.icons
cp -a cursors/Valyrian-Steel ~/.local/share/icons/Valyrian-Steel
cp -a cursors/Valyrian-Steel ~/.icons/Valyrian-Steel
hyprctl setcursor Valyrian-Steel 24
```

---

## Lockscreen Explorer QML Presets

Two custom QML lockscreen presets are included in [`lock-designs/`](lock-designs/) for **Omarchy Lockscreen Explorer**:

| `WesterosCenter.qml` — Centered Astrolabe Plaque | `WesterosSide.qml` — Night's Watch / House Banner HUD |
| :---: | :---: |
| ![WesterosCenter Lockscreen Preview](assets/lockscreen-westeros-center.webp) | ![WesterosSide Lockscreen Preview](assets/lockscreen-westeros-side.webp) |
| Centered North Frost (`#f2f4f8`) clock framed by ornate Crown Gold (`#d9a441`) astrolabe rings and Ice-to-Fire divider rules on `#160d0e`. | Asymmetric bottom-left Night's Watch / Great House banner HUD with Glacial Blue (`#6ca8e6`), Crown Gold (`#d9a441`), and Dragonfire Crimson (`#c93b3b`) accents. |

```bash
mkdir -p ~/.config/omarchy/lock-designs
cp lock-designs/WesterosCenter.qml lock-designs/WesterosSide.qml ~/.config/omarchy/lock-designs/
omarchy-shell lock rescanDesigns
```

---

## Custom ASCII Screensaver

<div align="center">
  <img src="assets/screensaver-preview.webp" alt="Game of Thrones Custom ASCII Screensaver Preview" width="88%" />
</div>

[`screensaver/game-of-thrones.txt`](screensaver/game-of-thrones.txt) features a block-art **Iron Throne** silhouette paired with a tracked-out `GAME OF THRONES` wordmark (`68×20` UTF-8) sized cleanly for `omarchy-screensaver` / `tte` so it never wraps in a fullscreen terminal.

```bash
cp ~/.config/omarchy/branding/screensaver.txt ~/.config/omarchy/branding/screensaver.txt.bak.$(date +%Y%m%d-%H%M%S)
cp screensaver/game-of-thrones.txt ~/.config/omarchy/branding/screensaver.txt
```

---

## Fastfetch Layout

[`fastfetch/game-of-thrones.txt`](fastfetch/game-of-thrones.txt) and [`fastfetch/config.jsonc`](fastfetch/config.jsonc) pair a minimalist Iron Throne & Astrolabe Ring emblem with true-color Ice & Fire system telemetry.

```bash
mkdir -p ~/.config/fastfetch
cp fastfetch/config.jsonc fastfetch/game-of-thrones.txt ~/.config/fastfetch/
fastfetch
```

---

## Discord / Vencord Theme

A self-contained [`vencord.theme.css`](vencord.theme.css) theme file (compatible with **Vencord**, **Vesktop**, and **BetterDiscord**, with zero external `@import` dependencies) is included at the repository root to match **Game of Thrones — Ice & Fire**'s blood-crimson charcoal surfaces and antique gold accents.

1. Copy [`vencord.theme.css`](vencord.theme.css) into your Discord client's `themes/` directory (for example `~/.config/vesktop/themes/`, `~/.config/Vencord/themes/`, or `~/.config/BetterDiscord/themes/`):
   ```bash
   # Example for Vesktop (adjust path for Vencord or BetterDiscord)
   mkdir -p ~/.config/vesktop/themes
   cp vencord.theme.css ~/.config/vesktop/themes/game-of-thrones.theme.css
   ```
2. Open Discord/Vesktop → **Settings → Themes** (or **Vencord → Themes**) and toggle **Game of Thrones — Ice & Fire** on.

---

## Installation

### Option 1: Omarchy CLI (Recommended)

```bash
omarchy-theme-install https://github.com/techaeris/omarchy-theme-game-of-thrones
```

### Option 2: Manual / Full Local Install (Includes Multi-Monitor Adapter, GTK Hook & Strata Palette)

```bash
git clone https://github.com/techaeris/omarchy-theme-game-of-thrones.git
cd omarchy-theme-game-of-thrones
./install.sh
omarchy-theme-set game-of-thrones
```

### Using Tern?

This theme works automatically with **[Omarchy for Tern](https://github.com/acrogenesis/tern-omarchy)** by [@acrogenesis](https://github.com/acrogenesis). Install the plugin once inside Tern and it will sync your tabs, sidebar, cursor, selection, and all 16 ANSI colors live whenever you switch Omarchy themes:

```bash
tern plugin install github.com/acrogenesis/tern-omarchy
```

---

## License & Credits

- **License:** [MIT License](LICENSE) covers all theme configurations, color palettes, scripts, cursor builders and cursor packs, Lockscreen Explorer QML presets, fastfetch art, custom ASCII screensaver, and ornate heraldic framing overlays.
- **Wallpaper Attribution:** Curated *Game of Thrones* wallpapers featured inside [`backgrounds/`](backgrounds/) are credited to their respective artists, illustrators, and rights holders (see [`CREDITS.md`](CREDITS.md)).

---

<div align="center">

Explore more custom Omarchy themes at **[techaeris.com/omarchy-themes-github](https://techaeris.com/omarchy-themes-github/)**

</div>
