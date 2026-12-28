# ⚔ Emberveil : Árnyékparázs — Chronicles of the Rift

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Textual TUI](https://img.shields.io/badge/TUI-Textual-purple.svg)](https://textual.textualize.io/)

**Saját világú, nyílt forráskódú (MIT), kétnyelvű (`Magyar` / `English`, élőben váltható `F8`-cal) Terminálos Akció-RPG (TUI)** Python + Textual alapokon, négyzetes (2 karakter/mező) 24-bites RGB fáklyafénnyel és `F7`-tel váltható **Retro Unicode / Színes Sprite** grafikával.

---

## 🚀 Telepítés / Installation

### 1. Egyparancsos telepítés GitHubról (`pipx` vagy `uv`) / One-Command Install
```bash
# uv-vel (ajánlott / recommended):
uv tool install git+https://github.com/istvanpasztor/emberveil.git

# vagy pipx-szel:
pipx install git+https://github.com/istvanpasztor/emberveil.git

# Indítás bárhonnan / Run from anywhere:
emberveil
emberveil --lang en --gfx sprite
```

### 2. Helyi telepítés klónozott repóból / Local Install from Source
```bash
git clone https://github.com/istvanpasztor/emberveil.git
cd emberveil
python3 -m venv .venv
./.venv/bin/pip install .

# Indítás a telepített CLI paranccsal:
./.venv/bin/emberveil
```

*(A mentések automatikusan a felhasználói adatmappába kerülnek — pl. Linuxon `~/.local/share/emberveil/savegame.json` —, a pontos hely lekérdezhető az `emberveil --print-save-path` paranccsal.)*

---

## Magyar Áttekintés
- **Négyzetes (2 karakter széles) 24-bites RGB térkép + `F7` Grafikai Módváltás:**
  - **Retro Unicode mód (`@ `, `w `, `W★`, `♔♛`, `▓▓`):** Arányos négyzetes szobák, pislákoló RGB fáklyafény-háttérrel és kőpadló-textúrával.
  - **Színes Sprite / Ikon mód (`🤺`/`🧙`/`🧝`/`🔧`, `🐺`, `💀`, `👑`, `🐉`, `💎`, `🌀`):** Bármikor élőben átkapcsolható **`F7`**-tel!
- **Dinamikus Veszélyességi Színkódolás (5 fokozat):** Az ellenfelek színe (Sprite módban a háttér-aurájuk is) valós időben mutatja az erősségüket a hősöd pillanatnyi sebzéséhez, páncéljához és életerejéhez képest:
  - 🟢 **Zöld (`#3fb950`)** – *Gyenge / Könnyű préda*
  - 🟡 **Sárga (`#e3b341`)** – *Mérsékelt ellenfél*
  - 🟠 **Narancs (`#ff8c24`)** – *Erős / Óvatosan*
  - 🔴 **Élénkpiros (`#ff4444`)** – *Veszélyes: esélyes, hogy legyőz!*
  - 💀 **Mélyvörös (`#ff1744`)** – *Halálos: jelenlegi állapotodban legyőzne!*
- **Élő nyelvváltás (`F8` vagy főmenü gomb):** A teljes felület, a kasztok, a képességek, a küldetések, a szörnyek és **a hátizsákban lévő tárgyak nevei is** valós időben váltanak magyar és angol nyelv között.
- **4 saját Hivatás (Kaszt):** **Parázslovag (*Pyreblade*)**, **Csillagszövő (*Astral Weaver*)**, **Árnyvadász (*Umbral Stalker*)** és **Óramű-Mester (*Clockwork Savant*)** önműködő **Étertornyokkal (`Ŧ` / `🗼`)**.
- **Hasadék-Rezonancia (`[R]`):** `100%` töltésnél az **`R`** gombbal elsüthető a **Hasadék-Kitörés (*Rift Overdrive*)** területi kábítással, gyógyulással és harci turbóval.

---

## English Overview
- **Square (2-char) 24-bit RGB Lighting + Live `F7` Graphics Toggle:** Switch anytime via **`F7`** between **Retro Unicode (`@ `, `W★`, `▓▓`)** and **Color Sprites (`🤺`, `🧙`, `🐺`, `👑`, `💎`, `🌀`)** over warm distance-shaded RGB torchlight.
- **Real-Time 5-Tier Threat Coloring:** Enemy glyph colors (and tile auras in Sprite Mode) dynamically reflect a live duel simulation against your current stats & HP—from **Green** (*Weak*) → **Yellow** (*Moderate*) → **Orange** (*Tough*) → **Bright Red** (*High Risk*) → **Deep Crimson** (*Will defeat you!*).
- **Live Bilingual Toggle (`F8`):** Instant switch between **English** and **Hungarian**, including dynamic translation of existing inventory items!

---

## CLI Kapcsolók / CLI Flags
```text
emberveil                   # Indítás magyarul, Retro RGB módban
emberveil --lang en         # Start in English
emberveil --gfx sprite      # Start in Color Sprite/Emoji mode
emberveil --print-save-path # Mentési fájl útvonalának kiírása
emberveil --reset-save      # Mentés törlése és tiszta indulás
emberveil --version         # Verziószám kiírása
```

## Licenc / License
MIT License — see [LICENSE](LICENSE).
