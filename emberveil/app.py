"""Textual TUI felület az Emberveil (Árnyékparázs) kétnyelvű (HU/EN) ARPG játékhoz."""

from __future__ import annotations

from pathlib import Path
from typing import List, Optional

from rich.text import Text
from textual import events
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import (
    Button,
    Footer,
    Input,
    Label,
    OptionList,
    Static,
    TabbedContent,
    TabPane,
)
from textual.widgets.option_list import Option

from .i18n import STAT_LABELS, SUPPORTED_LANGS, tr
from .models import (
    CLASSES,
    DIFFICULTIES,
    GEM_COLORS,
    RARITIES,
    SLOT_KEYS,
    TALENTS,
    Hero,
    Item,
    create_new_hero,
    gem_bonus_text,
    gem_display_name,
    load_hero,
    parse_gem_key,
    save_hero,
    slot_label,
)
from .world import ZONES, GameWorld, assess_enemy_threat


def get_default_save_path() -> Path:
    """Felhasználói adatmappa (pl. ~/.local/share/emberveil/savegame.json), hogy pip telepítés után bárhonnan működjön."""
    try:
        from platformdirs import user_data_dir

        base = Path(user_data_dir("emberveil", "emberveil"))
    except Exception:
        base = Path.home() / ".emberveil"
    base.mkdir(parents=True, exist_ok=True)
    return base / "savegame.json"


SAVE_PATH = get_default_save_path()


def make_bar(current: int, maximum: int, width: int, fill_color: str, back_color: str = "grey23") -> str:
    maximum = max(1, maximum)
    ratio = max(0.0, min(1.0, current / maximum))
    filled = int(round(ratio * width))
    empty = width - filled
    return f"[{fill_color}]{'█' * filled}[/][{back_color}]{'░' * empty}[/]"


def format_item_stats(item: Item, lang: str) -> str:
    st = item.effective_stats()
    parts: List[str] = []
    for key in ("damage", "max_hp", "armor", "crit_chance", "crit_dmg", "magic_find"):
        if key in st:
            val = f"{st[key]:.1f}" if key == "crit_chance" else f"{int(round(st[key]))}"
            parts.append(STAT_LABELS[key][lang].format(v=val))
    if parts:
        return ", ".join(parts)
    return "Basic gear" if lang == "en" else "Alap felszerelés"


class MapCanvas(Static, can_focus=True):
    """Fókuszálható 2D térkép-vászon WASD / Nyíl / Képesség / Hasadék-Kitörés irányítással."""

    def on_key(self, event: events.Key) -> None:
        app: EmberveilApp = self.app  # type: ignore[assignment]
        key = event.key
        move_map = {
            "up": (0, -1),
            "w": (0, -1),
            "W": (0, -1),
            "down": (0, 1),
            "s": (0, 1),
            "S": (0, 1),
            "left": (-1, 0),
            "a": (-1, 0),
            "A": (-1, 0),
            "right": (1, 0),
            "d": (1, 0),
            "D": (1, 0),
        }
        if key in move_map:
            dx, dy = move_map[key]
            app.handle_hero_move(dx, dy)
            event.stop()
            event.prevent_default()
        elif key == "space":
            app.handle_skill(0)
            event.stop()
            event.prevent_default()
        elif key in ("1", "2", "3", "4"):
            app.handle_skill(int(key) - 1)
            event.stop()
            event.prevent_default()
        elif key in ("r", "R"):
            app.action_rift_overdrive()
            event.stop()
            event.prevent_default()
        elif key in ("q", "Q"):
            app.action_drink_potion()
            event.stop()
            event.prevent_default()
        elif key in ("e", "E", "enter"):
            app.action_interact()
            event.stop()
            event.prevent_default()
        elif key in ("h", "H"):
            app.action_return_town()
            event.stop()
            event.prevent_default()
        elif key in ("p", "P"):
            app.action_toggle_pause()
            event.stop()
            event.prevent_default()


class TitleScreen(Screen):
    """Kétnyelvű (HU/EN) főmenü, grafikai módválasztó és karakterkészítő képernyő."""

    BINDINGS = [
        Binding("f7", "toggle_gfx", "Retro / Sprite"),
        Binding("f8", "toggle_lang", "HU / EN"),
        Binding("escape", "app.quit", "Quit / Kilépés"),
    ]

    def __init__(self, saved_hero: Optional[Hero] = None, initial_lang: str = "hu", initial_gfx: str = "retro") -> None:
        super().__init__()
        self.saved_hero = saved_hero
        self.lang = saved_hero.language if saved_hero is not None else initial_lang
        if self.lang not in SUPPORTED_LANGS:
            self.lang = "hu"
        self.gfx = saved_hero.graphics_mode if saved_hero is not None else initial_gfx
        if self.gfx not in ("retro", "sprite"):
            self.gfx = "retro"
        self.selected_class = "pyreblade"

    def compose(self) -> ComposeResult:
        with Container(id="title-box"):
            yield Static("", id="title-banner")
            with Horizontal(id="title-toggles"):
                yield Button("", id="btn-lang-title", variant="primary")
                yield Button("", id="btn-gfx-title", variant="default")
            if self.saved_hero is not None:
                yield Button("", id="btn-continue", variant="success")

            with Horizontal(id="create-row"):
                with Vertical(id="class-pick-col"):
                    yield Label("", id="lbl-hero-name")
                    yield Input(value=tr(self.lang, "default_hero_name"), id="hero-name-input")
                    yield Label("", id="lbl-pick-class")
                    yield OptionList(id="class-list")
                with Vertical(id="class-preview-col"):
                    yield Static("", id="class-preview")
                    yield Button("", id="btn-start-new", variant="warning")

    def on_mount(self) -> None:
        self._rebuild_localized_ui()

    def action_toggle_lang(self) -> None:
        old_default = tr(self.lang, "default_hero_name")
        self.lang = "en" if self.lang == "hu" else "hu"
        inp = self.query_one("#hero-name-input", Input)
        if inp.value.strip() in ("", old_default):
            inp.value = tr(self.lang, "default_hero_name")
        self._rebuild_localized_ui()

    def action_toggle_gfx(self) -> None:
        self.gfx = "sprite" if self.gfx == "retro" else "retro"
        self._rebuild_localized_ui()

    def _rebuild_localized_ui(self) -> None:
        lg = self.lang
        self.query_one("#title-banner", Static).update(tr(lg, "banner"))
        self.query_one("#btn-lang-title", Button).label = tr(lg, "lang_button")
        gfx_key = "gfx_button_sprite" if self.gfx == "sprite" else "gfx_button_retro"
        self.query_one("#btn-gfx-title", Button).label = tr(lg, gfx_key)
        self.query_one("#lbl-hero-name", Label).update(tr(lg, "lbl_hero_name"))
        self.query_one("#hero-name-input", Input).placeholder = tr(lg, "ph_hero_name")
        self.query_one("#lbl-pick-class", Label).update(tr(lg, "lbl_pick_class"))
        self.query_one("#btn-start-new", Button).label = tr(lg, "btn_start_new")

        if self.saved_hero is not None:
            sh = self.saved_hero
            cdef = CLASSES[sh.class_key]
            self.query_one("#btn-continue", Button).label = tr(
                lg,
                "btn_continue",
                name=sh.name,
                level=sh.level,
                cls=cdef.name(lg),
                gold=sh.gold,
                shards=sh.astral_shards,
            )

        olist = self.query_one("#class-list", OptionList)
        olist.clear_options()
        ckeys = list(CLASSES.keys())
        for c in CLASSES.values():
            olist.add_option(Option(f"{c.name(lg)} ({c.resource_name(lg)})", id=c.key))
        olist.highlighted = ckeys.index(self.selected_class) if self.selected_class in ckeys else 0
        self._refresh_preview()

    def _refresh_preview(self) -> None:
        lg = self.lang
        c = CLASSES[self.selected_class]
        rname = c.resource_name(lg)
        icon_preview = c.sprite if self.gfx == "sprite" else c.symbol
        lines = [
            f"[bold {c.color}]{icon_preview} {c.name(lg)}[/] — [italic]{c.title(lg)}[/]",
            f"{c.lore(lg)}\n",
            f"[bold]{tr(lg, 'resource_lbl')}:[/] [{c.resource_color}]{rname} ({c.max_resource})[/]  |  "
            f"[bold]{tr(lg, 'base_hp_lbl')}:[/] {c.base_hp}  |  [bold]{tr(lg, 'dmg_lbl')}:[/] {c.base_damage}  |  "
            f"[bold]{tr(lg, 'crit_lbl')}:[/] {c.base_crit:.0f}%\n",
            tr(lg, "skills_header"),
        ]
        for sk in c.skills:
            cost_txt = f"+{-sk.cost} {rname}" if sk.cost < 0 else f"{sk.cost} {rname}"
            lines.append(f" [{sk.color}][{sk.hotkey}] {sk.symbol} {sk.name(lg)}[/] ({cost_txt}): {sk.desc(lg)}")
        self.query_one("#class-preview", Static).update("\n".join(lines))

    def on_option_list_option_highlighted(self, event: OptionList.OptionHighlighted) -> None:
        if event.option_list.id == "class-list" and event.option.id:
            self.selected_class = str(event.option.id)
            self._refresh_preview()

    def on_option_list_option_selected(self, event: OptionList.OptionSelected) -> None:
        if event.option_list.id == "class-list" and event.option.id:
            self.selected_class = str(event.option.id)
            self._refresh_preview()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        app: EmberveilApp = self.app  # type: ignore[assignment]
        if event.button.id == "btn-lang-title":
            self.action_toggle_lang()
        elif event.button.id == "btn-gfx-title":
            self.action_toggle_gfx()
        elif event.button.id == "btn-continue" and self.saved_hero is not None:
            self.saved_hero.language = self.lang
            self.saved_hero.graphics_mode = self.gfx
            app.start_game_with_hero(self.saved_hero)
        elif event.button.id == "btn-start-new":
            name = self.query_one("#hero-name-input", Input).value.strip()
            hero = create_new_hero(name, self.selected_class, language=self.lang, graphics_mode=self.gfx)
            app.start_game_with_hero(hero)


class EmberveilApp(App):
    """Emberveil (Árnyékparázs) kétnyelvű TUI ARPG főalkalmazás."""

    TITLE = "Emberveil - Chronicles of the Rift"

    CSS = """
    Screen {
        background: #0d1117;
        color: #e6edf3;
    }
    #title-box {
        width: 98;
        height: auto;
        margin: 1 2;
        padding: 1 2;
        border: heavy #d29922;
        background: #161b22;
    }
    #title-banner {
        text-align: center;
    }
    #title-toggles {
        height: auto;
        margin-bottom: 1;
    }
    #btn-lang-title, #btn-gfx-title {
        width: 1fr;
        margin-right: 1;
    }
    #btn-continue {
        width: 100%;
        margin-bottom: 1;
    }
    #create-row {
        height: 21;
    }
    #class-pick-col {
        width: 34;
        padding-right: 2;
    }
    #class-preview-col {
        width: 1fr;
        padding: 1;
        border: round #30363d;
        background: #0d1117;
    }
    #class-preview {
        height: 1fr;
    }
    #btn-start-new {
        width: 100%;
    }
    #top-bar {
        height: 4;
        padding: 0 1;
        border: round #d29922;
        background: #161b22;
    }
    #body-row {
        height: 1fr;
    }
    #main-left {
        width: 2fr;
        height: 1fr;
    }
    #sidebar {
        width: 1fr;
        min-width: 35;
        max-width: 45;
        height: 1fr;
        padding-left: 1;
    }
    TabPane {
        overflow-y: auto;
    }
    #map-canvas {
        height: 15;
        padding: 0 1;
        border: heavy #30363d;
        background: #090c10;
    }
    #map-canvas:focus {
        border: heavy #58a6ff;
    }
    #skill-bar {
        height: 4;
        padding: 0 1;
        border: round #30363d;
        background: #161b22;
    }
    #combat-log {
        height: 1fr;
        min-height: 5;
        padding: 0 1;
        border: round #30363d;
        background: #0d1117;
    }
    #vitals-panel {
        height: auto;
        padding: 0 1;
        border: round #d29922;
        background: #161b22;
    }
    #target-panel {
        height: auto;
        min-height: 5;
        padding: 0 1;
        border: round #8b949e;
        background: #161b22;
    }
    #help-panel {
        height: 1fr;
        padding: 0 1;
        border: round #30363d;
        background: #0d1117;
    }
    .row-btns {
        height: auto;
        margin-top: 1;
    }
    .row-btns Button {
        margin-right: 1;
    }
    #inv-split, #forge-split, #zone-split {
        height: 11;
    }
    #inv-list, #forge-slot-list, #gem-list, #talent-list, #zone-list, #diff-list {
        height: 1fr;
    }
    #item-detail, #forge-detail, #full-stats {
        width: 1fr;
        padding: 0 1;
        border: round #30363d;
        background: #161b22;
    }
    #equipped-view {
        height: auto;
        padding: 0 1;
        border: round #30363d;
        background: #161b22;
        margin-bottom: 1;
    }
    """

    BINDINGS = [
        Binding("f1", "switch_tab('tab-world')", "World/Világ"),
        Binding("f2", "switch_tab('tab-inv')", "Inv/Táska"),
        Binding("f3", "switch_tab('tab-forge')", "Forge/Kovács"),
        Binding("f4", "switch_tab('tab-talents')", "Talents/Fa"),
        Binding("f5", "switch_tab('tab-zones')", "Rifts/Hasadék"),
        Binding("f7", "toggle_graphics", "Retro/Sprite"),
        Binding("f8", "toggle_language", "HU / EN"),
        Binding("f9", "save_now", "Save/Mentés"),
        Binding("r", "rift_overdrive", "Overdrive", show=False),
        Binding("q", "drink_potion", "Elixir", show=False),
        Binding("h", "return_town", "Sanctuary", show=False),
        Binding("p", "toggle_pause", "Pause", show=False),
    ]

    def __init__(self, initial_lang: str = "hu", initial_gfx: str = "retro") -> None:
        super().__init__()
        self.initial_lang = initial_lang if initial_lang in SUPPORTED_LANGS else "hu"
        self.initial_gfx = initial_gfx if initial_gfx in ("retro", "sprite") else "retro"
        self.hero: Hero = create_new_hero("Vándor", "pyreblade", language=self.initial_lang, graphics_mode=self.initial_gfx)
        self.world: GameWorld = GameWorld(self.hero)
        self.game_started: bool = False
        self.selected_inv_idx: int = 0
        self.selected_forge_slot: str = "weapon"
        self.selected_gem_key: Optional[str] = None
        self.selected_talent_idx: int = 0
        self.selected_zone_idx: int = 0

    @property
    def lang(self) -> str:
        return self.hero.language

    def compose(self) -> ComposeResult:
        yield Static("", id="top-bar")
        with Horizontal(id="body-row"):
            with Vertical(id="main-left"):
                with TabbedContent(id="tabs"):
                    with TabPane("Világ [F1]", id="tab-world"):
                        yield MapCanvas("", id="map-canvas")
                        yield Static("", id="skill-bar")
                        yield Static("", id="combat-log")
                    with TabPane("Hátizsák [F2]", id="tab-inv"):
                        yield Static("", id="equipped-view")
                        with Horizontal(id="inv-split"):
                            yield OptionList(id="inv-list")
                            yield Static("", id="item-detail")
                        with Horizontal(classes="row-btns"):
                            yield Button("", id="btn-equip", variant="primary")
                            yield Button("", id="btn-salvage", variant="warning")
                            yield Button("", id="btn-sell")
                            yield Button("", id="btn-salvage-low")
                            yield Button("", id="btn-toggle-autosalvage")
                    with TabPane("Kovács & Ékkő [F3]", id="tab-forge"):
                        with Horizontal(id="forge-split"):
                            yield OptionList(id="forge-slot-list")
                            yield OptionList(id="gem-list")
                            yield Static("", id="forge-detail")
                        with Horizontal(classes="row-btns"):
                            yield Button("", id="btn-upgrade", variant="warning")
                            yield Button("", id="btn-socket", variant="primary")
                            yield Button("", id="btn-unsocket")
                            yield Button("", id="btn-combine-gem", variant="success")
                        with Horizontal(classes="row-btns"):
                            yield Button("", id="btn-gamble-gold")
                            yield Button("", id="btn-gamble-shard", variant="primary")
                            yield Button("", id="btn-buy-potions", variant="error")
                    with TabPane("Tehetségfa [F4]", id="tab-talents"):
                        with Horizontal(id="inv-split"):
                            yield OptionList(id="talent-list")
                            yield Static("", id="full-stats")
                        with Horizontal(classes="row-btns"):
                            yield Button("", id="btn-spend-talent", variant="success")
                    with TabPane("Hasadékok [F5]", id="tab-zones"):
                        with Horizontal(id="zone-split"):
                            yield OptionList(id="zone-list")
                            yield OptionList(id="diff-list")
                        with Horizontal(classes="row-btns"):
                            yield Button("", id="btn-enter-zone", variant="warning")
                            yield Button("", id="btn-claim-quest", variant="success")
                            yield Button("", id="btn-go-town", variant="primary")
            with Vertical(id="sidebar"):
                yield Static("", id="vitals-panel")
                yield Static("", id="target-panel")
                yield Static("", id="help-panel")
        yield Footer()

    def on_mount(self) -> None:
        saved = load_hero(SAVE_PATH)
        self.push_screen(TitleScreen(saved_hero=saved, initial_lang=self.initial_lang, initial_gfx=self.initial_gfx))
        self.set_interval(0.50, self._on_game_tick)

    def start_game_with_hero(self, hero: Hero) -> None:
        self.hero = hero
        self.world = GameWorld(self.hero)
        self.selected_zone_idx = self.hero.highest_zone_unlocked
        self.game_started = True
        if len(self.screen_stack) > 1:
            self.pop_screen()
        self._apply_static_labels()
        self.refresh_all_panels(rebuild_lists=True)
        self.set_timer(0.05, self._focus_map)

    def _focus_map(self) -> None:
        try:
            self.query_one("#map-canvas", MapCanvas).focus()
        except Exception:
            pass

    def _apply_static_labels(self) -> None:
        lg = self.lang
        self.title = tr(lg, "app_title")
        tabs = self.query_one("#tabs", TabbedContent)
        for tid, tkey in [
            ("tab-world", "tab_world"),
            ("tab-inv", "tab_inv"),
            ("tab-forge", "tab_forge"),
            ("tab-talents", "tab_talents"),
            ("tab-zones", "tab_zones"),
        ]:
            try:
                tabs.get_tab(tid).label = tr(lg, tkey)
            except Exception:
                pass

        btn_map = {
            "btn-equip": "btn_equip",
            "btn-salvage": "btn_salvage",
            "btn-sell": "btn_sell",
            "btn-salvage-low": "btn_salvage_low",
            "btn-upgrade": "btn_upgrade",
            "btn-socket": "btn_socket",
            "btn-unsocket": "btn_unsocket",
            "btn-combine-gem": "btn_combine_gem",
            "btn-gamble-gold": "btn_gamble_gold",
            "btn-gamble-shard": "btn_gamble_shard",
            "btn-buy-potions": "btn_buy_potions",
            "btn-spend-talent": "btn_spend_talent",
            "btn-enter-zone": "btn_enter_zone",
            "btn-claim-quest": "btn_claim_quest",
            "btn-go-town": "btn_go_town",
        }
        for bid, bkey in btn_map.items():
            self.query_one(f"#{bid}", Button).label = tr(lg, bkey)

    def action_toggle_graphics(self) -> None:
        if len(self.screen_stack) > 1 and isinstance(self.screen, TitleScreen):
            self.screen.action_toggle_gfx()
            return
        self.hero.graphics_mode = "sprite" if self.hero.graphics_mode == "retro" else "retro"
        if self.lang == "en":
            mode_lbl = "COLOR SPRITES" if self.hero.graphics_mode == "sprite" else "RETRO UNICODE"
            note = f"Graphics mode: {mode_lbl}!"
        else:
            mode_lbl = "SZÍNES SPRITE/IKON" if self.hero.graphics_mode == "sprite" else "RETRO UNICODE"
            note = f"Grafikai mód: {mode_lbl}!"
        self.world.log(f"[bold bright_green]🎨 {note}[/]")
        self.notify(note)
        save_hero(self.hero, SAVE_PATH)
        self.refresh_world_and_sidebar()

    def action_toggle_language(self) -> None:
        if len(self.screen_stack) > 1 and isinstance(self.screen, TitleScreen):
            self.screen.action_toggle_lang()
            return
        self.hero.language = "en" if self.hero.language == "hu" else "hu"
        self._apply_static_labels()
        note = "Language switched to ENGLISH!" if self.lang == "en" else "Nyelv átváltva MAGYARRA!"
        self.world.log(f"[bold bright_cyan]🌐 {note}[/]")
        self.notify(note)
        save_hero(self.hero, SAVE_PATH)
        self.refresh_all_panels(rebuild_lists=True)

    def _on_game_tick(self) -> None:
        if not self.game_started or len(self.screen_stack) > 1:
            return
        self.world.tick()
        self.refresh_world_and_sidebar()

    # --- Irányítás ---
    def handle_hero_move(self, dx: int, dy: int) -> None:
        if not self.game_started:
            return
        ui_cmd = self.world.move_hero(dx, dy)
        if ui_cmd == "open_forge":
            self.action_switch_tab("tab-forge")
        self.refresh_world_and_sidebar()

    def handle_skill(self, idx: int) -> None:
        if not self.game_started:
            return
        self.world.use_skill(idx)
        self.refresh_world_and_sidebar()

    def action_rift_overdrive(self) -> None:
        if not self.game_started:
            return
        self.world.trigger_rift_overdrive()
        self.refresh_world_and_sidebar()

    def action_drink_potion(self) -> None:
        if not self.game_started:
            return
        self.world.drink_potion()
        self.refresh_world_and_sidebar()

    def action_interact(self) -> None:
        if not self.game_started:
            return
        ui_cmd = self.world.interact_here_or_adjacent()
        if ui_cmd == "open_forge":
            self.action_switch_tab("tab-forge")
        self.refresh_all_panels(rebuild_lists=False)

    def action_return_town(self) -> None:
        if not self.game_started:
            return
        self.world.enter_town()
        self.action_switch_tab("tab-world")
        self.refresh_world_and_sidebar()

    def action_toggle_pause(self) -> None:
        if not self.game_started:
            return
        self.world.paused = not self.world.paused
        if self.lang == "en":
            msg = "⏸ Game PAUSED." if self.world.paused else "▶ Game RESUMED."
        else:
            msg = "⏸ Játék SZÜNETEL." if self.world.paused else "▶ Játék FOLYTATÓDIK."
        self.world.log(f"[bold yellow]{msg}[/]")
        self.refresh_world_and_sidebar()

    def action_save_now(self) -> None:
        if not self.game_started:
            return
        save_hero(self.hero, SAVE_PATH)
        msg = f"💾 Saved to {SAVE_PATH.name}!" if self.lang == "en" else f"💾 Állás elmentve ({SAVE_PATH.name})!"
        self.world.log(f"[bold bright_green]{msg}[/]")
        self.notify(msg)
        self.refresh_world_and_sidebar()

    def action_switch_tab(self, tab_id: str) -> None:
        tabs = self.query_one("#tabs", TabbedContent)
        tabs.active = tab_id
        self.refresh_all_panels(rebuild_lists=True)
        if tab_id == "tab-world":
            self.set_timer(0.05, self._focus_map)

    def on_tabbed_content_tab_activated(self, event: TabbedContent.TabActivated) -> None:
        if not self.game_started:
            return
        self.refresh_all_panels(rebuild_lists=True)
        if event.pane.id == "tab-world":
            self.set_timer(0.05, self._focus_map)

    # --- UI Frissítés ---
    def refresh_all_panels(self, rebuild_lists: bool = True) -> None:
        self.refresh_world_and_sidebar()
        if rebuild_lists:
            self._rebuild_inventory_tab()
            self._rebuild_forge_tab()
            self._rebuild_talents_tab()
            self._rebuild_zones_tab()

    def refresh_world_and_sidebar(self) -> None:
        lg = self.lang
        h = self.hero
        c = h.cdef
        st = h.computed_stats()
        zone = ZONES[self.world.current_zone_idx]
        diff = DIFFICULTIES[h.selected_difficulty]
        loc_txt = (
            f"[bright_cyan]{tr(lg, 'town_name')}[/]"
            if self.world.in_town
            else f"[magenta]{zone.name(lg)}[/] ([{diff.color}]{diff.label(lg)}[/])"
        )

        q_txt = ""
        if h.active_quest:
            q = h.active_quest
            rdy = f" [bold bright_green]{tr(lg, 'quest_ready')}[/]" if q.is_ready() else ""
            q_txt = f"  |  [yellow]? {self.world.quest_title(q)}: {q.progress_kills}/{q.target_kills}{rdy}[/]"

        pause_txt = f" [bold reverse yellow]{tr(lg, 'paused_badge')}[/]" if self.world.paused else ""
        top = (
            f"[bold {c.color}]{h.name}[/] — {tr(lg, 'level_short')} [bold]{h.level}[/] {c.name(lg)}  |  "
            f"{tr(lg, 'loc_lbl')}: {loc_txt}{pause_txt}\n"
            f"[gold1]$ {tr(lg, 'gold_lbl')}: {h.gold}[/]   [bright_cyan]❖ {tr(lg, 'shards_lbl')}: {h.astral_shards}[/]   "
            f"[medium_orchid1]⚒ {tr(lg, 'ash_lbl')}: {h.soul_ash}[/]   [bright_green]★ {tr(lg, 'tp_lbl')}: {h.talent_points}[/]{q_txt}"
        )
        self.query_one("#top-bar", Static).update(top)

        self.query_one("#map-canvas", MapCanvas).update(self.world.render_map(view_tiles_w=28, view_tiles_h=12))

        sk_parts: List[str] = []
        for sk in c.skills:
            cd = h.cooldowns.get(sk.key, 0)
            sname = sk.name(lg)
            if cd > 0:
                sk_parts.append(f"[grey53][{sk.hotkey}] {sname} ({cd}s)[/]")
            elif sk.cost > 0 and h.resource < sk.cost:
                sk_parts.append(f"[red][{sk.hotkey}] {sname} ({sk.cost})[/]")
            else:
                cost_s = f"+{-sk.cost}" if sk.cost < 0 else f"-{sk.cost}"
                sk_parts.append(f"[bold {sk.color}][{sk.hotkey}] {sk.symbol} {sname}[/][grey70]({cost_s})[/]")
        gfx_short = tr(lg, "gfx_short_sprite" if h.graphics_mode == "sprite" else "gfx_short_retro")
        extra = tr(lg, "hotbar_extra", potions=h.potions, rift=h.rift_charge, gfx=gfx_short)
        self.query_one("#skill-bar", Static).update("  ".join(sk_parts) + "\n" + extra)

        self.query_one("#combat-log", Static).update("\n".join(self.world.logs[-5:]))

        max_hp = int(st["max_hp"])
        hp_bar = make_bar(h.hp, max_hp, 16, "bright_red")
        res_bar = make_bar(h.resource, c.max_resource, 16, c.resource_color)
        rift_col = "bright_magenta" if h.rift_charge >= 100 else "medium_orchid1"
        rift_bar = make_bar(h.rift_charge, 100, 16, rift_col)
        xp_next = h.xp_to_next()
        xp_bar = make_bar(h.xp, xp_next, 16, "bright_yellow")

        buffs: List[str] = []
        if h.overdrive_ticks > 0:
            buffs.append(f"[bold bright_magenta]{tr(lg, 'buff_overdrive', t=h.overdrive_ticks)}[/]")
        if h.shield_ticks > 0:
            buffs.append(f"[cyan]{tr(lg, 'buff_shield', t=h.shield_ticks)}[/]")
        if h.crit_buff_ticks > 0:
            buffs.append(f"[gold1]{tr(lg, 'buff_crit', t=h.crit_buff_ticks)}[/]")
        buff_line = " ".join(buffs) if buffs else f"[grey53]{tr(lg, 'no_buffs')}[/]"

        rlabel = c.resource_name(lg)[:7]
        vitals = (
            f"[bold underline]{tr(lg, 'vitals_title')}[/]\n"
            f"{tr(lg, 'hp_lbl'):<7}: {hp_bar} [bold]{h.hp}/{max_hp}[/]\n"
            f"{rlabel:<7}: {res_bar} [bold]{h.resource}/{c.max_resource}[/]\n"
            f"{tr(lg, 'rift_lbl'):<7}: {rift_bar} [bold]{h.rift_charge}%[/]\n"
            f"{tr(lg, 'xp_lbl'):<7}: {xp_bar} {h.xp}/{xp_next}\n"
            f"{tr(lg, 'dmg_lbl'):<7}: [bold white]{st['damage']:.0f}[/]  {tr(lg, 'crit_lbl')}: [bold yellow]{st['crit_chance']:.1f}%[/] ({st['crit_dmg']:.0f}%)\n"
            f"{tr(lg, 'armor_lbl'):<7}: [bold cyan]{st['armor']}[/] ({st['dmg_reduction']:.0f}% {tr(lg, 'mit_short')})  Loot+: [green]+{st['magic_find']:.0f}%[/]\n"
            f"{buff_line}"
        )
        self.query_one("#vitals-panel", Static).update(vitals)

        boss = self.world.visible_boss()
        target = boss or self.world.nearest_enemy(max_dist=8)
        if self.world.in_town:
            t_txt = f"[bold bright_cyan]{tr(lg, 'town_radar_title')}[/]\n{tr(lg, 'town_radar_hint')}"
        elif target is not None:
            threat = assess_enemy_threat(h, target)
            t_bar = make_bar(target.hp, target.max_hp, 18, threat.fg)
            tag = (
                f" [bold gold1]{tr(lg, 'boss_tag')}[/]"
                if target.is_boss
                else (f" [gold1]{tr(lg, 'elite_tag')}[/]" if target.is_elite else "")
            )
            cc = []
            if target.stun_ticks > 0:
                cc.append(tr(lg, "cc_stun"))
            if target.slow_ticks > 0:
                cc.append(tr(lg, "cc_slow"))
            cc_s = f" [cyan]({', '.join(cc)})[/]" if cc else ""
            hp_u = "HP" if lg == "en" else "ÉP"
            t_icon = target.sprite if h.graphics_mode == "sprite" else target.symbol
            t_txt = (
                f"[bold {threat.fg}]{t_icon} {target.name(lg)}[/]{tag}{cc_s}\n"
                f"{threat.label(lg)}\n"
                f"{hp_u}: {t_bar} {max(0, target.hp)}/{target.max_hp}  |  {tr(lg, 'enemies_left')}: [bold]{len(self.world.enemies)}[/]"
            )
        else:
            t_txt = f"[grey70]{tr(lg, 'no_visible_foes')}[/]\n{tr(lg, 'enemies_left')}: [bold]{len(self.world.enemies)}[/]"
        self.query_one("#target-panel", Static).update(t_txt)

        self.query_one("#help-panel", Static).update(
            tr(lg, "help_block", kills=h.kills_total, bosses=h.bosses_slain)
        )

    # --- F2: Hátizsák ---
    def _rebuild_inventory_tab(self) -> None:
        lg = self.lang
        h = self.hero
        eq_lines = [f"[bold underline]{tr(lg, 'equipped_header')}[/]"]
        row_items: List[str] = []
        for s_key in SLOT_KEYS:
            s_name = slot_label(s_key, lg)
            it = h.equipped.get(s_key)
            if it is None:
                row_items.append(f"[grey53]{s_name}: {tr(lg, 'empty_slot')}[/]")
            else:
                rc = RARITIES[it.rarity].color
                row_items.append(
                    f"{s_name}: [bold {rc}]{it.display_title(lg)}[/] [grey70]({tr(lg, 'power_short')}:{it.power_score()})[/]"
                )
        eq_lines.append("  |  ".join(row_items[:3]))
        eq_lines.append("  |  ".join(row_items[3:]))
        self.query_one("#equipped-view", Static).update("\n".join(eq_lines))

        inv_list = self.query_one("#inv-list", OptionList)
        inv_list.clear_options()
        for idx, it in enumerate(h.inventory):
            rc = RARITIES[it.rarity].color
            prompt = Text.from_markup(
                f"[{rc}]{it.display_title(lg)}[/] [grey70]({slot_label(it.slot, lg)}, "
                f"{tr(lg, 'level_short')}{it.level}, {tr(lg, 'power_short')}:{it.power_score()})[/]"
            )
            inv_list.add_option(Option(prompt, id=f"inv_{idx}"))

        if h.inventory:
            self.selected_inv_idx = min(self.selected_inv_idx, len(h.inventory) - 1)
            inv_list.highlighted = self.selected_inv_idx
        self._update_inv_detail()

        auto_btn = self.query_one("#btn-toggle-autosalvage", Button)
        auto_btn.label = tr(lg, "btn_autosalvage_on" if h.auto_salvage_common else "btn_autosalvage_off")

    def _update_inv_detail(self) -> None:
        lg = self.lang
        h = self.hero
        panel = self.query_one("#item-detail", Static)
        if not h.inventory or self.selected_inv_idx >= len(h.inventory):
            panel.update(f"[grey62]{tr(lg, 'inv_empty')}[/]")
            return
        it = h.inventory[self.selected_inv_idx]
        rinfo = RARITIES[it.rarity]
        cur = h.equipped.get(it.slot)
        diff_power = it.power_score() - (cur.power_score() if cur else 0)
        diff_col = "bright_green" if diff_power >= 0 else "bright_red"
        diff_sign = "+" if diff_power >= 0 else ""

        gem_lines = [f"  ◈ {gem_display_name(g, lg)} ({gem_bonus_text(g, lg)})" for g in it.gems]
        for _ in range(it.max_sockets - len(it.gems)):
            gem_lines.append(f"  {tr(lg, 'empty_socket')}")
        gem_block = "\n".join(gem_lines) if gem_lines else f"  {tr(lg, 'no_sockets')}"

        cur_txt = (
            f"[{RARITIES[cur.rarity].color}]{cur.display_title(lg)}[/]\n  {format_item_stats(cur, lg)}"
            if cur
            else f"[grey53]{tr(lg, 'nothing_equipped')}[/]"
        )
        detail = (
            f"[bold {rinfo.color}]{it.display_title(lg)}[/]\n"
            f"{tr(lg, 'rarity_lbl')}: [{rinfo.color}]{rinfo.label(lg)}[/]  |  "
            f"{tr(lg, 'slot_lbl')}: {slot_label(it.slot, lg)}  |  {tr(lg, 'level_short')}: {it.level}\n"
            f"{tr(lg, 'stats_lbl')}: [bold white]{format_item_stats(it, lg)}[/]\n"
            f"{tr(lg, 'power_short')}: [bold]{it.power_score()}[/] ([{diff_col}]{diff_sign}{diff_power} {tr(lg, 'vs_equipped')}[/])\n"
            f"{tr(lg, 'sockets_lbl')}:\n{gem_block}\n\n"
            f"[underline]{tr(lg, 'currently_equipped')} ({slot_label(it.slot, lg)}):[/]\n{cur_txt}"
        )
        panel.update(detail)

    # --- F3: Kovács & Ékkő ---
    def _rebuild_forge_tab(self) -> None:
        lg = self.lang
        h = self.hero
        s_list = self.query_one("#forge-slot-list", OptionList)
        s_list.clear_options()
        for sk in SLOT_KEYS:
            it = h.equipped.get(sk)
            if it is None:
                prompt = Text.from_markup(f"[grey53]{slot_label(sk, lg)}: {tr(lg, 'empty_slot')}[/]")
            else:
                rc = RARITIES[it.rarity].color
                prompt = Text.from_markup(f"{slot_label(sk, lg)}: [{rc}]{it.display_title(lg)}[/]")
            s_list.add_option(Option(prompt, id=f"fslot_{sk}"))
        if self.selected_forge_slot in SLOT_KEYS:
            s_list.highlighted = SLOT_KEYS.index(self.selected_forge_slot)

        g_list = self.query_one("#gem-list", OptionList)
        g_list.clear_options()
        sorted_gems = sorted(
            [(k, cnt) for k, cnt in h.gem_bag.items() if cnt > 0],
            key=lambda pair: (0 if pair[1] >= 3 else 1, -parse_gem_key(pair[0])[1], parse_gem_key(pair[0])[0]),
        )
        if not sorted_gems:
            self.selected_gem_key = None
            g_list.add_option(Option(Text.from_markup(f"[grey53]{tr(lg, 'no_gems_bag')}[/]"), id="gem_none"))
        else:
            valid_keys = [k for k, _ in sorted_gems]
            if self.selected_gem_key not in valid_keys:
                self.selected_gem_key = valid_keys[0]
            for gk, cnt in sorted_gems:
                gtype, _ = parse_gem_key(gk)
                gcol = GEM_COLORS[gtype]
                prompt = Text.from_markup(
                    f"[{gcol}]◆ {gem_display_name(gk, lg)}[/] x{cnt} [grey70]({gem_bonus_text(gk, lg)})[/]"
                )
                g_list.add_option(Option(prompt, id=f"gem_{gk}"))
            g_list.highlighted = valid_keys.index(self.selected_gem_key)

        self._update_forge_detail()

    def _update_forge_detail(self) -> None:
        lg = self.lang
        h = self.hero
        it = h.equipped.get(self.selected_forge_slot)
        panel = self.query_one("#forge-detail", Static)
        if it is None:
            panel.update(f"[grey62]{tr(lg, 'no_item_in_slot', slot=slot_label(self.selected_forge_slot, lg))}[/]")
            return
        rc = RARITIES[it.rarity].color
        gems_s = (
            "\n".join(f" ◈ {gem_display_name(g, lg)}: {gem_bonus_text(g, lg)}" for g in it.gems)
            or f" {tr(lg, 'no_socketed_gems')}"
        )
        sel_gem_txt = (
            f"{gem_display_name(self.selected_gem_key, lg)} ({gem_bonus_text(self.selected_gem_key, lg)})"
            if self.selected_gem_key
            else tr(lg, "none_selected")
        )
        txt = (
            f"[bold {rc}]{it.display_title(lg)}[/]\n"
            f"{tr(lg, 'stats_lbl')}: {format_item_stats(it, lg)}\n"
            f"{tr(lg, 'temper_cost', lv=it.upgrade_level + 1)}:\n"
            f"  [medium_orchid1]{it.upgrade_cost_ash()} {tr(lg, 'ash_lbl')}[/] + [gold1]{it.upgrade_cost_gold()} {tr(lg, 'gold_lbl')}[/]\n"
            f"{tr(lg, 'sockets_lbl')} ({len(it.gems)}/{it.max_sockets}):\n{gems_s}\n\n"
            f"{tr(lg, 'selected_gem')}: [bold]{sel_gem_txt}[/]"
        )
        panel.update(txt)

    # --- F4: Tehetségfa ---
    def _rebuild_talents_tab(self) -> None:
        lg = self.lang
        h = self.hero
        t_list = self.query_one("#talent-list", OptionList)
        t_list.clear_options()
        for idx, tdef in enumerate(TALENTS):
            rank = h.talents.get(tdef.key, 0)
            col = "gold1" if rank >= tdef.max_rank else "bright_green"
            prompt = Text.from_markup(
                f"[bold {col}]{tdef.name(lg)}[/] [{rank}/{tdef.max_rank}] — [grey78]{tdef.desc(lg)}[/]"
            )
            t_list.add_option(Option(prompt, id=f"tal_{idx}"))
        t_list.highlighted = min(self.selected_talent_idx, len(TALENTS) - 1)

        st = h.computed_stats()
        stats_sheet = (
            f"[bold gold1]{tr(lg, 'avail_tp')}: {h.talent_points}[/]\n\n"
            f"[bold underline]{tr(lg, 'char_sheet')} ({h.cdef.name(lg)})[/]\n"
            f"• {tr(lg, 'level_short')}: [bold]{h.level}[/] ({h.xp}/{h.xp_to_next()} XP)\n"
            f"• {tr(lg, 'total_dmg')}: [bold]{st['damage']:.1f}[/]\n"
            f"• {tr(lg, 'max_hp_full')}: [bold]{st['max_hp']}[/]\n"
            f"• {tr(lg, 'armor_full')}: [bold]{st['armor']}[/] ({st['dmg_reduction']:.1f}% {tr(lg, 'dmg_red_full')})\n"
            f"• {tr(lg, 'crit_ch_full')}: [bold]{st['crit_chance']:.1f}%[/]\n"
            f"• {tr(lg, 'crit_dmg_full')}: [bold]{st['crit_dmg']:.0f}%[/]\n"
            f"• {tr(lg, 'loot_bonus_full')}: [bold]+{st['magic_find']:.0f}%[/]"
        )
        self.query_one("#full-stats", Static).update(stats_sheet)

    # --- F5: Hasadékok & Nehézség ---
    def _rebuild_zones_tab(self) -> None:
        lg = self.lang
        h = self.hero
        z_list = self.query_one("#zone-list", OptionList)
        z_list.clear_options()
        for z in ZONES:
            unlocked = z.index <= h.highest_zone_unlocked
            if unlocked:
                prompt = Text.from_markup(
                    f"[bold bright_white]{z.index + 1}. {z.name(lg)}[/] ({tr(lg, 'rec_lv')}{z.rec_level}+) — "
                    f"{tr(lg, 'boss_lbl')}: [{z.boss_color}]{z.boss_name(lg)}[/]"
                )
            else:
                prompt = Text.from_markup(f"[grey46]🔒 {z.index + 1}. {z.name(lg)} {tr(lg, 'locked_zone')}[/]")
            z_list.add_option(Option(prompt, id=f"zone_{z.index}"))
        z_list.highlighted = min(self.selected_zone_idx, len(ZONES) - 1)

        d_list = self.query_one("#diff-list", OptionList)
        d_list.clear_options()
        d_keys = list(DIFFICULTIES.keys())
        for dk, dinfo in DIFFICULTIES.items():
            mark = "▶ " if dk == h.selected_difficulty else "  "
            row_info = tr(lg, "diff_row", em=dinfo.enemy_mult, xm=dinfo.xp_mult, lb=int(dinfo.loot_bonus * 100))
            prompt = Text.from_markup(f"{mark}[bold {dinfo.color}]{dinfo.label(lg)}[/] — {row_info}")
            d_list.add_option(Option(prompt, id=f"diff_{dk}"))
        if h.selected_difficulty in d_keys:
            d_list.highlighted = d_keys.index(h.selected_difficulty)

    # --- Eseménykezelők ---
    def on_option_list_option_highlighted(self, event: OptionList.OptionHighlighted) -> None:
        oid = str(event.option.id or "")
        if oid.startswith("inv_"):
            self.selected_inv_idx = int(oid.split("_")[1])
            self._update_inv_detail()
        elif oid.startswith("fslot_"):
            self.selected_forge_slot = oid.replace("fslot_", "")
            self._update_forge_detail()
        elif oid.startswith("gem_") and oid != "gem_none":
            self.selected_gem_key = oid.replace("gem_", "")
            self._update_forge_detail()
        elif oid.startswith("tal_"):
            self.selected_talent_idx = int(oid.split("_")[1])
        elif oid.startswith("zone_"):
            self.selected_zone_idx = int(oid.split("_")[1])
        elif oid.startswith("diff_"):
            dk = oid.replace("diff_", "")
            if dk in DIFFICULTIES:
                self.hero.selected_difficulty = dk

    def on_option_list_option_selected(self, event: OptionList.OptionSelected) -> None:
        if not self.game_started:
            return
        oid = str(event.option.id or "")
        if oid.startswith("inv_"):
            self.selected_inv_idx = int(oid.split("_")[1])
            msg = self.hero.equip_item(self.selected_inv_idx)
            self.world.log(f"[cyan]{msg}[/]")
            self.notify(msg)
            save_hero(self.hero, SAVE_PATH)
            self.refresh_all_panels(rebuild_lists=True)
        elif oid.startswith("tal_"):
            self.selected_talent_idx = int(oid.split("_")[1])
            self.query_one("#btn-spend-talent", Button).press()
        elif oid.startswith("zone_"):
            self.selected_zone_idx = int(oid.split("_")[1])
            self.query_one("#btn-enter-zone", Button).press()
        elif oid.startswith("diff_"):
            dk = oid.replace("diff_", "")
            if dk in DIFFICULTIES:
                self.hero.selected_difficulty = dk
                self._rebuild_zones_tab()
                self.refresh_world_and_sidebar()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if not self.game_started:
            return
        lg = self.lang
        bid = event.button.id
        msg = ""
        if bid == "btn-equip":
            msg = self.hero.equip_item(self.selected_inv_idx)
        elif bid == "btn-salvage":
            msg = self.hero.salvage_item(self.selected_inv_idx)
        elif bid == "btn-sell":
            msg = self.hero.sell_item(self.selected_inv_idx)
        elif bid == "btn-salvage-low":
            msg = self.hero.salvage_low_rarities()
        elif bid == "btn-toggle-autosalvage":
            self.hero.auto_salvage_common = not self.hero.auto_salvage_common
            if lg == "en":
                msg = f"Auto-salvage Common/Refined gear: {'ON' if self.hero.auto_salvage_common else 'OFF'}."
            else:
                msg = f"Automatikus fehér/zöld olvasztás: {'BE' if self.hero.auto_salvage_common else 'KI'}."
        elif bid == "btn-upgrade":
            msg = self.hero.upgrade_equipped(self.selected_forge_slot)
        elif bid == "btn-socket":
            if self.selected_gem_key:
                msg = self.hero.socket_gem_into_equipped(self.selected_forge_slot, self.selected_gem_key)
            else:
                msg = "No gem selected!" if lg == "en" else "Nincs kiválasztott ékkő!"
        elif bid == "btn-unsocket":
            msg = self.hero.unsocket_all_gems(self.selected_forge_slot)
        elif bid == "btn-combine-gem":
            target_gem = self.selected_gem_key
            if not target_gem or self.hero.gem_bag.get(target_gem, 0) < 3:
                for gk, cnt in self.hero.gem_bag.items():
                    if cnt >= 3 and parse_gem_key(gk)[1] < 5:
                        target_gem = gk
                        break
            if target_gem:
                msg = self.hero.combine_gems(target_gem)
            else:
                msg = "Select a gem with at least 3 copies!" if lg == "en" else "Válassz egy ékkövet, amiből legalább 3 db van!"
        elif bid == "btn-gamble-gold":
            msg = self.world.gamble_mystery_chest(use_shards=False)
        elif bid == "btn-gamble-shard":
            msg = self.world.gamble_mystery_chest(use_shards=True)
        elif bid == "btn-buy-potions":
            msg = self.world.buy_potions(3)
        elif bid == "btn-spend-talent":
            if self.hero.talent_points <= 0:
                msg = "No Talent Points available! Level up in the Rifts." if lg == "en" else "Nincs elkölthető Tehetségpontod!"
            else:
                tdef = TALENTS[self.selected_talent_idx]
                cur_r = self.hero.talents.get(tdef.key, 0)
                if cur_r >= tdef.max_rank:
                    msg = f"{tdef.name(lg)} is already max rank!" if lg == "en" else f"{tdef.name(lg)} már maximális szintű!"
                else:
                    self.hero.talents[tdef.key] = cur_r + 1
                    self.hero.talent_points -= 1
                    self.hero.hp = min(self.hero.max_hp(), self.hero.hp + 20)
                    up_w = "Upgraded" if lg == "en" else "Fejlesztve"
                    msg = f"★ {up_w}: {tdef.name(lg)} ({cur_r + 1}/{tdef.max_rank})!"
        elif bid == "btn-enter-zone":
            if self.selected_zone_idx > self.hero.highest_zone_unlocked:
                msg = (
                    "This Rift is locked! Defeat the previous Rift Boss first!"
                    if lg == "en"
                    else "Ez a Hasadék még zárolva van! Győzd le az előző főellenséget!"
                )
                self.notify(msg, severity="warning")
                return
            self.world.enter_dungeon(self.selected_zone_idx)
            save_hero(self.hero, SAVE_PATH)
            self.action_switch_tab("tab-world")
            return
        elif bid == "btn-claim-quest":
            msg = self.world.try_claim_quest()
        elif bid == "btn-go-town":
            self.action_return_town()
            return

        if msg:
            self.world.log(f"[cyan]{msg}[/]")
            self.notify(msg)
        save_hero(self.hero, SAVE_PATH)
        self.refresh_all_panels(rebuild_lists=True)
