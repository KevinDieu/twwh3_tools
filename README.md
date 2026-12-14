# twwh3_tools

What my Total War: Warhammer III mods (`../twwh3_*`) share: building and deploying packs, reading the
game's packs and db tables, thumbnail helpers, and Lua mocks for tests.

## Use
Run it through a mod:

    python tools/wh3.py deploy --build-only     # build dist/<mod>.pack
    python tools/wh3.py deploy                  # and copy it to the game (quit the game first)
    python tools/wh3.py list <pack> [text]
    python tools/wh3.py extract <pack> <text> <out dir>

`wh3.py` in this folder does the same without a mod, for `list` and `extract`. `--version` prints the version.
`TWWH3_DIR` or `--game-dir` overrides the game folder.

## How a mod uses it
- `tools/wh3.py`, the same small file in every mod, looks for a `twwh3_tools` folder next to the mod (or next
  to a folder above it, so git worktrees work) and puts it on the import path. If there is none, it says so.
  Scripts in `tools/` then use `from wh3 import ROOT, dbtable, pack`.
- The mod's `pyproject.toml` has its version and, under `[tool.twwh3]`, the pack's name.

By path and not as an installed package, because nothing has to be installed or updated: a change here is
live in every mod at once. The price is that a breaking change also hits them all, so run their tests too.

## Tests
`python -m pytest`. `tests/test_game_packs.py` reads the installed game's packs (read only) and is skipped
without the game. Needs `pytest`, `lupa`, `zstandard` and `pillow`.

## Skill
`skill/twwh3-modding/` is a draft Claude Code skill: how to start, change and test a mod, and what is known about the
game's engine. The mods' `CLAUDE.md` files point to its reference files, so keep them here. It isn't installed.
