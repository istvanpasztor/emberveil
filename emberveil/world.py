"""2D négyzetes (2 karakter/mező) RGB világmotor: fáklyafény, Retro/Sprite mód és dinamikus veszélyességi színezés."""

from __future__ import annotations

from dataclasses import dataclass
import math
import random
from typing import Dict, List, Optional, Set, Tuple

from rich.cells import cell_len
from rich.text import Text

from .i18n import tr
from .models import (
    DIFFICULTIES,
    GEM_COLORS,
    RARITIES,
    Hero,
    Item,
    Quest,
    SkillDef,
    gem_display_name,
    gem_key,
    generate_item,
)


def cell2(glyph: str) -> str:
    """Garantálja, hogy minden térképcsempe pontosan 2 terminál-oszlop széles legyen."""
    w = cell_len(glyph)
    if w == 2:
        return glyph
    if w == 1:
        return glyph + " "
    if w == 0:
        return "  "
    # Ha >2 (pl. összetett szekvencia), levágjuk az első karakterre és igazítjuk
    first = glyph[0]
    return first if cell_len(first) == 2 else (first + " ")


def lerp_hex(rgb_a: Tuple[int, int, int], rgb_b: Tuple[int, int, int], t: float) -> str:
    t = max(0.0, min(1.0, t))
    r = int(round(rgb_a[0] + (rgb_b[0] - rgb_a[0]) * t))
    g = int(round(rgb_a[1] + (rgb_b[1] - rgb_a[1]) * t))
    b = int(round(rgb_a[2] + (rgb_b[2] - rgb_a[2]) * t))
    return f"#{r:02x}{g:02x}{b:02x}"


@dataclass(frozen=True)
class ThreatAssessment:
    key: str
    fg: str
    retro_bg: Optional[str]  # Extra sötétvörös háttérkiemelés a halálos ellenfeleknek Retro módban
    sprite_bg: str           # Háttér-aura Sprite/Emoji módban, hogy az erősség ott is azonnal látsszon!
    label_hu: str
    label_en: str

    def label(self, lang: str) -> str:
        return self.label_en if lang == "en" else self.label_hu


THREAT_TIERS: Dict[str, ThreatAssessment] = {
    "trivial": ThreatAssessment(
        "trivial", "#3fb950", None, "#11331d",
        "[#3fb950]■ Gyenge (Könnyű)[/]", "[#3fb950]■ Weak (Easy)[/]",
    ),
    "moderate": ThreatAssessment(
        "moderate", "#e3b341", None, "#332a10",
        "[#e3b341]■ Mérsékelt[/]", "[#e3b341]■ Moderate[/]",
    ),
    "dangerous": ThreatAssessment(
        "dangerous", "#ff8c24", None, "#45210a",
        "[#ff8c24]■ Erős (Óvatosan)[/]", "[#ff8c24]■ Tough (Caution)[/]",
    ),
    "deadly": ThreatAssessment(
        "deadly", "#ff4444", "#2b0909", "#631212",
        "[bold #ff4444]■ PIROS (Esélyes, hogy legyőz!)[/]", "[bold #ff4444]■ RED (High chance to defeat you!)[/]",
    ),
    "lethal": ThreatAssessment(
        "lethal", "#ff1744", "#47040e", "#82061a",
        "[bold #ff1744 on #3b040c]■ VÖRÖS (Legyőz!)[/]", "[bold #ff1744 on #3b040c]■ CRIMSON (Will defeat you!)[/]",
    ),
}


def assess_enemy_threat(hero: Hero, enemy: "Enemy") -> ThreatAssessment:
    """Kiszámolja az ellenfél veszélyességét a hős pillanatnyi ÉP-je, sebzése és páncélja alapján."""
    st = hero.computed_stats()
    crit_mult = 1.0 + (st["crit_chance"] / 100.0) * ((st["crit_dmg"] / 100.0) - 1.0)
    hero_dps = max(1.0, st["damage"] * 1.22 * crit_mult)
    ticks_to_kill = max(1.0, enemy.hp / hero_dps)

    enemy_hit = max(1.0, enemy.damage * (1.0 - st["dmg_reduction"] / 100.0))
    if enemy.attack_range > 1:
        enemy_hit *= 1.15

    expected_hp_loss = ticks_to_kill * enemy_hit
    ratio = expected_hp_loss / max(1.0, float(hero.hp))

    if ratio < 0.038:
        return THREAT_TIERS["trivial"]
    if ratio < 0.15:
        return THREAT_TIERS["moderate"]
    if ratio < 0.48:
        return THREAT_TIERS["dangerous"]
    if ratio < 0.98:
        return THREAT_TIERS["deadly"]
    return THREAT_TIERS["lethal"]


@dataclass(frozen=True)
class EnemyTemplate:
    names: Dict[str, str]
    symbol: str
    sprite: str
    color: str
    hp_mult: float
    dmg_mult: float
    attack_range: int


@dataclass(frozen=True)
class ZoneDef:
    index: int
    key: str
    names: Dict[str, str]
    rec_level: int
    floor_lit_rgb: Tuple[int, int, int]
    floor_far_rgb: Tuple[int, int, int]
    wall_lit_rgb: Tuple[int, int, int]
    wall_far_rgb: Tuple[int, int, int]
    enemies: List[EnemyTemplate]
    boss_names: Dict[str, str]
    boss_symbol: str
    boss_sprite: str
    boss_color: str

    def name(self, lang: str) -> str:
        return self.names.get(lang, self.names["hu"])

    def boss_name(self, lang: str) -> str:
        return self.boss_names.get(lang, self.boss_names["hu"])


ZONES: List[ZoneDef] = [
    ZoneDef(
        0,
        "cinderwood",
        {"hu": "Üszkös Liget", "en": "Cinderwood Hollow"},
        1,
        (46, 38, 24),
        (17, 22, 18),
        (92, 118, 66),
        (38, 52, 30),
        [
            EnemyTemplate({"hu": "Hamufarkas", "en": "Ashfang Wolf"}, "w", "🐺", "grey78", 0.75, 0.75, 1),
            EnemyTemplate({"hu": "Üszkös Fosztogató", "en": "Cinder Marauder"}, "m", "👺", "bright_green", 1.0, 0.95, 1),
            EnemyTemplate({"hu": "Hasadék-Kultista", "en": "Rift Cultist"}, "c", "🔮", "medium_orchid1", 0.9, 1.15, 3),
        ],
        {"hu": "Vargmor, a Hamufarkas", "en": "Vargmor the Ashfang"},
        "W",
        "👑",
        "bright_red",
    ),
    ZoneDef(
        1,
        "ossuary",
        {"hu": "Néma Kripták", "en": "Silent Ossuary"},
        4,
        (38, 38, 52),
        (15, 17, 26),
        (78, 102, 148),
        (34, 44, 68),
        [
            EnemyTemplate({"hu": "Csontőr", "en": "Ossuary Guard"}, "s", "💀", "white", 1.05, 1.0, 1),
            EnemyTemplate({"hu": "Síri Íjász", "en": "Crypt Marksman"}, "a", "🏹", "khaki1", 0.85, 1.2, 4),
            EnemyTemplate({"hu": "Éterlidérc", "en": "Aether Wraith"}, "L", "👻", "cyan1", 1.25, 1.15, 2),
        ],
        {"hu": "Malakor, a Csontkormányzó", "en": "Malakor the Bone Regent"},
        "♔",
        "👑",
        "bright_cyan",
    ),
    ZoneDef(
        2,
        "mire",
        {"hu": "Suttogó Láp", "en": "Whispering Mire"},
        7,
        (28, 46, 38),
        (12, 22, 19),
        (58, 126, 98),
        (24, 56, 44),
        [
            EnemyTemplate({"hu": "Lápi Korcs", "en": "Mire Stalker"}, "l", "🦎", "chartreuse3", 1.05, 1.05, 1),
            EnemyTemplate({"hu": "Ködboszorkány", "en": "Mist Hag"}, "h", "🔮", "orchid1", 0.95, 1.30, 4),
            EnemyTemplate({"hu": "Spóragólem", "en": "Spore Hulk"}, "G", "🍄", "spring_green2", 1.45, 1.15, 1),
        ],
        {"hu": "Sylvara, a Ködök Anyja", "en": "Sylvara, Mother of Mists"},
        "Ψ",
        "🔱",
        "magenta1",
    ),
    ZoneDef(
        3,
        "aetherforge",
        {"hu": "Éterkohó Csarnoka", "en": "Aetherforge Vaults"},
        10,
        (54, 38, 24),
        (22, 16, 12),
        (168, 108, 46),
        (68, 42, 18),
        [
            EnemyTemplate({"hu": "Óramű Őrszem", "en": "Clockwork Warden"}, "o", "🤖", "gold3", 1.10, 1.10, 1),
            EnemyTemplate({"hu": "Ívvető Automata", "en": "Arc Construct"}, "k", "⚡", "dark_orange", 1.05, 1.30, 3),
            EnemyTemplate({"hu": "Obszidián Kolosszus", "en": "Obsidian Juggernaut"}, "J", "🗿", "grey82", 1.55, 1.20, 1),
        ],
        {"hu": "Kronosz-IX Gólem", "en": "Chronos-IX Automaton"},
        "⚙",
        "👑",
        "gold1",
    ),
    ZoneDef(
        4,
        "riftheart",
        {"hu": "A Hasadék Szíve", "en": "Heart of the Rift"},
        14,
        (58, 24, 36),
        (22, 10, 16),
        (168, 48, 68),
        (68, 18, 28),
        [
            EnemyTemplate({"hu": "Ürességfatty", "en": "Voidspawn"}, "v", "👿", "bright_red", 1.20, 1.25, 1),
            EnemyTemplate({"hu": "Csillagfaló Árny", "en": "Star-Eater Shade"}, "s", "🌑", "deep_pink2", 1.05, 1.40, 4),
            EnemyTemplate({"hu": "Hasadéksárkány", "en": "Rift Wyrm"}, "D", "🐉", "orange_red1", 1.55, 1.35, 2),
        ],
        {"hu": "Xal'korath, a Hasadékfaló", "en": "Xal'korath the Rift-Eater"},
        "Đ",
        "🐉",
        "bright_yellow",
    ),
]


@dataclass
class Enemy:
    uid: int
    names: Dict[str, str]
    symbol: str
    sprite: str
    color: str
    x: int
    y: int
    max_hp: int
    hp: int
    damage: int
    attack_range: int
    xp_reward: int
    is_elite: bool = False
    is_boss: bool = False
    stun_ticks: int = 0
    slow_ticks: int = 0
    move_skip: bool = False

    def name(self, lang: str) -> str:
        base = self.names.get(lang, self.names["hu"])
        if self.is_elite and not self.is_boss:
            pref = "Elite " if lang == "en" else "Elit "
            return pref + base
        return base

    def retro_tile(self) -> str:
        if self.is_boss:
            return cell2(self.symbol + "♛")
        if self.is_elite:
            return cell2(self.symbol.upper() + "★")
        return cell2(self.symbol)


@dataclass
class GroundDrop:
    x: int
    y: int
    kind: str  # "gold", "shards", "potion", "gem", "item"
    symbol: str
    sprite: str
    color: str
    amount: int = 0
    gem_key: str = ""
    item: Optional[Item] = None


@dataclass
class Turret:
    x: int
    y: int
    ttl: int
    damage: int


@dataclass
class VisualFX:
    symbol: str
    sprite: str
    color: str
    ttl: int


class GameWorld:
    """Négyzetes (2 karakter/mező) 2D térképmotor RGB fáklyafénnyel és veszélyességi színkódolással."""

    def __init__(self, hero: Hero) -> None:
        self.hero = hero
        self.in_town: bool = True
        self.current_zone_idx: int = min(hero.highest_zone_unlocked, len(ZONES) - 1)
        self.floor_number: int = 1
        self.width: int = 28
        self.height: int = 12
        self.tiles: List[List[str]] = []
        self.torches: Set[Tuple[int, int]] = set()
        self.hero_x: int = 13
        self.hero_y: int = 6
        self.explored: Set[Tuple[int, int]] = set()
        self.visible: Set[Tuple[int, int]] = set()
        self.enemies: List[Enemy] = []
        self.drops: List[GroundDrop] = []
        self.turrets: List[Turret] = []
        self.fx: Dict[Tuple[int, int], VisualFX] = {}
        self.npcs: Dict[Tuple[int, int], Tuple[str, str, str, str]] = {}
        # (x, y) -> (retro_sym, sprite_sym, color, action)
        self.portals: Dict[Tuple[int, int], str] = {}
        self.logs: List[str] = []
        self.paused: bool = False
        self._enemy_seq: int = 1
        self._tick_phase: int = 0

        if self.hero.active_quest is None:
            self.assign_new_quest()
        self.enter_town(welcome=True)

    @property
    def lang(self) -> str:
        return self.hero.language

    def log(self, msg: str) -> None:
        self.logs.append(msg)
        if len(self.logs) > 80:
            self.logs = self.logs[-80:]

    def quest_title(self, q: Quest) -> str:
        zname = ZONES[min(q.target_zone_idx, len(ZONES) - 1)].name(self.lang)
        return f"Purge Rift: {zname}" if self.lang == "en" else f"Tisztítsd meg: {zname}"

    def assign_new_quest(self) -> Quest:
        z_idx = min(self.hero.highest_zone_unlocked, len(ZONES) - 1)
        zone = ZONES[z_idx]
        lvl = max(self.hero.level, zone.rec_level)
        kills = 8 + z_idx * 3
        q = Quest(
            uid=f"q_{random.randint(1000, 9999)}",
            target_zone_idx=z_idx,
            target_kills=kills,
            boss_required=True,
            reward_gold=110 + lvl * 45,
            reward_xp=130 + lvl * 65,
            reward_shards=30 + z_idx * 15,
        )
        self.hero.active_quest = q
        return q

    def try_claim_quest(self) -> str:
        q = self.hero.active_quest
        if q is None:
            nq = self.assign_new_quest()
            if self.lang == "en":
                return f"? New Contract accepted: {self.quest_title(nq)}!"
            return f"? Új megbízás felvéve: {self.quest_title(nq)}!"
        if not q.is_ready():
            if self.lang == "en":
                bt = " (Boss defeated!)" if q.boss_done else " (+ Slay Rift Boss)"
                return f"? Contract active: {self.quest_title(q)} — {q.progress_kills}/{q.target_kills} foes{bt}"
            bt = " (Főellenség legyőzve!)" if q.boss_done else " (+ Főellenség legyőzése)"
            return f"? Megbízás folyamatban: {self.quest_title(q)} — {q.progress_kills}/{q.target_kills} lény{bt}"

        self.hero.gold += q.reward_gold
        self.hero.astral_shards += q.reward_shards
        lvl_msgs = self.hero.gain_xp(q.reward_xp)
        if self.lang == "en":
            msg = f"? CONTRACT COMPLETE! +{q.reward_gold} Gold, +{q.reward_shards} Astral Shards, +{q.reward_xp} XP!"
        else:
            msg = f"? MEGBÍZÁS TELJESÍTVE! +{q.reward_gold} Arany, +{q.reward_shards} Csillagszilánk, +{q.reward_xp} XP!"
        self.log(f"[bold gold1]{msg}[/]")
        for m in lvl_msgs:
            self.log(f"[bold bright_yellow]{m}[/]")
        nq = self.assign_new_quest()
        if self.lang == "en":
            self.log(f"[cyan]? New Contract: {self.quest_title(nq)}[/]")
        else:
            self.log(f"[cyan]? Új megbízás: {self.quest_title(nq)}[/]")
        return msg

    # --- Parázsvár / Emberhold (28x12 négyzetes csempe = 56 oszlop széles!) ---
    def enter_town(self, welcome: bool = False) -> None:
        self.in_town = True
        self.width = 28
        self.height = 12
        self.tiles = [["." for _ in range(self.width)] for _ in range(self.height)]
        for x in range(self.width):
            self.tiles[0][x] = "#"
            self.tiles[self.height - 1][x] = "#"
        for y in range(self.height):
            self.tiles[y][0] = "#"
            self.tiles[y][self.width - 1] = "#"

        for px, py in [(6, 3), (21, 3), (6, 8), (21, 8)]:
            self.tiles[py][px] = "#"

        self.torches = {(6, 4), (21, 4), (6, 7), (21, 7)}
        self.enemies.clear()
        self.drops.clear()
        self.turrets.clear()
        self.fx.clear()
        self.portals.clear()
        self.npcs = {
            (14, 6): ("⚕", "⛲", "bright_cyan", "heal"),
            (8, 5): ("⚒", "🔨", "dark_orange", "forge"),
            (8, 8): ("?", "📜", "bright_yellow", "quest"),
            (19, 5): ("⚖", "🎁", "gold1", "merchant"),
        }
        self.portals[(23, 6)] = "enter_dungeon"

        self.hero_x, self.hero_y = 12, 6
        self.hero.full_restore()
        self.explored = {(x, y) for x in range(self.width) for y in range(self.height)}
        self.visible = set(self.explored)
        if welcome:
            if self.lang == "en":
                self.log(
                    "[bold gold1]Welcome to Emberhold![/] "
                    "Move: [bold]WASD / Arrows[/] | Toggle Retro/Sprite graphics: [bold]F7[/] | Lang: [bold]F8[/]"
                )
            else:
                self.log(
                    "[bold gold1]Üdvözlünk Parázsvárban![/] "
                    "Mozgás: [bold]WASD / Nyilak[/] | Retro/Sprite grafika váltása: [bold]F7[/] | Nyelv: [bold]F8[/]"
                )
        else:
            if self.lang == "en":
                self.log("[bright_cyan]Returned safely to Emberhold. Health and resources restored![/]")
            else:
                self.log("[bright_cyan]Visszatértél Parázsvár biztonságába. Életerőd feltöltődött![/]")

    # --- Hasadék-kazamata generálása ---
    def enter_dungeon(self, zone_idx: Optional[int] = None) -> None:
        if zone_idx is not None:
            self.current_zone_idx = max(0, min(zone_idx, len(ZONES) - 1))
        zone = ZONES[self.current_zone_idx]
        diff = DIFFICULTIES[self.hero.selected_difficulty]

        self.in_town = False
        self.width = 44
        self.height = 24
        self.tiles = [["#" for _ in range(self.width)] for _ in range(self.height)]
        self.torches.clear()
        self.enemies.clear()
        self.drops.clear()
        self.turrets.clear()
        self.fx.clear()
        self.npcs.clear()
        self.portals.clear()
        self.explored.clear()
        self.visible.clear()

        rooms: List[Tuple[int, int, int, int]] = []
        for _ in range(24):
            rw = random.randint(5, 8)
            rh = random.randint(5, 7)
            rx = random.randint(2, self.width - rw - 3)
            ry = random.randint(2, self.height - rh - 3)
            overlap = any(
                rx < ox + ow + 2 and rx + rw + 2 > ox and ry < oy + oh + 2 and ry + rh + 2 > oy
                for ox, oy, ow, oh in rooms
            )
            if not overlap:
                rooms.append((rx, ry, rw, rh))
                for yy in range(ry, ry + rh):
                    for xx in range(rx, rx + rw):
                        self.tiles[yy][xx] = "."
                self.torches.add((rx, ry))
            if len(rooms) >= 7:
                break

        if len(rooms) < 3:
            rooms = [(3, 3, 8, 6), (18, 8, 9, 7), (31, 13, 9, 7)]
            for rx, ry, rw, rh in rooms:
                for yy in range(ry, ry + rh):
                    for xx in range(rx, rx + rw):
                        self.tiles[yy][xx] = "."
                self.torches.add((rx, ry))

        centers = [(rx + rw // 2, ry + rh // 2) for rx, ry, rw, rh in rooms]
        for i in range(len(centers) - 1):
            cx, cy = centers[i]
            x2, y2 = centers[i + 1]
            while cx != x2:
                self.tiles[cy][cx] = "."
                if cy + 1 < self.height - 1:
                    self.tiles[cy + 1][cx] = "."
                cx += 1 if x2 > cx else -1
            while cy != y2:
                self.tiles[cy][cx] = "."
                if cx + 1 < self.width - 1:
                    self.tiles[cy][cx + 1] = "."
                cy += 1 if y2 > cy else -1

        sx, sy = centers[0]
        self.hero_x, self.hero_y = sx, sy
        self.portals[(max(1, sx - 1), sy)] = "return_town"
        self.tiles[sy][max(1, sx - 1)] = "."

        eff_lvl = max(zone.rec_level, self.hero.level)
        for r_i, (rx, ry, rw, rh) in enumerate(rooms[1:], start=1):
            is_last = r_i == len(rooms) - 1
            count = random.randint(2, 4) if not is_last else 2
            for _ in range(count):
                ex = random.randint(rx + 1, rx + rw - 2)
                ey = random.randint(ry + 1, ry + rh - 2)
                if (ex, ey) == (self.hero_x, self.hero_y):
                    continue
                et = random.choice(zone.enemies)
                elite = random.random() < 0.22
                base_hp = int((48 + eff_lvl * 24) * et.hp_mult * diff.enemy_mult)
                base_dmg = int((9 + eff_lvl * 4.2) * et.dmg_mult * diff.enemy_mult)
                xp_val = int((22 + eff_lvl * 10) * diff.xp_mult)
                ecol = "gold1" if elite else et.color
                if elite:
                    base_hp = int(base_hp * 1.9)
                    base_dmg = int(base_dmg * 1.35)
                    xp_val = int(xp_val * 2.3)
                self._enemy_seq += 1
                self.enemies.append(
                    Enemy(
                        uid=self._enemy_seq,
                        names=et.names,
                        symbol=et.symbol,
                        sprite=et.sprite,
                        color=ecol,
                        x=ex,
                        y=ey,
                        max_hp=base_hp,
                        hp=base_hp,
                        damage=max(3, base_dmg),
                        attack_range=et.attack_range,
                        xp_reward=xp_val,
                        is_elite=elite,
                    )
                )

            if random.random() < 0.45:
                dx = random.randint(rx + 1, rx + rw - 2)
                dy = random.randint(ry + 1, ry + rh - 2)
                self.drops.append(
                    GroundDrop(dx, dy, "gold", "$", "💰", "gold1", amount=int((18 + eff_lvl * 9) * diff.xp_mult))
                )

        bx, by = centers[-1]
        boss_hp = int((220 + eff_lvl * 95) * diff.enemy_mult)
        boss_dmg = int((16 + eff_lvl * 6.5) * diff.enemy_mult)
        boss_xp = int((130 + eff_lvl * 55) * diff.xp_mult)
        self._enemy_seq += 1
        self.enemies.append(
            Enemy(
                uid=self._enemy_seq,
                names=zone.boss_names,
                symbol=zone.boss_symbol,
                sprite=zone.boss_sprite,
                color=zone.boss_color,
                x=bx,
                y=by,
                max_hp=boss_hp,
                hp=boss_hp,
                damage=boss_dmg,
                attack_range=2,
                xp_reward=boss_xp,
                is_elite=True,
                is_boss=True,
            )
        )

        self.update_fov()
        if self.lang == "en":
            self.log(
                f"[bold magenta]Entered Rift: {zone.name('en')}[/] "
                f"([{diff.color}]{diff.label('en')}[/], Boss: [bold {zone.boss_color}]{zone.boss_name('en')}[/])!"
            )
        else:
            self.log(
                f"[bold magenta]Beléptél a Hasadékba: {zone.name('hu')}[/] "
                f"([{diff.color}]{diff.label('hu')}[/], Főellenség: [bold {zone.boss_color}]{zone.boss_name('hu')}[/])!"
            )

    def update_fov(self) -> None:
        if self.in_town:
            return
        self.visible.clear()
        radius = 8
        hx, hy = self.hero_x, self.hero_y
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                if dx * dx + dy * dy <= radius * radius:
                    tx, ty = hx + dx, hy + dy
                    if 0 <= tx < self.width and 0 <= ty < self.height:
                        if self._has_line_of_sight(hx, hy, tx, ty):
                            self.visible.add((tx, ty))
                            self.explored.add((tx, ty))

    def _has_line_of_sight(self, x0: int, y0: int, x1: int, y1: int) -> bool:
        steps = max(abs(x1 - x0), abs(y1 - y0))
        if steps <= 1:
            return True
        for i in range(1, steps):
            ix = round(x0 + (x1 - x0) * (i / steps))
            iy = round(y0 + (y1 - y0) * (i / steps))
            if self.tiles[iy][ix] == "#":
                return False
        return True

    def enemy_at(self, x: int, y: int) -> Optional[Enemy]:
        for e in self.enemies:
            if e.x == x and e.y == y and e.hp > 0:
                return e
        return None

    def nearest_enemy(self, max_dist: int = 8) -> Optional[Enemy]:
        best: Optional[Enemy] = None
        best_d = 999.0
        for e in self.enemies:
            if e.hp <= 0:
                continue
            d = math.hypot(e.x - self.hero_x, e.y - self.hero_y)
            if d <= max_dist and d < best_d and self._has_line_of_sight(self.hero_x, self.hero_y, e.x, e.y):
                best = e
                best_d = d
        return best

    def visible_boss(self) -> Optional[Enemy]:
        for e in self.enemies:
            if e.is_boss and e.hp > 0 and (e.x, e.y) in self.visible:
                return e
        return None

    # --- Mozgás és Interakció ---
    def move_hero(self, dx: int, dy: int) -> Optional[str]:
        nx, ny = self.hero_x + dx, self.hero_y + dy
        if not (0 <= nx < self.width and 0 <= ny < self.height):
            return None
        if self.tiles[ny][nx] == "#":
            return None

        if self.in_town and (nx, ny) in self.npcs:
            return self._interact_npc(nx, ny)

        target = self.enemy_at(nx, ny)
        if target is not None:
            self.use_skill(0, preferred_target=target)
            return None

        self.hero_x, self.hero_y = nx, ny
        self.update_fov()
        self._pickup_here()

        if (nx, ny) in self.portals:
            ptype = self.portals[(nx, ny)]
            if self.lang == "en":
                if ptype == "enter_dungeon":
                    self.log("[magenta]Ω Rift Portal: press [bold]E[/] to enter (or F5 to select region)![/]")
                elif ptype == "return_town":
                    self.log("[cyan]Ω Sanctuary Portal: press [bold]E[/] to return to Emberhold![/]")
                elif ptype == "next_floor":
                    self.log("[gold1]Ω Deeper Rift Portal: press [bold]E[/] for next depth or [bold]H[/] for Sanctuary![/]")
            else:
                if ptype == "enter_dungeon":
                    self.log("[magenta]Ω Hasadék-portál: nyomj [bold]E[/]-t a belépéshez (vagy F5 a régióválasztáshoz)![/]")
                elif ptype == "return_town":
                    self.log("[cyan]Ω Menedék-portál: nyomj [bold]E[/]-t a Parázsvárba való visszatéréshez![/]")
                elif ptype == "next_floor":
                    self.log("[gold1]Ω Mélyebb Hasadék: nyomj [bold]E[/]-t a következő szinthez vagy [bold]H[/]-t a menedékhez![/]")
        return None

    def interact_here_or_adjacent(self) -> Optional[str]:
        if (self.hero_x, self.hero_y) in self.portals:
            ptype = self.portals[(self.hero_x, self.hero_y)]
            if ptype == "enter_dungeon":
                self.enter_dungeon(self.current_zone_idx)
                return None
            if ptype == "return_town":
                self.enter_town()
                return None
            if ptype == "next_floor":
                self.floor_number += 1
                self.enter_dungeon(self.current_zone_idx)
                return None

        if self.in_town:
            for nx, ny in self.npcs:
                if abs(nx - self.hero_x) <= 1 and abs(ny - self.hero_y) <= 1:
                    return self._interact_npc(nx, ny)
            for (px, py), ptype in self.portals.items():
                if abs(px - self.hero_x) <= 1 and abs(py - self.hero_y) <= 1 and ptype == "enter_dungeon":
                    self.enter_dungeon(self.current_zone_idx)
                    return None
        return None

    def _interact_npc(self, nx: int, ny: int) -> Optional[str]:
        _, _, _, action = self.npcs[(nx, ny)]
        if action == "heal":
            self.hero.full_restore()
            if self.lang == "en":
                self.log("[bold bright_cyan]⚕ The Wellspring fully restored your health and resources![/]")
            else:
                self.log("[bold bright_cyan]⚕ A Gyógyító Kút teljesen feltöltötte az életerődet és erőforrásodat![/]")
            return None
        if action == "quest":
            self.try_claim_quest()
            return None
        if action == "forge":
            if self.lang == "en":
                self.log("[dark_orange]⚒ Soulforge & Jeweler opened![/]")
            else:
                self.log("[dark_orange]⚒ Lélekkovács és Ékszerész műhelye megnyitva![/]")
            return "open_forge"
        if action == "merchant":
            self.gamble_mystery_chest(use_shards=False)
            return None
        return None

    def gamble_mystery_chest(self, use_shards: bool = False) -> str:
        lg = self.lang
        if use_shards:
            cost = 40
            if self.hero.astral_shards < cost:
                msg = f"Need {cost} Astral Shards!" if lg == "en" else f"Nincs elég Csillagszilánk ({cost} szükséges)!"
                self.log(f"[red]{msg}[/]")
                return msg
            self.hero.astral_shards -= cost
            item = generate_item(self.hero.level, self.hero.class_key, 1.4, guaranteed_min_rarity="extraordinary")
        else:
            cost = 75 + self.hero.level * 35
            if self.hero.gold < cost:
                msg = f"Need {cost} Gold!" if lg == "en" else f"Nincs elég Arany ({cost} szükséges)!"
                self.log(f"[red]{msg}[/]")
                return msg
            self.hero.gold -= cost
            item = generate_item(self.hero.level, self.hero.class_key, 0.5, guaranteed_min_rarity="magic")

        self.hero.inventory.append(item)
        rinfo = RARITIES[item.rarity]
        if lg == "en":
            self.log(f"⚖ Reliquary opened: [{rinfo.color}]{item.display_title('en')}[/] ({rinfo.label('en')})!")
            return f"Obtained: {item.display_title('en')} ({rinfo.label('en')})!"
        self.log(f"⚖ Relikvialáda kinyitva: [{rinfo.color}]{item.display_title('hu')}[/] ({rinfo.label('hu')})!")
        return f"Megszerezted: {item.display_title('hu')} ({rinfo.label('hu')})!"

    def buy_potions(self, count: int = 3) -> str:
        lg = self.lang
        cost = count * (20 + self.hero.level * 5)
        if self.hero.gold < cost:
            msg = f"Need {cost} Gold for {count} elixirs." if lg == "en" else f"{cost} Arany szükséges {count} elixírhez."
            self.log(f"[red]{msg}[/]")
            return msg
        self.hero.gold -= cost
        self.hero.potions += count
        msg = f"Bought +{count} Elixirs (-{cost} Gold)." if lg == "en" else f"Vásároltál +{count} Életelixírt (-{cost} Arany)."
        self.log(f"[bright_green]{msg}[/]")
        return msg

    # --- Hasadék-Kitörés / Rift Overdrive [R] ---
    def trigger_rift_overdrive(self) -> None:
        lg = self.lang
        if self.hero.rift_charge < 100:
            msg = (
                f"[grey70]Rift Resonance at {self.hero.rift_charge}% (need 100% to unleash Overdrive!).[/]"
                if lg == "en"
                else f"[grey70]Hasadék-Rezonancia: {self.hero.rift_charge}% (100% szükséges a Kitöréshez!).[/]"
            )
            self.log(msg)
            return

        self.hero.rift_charge = 0
        self.hero.overdrive_ticks = 8
        stats = self.hero.computed_stats()
        heal = int(stats["max_hp"] * 0.25)
        self.hero.hp = min(int(stats["max_hp"]), self.hero.hp + heal)

        for dy in range(-2, 3):
            for dx in range(-2, 3):
                px, py = self.hero_x + dx, self.hero_y + dy
                if 0 <= px < self.width and 0 <= py < self.height and self.tiles[py][px] != "#":
                    self.fx[(px, py)] = VisualFX("✺", "💥", "bright_magenta", 2)

        if lg == "en":
            self.log(f"[bold bright_magenta]✺ RIFT OVERDRIVE! +{heal} HP, +30% Dmg, +25% Crit & Shockwave![/]")
        else:
            self.log(f"[bold bright_magenta]✺ HASADÉK-KITÖRÉS! +{heal} ÉP, +30% Sebzés, +25% Krit és Lökéshullám![/]")

        src = "Rift Overdrive" if lg == "en" else "Hasadék-Kitörés"
        for e in list(self.enemies):
            if e.hp > 0 and max(abs(e.x - self.hero_x), abs(e.y - self.hero_y)) <= 2:
                self._deal_damage_to_enemy(e, stats, 2.20, src, "stun")

    # --- Harc és Képességek ---
    def drink_potion(self) -> None:
        lg = self.lang
        if self.hero.potions <= 0:
            self.log("[red]Out of Healing Elixirs![/]" if lg == "en" else "[red]Nincs több Életelixíred![/]")
            return
        if self.hero.hp >= self.hero.max_hp():
            self.log("[grey70]Health is already full.[/]" if lg == "en" else "[grey70]Az életerőd már maximumon van.[/]")
            return
        self.hero.potions -= 1
        heal = int(self.hero.max_hp() * 0.45)
        self.hero.hp = min(self.hero.max_hp(), self.hero.hp + heal)
        self.fx[(self.hero_x, self.hero_y)] = VisualFX("✚", "💚", "bright_green", 2)
        if lg == "en":
            self.log(f"[bold bright_green]! Drank Elixir: +{heal} HP ({self.hero.potions} left)[/]")
        else:
            self.log(f"[bold bright_green]! Életelixír megiva: +{heal} ÉP ({self.hero.potions} maradt)[/]")

    def use_skill(self, skill_idx: int, preferred_target: Optional[Enemy] = None) -> None:
        lg = self.lang
        skills = self.hero.cdef.skills
        if skill_idx < 0 or skill_idx >= len(skills):
            return
        sk: SkillDef = skills[skill_idx]
        sk_name = sk.name(lg)

        if self.in_town and sk.damage_mult > 0 and sk.effect != "turret":
            if lg == "en":
                self.log("[grey70]Emberhold is a peaceful sanctuary. Enter the Ω Rift Portal on the right![/]")
            else:
                self.log("[grey70]Parázsvár védett menedék. Lépj be a jobboldali Ω Hasadék-Portálon![/]")
            return

        cd = self.hero.cooldowns.get(sk.key, 0)
        if cd > 0:
            self.log(f"[yellow]{sk_name}: cooldown ({cd}s)![/]" if lg == "en" else f"[yellow]{sk_name} töltődik ({cd}s)![/]")
            return

        res_name = self.hero.cdef.resource_name(lg)
        if sk.cost > 0 and self.hero.resource < sk.cost:
            if lg == "en":
                self.log(f"[red]Not enough {res_name} ({sk.cost} required)![/]")
            else:
                self.log(f"[red]Nincs elég {res_name} ({sk.cost} szükséges)![/]")
            return

        target = preferred_target
        if sk.range_tiles > 0 and sk.effect != "turret":
            if target is None:
                target = self.nearest_enemy(max_dist=sk.range_tiles)
            elif math.hypot(target.x - self.hero_x, target.y - self.hero_y) > sk.range_tiles + 0.6:
                target = None
            if target is None and sk.aoe_radius == 0:
                if lg == "en":
                    self.log(f"[grey70]No target within range ({sk.range_tiles} tiles): {sk_name}[/]")
                else:
                    self.log(f"[grey70]Nincs célpont lőtávolon ({sk.range_tiles} mező) belül: {sk_name}[/]")
                return

        if sk.cost > 0:
            self.hero.resource -= sk.cost
        else:
            self.hero.resource = min(self.hero.cdef.max_resource, self.hero.resource - sk.cost)
        if sk.cooldown > 0:
            self.hero.cooldowns[sk.key] = sk.cooldown

        stats = self.hero.computed_stats()
        fx_sprite = "⚡" if sk.effect == "chain" else ("🔥" if sk.color in ("dark_orange", "red1") else "✨")

        if sk.effect == "shield_heal":
            heal = int(stats["max_hp"] * 0.27)
            self.hero.hp = min(int(stats["max_hp"]), self.hero.hp + heal)
            self.hero.shield_ticks = 5
            self.fx[(self.hero_x, self.hero_y)] = VisualFX(sk.symbol, "✨", sk.color, 2)
            if lg == "en":
                self.log(f"[bold {sk.color}]{sk.symbol} {sk_name}: +{heal} HP & protective ward![/]")
            else:
                self.log(f"[bold {sk.color}]{sk.symbol} {sk_name}: +{heal} ÉP és védőpajzs![/]")
            if sk.damage_mult <= 0:
                return

        if sk.effect == "buff_crit":
            heal = int(stats["max_hp"] * 0.24)
            self.hero.hp = min(int(stats["max_hp"]), self.hero.hp + heal)
            self.hero.crit_buff_ticks = 5
            self.fx[(self.hero_x, self.hero_y)] = VisualFX(sk.symbol, "✨", sk.color, 2)
            if lg == "en":
                self.log(f"[bold {sk.color}]{sk.symbol} {sk_name}: +{heal} HP & +20% Crit Chance![/]")
            else:
                self.log(f"[bold {sk.color}]{sk.symbol} {sk_name}: +{heal} ÉP és +20% Kritikus esély![/]")
            return

        if sk.effect == "turret":
            tx, ty = self._find_free_adjacent(self.hero_x, self.hero_y)
            tdmg = max(5, int(stats["damage"] * 0.85))
            self.turrets = self.turrets[-1:] + [Turret(tx, ty, ttl=12, damage=tdmg)]
            self.fx[(tx, ty)] = VisualFX("Ŧ", "🗼", "bright_yellow", 2)
            if lg == "en":
                self.log(f"[bold gold1]Ŧ Aether Sentry deployed ({tdmg} dmg/tick, 12 ticks)![/]")
            else:
                self.log(f"[bold gold1]Ŧ Étertorony telepítve ({tdmg} sebzés/tick, 12 tickig)![/]")
            return

        if target is not None:
            cx, cy = target.x, target.y
            self._draw_projectile_fx(self.hero_x, self.hero_y, cx, cy, sk.symbol, fx_sprite, sk.color)
        else:
            cx, cy = self.hero_x, self.hero_y

        hit_enemies: List[Enemy] = []
        if sk.aoe_radius > 0:
            for dy in range(-sk.aoe_radius, sk.aoe_radius + 1):
                for dx in range(-sk.aoe_radius, sk.aoe_radius + 1):
                    px, py = cx + dx, cy + dy
                    if 0 <= px < self.width and 0 <= py < self.height and self.tiles[py][px] != "#":
                        self.fx[(px, py)] = VisualFX(sk.symbol, fx_sprite, sk.color, 2)
            for e in list(self.enemies):
                if e.hp > 0 and max(abs(e.x - cx), abs(e.y - cy)) <= sk.aoe_radius:
                    hit_enemies.append(e)
        elif target is not None:
            hit_enemies.append(target)

        if sk.key == "aw_stasis":
            heal = int(stats["max_hp"] * 0.20)
            self.hero.hp = min(int(stats["max_hp"]), self.hero.hp + heal)
            self.hero.shield_ticks = 4

        for e in hit_enemies:
            self._deal_damage_to_enemy(e, stats, sk.damage_mult, sk_name, sk.effect)

    def _find_free_adjacent(self, x: int, y: int) -> Tuple[int, int]:
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.width and 0 <= ny < self.height and self.tiles[ny][nx] == ".":
                if self.enemy_at(nx, ny) is None:
                    return nx, ny
        return x, y

    def _draw_projectile_fx(self, x0: int, y0: int, x1: int, y1: int, sym: str, sprite: str, col: str) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(1, steps + 1):
            ix = round(x0 + (x1 - x0) * (i / steps))
            iy = round(y0 + (y1 - y0) * (i / steps))
            self.fx[(ix, iy)] = VisualFX(sym, sprite, col, 2)

    def _deal_damage_to_enemy(
        self, enemy: Enemy, stats: Dict[str, float], mult: float, source_name: str, effect: str
    ) -> None:
        lg = self.lang
        is_crit = random.random() * 100.0 < stats["crit_chance"]
        raw = stats["damage"] * mult * random.uniform(0.92, 1.08)
        if is_crit:
            raw *= stats["crit_dmg"] / 100.0
        dmg = max(1, int(round(raw)))
        enemy.hp -= dmg

        if effect == "stun":
            enemy.stun_ticks = max(enemy.stun_ticks, 2)
        elif effect == "slow":
            enemy.slow_ticks = max(enemy.slow_ticks, 4)

        crit_word = "CRIT!" if lg == "en" else "KRITIKUS!"
        crit_tag = f" [bold bright_yellow]{crit_word}[/]" if is_crit else ""
        hp_u = "HP" if lg == "en" else "ÉP"
        tcol = assess_enemy_threat(self.hero, enemy).fg if enemy.hp > 0 else "grey70"
        self.log(f"⚔ {source_name} -> [{tcol}]{enemy.name(lg)}[/]: [bold white]-{dmg} {hp_u}[/]{crit_tag}")

        if enemy.hp <= 0:
            self._on_enemy_killed(enemy, stats)

    def _on_enemy_killed(self, enemy: Enemy, stats: Dict[str, float]) -> None:
        lg = self.lang
        if enemy in self.enemies:
            self.enemies.remove(enemy)
        self.hero.kills_total += 1

        charge_gain = 100 if enemy.is_boss else (35 if enemy.is_elite else 15)
        old_c = self.hero.rift_charge
        self.hero.rift_charge = min(100, self.hero.rift_charge + charge_gain)
        if old_c < 100 and self.hero.rift_charge == 100:
            if lg == "en":
                self.log("[bold bright_magenta]⚡ RIFT RESONANCE 100%! Press [R] for Rift Overdrive![/]")
            else:
                self.log("[bold bright_magenta]⚡ HASADÉK-REZONANCIA 100%! Nyomd meg az [R] gombot a Kitöréshez![/]")

        lvl_msgs = self.hero.gain_xp(enemy.xp_reward)
        zone = ZONES[self.current_zone_idx]
        diff = DIFFICULTIES[self.hero.selected_difficulty]
        mf_total = (stats["magic_find"] / 100.0) + diff.loot_bonus

        q = self.hero.active_quest
        if q is not None and q.target_zone_idx == zone.index:
            q.progress_kills += 1
            if enemy.is_boss:
                q.boss_done = True

        slain_txt = "slain" if lg == "en" else "legyőzve"
        self.log(f"[grey82]☠ {enemy.name(lg)} {slain_txt}! (+{enemy.xp_reward} XP)[/]")
        for m in lvl_msgs:
            self.log(f"[bold bright_yellow]{m}[/]")

        ex, ey = enemy.x, enemy.y
        eff_lvl = max(zone.rec_level, self.hero.level)

        if enemy.is_boss:
            self.hero.bosses_slain += 1
            if self.current_zone_idx >= self.hero.highest_zone_unlocked:
                if self.current_zone_idx + 1 < len(ZONES):
                    self.hero.highest_zone_unlocked = self.current_zone_idx + 1
                    next_z = ZONES[self.hero.highest_zone_unlocked]
                    if lg == "en":
                        self.log(f"[bold bright_green]★ NEW RIFT UNLOCKED: {next_z.name('en')}![/]")
                    else:
                        self.log(f"[bold bright_green]★ ÚJ HASADÉK FELOLDVA: {next_z.name('hu')}![/]")

            shards = int((25 + self.current_zone_idx * 12) * diff.shard_mult)
            self.drops.append(GroundDrop(ex, ey, "shards", "❖", "💠", "bright_cyan", amount=shards))
            for idx, (ox, oy) in enumerate([(0, 0), (1, 0), (-1, 0)]):
                tx, ty = self._clamp_floor(ex + ox, ey + oy)
                min_rar = "extraordinary" if idx == 0 else "magic"
                it = generate_item(eff_lvl + 1, self.hero.class_key, mf_total + 0.5, guaranteed_min_rarity=min_rar)
                self.drops.append(GroundDrop(tx, ty, "item", "★", "✨", RARITIES[it.rarity].color, item=it))
            gtype = random.choice(list(GEM_COLORS.keys()))
            gtier = min(4, 1 + self.current_zone_idx // 2 + (1 if random.random() < 0.35 else 0))
            tx, ty = self._clamp_floor(ex, ey + 1)
            self.drops.append(GroundDrop(tx, ty, "gem", "◆", "💎", GEM_COLORS[gtype], gem_key=gem_key(gtype, gtier)))
            px, py = self._find_free_adjacent(ex, ey)
            self.portals[(px, py)] = "next_floor"
            if lg == "en":
                self.log(f"[bold gold1]👑 RIFT BOSS VANQUISHED: {enemy.name('en')}![/] Collect your spoils and enter [bold magenta]Ω[/]!")
            else:
                self.log(f"[bold gold1]👑 FŐELLENSÉG LEGYŐZVE: {enemy.name('hu')}![/] Vedd fel a zsákmányt és lépj az [bold magenta]Ω[/] portálra!")
            return

        roll = random.random()
        if enemy.is_elite or roll < 0.38:
            min_r = "magic" if enemy.is_elite else None
            it = generate_item(eff_lvl, self.hero.class_key, mf_total, guaranteed_min_rarity=min_r)
            self.drops.append(GroundDrop(ex, ey, "item", "★", "✨", RARITIES[it.rarity].color, item=it))
        elif roll < 0.68:
            g_amt = int((12 + eff_lvl * 6) * (1.0 + 0.1 * self.hero.talents.get("fortune", 0)))
            self.drops.append(GroundDrop(ex, ey, "gold", "$", "💰", "gold1", amount=g_amt))
        elif roll < 0.82:
            self.drops.append(GroundDrop(ex, ey, "potion", "!", "🧪", "bright_red", amount=1))

        if enemy.is_elite or random.random() < 0.16:
            gtype = random.choice(list(GEM_COLORS.keys()))
            gtier = 2 if (enemy.is_elite and random.random() < 0.35) else 1
            self.drops.append(GroundDrop(ex, ey, "gem", "◆", "💎", GEM_COLORS[gtype], gem_key=gem_key(gtype, gtier)))

        if enemy.is_elite or random.random() < 0.14:
            shards = int(random.randint(4, 10) * diff.shard_mult)
            self.drops.append(GroundDrop(ex, ey, "shards", "❖", "💠", "bright_cyan", amount=shards))

    def _clamp_floor(self, x: int, y: int) -> Tuple[int, int]:
        if 0 <= x < self.width and 0 <= y < self.height and self.tiles[y][x] == ".":
            return x, y
        return self.hero_x, self.hero_y

    def _pickup_here(self) -> None:
        lg = self.lang
        remaining: List[GroundDrop] = []
        for d in self.drops:
            if d.x == self.hero_x and d.y == self.hero_y:
                if d.kind == "gold":
                    self.hero.gold += d.amount
                    self.log(f"[gold1]$ +{d.amount} Gold[/]" if lg == "en" else f"[gold1]$ +{d.amount} Arany[/]")
                elif d.kind == "shards":
                    self.hero.astral_shards += d.amount
                    self.log(
                        f"[bold bright_cyan]❖ +{d.amount} Astral Shards![/]"
                        if lg == "en"
                        else f"[bold bright_cyan]❖ +{d.amount} Csillagszilánk![/]"
                    )
                elif d.kind == "potion":
                    self.hero.potions += d.amount
                    self.log("[bright_red]! +1 Elixir[/]" if lg == "en" else "[bright_red]! +1 Életelixír[/]")
                elif d.kind == "gem":
                    self.hero.add_gem(d.gem_key, 1)
                    self.log(f"[bold {d.color}]◆ {gem_display_name(d.gem_key, lg)}![/]")
                elif d.kind == "item" and d.item is not None:
                    it = d.item
                    if self.hero.auto_salvage_common and it.rarity in ("common", "improved"):
                        ash = RARITIES[it.rarity].salvage_ash + it.level * 2
                        self.hero.soul_ash += ash
                        if lg == "en":
                            self.log(f"[grey74]⚒ Auto-salvage: {it.localized_name('en')} -> +{ash} Soul Ash[/]")
                        else:
                            self.log(f"[grey74]⚒ Auto-olvasztás: {it.localized_name('hu')} -> +{ash} Lélekhamu[/]")
                    elif len(self.hero.inventory) >= 36:
                        if lg == "en":
                            self.log("[red]Inventory full (36/36)! Salvage gear in F2![/]")
                        else:
                            self.log("[red]A hátizsák megtelt (36/36)! Olvassz be tárgyakat az F2 fülön![/]")
                        remaining.append(d)
                    else:
                        self.hero.inventory.append(it)
                        rinfo = RARITIES[it.rarity]
                        self.log(f"[bold {rinfo.color}]★ {it.display_title(lg)} ({rinfo.label(lg)})![/]")
            else:
                remaining.append(d)
        self.drops = remaining

    # --- Valós idejű világ-tick ---
    def tick(self) -> None:
        self._tick_phase = (self._tick_phase + 1) % 4
        lg = self.lang
        expired = [pos for pos, v in self.fx.items() if v.ttl <= 1]
        for pos in expired:
            self.fx.pop(pos, None)
        for v in self.fx.values():
            v.ttl -= 1

        if self.paused:
            return

        for k in list(self.hero.cooldowns.keys()):
            self.hero.cooldowns[k] -= 1
            if self.hero.cooldowns[k] <= 0:
                self.hero.cooldowns.pop(k, None)

        if self.hero.shield_ticks > 0:
            self.hero.shield_ticks -= 1
        if self.hero.crit_buff_ticks > 0:
            self.hero.crit_buff_ticks -= 1
        if self.hero.overdrive_ticks > 0:
            self.hero.overdrive_ticks -= 1

        regen = self.hero.cdef.regen_per_tick
        if regen > 0:
            self.hero.resource = min(self.hero.cdef.max_resource, self.hero.resource + regen)

        if self.in_town:
            return

        stats = self.hero.computed_stats()

        active_turrets: List[Turret] = []
        for t in self.turrets:
            t.ttl -= 1
            target = None
            best_d = 5.5
            for e in self.enemies:
                d = math.hypot(e.x - t.x, e.y - t.y)
                if d <= best_d and self._has_line_of_sight(t.x, t.y, e.x, e.y):
                    target = e
                    best_d = d
            if target is not None:
                self._draw_projectile_fx(t.x, t.y, target.x, target.y, "•", "⚡", "gold1")
                target.hp -= t.damage
                sname = "Sentry" if lg == "en" else "Étertorony"
                hp_u = "HP" if lg == "en" else "ÉP"
                self.log(f"[gold1]Ŧ {sname} -> {target.name(lg)}: -{t.damage} {hp_u}[/]")
                if target.hp <= 0:
                    self._on_enemy_killed(target, stats)
            if t.ttl > 0:
                active_turrets.append(t)
        self.turrets = active_turrets

        for e in list(self.enemies):
            if e.hp <= 0:
                continue
            if e.stun_ticks > 0:
                e.stun_ticks -= 1
                continue
            if e.slow_ticks > 0:
                e.slow_ticks -= 1
                e.move_skip = not e.move_skip
                if e.move_skip:
                    continue

            dist = math.hypot(e.x - self.hero_x, e.y - self.hero_y)
            if dist > 9.5:
                continue

            if dist <= e.attack_range + 0.45 and self._has_line_of_sight(e.x, e.y, self.hero_x, self.hero_y):
                mitigation = stats["dmg_reduction"] / 100.0
                taken = max(1, int(round(e.damage * (1.0 - mitigation) * random.uniform(0.9, 1.1))))
                self.hero.hp -= taken
                if e.attack_range > 1:
                    self._draw_projectile_fx(e.x, e.y, self.hero_x, self.hero_y, "·", "💥", "bright_red")
                else:
                    self.fx[(self.hero_x, self.hero_y)] = VisualFX("✕", "❌", "bright_red", 1)
                if lg == "en":
                    self.log(f"[red]◄ {e.name('en')} struck you: -{taken} HP[/]")
                else:
                    self.log(f"[red]◄ {e.name('hu')} megsebzett: -{taken} ÉP[/]")
                if self.hero.hp <= 0:
                    self._on_hero_defeated()
                    return
            else:
                step_x = 0 if e.x == self.hero_x else (1 if self.hero_x > e.x else -1)
                step_y = 0 if e.y == self.hero_y else (1 if self.hero_y > e.y else -1)
                for nx, ny in [(e.x + step_x, e.y + step_y), (e.x + step_x, e.y), (e.x, e.y + step_y)]:
                    if (
                        0 <= nx < self.width
                        and 0 <= ny < self.height
                        and self.tiles[ny][nx] == "."
                        and (nx, ny) != (self.hero_x, self.hero_y)
                        and self.enemy_at(nx, ny) is None
                    ):
                        e.x, e.y = nx, ny
                        break

    def _on_hero_defeated(self) -> None:
        loss = min(self.hero.gold, int(self.hero.gold * 0.10))
        self.hero.gold -= loss
        if self.lang == "en":
            self.log(f"[bold bright_red]☠ FALLEN IN THE RIFT![/] Rescued back to Emberhold (-{loss} Gold).")
        else:
            self.log(f"[bold bright_red]☠ ELESTÉL A HASADÉKBAN![/] Parázsvár őrei kimentettek (-{loss} Arany).")
        self.enter_town(welcome=False)

    # --- 2-karakteres Négyzetes RGB Térkép + Veszélyességi Színkódolás ---
    def render_map(self, view_tiles_w: int = 28, view_tiles_h: int = 12) -> Text:
        use_sprites = self.hero.graphics_mode == "sprite"
        cam_x = max(0, min(self.width - view_tiles_w, self.hero_x - view_tiles_w // 2))
        cam_y = max(0, min(self.height - view_tiles_h, self.hero_y - view_tiles_h // 2))
        if self.width <= view_tiles_w:
            cam_x = 0
        if self.height <= view_tiles_h:
            cam_y = 0

        zone = ZONES[self.current_zone_idx]
        enemy_map = {(e.x, e.y): e for e in self.enemies if e.hp > 0}
        drop_map = {(d.x, d.y): d for d in self.drops}
        turret_map = {(t.x, t.y): t for t in self.turrets}

        # Fáklya enyhe meleg pislákolása (0..1)
        flicker = 0.06 if (self._tick_phase % 2 == 0) else 0.0

        txt = Text()
        max_y = min(self.height, cam_y + view_tiles_h)
        max_x = min(self.width, cam_x + view_tiles_w)

        for y in range(cam_y, max_y):
            for x in range(cam_x, max_x):
                pos = (x, y)
                if not self.in_town and pos not in self.explored:
                    txt.append("  ", style="on #07090d")
                    continue

                is_vis = self.in_town or (pos in self.visible)
                dist = math.hypot(x - self.hero_x, y - self.hero_y)

                # Aktuális padló RGB háttérszín kiszámítása
                if self.in_town:
                    f_dist = math.hypot(x - 14, y - 6)
                    floor_bg = lerp_hex((26, 38, 52), (22, 26, 34), min(1.0, f_dist / 9.0))
                elif not is_vis:
                    floor_bg = "#0e1117"
                else:
                    t_norm = min(1.0, max(0.0, (dist / 8.2) - flicker))
                    floor_bg = lerp_hex(zone.floor_lit_rgb, zone.floor_far_rgb, t_norm)

                if pos in self.fx and is_vis:
                    fx = self.fx[pos]
                    glyph = cell2(fx.sprite if use_sprites else fx.symbol)
                    txt.append(glyph, style=f"bold {fx.color} on {floor_bg}")
                elif x == self.hero_x and y == self.hero_y:
                    h_glyph = cell2(self.hero.cdef.sprite if use_sprites else self.hero.cdef.symbol)
                    if self.hero.overdrive_ticks > 0:
                        h_style = f"bold bright_white on #7a127a"
                    elif self.hero.shield_ticks > 0:
                        h_style = f"bold {self.hero.cdef.color} on #193d54"
                    else:
                        h_style = f"bold {self.hero.cdef.color} on #2d2616"
                    txt.append(h_glyph, style=h_style)
                elif is_vis and pos in enemy_map:
                    e = enemy_map[pos]
                    threat = assess_enemy_threat(self.hero, e)
                    if use_sprites:
                        # Sprite módban az RGB háttér-aura színe mutatja a veszélyességet (zöld -> piros -> mélyvörös)!
                        txt.append(cell2(e.sprite), style=f"bold {threat.fg} on {threat.sprite_bg}")
                    else:
                        # Retro módban maga a karakter színe (zöld -> sárga -> narancs -> piros -> vörös háttérkiemeléssel)!
                        ebg = threat.retro_bg if threat.retro_bg else floor_bg
                        txt.append(e.retro_tile(), style=f"bold {threat.fg} on {ebg}")
                elif is_vis and pos in turret_map:
                    tg = cell2("🗼" if use_sprites else "Ŧ")
                    txt.append(tg, style=f"bold bright_yellow on {floor_bg}")
                elif pos in self.npcs:
                    rsym, ssym, col, _ = self.npcs[pos]
                    ng = cell2(ssym if use_sprites else rsym)
                    txt.append(ng, style=f"bold {col} on {floor_bg}")
                elif pos in self.portals and (is_vis or pos in self.explored):
                    ptype = self.portals[pos]
                    pcol = "bright_magenta" if ptype == "enter_dungeon" else ("bright_cyan" if ptype == "return_town" else "gold1")
                    pg = cell2("🌀" if use_sprites else "Ω")
                    txt.append(pg, style=f"bold {pcol} on #2a1438")
                elif is_vis and pos in drop_map:
                    d = drop_map[pos]
                    dg = cell2(d.sprite if use_sprites else d.symbol)
                    txt.append(dg, style=f"bold {d.color} on {floor_bg}")
                elif pos in self.torches and is_vis and self.tiles[y][x] == ".":
                    t_col = "bright_yellow" if (self._tick_phase + x) % 2 == 0 else "dark_orange"
                    tg = cell2("🔥" if use_sprites else "¥")
                    txt.append(tg, style=f"bold {t_col} on {floor_bg}")
                else:
                    ch = self.tiles[y][x]
                    if ch == "#":
                        if self.in_town:
                            txt.append("▓▓", style="#6e88a6 on #243040")
                        elif not is_vis:
                            txt.append("░░", style="#262c36 on #12161d")
                        else:
                            t_norm = min(1.0, max(0.0, (dist / 8.0) - flicker))
                            w_fg = lerp_hex(zone.wall_lit_rgb, zone.wall_far_rgb, t_norm)
                            w_bg = lerp_hex(
                                (zone.wall_far_rgb[0] // 2, zone.wall_far_rgb[1] // 2, zone.wall_far_rgb[2] // 2),
                                (14, 16, 22),
                                t_norm,
                            )
                            txt.append("▓▓", style=f"{w_fg} on {w_bg}")
                    else:
                        if not is_vis:
                            txt.append("  ", style=f"on {floor_bg}")
                        else:
                            # Finom, természetes kőpadló textúra
                            hval = (x * 31 + y * 17) % 13
                            pebble = "· " if hval == 0 else (" ·" if hval == 4 else (",. "[:2] if hval == 9 else "  "))
                            p_col = "#6e6454" if dist <= 3.8 else "#454a54"
                            txt.append(pebble, style=f"{p_col} on {floor_bg}")
            if y < max_y - 1:
                txt.append("\n")

        if self.in_town:
            txt.append(tr(self.lang, "town_legend"), style="grey78")
        else:
            txt.append("\n")
            txt.append_text(Text.from_markup(tr(self.lang, "threat_legend")))
        return txt
