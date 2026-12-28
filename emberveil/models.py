"""Eredeti kétnyelvű (HU/EN) karakterkasztok, loot, ékkő-kovácsolás és Hasadék-Rezonancia."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
import random
import uuid
from typing import Dict, List, Optional, Tuple

from .i18n import (
    ARMOR_BASES,
    DIFF_NAMES,
    GEM_NAMES,
    GEM_TIER_NAMES,
    ITEM_PREFIXES,
    ITEM_SUFFIXES,
    MYTHIC_NAMES,
    RARITY_NAMES,
    SLOT_NAMES,
    SUPPORTED_LANGS,
    WEAPON_BASES,
)


@dataclass(frozen=True)
class RarityInfo:
    key: str
    color: str
    stat_mult: float
    affix_count: int
    max_sockets: int
    salvage_ash: int
    gold_mult: int

    def label(self, lang: str) -> str:
        return RARITY_NAMES[self.key].get(lang, RARITY_NAMES[self.key]["hu"])


RARITIES: Dict[str, RarityInfo] = {
    "common": RarityInfo("common", "white", 1.0, 0, 0, 2, 10),
    "improved": RarityInfo("improved", "bright_green", 1.18, 1, 1, 5, 22),
    "magic": RarityInfo("magic", "dodger_blue1", 1.38, 2, 1, 12, 45),
    "extraordinary": RarityInfo("extraordinary", "medium_orchid1", 1.68, 3, 2, 28, 95),
    "legendary": RarityInfo("legendary", "dark_orange", 2.10, 4, 3, 65, 210),
    "mythic": RarityInfo("mythic", "gold1", 2.65, 4, 3, 150, 480),
}

RARITY_ORDER = ["common", "improved", "magic", "extraordinary", "legendary", "mythic"]


@dataclass(frozen=True)
class DifficultyInfo:
    key: str
    color: str
    enemy_mult: float
    xp_mult: float
    loot_bonus: float
    shard_mult: float

    def label(self, lang: str) -> str:
        return DIFF_NAMES[self.key].get(lang, DIFF_NAMES[self.key]["hu"])


DIFFICULTIES: Dict[str, DifficultyInfo] = {
    "normal": DifficultyInfo("normal", "bright_white", 1.0, 1.0, 0.0, 1.0),
    "painful": DifficultyInfo("painful", "bright_green", 1.45, 1.5, 0.25, 1.4),
    "excruciating": DifficultyInfo("excruciating", "dodger_blue1", 2.05, 2.2, 0.55, 2.0),
    "fatal": DifficultyInfo("fatal", "medium_orchid1", 2.9, 3.2, 0.95, 2.8),
    "infernal": DifficultyInfo("infernal", "dark_orange", 4.1, 4.8, 1.50, 4.0),
}

SLOT_KEYS = ["weapon", "helm", "armor", "boots", "ring", "amulet"]


def slot_label(slot: str, lang: str) -> str:
    return SLOT_NAMES[slot].get(lang, SLOT_NAMES[slot]["hu"])


# --- Ékkövek ---
GEM_COLORS: Dict[str, str] = {
    "ruby": "bright_red",
    "emerald": "bright_green",
    "sapphire": "bright_cyan",
    "onyx": "grey70",
    "diamond": "bright_white",
}

GEM_VALUES: Dict[str, List[float]] = {
    "ruby": [0, 5, 12, 26, 52, 95],
    "emerald": [0, 28, 65, 145, 300, 580],
    "sapphire": [0, 2.0, 4.0, 6.5, 9.5, 14.0],
    "onyx": [0, 8, 18, 38, 75, 140],
    "diamond": [0, 3, 7, 15, 30, 55],
}


def gem_key(gem_type: str, tier: int) -> str:
    return f"{gem_type}:{tier}"


def parse_gem_key(key: str) -> Tuple[str, int]:
    gtype, tier_s = key.split(":")
    return gtype, int(tier_s)


def gem_display_name(key: str, lang: str = "hu") -> str:
    gtype, tier = parse_gem_key(key)
    t_name = GEM_TIER_NAMES.get(tier, {}).get(lang, f"T{tier}")
    g_name = GEM_NAMES[gtype].get(lang, gtype)
    return f"{t_name} {g_name}"


def gem_bonus_text(key: str, lang: str = "hu") -> str:
    gtype, tier = parse_gem_key(key)
    val = GEM_VALUES[gtype][tier]
    if lang == "en":
        if gtype == "ruby":
            return f"+{int(val)} Damage"
        if gtype == "emerald":
            return f"+{int(val)} Health"
        if gtype == "sapphire":
            return f"+{val:.1f}% Crit%"
        if gtype == "onyx":
            return f"+{int(val)} Armor"
        return f"+{int(val)} Dmg/Armor, +{int(val * 4)} HP"
    if gtype == "ruby":
        return f"+{int(val)} Sebzés"
    if gtype == "emerald":
        return f"+{int(val)} Életerő"
    if gtype == "sapphire":
        return f"+{val:.1f}% Krit%"
    if gtype == "onyx":
        return f"+{int(val)} Páncél"
    return f"+{int(val)} Sebzés/Páncél, +{int(val * 4)} ÉP"


# --- Eredeti Képességek és Hivatások ---
@dataclass(frozen=True)
class SkillDef:
    key: str
    names: Dict[str, str]
    hotkey: str
    cost: int  # Negatív = tölti az erőforrást
    cooldown: int
    range_tiles: int
    aoe_radius: int
    damage_mult: float
    effect: str
    symbol: str  # szigorúan 1 oszlop széles Unicode jel!
    color: str
    descriptions: Dict[str, str]

    def name(self, lang: str) -> str:
        return self.names.get(lang, self.names["hu"])

    def desc(self, lang: str) -> str:
        return self.descriptions.get(lang, self.descriptions["hu"])


@dataclass(frozen=True)
class ClassDef:
    key: str
    names: Dict[str, str]
    titles: Dict[str, str]
    symbol: str
    sprite: str
    color: str
    resource_names: Dict[str, str]
    resource_color: str
    max_resource: int
    start_full_resource: bool
    regen_per_tick: int
    base_hp: int
    hp_per_level: int
    base_damage: int
    dmg_per_level: int
    base_armor: int
    armor_per_level: int
    base_crit: float
    lores: Dict[str, str]
    skills: List[SkillDef]

    def name(self, lang: str) -> str:
        return self.names.get(lang, self.names["hu"])

    def title(self, lang: str) -> str:
        return self.titles.get(lang, self.titles["hu"])

    def resource_name(self, lang: str) -> str:
        return self.resource_names.get(lang, self.resource_names["hu"])

    def lore(self, lang: str) -> str:
        return self.lores.get(lang, self.lores["hu"])


CLASSES: Dict[str, ClassDef] = {
    "pyreblade": ClassDef(
        key="pyreblade",
        names={"hu": "Parázslovag", "en": "Pyreblade"},
        titles={"hu": "Az Obszidián Pajzs és Lángpöröly Bajnoka", "en": "Vanguard of Obsidian & Volcanic Fury"},
        symbol="@",
        sprite="🤺",
        color="bright_red",
        resource_names={"hu": "Harag", "en": "Fury"},
        resource_color="red1",
        max_resource=100,
        start_full_resource=False,
        regen_per_tick=0,
        base_hp=215,
        hp_per_level=36,
        base_damage=20,
        dmg_per_level=5,
        base_armor=24,
        armor_per_level=5,
        base_crit=8.0,
        lores={
            "hu": "Közelharci lánglovag, aki csapásaival Haragot gerjeszt, majd rengésekkel és tűzörvénnyel söpri el a hordát.",
            "en": "Frontline juggernaut who builds volcanic Fury with strikes, unleashing seismic slams and fiery maelstroms.",
        },
        skills=[
            SkillDef(
                "pb_cleave",
                {"hu": "Parázscsapás", "en": "Cinder Cleave"},
                "1", -22, 0, 1, 0, 1.15, "normal", "⚔", "bright_red",
                {"hu": "Közelharci vágás (115% sebzés), +22 Haragot tölt.", "en": "Melee strike (115% dmg), generates +22 Fury."},
            ),
            SkillDef(
                "pb_quake",
                {"hu": "Bazaltrengés", "en": "Basalt Slam"},
                "2", 30, 3, 2, 1, 1.75, "stun", "✸", "dark_orange",
                {"hu": "Területi rengés (175% sebzés), elkábítja a célpontokat.", "en": "Seismic AoE (175% dmg) that stuns struck foes."},
            ),
            SkillDef(
                "pb_aegis",
                {"hu": "Hamupajzs", "en": "Ashen Aegis"},
                "3", 25, 6, 0, 0, 0.0, "shield_heal", "❖", "gold1",
                {"hu": "Gyógyít 27% ÉP-t és obszidiánpajzsot ad 5 tickre.", "en": "Restores 27% HP and grants an obsidian aegis for 5 ticks."},
            ),
            SkillDef(
                "pb_maelstrom",
                {"hu": "Lángörvény", "en": "Infernal Maelstrom"},
                "4", 50, 5, 1, 2, 2.45, "normal", "❂", "red1",
                {"hu": "Tüzes forgószél minden közeli ellenfélre (245% sebzés).", "en": "Blazing whirlwind hitting all nearby enemies (245% dmg)."},
            ),
        ],
    ),
    "weaver": ClassDef(
        key="weaver",
        names={"hu": "Csillagszövő", "en": "Astral Weaver"},
        titles={"hu": "Az Éter és Kozmikus Viharok Mestere", "en": "Conduit of Cosmic Frost & Starfire"},
        symbol="@",
        sprite="🧙",
        color="bright_cyan",
        resource_names={"hu": "Asztrál", "en": "Astral"},
        resource_color="dodger_blue1",
        max_resource=120,
        start_full_resource=True,
        regen_per_tick=8,
        base_hp=145,
        hp_per_level=24,
        base_damage=26,
        dmg_per_level=7,
        base_armor=12,
        armor_per_level=3,
        base_crit=12.0,
        lores={
            "hu": "Távolsági étermágus fagyüstökösökkel, szupernóva-robbanással és csillaghullás-villámokkal.",
            "en": "Ranged cosmic arcanist commanding frost comets, collapsing supernovae, and starfall lightning.",
        },
        skills=[
            SkillDef(
                "aw_comet",
                {"hu": "Fagyüstökös", "en": "Frost Comet"},
                "1", -10, 0, 5, 0, 1.15, "slow", "❄", "bright_cyan",
                {"hu": "Jéglövedék távolra (115% sebzés, lassít), +10 Asztrál.", "en": "Chilling bolt (115% dmg, slows), restores +10 Astral."},
            ),
            SkillDef(
                "aw_nova",
                {"hu": "Napkitörés", "en": "Solar Flare"},
                "2", 30, 2, 5, 1, 1.85, "normal", "✸", "dark_orange",
                {"hu": "Robbanó csillagláng távolra (185% területi sebzés).", "en": "Explosive starfire blast at range (185% AoE dmg)."},
            ),
            SkillDef(
                "aw_stasis",
                {"hu": "Időburok", "en": "Chrono Stasis"},
                "3", 28, 6, 0, 2, 1.10, "stun", "✺", "cyan1",
                {"hu": "Megfagyasztja a közelieket, +20% ÉP és védőburok.", "en": "Freezes nearby foes, restores 20% HP and grants a ward."},
            ),
            SkillDef(
                "aw_starfall",
                {"hu": "Csillaghullás", "en": "Starfall Tempest"},
                "4", 48, 5, 5, 2, 2.55, "chain", "✦", "bright_yellow",
                {"hu": "Kozmikus villámzápor a célterületre (255% sebzés).", "en": "Cosmic lightning storm across target area (255% dmg)."},
            ),
        ],
    ),
    "stalker": ClassDef(
        key="stalker",
        names={"hu": "Árnyvadász", "en": "Umbral Stalker"},
        titles={"hu": "A Holdfényes Ligetek Fantomíjásza", "en": "Phantom Marksman of the Eclipse"},
        symbol="@",
        sprite="🧝",
        color="bright_green",
        resource_names={"hu": "Fókusz", "en": "Focus"},
        resource_color="chartreuse1",
        max_resource=100,
        start_full_resource=True,
        regen_per_tick=5,
        base_hp=165,
        hp_per_level=28,
        base_damage=23,
        dmg_per_level=6,
        base_armor=16,
        armor_per_level=4,
        base_crit=16.0,
        lores={
            "hu": "Halálos precizitású árnyíjász kiemelkedő kritikus sebzéssel, töviszáporral és vérhold-ösztönnel.",
            "en": "Agile phantom archer excelling at lethal critical hits, briar volleys, and blood-moon reflexes.",
        },
        skills=[
            SkillDef(
                "us_bolt",
                {"hu": "Árnylövés", "en": "Umbral Shot"},
                "1", -15, 0, 5, 0, 1.20, "normal", "➵", "bright_green",
                {"hu": "Gyors nyíllövés (120% sebzés), +15 Fókusz.", "en": "Swift arrow (120% dmg), restores +15 Focus."},
            ),
            SkillDef(
                "us_volley",
                {"hu": "Töviszápor", "en": "Briar Volley"},
                "2", 30, 3, 5, 1, 1.75, "slow", "⁂", "green1",
                {"hu": "Tüskés nyílzápor (175% területi sebzés és lassítás).", "en": "Barbed arrow rain (175% AoE dmg and slow)."},
            ),
            SkillDef(
                "us_moon",
                {"hu": "Vérhold Ösztön", "en": "Bloodmoon Reflex"},
                "3", 25, 6, 0, 0, 0.0, "buff_crit", "✦", "gold1",
                {"hu": "+24% ÉP gyógyulás és +20% Kritikus esély 5 tickre.", "en": "Heals 24% HP and boosts Crit Chance by +20% for 5 ticks."},
            ),
            SkillDef(
                "us_exec",
                {"hu": "Hóhérlövés", "en": "Executioner Bolt"},
                "4", 45, 4, 6, 1, 2.75, "normal", "✪", "bright_yellow",
                {"hu": "Páncéltörő fantomnyíl óriási sebzéssel (275% sebzés).", "en": "Armor-piercing phantom bolt dealing massive 275% dmg."},
            ),
        ],
    ),
    "savant": ClassDef(
        key="savant",
        names={"hu": "Óramű-Mester", "en": "Clockwork Savant"},
        titles={"hu": "Étertekercsek és Gépőrök Feltalálója", "en": "Artificer of Aether Coils & Sentries"},
        symbol="@",
        sprite="🔧",
        color="gold1",
        resource_names={"hu": "Töltés", "en": "Charge"},
        resource_color="orange1",
        max_resource=100,
        start_full_resource=True,
        regen_per_tick=6,
        base_hp=185,
        hp_per_level=31,
        base_damage=22,
        dmg_per_level=6,
        base_armor=21,
        armor_per_level=4,
        base_crit=11.0,
        lores={
            "hu": "Páncélozott feltaláló, aki önműködő Étertornyokat [Ŧ] épít a harctéren és szingularitás-aknákkal robbant.",
            "en": "Armored artificer deploying autonomous Aether Sentries [Ŧ] and detonating singularity charges.",
        },
        skills=[
            SkillDef(
                "cs_blast",
                {"hu": "Repeszlövés", "en": "Flechette Blast"},
                "1", -14, 0, 4, 0, 1.18, "normal", "*", "gold1",
                {"hu": "Közepes távú repesz (118% sebzés), +14 Töltés.", "en": "Mid-range flechette burst (118% dmg), +14 Charge."},
            ),
            SkillDef(
                "cs_sentry",
                {"hu": "Étertorony", "en": "Aether Sentry"},
                "2", 35, 5, 2, 0, 1.0, "turret", "Ŧ", "bright_yellow",
                {"hu": "Önműködő Étertornyot [Ŧ] telepít, amely minden körben tüzel!", "en": "Deploys an autonomous Aether Sentry [Ŧ] that fires every tick!"},
            ),
            SkillDef(
                "cs_field",
                {"hu": "Kinetikus Mező", "en": "Kinetic Barrier"},
                "3", 25, 6, 0, 1, 0.9, "shield_heal", "⚙", "cyan1",
                {"hu": "+27% ÉP, védőmező és lökés a melletted állókra.", "en": "Restores 27% HP, raises a barrier, and shocks adjacent foes."},
            ),
            SkillDef(
                "cs_mine",
                {"hu": "Szingularitás Bomba", "en": "Singularity Charge"},
                "4", 48, 5, 5, 2, 2.45, "stun", "✸", "red1",
                {"hu": "Pusztító robbanás 2 mezős körben (245% sebzés + kábítás).", "en": "Devastating 2-tile detonation (245% dmg + stun)."},
            ),
        ],
    ),
}


@dataclass(frozen=True)
class TalentDef:
    key: str
    names: Dict[str, str]
    max_rank: int
    descs: Dict[str, str]

    def name(self, lang: str) -> str:
        return self.names.get(lang, self.names["hu"])

    def desc(self, lang: str) -> str:
        return self.descs.get(lang, self.descs["hu"])


TALENTS: List[TalentDef] = [
    TalentDef("might", {"hu": "Parázserő", "en": "Ember Might"}, 10,
              {"hu": "+6% Össz-Sebzés szintenként", "en": "+6% Total Damage per rank"}),
    TalentDef("vitality", {"hu": "Örök Életerő", "en": "Undying Vigor"}, 10,
              {"hu": "+8% Maximális Életerő szintenként", "en": "+8% Maximum Health per rank"}),
    TalentDef("precision", {"hu": "Halálos Fókusz", "en": "Lethal Precision"}, 10,
              {"hu": "+2.0% Kritikus találati esély szintenként", "en": "+2.0% Critical Chance per rank"}),
    TalentDef("ferocity", {"hu": "Hasadék-Düh", "en": "Rift Ferocity"}, 10,
              {"hu": "+12% Kritikus sebzés szintenként", "en": "+12% Critical Damage per rank"}),
    TalentDef("ironhide", {"hu": "Obszidiánbőr", "en": "Obsidian Ward"}, 10,
              {"hu": "+8% Páncél szintenként", "en": "+8% Armor Rating per rank"}),
    TalentDef("fortune", {"hu": "Csillagkegy", "en": "Starlight Fortune"}, 10,
              {"hu": "+10% Arany, XP és Mágikus Zsákmány szintenként", "en": "+10% Gold, XP & Magic Find per rank"}),
]


MYTHIC_TEMPLATES: List[Tuple[str, str, Dict[str, float]]] = [
    ("malakor_crown", "helm", {"max_hp": 125, "armor": 36, "crit_chance": 6.0}),
    ("sylvara_staff", "weapon", {"damage": 49, "crit_chance": 8.0, "crit_dmg": 30.0}),
    ("pyre_maul", "weapon", {"damage": 55, "max_hp": 95, "armor": 20}),
    ("xalkorath_plate", "armor", {"max_hp": 185, "armor": 56, "damage": 18}),
    ("astral_heart", "amulet", {"damage": 31, "max_hp": 115, "crit_chance": 7.0}),
    ("ember_signet", "ring", {"damage": 27, "crit_chance": 7.5, "crit_dmg": 28.0}),
    ("wind_greaves", "boots", {"max_hp": 98, "armor": 33, "crit_chance": 6.5}),
]


@dataclass
class Item:
    uid: str
    slot: str
    rarity: str
    level: int
    class_origin: str = "pyreblade"
    base_idx: int = 0
    prefix_idx: int = -1
    suffix_idx: int = -1
    mythic_key: str = ""
    upgrade_level: int = 0
    stats: Dict[str, float] = field(default_factory=dict)
    max_sockets: int = 0
    gems: List[str] = field(default_factory=list)

    def localized_name(self, lang: str = "hu") -> str:
        lg = lang if lang in SUPPORTED_LANGS else "hu"
        if self.mythic_key and self.mythic_key in MYTHIC_NAMES:
            return MYTHIC_NAMES[self.mythic_key][lg]

        if self.slot == "weapon":
            pool = WEAPON_BASES.get(self.class_origin, WEAPON_BASES["pyreblade"])
        else:
            pool = ARMOR_BASES[self.slot]
        base_str = pool[self.base_idx % len(pool)][lg].strip()

        if self.rarity == "common":
            return base_str
        if self.rarity == "improved":
            return f"Edzett {base_str}" if lg == "hu" else f"Tempered {base_str}"

        pref = ITEM_PREFIXES[self.prefix_idx % len(ITEM_PREFIXES)][lg] if self.prefix_idx >= 0 else ""
        if self.rarity == "magic":
            return f"{pref} {base_str}".strip()
        suff = ITEM_SUFFIXES[self.suffix_idx % len(ITEM_SUFFIXES)][lg] if self.suffix_idx >= 0 else ""
        return f"{pref} {base_str} {suff}".strip()

    def display_title(self, lang: str = "hu") -> str:
        up = f" +{self.upgrade_level}" if self.upgrade_level > 0 else ""
        sock = f" [{len(self.gems)}/{self.max_sockets}◈]" if self.max_sockets > 0 else ""
        return f"{self.localized_name(lang)}{up}{sock}"

    def effective_stats(self) -> Dict[str, float]:
        mult = 1.0 + 0.10 * self.upgrade_level
        result: Dict[str, float] = {}
        for k, v in self.stats.items():
            if k == "crit_chance":
                result[k] = round(v + 0.35 * self.upgrade_level, 2)
            else:
                result[k] = round(v * mult, 1)

        for gkey in self.gems:
            gtype, tier = parse_gem_key(gkey)
            val = GEM_VALUES[gtype][tier]
            if gtype == "ruby":
                result["damage"] = result.get("damage", 0.0) + val
            elif gtype == "emerald":
                result["max_hp"] = result.get("max_hp", 0.0) + val
            elif gtype == "sapphire":
                result["crit_chance"] = result.get("crit_chance", 0.0) + val
            elif gtype == "onyx":
                result["armor"] = result.get("armor", 0.0) + val
            elif gtype == "diamond":
                result["damage"] = result.get("damage", 0.0) + val
                result["armor"] = result.get("armor", 0.0) + val
                result["max_hp"] = result.get("max_hp", 0.0) + val * 4
        return result

    def power_score(self) -> int:
        st = self.effective_stats()
        score = (
            st.get("damage", 0) * 3.5
            + st.get("max_hp", 0) * 0.45
            + st.get("armor", 0) * 1.6
            + st.get("crit_chance", 0) * 9.0
            + st.get("crit_dmg", 0) * 1.4
            + st.get("magic_find", 0) * 1.2
        )
        return max(1, int(round(score)))

    def upgrade_cost_ash(self) -> int:
        return 12 + self.upgrade_level * 16 + self.level * 2

    def upgrade_cost_gold(self) -> int:
        return 40 + self.upgrade_level * 65 + self.level * 12


def generate_item(
    level: int,
    class_key: str,
    magic_find_bonus: float = 0.0,
    guaranteed_min_rarity: Optional[str] = None,
    forced_slot: Optional[str] = None,
) -> Item:
    lvl = max(1, level)
    slot = forced_slot or random.choice(SLOT_KEYS)

    roll = random.random() * 100.0
    mf = 1.0 + magic_find_bonus
    if roll < 1.3 * mf:
        rarity = "mythic"
    elif roll < 5.8 * mf:
        rarity = "legendary"
    elif roll < 16.5 * mf:
        rarity = "extraordinary"
    elif roll < 38.0 * mf:
        rarity = "magic"
    elif roll < 68.0 * mf:
        rarity = "improved"
    else:
        rarity = "common"

    if guaranteed_min_rarity and RARITY_ORDER.index(rarity) < RARITY_ORDER.index(guaranteed_min_rarity):
        rarity = guaranteed_min_rarity

    rinfo = RARITIES[rarity]
    stats: Dict[str, float] = {}
    mythic_key = ""
    base_idx = random.randint(0, 10)
    prefix_idx = random.randint(0, len(ITEM_PREFIXES) - 1)
    suffix_idx = random.randint(0, len(ITEM_SUFFIXES) - 1)

    if rarity == "mythic":
        candidates = [m for m in MYTHIC_TEMPLATES if m[1] == slot] or MYTHIC_TEMPLATES
        mythic_key, slot, m_bonus = random.choice(candidates)
        for k, v in m_bonus.items():
            if k == "crit_chance":
                stats[k] = round(v + min(8.0, lvl * 0.25), 1)
            elif k == "crit_dmg":
                stats[k] = round(v + lvl * 1.2, 1)
            else:
                stats[k] = round(v * (0.55 + lvl * 0.14), 0)
        sockets = 3
    else:
        scale = rinfo.stat_mult
        if slot == "weapon":
            stats["damage"] = round((9 + lvl * 5.2) * scale * random.uniform(0.92, 1.12))
        elif slot == "helm":
            stats["max_hp"] = round((26 + lvl * 14) * scale * random.uniform(0.92, 1.10))
            stats["armor"] = round((5 + lvl * 2.8) * scale)
        elif slot == "armor":
            stats["max_hp"] = round((38 + lvl * 20) * scale * random.uniform(0.92, 1.10))
            stats["armor"] = round((9 + lvl * 4.5) * scale)
        elif slot == "boots":
            stats["armor"] = round((6 + lvl * 3.0) * scale)
            stats["max_hp"] = round((20 + lvl * 11) * scale)
        elif slot == "ring":
            stats["damage"] = round((4 + lvl * 2.5) * scale)
            stats["crit_chance"] = round(random.uniform(1.5, 3.2) * (1 + lvl * 0.03), 1)
        else:
            stats["max_hp"] = round((28 + lvl * 13) * scale)
            stats["damage"] = round((4 + lvl * 2.2) * scale)

        affix_pool = ["damage", "max_hp", "armor", "crit_chance", "crit_dmg", "magic_find"]
        for aff in random.sample(affix_pool, k=min(rinfo.affix_count, len(affix_pool))):
            if aff == "damage":
                stats["damage"] = stats.get("damage", 0) + round((3 + lvl * 2.1) * scale)
            elif aff == "max_hp":
                stats["max_hp"] = stats.get("max_hp", 0) + round((18 + lvl * 9.5) * scale)
            elif aff == "armor":
                stats["armor"] = stats.get("armor", 0) + round((4 + lvl * 2.2) * scale)
            elif aff == "crit_chance":
                stats["crit_chance"] = round(stats.get("crit_chance", 0) + random.uniform(1.5, 3.8), 1)
            elif aff == "crit_dmg":
                stats["crit_dmg"] = round(stats.get("crit_dmg", 0) + random.uniform(10.0, 24.0), 1)
            elif aff == "magic_find":
                stats["magic_find"] = round(stats.get("magic_find", 0) + random.uniform(6.0, 16.0), 1)

        sockets = random.randint(max(0, rinfo.max_sockets - 1), rinfo.max_sockets) if rinfo.max_sockets > 0 else 0

    return Item(
        uid=uuid.uuid4().hex[:8],
        slot=slot,
        rarity=rarity,
        level=lvl,
        class_origin=class_key,
        base_idx=base_idx,
        prefix_idx=prefix_idx,
        suffix_idx=suffix_idx,
        mythic_key=mythic_key,
        upgrade_level=0,
        stats=stats,
        max_sockets=sockets,
        gems=[],
    )


@dataclass
class Quest:
    uid: str
    target_zone_idx: int
    target_kills: int
    boss_required: bool = True
    progress_kills: int = 0
    boss_done: bool = False
    reward_gold: int = 120
    reward_xp: int = 150
    reward_shards: int = 35

    def is_ready(self) -> bool:
        return self.progress_kills >= self.target_kills and (not self.boss_required or self.boss_done)


@dataclass
class Hero:
    name: str
    class_key: str
    language: str = "hu"
    graphics_mode: str = "retro"  # "retro" (2-char Unicode) vagy "sprite" (2-col színes ikonok)
    level: int = 1
    xp: int = 0
    gold: int = 120
    astral_shards: int = 50
    soul_ash: int = 25
    potions: int = 5
    talent_points: int = 1
    talents: Dict[str, int] = field(default_factory=lambda: {t.key: 0 for t in TALENTS})
    equipped: Dict[str, Optional[Item]] = field(default_factory=lambda: {s: None for s in SLOT_KEYS})
    inventory: List[Item] = field(default_factory=list)
    gem_bag: Dict[str, int] = field(default_factory=lambda: {"ruby:1": 2, "emerald:1": 1})
    hp: int = 200
    resource: int = 100
    rift_charge: int = 0  # Eredeti mechanika: 0..100% Hasadék-Rezonancia!
    overdrive_ticks: int = 0
    shield_ticks: int = 0
    crit_buff_ticks: int = 0
    cooldowns: Dict[str, int] = field(default_factory=dict)
    highest_zone_unlocked: int = 0
    selected_difficulty: str = "normal"
    auto_salvage_common: bool = False
    kills_total: int = 0
    bosses_slain: int = 0
    active_quest: Optional[Quest] = None

    @property
    def cdef(self) -> ClassDef:
        return CLASSES[self.class_key]

    def xp_to_next(self) -> int:
        return int(90 * (self.level ** 1.38))

    def computed_stats(self) -> Dict[str, float]:
        c = self.cdef
        dmg = float(c.base_damage + (self.level - 1) * c.dmg_per_level)
        max_hp = float(c.base_hp + (self.level - 1) * c.hp_per_level)
        armor = float(c.base_armor + (self.level - 1) * c.armor_per_level)
        crit_chance = float(c.base_crit)
        crit_dmg = 160.0
        magic_find = 0.0

        for item in self.equipped.values():
            if item is not None:
                ist = item.effective_stats()
                dmg += ist.get("damage", 0.0)
                max_hp += ist.get("max_hp", 0.0)
                armor += ist.get("armor", 0.0)
                crit_chance += ist.get("crit_chance", 0.0)
                crit_dmg += ist.get("crit_dmg", 0.0)
                magic_find += ist.get("magic_find", 0.0)

        dmg *= 1.0 + 0.06 * self.talents.get("might", 0)
        max_hp *= 1.0 + 0.08 * self.talents.get("vitality", 0)
        crit_chance += 2.0 * self.talents.get("precision", 0)
        crit_dmg += 12.0 * self.talents.get("ferocity", 0)
        armor *= 1.0 + 0.08 * self.talents.get("ironhide", 0)
        magic_find += 10.0 * self.talents.get("fortune", 0)

        if self.crit_buff_ticks > 0:
            crit_chance += 20.0
            armor *= 1.25
        if self.shield_ticks > 0:
            armor *= 1.45
        if self.overdrive_ticks > 0:
            dmg *= 1.30
            crit_chance += 25.0
            magic_find += 50.0

        crit_chance = min(90.0, crit_chance)
        dmg_reduction = min(74.0, (armor / (armor + 95.0 + self.level * 18.0)) * 100.0)

        return {
            "damage": round(dmg, 1),
            "max_hp": max(1, int(round(max_hp))),
            "armor": int(round(armor)),
            "crit_chance": round(crit_chance, 1),
            "crit_dmg": round(crit_dmg, 1),
            "magic_find": round(magic_find, 1),
            "dmg_reduction": round(dmg_reduction, 1),
        }

    def max_hp(self) -> int:
        return int(self.computed_stats()["max_hp"])

    def full_restore(self) -> None:
        self.hp = self.max_hp()
        if self.cdef.start_full_resource:
            self.resource = self.cdef.max_resource
        else:
            self.resource = max(self.resource, 0)
        self.cooldowns.clear()

    def gain_xp(self, amount: int) -> List[str]:
        msgs: List[str] = []
        fortune_mult = 1.0 + 0.10 * self.talents.get("fortune", 0)
        gained = max(1, int(round(amount * fortune_mult)))
        self.xp += gained
        while self.xp >= self.xp_to_next():
            self.xp -= self.xp_to_next()
            self.level += 1
            self.talent_points += 2
            self.hp = self.max_hp()
            if self.cdef.start_full_resource:
                self.resource = self.cdef.max_resource
            if self.language == "en":
                msgs.append(f"★ LEVEL UP! Reached Level {self.level}! (+2 Talent Points, full heal)")
            else:
                msgs.append(f"★ SZINTLÉPÉS! Elérted a(z) {self.level}. szintet! (+2 Tehetségpont, teljes gyógyulás)")
        return msgs

    def add_gem(self, gkey: str, count: int = 1) -> None:
        self.gem_bag[gkey] = self.gem_bag.get(gkey, 0) + count
        if self.gem_bag[gkey] <= 0:
            self.gem_bag.pop(gkey, None)

    def equip_item(self, inv_index: int) -> str:
        lg = self.language
        if inv_index < 0 or inv_index >= len(self.inventory):
            return "No item selected." if lg == "en" else "Nincs kiválasztott tárgy."
        item = self.inventory.pop(inv_index)
        old = self.equipped.get(item.slot)
        self.equipped[item.slot] = item
        if old is not None:
            self.inventory.insert(inv_index, old)
        self.hp = min(self.hp, self.max_hp())
        if lg == "en":
            return f"Equipped: {item.display_title('en')} ({slot_label(item.slot, 'en')})"
        return f"Felszerelve: {item.display_title('hu')} ({slot_label(item.slot, 'hu')})"

    def salvage_item(self, inv_index: int) -> str:
        lg = self.language
        if inv_index < 0 or inv_index >= len(self.inventory):
            return "No item selected." if lg == "en" else "Nincs kiválasztott tárgy."
        item = self.inventory.pop(inv_index)
        rinfo = RARITIES[item.rarity]
        ash = rinfo.salvage_ash + item.level * 2 + item.upgrade_level * 8
        returned_gems = len(item.gems)
        for g in item.gems:
            self.add_gem(g, 1)
        self.soul_ash += ash
        if lg == "en":
            gn = f" (+{returned_gems} gems recovered)" if returned_gems else ""
            return f"Salvaged: {item.localized_name('en')} -> +{ash} Soul Ash{gn}"
        gn = f" (+{returned_gems} ékkő visszanyerve)" if returned_gems else ""
        return f"Beolvasztva: {item.localized_name('hu')} -> +{ash} Lélekhamu{gn}"

    def sell_item(self, inv_index: int) -> str:
        lg = self.language
        if inv_index < 0 or inv_index >= len(self.inventory):
            return "No item selected." if lg == "en" else "Nincs kiválasztott tárgy."
        item = self.inventory.pop(inv_index)
        rinfo = RARITIES[item.rarity]
        gold = rinfo.gold_mult + item.level * 8
        for g in item.gems:
            self.add_gem(g, 1)
        self.gold += gold
        if lg == "en":
            return f"Sold: {item.localized_name('en')} -> +{gold} Gold"
        return f"Eladva: {item.localized_name('hu')} -> +{gold} Arany"

    def salvage_low_rarities(self) -> str:
        lg = self.language
        keep: List[Item] = []
        total_ash = 0
        count = 0
        for item in self.inventory:
            if item.rarity in ("common", "improved"):
                rinfo = RARITIES[item.rarity]
                total_ash += rinfo.salvage_ash + item.level * 2
                for g in item.gems:
                    self.add_gem(g, 1)
                count += 1
            else:
                keep.append(item)
        self.inventory = keep
        self.soul_ash += total_ash
        if count == 0:
            return "No Common/Refined items in inventory." if lg == "en" else "Nincs fehér/zöld tárgy a hátizsákban."
        if lg == "en":
            return f"Salvaged {count} Common/Refined items -> +{total_ash} Soul Ash!"
        return f"{count} db fehér/zöld tárgy beolvasztva -> +{total_ash} Lélekhamu!"

    def upgrade_equipped(self, slot: str) -> str:
        lg = self.language
        item = self.equipped.get(slot)
        if item is None:
            return "No item equipped in this slot." if lg == "en" else "Ezen a helyen nincs felszerelt tárgy."
        if item.upgrade_level >= 15:
            return "Maximum +15 Soul Temper reached!" if lg == "en" else "Ez a tárgy már elérte a maximális +15-ös szintet!"
        ash_cost = item.upgrade_cost_ash()
        gold_cost = item.upgrade_cost_gold()
        if self.soul_ash < ash_cost or self.gold < gold_cost:
            if lg == "en":
                return f"Insufficient resources! Need {ash_cost} Soul Ash & {gold_cost} Gold."
            return f"Nincs elég nyersanyag! Szükséges: {ash_cost} Lélekhamu és {gold_cost} Arany."
        self.soul_ash -= ash_cost
        self.gold -= gold_cost
        item.upgrade_level += 1
        if lg == "en":
            return f"⚒ Soul Temper succeeded! {item.display_title('en')} empowered!"
        return f"⚒ Lélekkovácsolás sikeres! {item.display_title('hu')} erősebb lett!"

    def socket_gem_into_equipped(self, slot: str, gkey: str) -> str:
        lg = self.language
        item = self.equipped.get(slot)
        if item is None:
            return "Select an equipped item!" if lg == "en" else "Válassz egy felszerelt tárgyat!"
        if item.max_sockets <= 0:
            return "This item has no gem sockets." if lg == "en" else "Ennek a tárgynak nincs ékkő-foglalata."
        if len(item.gems) >= item.max_sockets:
            return "All sockets are full! Unsocket first." if lg == "en" else "Minden foglalat tele van! Előbb vedd ki az ékköveket."
        if self.gem_bag.get(gkey, 0) <= 0:
            return "Gem not available in pouch." if lg == "en" else "Nincs ilyen ékkő a táskádban."
        self.add_gem(gkey, -1)
        item.gems.append(gkey)
        if lg == "en":
            return f"◈ Socketed {gem_display_name(gkey, 'en')} into {item.localized_name('en')}!"
        return f"◈ Befoglalva: {gem_display_name(gkey, 'hu')} -> {item.localized_name('hu')}!"

    def unsocket_all_gems(self, slot: str) -> str:
        lg = self.language
        item = self.equipped.get(slot)
        if item is None or not item.gems:
            return "No socketed gems in this item." if lg == "en" else "Nincs kivehető ékkő ebben a tárgyban."
        cost = 15 * len(item.gems)
        if self.gold < cost:
            return f"Need {cost} Gold to unsocket." if lg == "en" else f"Az ékkövek kivételéhez {cost} Arany szükséges."
        self.gold -= cost
        n = len(item.gems)
        for g in item.gems:
            self.add_gem(g, 1)
        item.gems.clear()
        return f"Extracted {n} gems (-{cost} Gold)." if lg == "en" else f"{n} ékkő épségben kivéve (-{cost} Arany)."

    def combine_gems(self, gkey: str) -> str:
        lg = self.language
        gtype, tier = parse_gem_key(gkey)
        if tier >= 5:
            return "Eternal (T5) gem is already max tier!" if lg == "en" else "Az Örökkévaló (T5) ékkő már maximális szintű!"
        if self.gem_bag.get(gkey, 0) < 3:
            return "Need 3 identical gems to combine!" if lg == "en" else "3 azonos ékkő szükséges az egyesítéshez!"
        gold_cost = tier * 30
        if self.gold < gold_cost:
            return f"Need {gold_cost} Gold to fuse gems." if lg == "en" else f"Az ékkő-csiszoláshoz {gold_cost} Arany szükséges."
        self.gold -= gold_cost
        self.add_gem(gkey, -3)
        new_key = gem_key(gtype, tier + 1)
        self.add_gem(new_key, 1)
        if lg == "en":
            return f"✦ Gem Fusion complete: {gem_display_name(new_key, 'en')}!"
        return f"✦ Ékkő-egyesítés sikeres: {gem_display_name(new_key, 'hu')}!"


def create_new_hero(name: str, class_key: str, language: str = "hu", graphics_mode: str = "retro") -> Hero:
    lg = language if language in SUPPORTED_LANGS else "hu"
    gfx = graphics_mode if graphics_mode in ("retro", "sprite") else "retro"
    fallback = "Wayfarer" if lg == "en" else "Vándor"
    hero = Hero(name=name.strip() or fallback, class_key=class_key, language=lg, graphics_mode=gfx)
    w = generate_item(1, class_key, guaranteed_min_rarity="improved", forced_slot="weapon")
    a = generate_item(1, class_key, guaranteed_min_rarity="common", forced_slot="armor")
    hero.equipped["weapon"] = w
    hero.equipped["armor"] = a
    hero.hp = hero.max_hp()
    hero.resource = hero.cdef.max_resource if hero.cdef.start_full_resource else 0
    return hero


def save_hero(hero: Hero, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    def item_to_dict(it: Optional[Item]) -> Optional[dict]:
        return asdict(it) if it is not None else None

    data = {
        "name": hero.name,
        "class_key": hero.class_key,
        "language": hero.language,
        "graphics_mode": hero.graphics_mode,
        "level": hero.level,
        "xp": hero.xp,
        "gold": hero.gold,
        "astral_shards": hero.astral_shards,
        "soul_ash": hero.soul_ash,
        "potions": hero.potions,
        "talent_points": hero.talent_points,
        "talents": hero.talents,
        "equipped": {k: item_to_dict(v) for k, v in hero.equipped.items()},
        "inventory": [asdict(it) for it in hero.inventory],
        "gem_bag": hero.gem_bag,
        "rift_charge": hero.rift_charge,
        "highest_zone_unlocked": hero.highest_zone_unlocked,
        "selected_difficulty": hero.selected_difficulty,
        "auto_salvage_common": hero.auto_salvage_common,
        "kills_total": hero.kills_total,
        "bosses_slain": hero.bosses_slain,
        "active_quest": asdict(hero.active_quest) if hero.active_quest else None,
    }
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def load_hero(path: Path) -> Optional[Hero]:
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        ckey = data["class_key"]
        if ckey not in CLASSES:
            return None
        equipped = {
            k: (Item(**v) if v is not None else None)
            for k, v in data.get("equipped", {}).items()
        }
        for s in SLOT_KEYS:
            equipped.setdefault(s, None)
        inv = [Item(**it) for it in data.get("inventory", [])]
        aq = data.get("active_quest")
        quest = Quest(**aq) if aq else None
        hero = Hero(
            name=data["name"],
            class_key=ckey,
            language=data.get("language", "hu"),
            graphics_mode=data.get("graphics_mode", "retro"),
            level=data.get("level", 1),
            xp=data.get("xp", 0),
            gold=data.get("gold", 100),
            astral_shards=data.get("astral_shards", 50),
            soul_ash=data.get("soul_ash", 25),
            potions=data.get("potions", 5),
            talent_points=data.get("talent_points", 0),
            talents=data.get("talents", {t.key: 0 for t in TALENTS}),
            equipped=equipped,
            inventory=inv,
            gem_bag=data.get("gem_bag", {}),
            rift_charge=data.get("rift_charge", 0),
            highest_zone_unlocked=data.get("highest_zone_unlocked", 0),
            selected_difficulty=data.get("selected_difficulty", "normal"),
            auto_salvage_common=data.get("auto_salvage_common", False),
            kills_total=data.get("kills_total", 0),
            bosses_slain=data.get("bosses_slain", 0),
            active_quest=quest,
        )
        hero.full_restore()
        return hero
    except Exception:
        return None
