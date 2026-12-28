"""Teljes kétnyelvű (Magyar / English) lokalizációs szótár az Emberveil TUI ARPG-hez."""

from __future__ import annotations

from typing import Dict, List, Tuple

SUPPORTED_LANGS = ("hu", "en")

UI_TEXT: Dict[str, Dict[str, str]] = {
    "app_title": {
        "hu": "Árnyékparázs (Emberveil) - A Hasadék Krónikái",
        "en": "Emberveil - Chronicles of the Rift",
    },
    "banner": {
        "hu": (
            "[bold gold1]╔══════════════════════════════════════════════════════════════════╗\n"
            "║       ⚔  E M B E R V E I L  :  Á R N Y É K P A R Á Z S  ⚔        ║\n"
            "║      Nyílt Forráskódú Terminálos Akció-RPG (HU / EN TUI)         ║\n"
            "╚══════════════════════════════════════════════════════════════════╝[/]"
        ),
        "en": (
            "[bold gold1]╔══════════════════════════════════════════════════════════════════╗\n"
            "║       ⚔  E M B E R V E I L  :  R I F T   C H R O N I C L E S  ⚔  ║\n"
            "║        Open-Source Terminal Action-RPG (Bilingual TUI)           ║\n"
            "╚══════════════════════════════════════════════════════════════════╝[/]"
        ),
    },
    "lang_button": {
        "hu": "🌐 Nyelv: MAGYAR (English [F8])",
        "en": "🌐 Language: ENGLISH (Magyar [F8])",
    },
    "gfx_button_retro": {
        "hu": "🎨 Grafika: RETRO UNICODE (Sprite mód [F7])",
        "en": "🎨 Graphics: RETRO UNICODE (Sprite Mode [F7])",
    },
    "gfx_button_sprite": {
        "hu": "🎨 Grafika: SZÍNES SPRITE/IKON (Retro mód [F7])",
        "en": "🎨 Graphics: COLOR SPRITES (Retro Mode [F7])",
    },
    "btn_continue": {
        "hu": "▶ FOLYTATÁS: {name} — Szint {level} {cls} ({gold} Arany, {shards} Csillagszilánk)",
        "en": "▶ CONTINUE: {name} — Lv.{level} {cls} ({gold} Gold, {shards} Astral Shards)",
    },
    "lbl_hero_name": {"hu": "[bold]1. Hős neve:[/]", "en": "[bold]1. Hero Name:[/]"},
    "ph_hero_name": {"hu": "Írd be a hősöd nevét...", "en": "Enter your hero's name..."},
    "default_hero_name": {"hu": "Vándor", "en": "Wayfarer"},
    "lbl_pick_class": {"hu": "[bold]2. Válassz hivatást:[/]", "en": "[bold]2. Choose Calling:[/]"},
    "btn_start_new": {"hu": "⚔ ÚJ KALAND INDÍTÁSA", "en": "⚔ START NEW EXPEDITION"},
    "resource_lbl": {"hu": "Erőforrás", "en": "Resource"},
    "base_hp_lbl": {"hu": "Alap ÉP", "en": "Base HP"},
    "dmg_lbl": {"hu": "Sebzés", "en": "Damage"},
    "crit_lbl": {"hu": "Krit", "en": "Crit"},
    "skills_header": {
        "hu": "[bold underline]Képességek (1-4 gyorsgombok + [R] Hasadék-Kitörés):[/]",
        "en": "[bold underline]Abilities (1-4 hotkeys + [R] Rift Overdrive):[/]",
    },
    # Fülek
    "tab_world": {"hu": "Világ [F1]", "en": "World [F1]"},
    "tab_inv": {"hu": "Hátizsák [F2]", "en": "Inventory [F2]"},
    "tab_forge": {"hu": "Kovács & Ékkő [F3]", "en": "Forge & Gems [F3]"},
    "tab_talents": {"hu": "Tehetségfa [F4]", "en": "Talents [F4]"},
    "tab_zones": {"hu": "Hasadékok [F5]", "en": "Rifts [F5]"},
    # Gombok
    "btn_equip": {"hu": "⚔ Felszerel", "en": "⚔ Equip"},
    "btn_salvage": {"hu": "⚒ Beolvaszt", "en": "⚒ Salvage"},
    "btn_sell": {"hu": "$ Elad", "en": "$ Sell"},
    "btn_salvage_low": {"hu": "♻ Fehér/Zöld olvasztás", "en": "♻ Salvage Common/Uncommon"},
    "btn_autosalvage_on": {"hu": "Auto-Olvaszt: BE", "en": "Auto-Salvage: ON"},
    "btn_autosalvage_off": {"hu": "Auto-Olvaszt: KI", "en": "Auto-Salvage: OFF"},
    "btn_upgrade": {"hu": "⚒ Lélekkovácsolás (+1)", "en": "⚒ Soul Temper (+1)"},
    "btn_socket": {"hu": "◈ Befoglal", "en": "◈ Socket Gem"},
    "btn_unsocket": {"hu": "◇ Ékkő kivétel", "en": "◇ Unsocket All"},
    "btn_combine_gem": {"hu": "✦ 3 Ékkő egyesítés", "en": "✦ Combine 3 Gems"},
    "btn_gamble_gold": {"hu": "⚖ Relikvialáda (Arany)", "en": "⚖ Relic Chest (Gold)"},
    "btn_gamble_shard": {"hu": "❖ Asztrálláda (40 Szilánk)", "en": "❖ Astral Chest (40 Shards)"},
    "btn_buy_potions": {"hu": "! +3 Életelixír", "en": "! +3 Healing Elixirs"},
    "btn_spend_talent": {"hu": "★ +1 Tehetségpont elköltése", "en": "★ Spend +1 Talent Point"},
    "btn_enter_zone": {"hu": "Ω Belépés a Hasadékba", "en": "Ω Enter Selected Rift"},
    "btn_claim_quest": {"hu": "? Megbízás leadása", "en": "? Claim Contract"},
    "btn_go_town": {"hu": "🏠 Vissza Parázsvárba", "en": "🏠 Return to Emberhold"},
    # Felső sáv & oldalsáv
    "level_short": {"hu": "Szint", "en": "Lv."},
    "loc_lbl": {"hu": "Helyszín", "en": "Location"},
    "town_name": {"hu": "Parázsvár (Menedék)", "en": "Emberhold (Sanctuary)"},
    "paused_badge": {"hu": " SZÜNET ", "en": " PAUSED "},
    "gold_lbl": {"hu": "Arany", "en": "Gold"},
    "shards_lbl": {"hu": "Csillagszilánk", "en": "Astral Shards"},
    "ash_lbl": {"hu": "Lélekhamu", "en": "Soul Ash"},
    "tp_lbl": {"hu": "Tehetségpont", "en": "Talent Pts"},
    "quest_ready": {"hu": "[LEADHATÓ!]", "en": "[CLAIMABLE!]"},
    "hotbar_extra": {
        "hu": "[bright_red][Q] Elixír({potions})[/] [magenta][R] Kitörés({rift}%)[/] [cyan][E] Portál/NPC[/] [gold1][H] Menedék[/] [bright_green][F7] {gfx}[/] [grey74][F8] EN [F9] Ment[/]",
        "en": "[bright_red][Q] Elixir({potions})[/] [magenta][R] Overdrive({rift}%)[/] [cyan][E] Portal/NPC[/] [gold1][H] Town[/] [bright_green][F7] {gfx}[/] [grey74][F8] HU [F9] Save[/]",
    },
    "gfx_short_retro": {"hu": "Retro", "en": "Retro"},
    "gfx_short_sprite": {"hu": "Sprite", "en": "Sprite"},
    "threat_legend": {
        "hu": "Erő: [#3fb950]■Gyenge[/] [#e3b341]■Mérsékelt[/] [#ff8c24]■Erős[/] [#ff4444]■Piros:Veszély[/] [bold #ff1744 on #3b040c]■Vörös:Legyőz[/]",
        "en": "Threat: [#3fb950]■Weak[/] [#e3b341]■Moderate[/] [#ff8c24]■Tough[/] [#ff4444]■Red:Deadly[/] [bold #ff1744 on #3b040c]■Crimson:Lethal[/]",
    },
    "town_legend": {
        "hu": "\n[⚕] Gyógyító Kút  [⚒] Lélekkovács  [?] Megbízások  [⚖] Relikviák  [Ω] Hasadék-Portál",
        "en": "\n[⚕] Wellspring  [⚒] Soulforge  [?] Contracts  [⚖] Reliquary  [Ω] Rift Portal",
    },
    "vitals_title": {"hu": "Hős Állapota", "en": "Hero Vitals"},
    "hp_lbl": {"hu": "Életerő", "en": "Health"},
    "xp_lbl": {"hu": "Tapaszt", "en": "Exp"},
    "rift_lbl": {"hu": "Hasadék", "en": "RiftChg"},
    "armor_lbl": {"hu": "Páncél", "en": "Armor"},
    "mit_short": {"hu": "véd.", "en": "red."},
    "no_buffs": {"hu": "Nincs aktív harci módosító", "en": "No active combat modifiers"},
    "buff_shield": {"hu": "🛡 Pajzs ({t})", "en": "🛡 Aegis ({t})"},
    "buff_crit": {"hu": "✦ Ragadozó ({t})", "en": "✦ Stalker ({t})"},
    "buff_overdrive": {"hu": "⚡ KITÖRÉS ({t})", "en": "⚡ OVERDRIVE ({t})"},
    "town_radar_title": {"hu": "Parázsvár Főtere", "en": "Emberhold Courtyard"},
    "town_radar_hint": {
        "hu": "Lépj oda az NPC-khez vagy a jobboldali [bold magenta]Ω[/] Hasadék-Portálhoz!",
        "en": "Walk up to NPCs or the [bold magenta]Ω[/] Rift Portal on the right!",
    },
    "boss_tag": {"hu": "👑 FŐELLENSÉG", "en": "👑 RIFT BOSS"},
    "elite_tag": {"hu": "★ ELIT", "en": "★ ELITE"},
    "cc_stun": {"hu": "KÁBULT", "en": "STUNNED"},
    "cc_slow": {"hu": "LASSÍTOTT", "en": "SLOWED"},
    "enemies_left": {"hu": "Hátralévő ellenfelek", "en": "Remaining foes"},
    "no_visible_foes": {"hu": "Nincs ellenfél a fénykörben.", "en": "No foes within torchlight."},
    "help_block": {
        "hu": (
            "[bold underline]Irányítás (Emberveil)[/]\n"
            "[bold]WASD / Nyilak[/]: Mozgás & Közelharc\n"
            "[bold]1 - 4[/]: Kaszt-képességek\n"
            "[bold]R[/]: Hasadék-Kitörés (100% töltésnél!)\n"
            "[bold]Q[/]: Elixír  |  [bold]E[/]: Portál / NPC\n"
            "[bold]H[/]: Menedék |  [bold]P[/]: Szünet\n"
            "[bold]F7[/]: Grafika (Retro / Sprite ikonok)\n"
            "[bold]F8[/]: Nyelv (HU/EN)  |  [bold]F9[/]: Mentés\n\n"
            "[grey62]Legyőzött lények: {kills} | Főellenségek: {bosses}[/]"
        ),
        "en": (
            "[bold underline]Controls (Emberveil)[/]\n"
            "[bold]WASD / Arrows[/]: Move & Melee Strike\n"
            "[bold]1 - 4[/]: Class Abilities\n"
            "[bold]R[/]: Rift Overdrive (at 100% charge!)\n"
            "[bold]Q[/]: Elixir  |  [bold]E[/]: Portal / NPC\n"
            "[bold]H[/]: Sanctuary | [bold]P[/]: Pause\n"
            "[bold]F7[/]: Graphics (Retro / Color Sprites)\n"
            "[bold]F8[/]: Lang (HU/EN)  |  [bold]F9[/]: Save\n\n"
            "[grey62]Foes Slain: {kills} | Rift Bosses: {bosses}[/]"
        ),
    },
    # Hátizsák & Kovács szövegek
    "equipped_header": {"hu": "Viselt Felszerelés:", "en": "Equipped Gear:"},
    "empty_slot": {"hu": "(üres)", "en": "(empty)"},
    "power_short": {"hu": "Erő", "en": "Pwr"},
    "inv_empty": {
        "hu": "A hátizsák üres. Győzz le szörnyeket a Hasadékokban vagy nyiss Relikvialádát!",
        "en": "Inventory is empty. Slay foes in the Rifts or open a Relic Chest!",
    },
    "rarity_lbl": {"hu": "Ritkaság", "en": "Rarity"},
    "slot_lbl": {"hu": "Hely", "en": "Slot"},
    "stats_lbl": {"hu": "Értékek", "en": "Stats"},
    "vs_equipped": {"hu": "a viselthez képest", "en": "vs equipped"},
    "sockets_lbl": {"hu": "Foglalatok", "en": "Sockets"},
    "empty_socket": {"hu": "◇ Üres ékkő-foglalat", "en": "◇ Empty gem socket"},
    "no_sockets": {"hu": "(Nincs foglalat)", "en": "(No sockets)"},
    "currently_equipped": {"hu": "Jelenleg viselt", "en": "Currently Equipped"},
    "nothing_equipped": {"hu": "(Nincs felszerelve semmi)", "en": "(Nothing equipped)"},
    "no_gems_bag": {"hu": "(Nincs ékkő a táskában)", "en": "(No gems in pouch)"},
    "no_item_in_slot": {
        "hu": "Nincs viselt tárgy ezen a helyen ({slot}).",
        "en": "No item equipped in this slot ({slot}).",
    },
    "temper_cost": {"hu": "Lélekkovácsolás (+{lv}) ára", "en": "Soul Temper (+{lv}) cost"},
    "selected_gem": {"hu": "Kiválasztott ékkő", "en": "Selected Gem"},
    "none_selected": {"hu": "Nincs kiválasztva", "en": "None selected"},
    "no_socketed_gems": {"hu": "(Nincs befoglalt ékkő)", "en": "(No socketed gems)"},
    "avail_tp": {"hu": "Elérhető Tehetségpontok", "en": "Available Talent Points"},
    "char_sheet": {"hu": "Teljes Karakterlap", "en": "Character Sheet"},
    "total_dmg": {"hu": "Össz-Sebzés", "en": "Total Damage"},
    "max_hp_full": {"hu": "Maximális Életerő", "en": "Maximum Health"},
    "armor_full": {"hu": "Páncélérték", "en": "Armor Rating"},
    "dmg_red_full": {"hu": "sebzéscsökkentés", "en": "damage reduction"},
    "crit_ch_full": {"hu": "Kritikus esély", "en": "Critical Chance"},
    "crit_dmg_full": {"hu": "Kritikus sebzés", "en": "Critical Damage"},
    "loot_bonus_full": {"hu": "Mágikus Zsákmány & Arany bónusz", "en": "Magic Find & Gold Bonus"},
    "rec_lv": {"hu": "Ajánlott Sz.", "en": "Rec. Lv."},
    "boss_lbl": {"hu": "Főellenség", "en": "Boss"},
    "locked_zone": {
        "hu": "(Győzd le az előző Hasadék főellenségét!)",
        "en": "(Defeat the previous Rift Boss to unlock!)",
    },
    "diff_row": {
        "hu": "Ellenfél x{em:.1f}, XP x{xm:.1f}, Loot +{lb}%",
        "en": "Foes x{em:.1f}, XP x{xm:.1f}, Loot +{lb}%",
    },
}

# Stat nevek formázása
STAT_LABELS: Dict[str, Dict[str, str]] = {
    "damage": {"hu": "+{v} Sebzés", "en": "+{v} Damage"},
    "max_hp": {"hu": "+{v} Életerő", "en": "+{v} Health"},
    "armor": {"hu": "+{v} Páncél", "en": "+{v} Armor"},
    "crit_chance": {"hu": "+{v}% Krit%", "en": "+{v}% Crit%"},
    "crit_dmg": {"hu": "+{v}% KritSebz", "en": "+{v}% CritDmg"},
    "magic_find": {"hu": "+{v}% Loot%", "en": "+{v}% MagicFind"},
}

RARITY_NAMES: Dict[str, Dict[str, str]] = {
    "common": {"hu": "Közönséges", "en": "Common"},
    "improved": {"hu": "Kifinomult", "en": "Refined"},
    "magic": {"hu": "Árkán", "en": "Arcane"},
    "extraordinary": {"hu": "Relikvia", "en": "Relic"},
    "legendary": {"hu": "Legendás", "en": "Legendary"},
    "mythic": {"hu": "Ősi Mítikus", "en": "Primordial Mythic"},
}

DIFF_NAMES: Dict[str, Dict[str, str]] = {
    "normal": {"hu": "Felfedező", "en": "Wayfarer"},
    "painful": {"hu": "Kegyetlen", "en": "Merciless"},
    "excruciating": {"hu": "Gyötrő", "en": "Torment"},
    "fatal": {"hu": "Végzetes", "en": "Lethal"},
    "infernal": {"hu": "Örvénylő Pokol", "en": "Abyssal"},
}

SLOT_NAMES: Dict[str, Dict[str, str]] = {
    "weapon": {"hu": "Fegyver", "en": "Weapon"},
    "helm": {"hu": "Fejvért", "en": "Helm"},
    "armor": {"hu": "Mellvért", "en": "Chestplate"},
    "boots": {"hu": "Csizma", "en": "Greaves"},
    "ring": {"hu": "Gyűrű", "en": "Signet"},
    "amulet": {"hu": "Talizmán", "en": "Talisman"},
}

GEM_NAMES: Dict[str, Dict[str, str]] = {
    "ruby": {"hu": "Vérkő Rubin", "en": "Crimson Ruby"},
    "emerald": {"hu": "Életsmaragd", "en": "Verdant Emerald"},
    "sapphire": {"hu": "Csillagzafír", "en": "Astral Sapphire"},
    "onyx": {"hu": "Obszidián Ónix", "en": "Obsidian Onyx"},
    "diamond": {"hu": "Hasadék-Gyémánt", "en": "Rift Diamond"},
}

GEM_TIER_NAMES: Dict[int, Dict[str, str]] = {
    1: {"hu": "Töredék", "en": "Chipped"},
    2: {"hu": "Csiszolt", "en": "Cut"},
    3: {"hu": "Sugárzó", "en": "Radiant"},
    4: {"hu": "Uralkodói", "en": "Sovereign"},
    5: {"hu": "Örökkévaló", "en": "Eternal"},
}

# Tárgy alapnevek, előtagok és utótagok (index alapján élőben fordíthatók!)
WEAPON_BASES: Dict[str, List[Dict[str, str]]] = {
    "pyreblade": [
        {"hu": "Obszidiánpenge", "en": "Obsidian Blade"},
        {"hu": "Parázspöröly", "en": "Cinder Maul"},
        {"hu": "Vulkánbárd", "en": "Volcanic Greataxe"},
        {"hu": "Naplángpallós", "en": "Sunfire Claymore"},
    ],
    "weaver": [
        {"hu": "Csillagpálca", "en": "Starwand"},
        {"hu": "Éterbot", "en": "Aether Staff"},
        {"hu": "Ürességkódex", "en": "Void Grimoire"},
        {"hu": "Asztráljogar", "en": "Astral Scepter"},
    ],
    "stalker": [
        {"hu": "Árnyékíj", "en": "Shadowbow"},
        {"hu": "Holdsarló Íj", "en": "Crescent Longbow"},
        {"hu": "Tövisvető", "en": "Briar Recurve"},
        {"hu": "Fantomszámszeríj", "en": "Phantom Arbalest"},
    ],
    "savant": [
        {"hu": "Éterkarabély", "en": "Aether Carbine"},
        {"hu": "Tekercsvető", "en": "Coil Launcher"},
        {"hu": "Óramű Mordály", "en": "Clockwork Blunderbuss"},
        {"hu": "Plazmaágyú", "en": "Arc Cannon"},
    ],
}

ARMOR_BASES: Dict[str, List[Dict[str, str]]] = {
    "helm": [
        {"hu": "Vassisak", "en": "Iron Greathelm"},
        {"hu": "Korona", "en": "Diadem"},
        {"hu": "Árnycsuklya", "en": "Shadow Cowl"},
    ],
    "armor": [
        {"hu": "Mellvért", "en": "Cuirass"},
        {"hu": "Rúnapáncél", "en": "Runeplate"},
        {"hu": "Csillagköpeny", "en": "Astral Vestment"},
    ],
    "boots": [
        {"hu": "Harci Csizma", "en": "War Greaves"},
        {"hu": "Vándorsaru", "en": "Strider Boots"},
        {"hu": "Vasalt Lábvért", "en": "Sabatons"},
    ],
    "ring": [
        {"hu": "Pecsétgyűrű", "en": "Signet Ring"},
        {"hu": "Étergyűrű", "en": "Aether Band"},
    ],
    "amulet": [
        {"hu": "Medál", "en": "Pendant"},
        {"hu": "Csillagszem", "en": "Starlight Amulet"},
    ],
}

ITEM_PREFIXES: List[Dict[str, str]] = [
    {"hu": "Parázsló", "en": "Smoldering"},
    {"hu": "Asztrális", "en": "Astral"},
    {"hu": "Árnyékszövött", "en": "Umbral"},
    {"hu": "Viharvert", "en": "Tempest"},
    {"hu": "Uralkodói", "en": "Sovereign"},
    {"hu": "Vérmarta", "en": "Bloodforged"},
    {"hu": "Fagyláncolt", "en": "Frostbound"},
]

ITEM_SUFFIXES: List[Dict[str, str]] = [
    {"hu": "a Pusztításból", "en": "of Ruin"},
    {"hu": "az Örökkévalóságból", "en": "of Eternity"},
    {"hu": "a Hasadékból", "en": "of the Rift"},
    {"hu": "a Vadászatból", "en": "of the Hunt"},
    {"hu": "a Csillagokból", "en": "of Starlight"},
]

MYTHIC_NAMES: Dict[str, Dict[str, str]] = {
    "malakor_crown": {"hu": "Malakor Csontkoronája", "en": "Crown of Regent Malakor"},
    "sylvara_staff": {"hu": "Sylvara Ködpálcája", "en": "Sylvara's Mistweaver Rod"},
    "pyre_maul": {"hu": "Parázsvár Örökpörölye", "en": "Eternal Maul of Emberhold"},
    "xalkorath_plate": {"hu": "Xal'korath Hasadékvértje", "en": "Riftplate of Xal'korath"},
    "astral_heart": {"hu": "A Hasadék Pulzáló Szíve", "en": "Beating Heart of the Rift"},
    "ember_signet": {"hu": "Az Első Őrző Pecsétje", "en": "Signet of the First Warden"},
    "wind_greaves": {"hu": "Csillagjáró Csizma", "en": "Starwalker Greaves"},
}


def tr(lang: str, key: str, **kwargs: object) -> str:
    lg = lang if lang in SUPPORTED_LANGS else "hu"
    entry = UI_TEXT.get(key)
    if not entry:
        return key
    template = entry.get(lg, entry.get("hu", key))
    return template.format(**kwargs) if kwargs else template
