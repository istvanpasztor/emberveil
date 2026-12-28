"""Parancssori belépési pont (CLI) a telepített `emberveil` csomaghoz."""

from __future__ import annotations

import argparse
import sys

from . import __version__
from .app import SAVE_PATH, EmberveilApp


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="emberveil",
        description="Emberveil (Árnyékparázs) - Bilingual (HU/EN) Open-Source TUI Action-RPG",
    )
    parser.add_argument(
        "--lang",
        choices=["hu", "en"],
        default="hu",
        help="Initial UI language / Kezdőnyelv (hu or en, toggle live with F8)",
    )
    parser.add_argument(
        "--gfx",
        choices=["retro", "sprite"],
        default="retro",
        help="Initial graphics mode / Grafikai mód (retro or sprite, toggle live with F7)",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"emberveil {__version__}",
    )
    parser.add_argument(
        "--print-save-path",
        action="store_true",
        help="Print the path to savegame.json and exit / Mentési fájl helyének kiírása",
    )
    parser.add_argument(
        "--reset-save",
        action="store_true",
        help="Delete existing savegame before launching / Meglévő mentés törlése indítás előtt",
    )
    args = parser.parse_args(argv)

    if args.print_save_path:
        print(SAVE_PATH)
        return 0

    if args.reset_save and SAVE_PATH.exists():
        SAVE_PATH.unlink()

    app = EmberveilApp(initial_lang=args.lang, initial_gfx=args.gfx)
    app.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
