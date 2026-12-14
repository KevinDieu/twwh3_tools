---
name: twwh3-modding
description: Start, change, test or release Kevin's own Total War Warhammer III (WH3, TWWH3) mods, the Lua script mods in twwh3_* (Auto Equip, One Click Respec, Lore Replay, Camera Presets). Covers project layout, the shared build/deploy/pack tools, when the game may be touched, live testing, and what is known about the game's engine, UI and db tables. Use for "make a Warhammer mod", "WH3 mod", "add a button to the campaign UI", "my respec/auto-equip/lore mod broke after a patch", "look inside a .pack", "deploy the mod", or any script error from one of these mods, even if the word "skill" never comes up. Not for playing advice or game mechanics research (that goes in twwh3_findings).
---

# Warhammer III modding

Each mod is its own git repo `twwh3_<name>`, next to `twwh3_tools`, which holds what they share.
Read the mod's `CLAUDE.md` first (Camera Presets has none: read the comments in its script).

Read when needed:
- `references/engine-findings.md`: UI, script and db behaviour that holds for any mod, with how each was checked.
  Read it before writing Lua that touches the UI, context objects or db data.
- `references/live-testing.md`: logs, loading a save directly, driving the settings page, console scripts.

## Rules about the running game
1. **Only launch or drive the game when the user says the PC is free.** They play and work on it.
2. **Deploy only after the game has quit.** It keeps the pack open, so the copy fails while it runs.
   `deploy --build-only` is always safe.
3. The user turns a new mod on in the launcher. Never edit launcher settings.
4. Test on a copy of a save, never on the campaign itself. End-turn tests write an auto-save and push out the
   oldest one: back up that campaign's saves first and put them back.
5. Say what was checked in-game and what only by pytest, in the report and in `CLAUDE.md`, with the date.

## Commands
Run in the mod's folder, with a Python that has `zstandard`, `pillow`, `lupa` and `pytest`:

```
python tools/wh3.py deploy --build-only        # build dist/<name>.pack
python tools/wh3.py deploy                     # and copy it, with the thumbnail, to the game
python tools/wh3.py list <pack> [text]         # files in any pack whose name contains text
python tools/wh3.py extract <pack> <text> <dir>
python -m pytest
```

The game's packs are in the game folder's `data` (`TWWH3_DIR`, else the default in `twwh3_tools/deploy.py`):
- `data_script.pack`: vanilla Lua. `script\_lib\` is the library every script uses, with documentation in comments.
- `ui*.pack`: UI layouts (`.twui.xml`) and images. `db.pack`: tables. `local_en.pack`: texts.

When unsure how a game function behaves, extract its Lua and read it before guessing.

## Layout of a mod
```
CLAUDE.md  CHANGELOG.md  pyproject.toml  .gitignore (dist/, reference/)
assets/<name>.png                           launcher thumbnail, 256x256, drawn by tools/make_thumbnail.py
src/                                        exactly what goes in the pack
src/script/campaign/mod/<name>.lua          loaded by the game in every campaign
src/script/mct/settings/<name>.lua          settings page (Mod Configuration Tool); optional
src/script/<name>/*.lua                     loaded with require()
tests/                                      pytest; mock_*.lua is the fake game
tools/wh3.py                                the same file in every mod
```

## Starting a mod
1. `git init`, then copy `.gitignore`, `pyproject.toml`, `tools/wh3.py` and `tests/conftest.py` from
   `twwh3_one_click_respec`. In `pyproject.toml` change the name, description and `[tool.twwh3] pack`, and set
   the version to `0.1.0`.
2. Write the script. Wrap event callbacks in `pcall` and log failures. Write `@VERSION@` where the version goes:
   the build fills it in from `pyproject.toml`.
3. Give it a "Debug log" setting, off by default, that writes `<name>_log.txt` to the game folder.
4. Don't put db tables in the pack if a script can do it: table formats change with patches.
5. Don't copy code from other people's mods unless their license allows it.

## Tests
- The mod's real Lua runs in LuaJIT (`lupa`). `testing.new_lua()` loads the shared `mock_core.lua` (listeners,
  `find_uicomponent`, `UITrigger`, checked against the game's own Lua) and then the mod's mock files.
- The mock stands in for the engine, so a passing test only proves the mod right if the mock is. Keep the list
  at the top of each mock: what it assumes, and whether that was seen in-game.
- Prefer recorded data. `twwh3_one_click_respec/tests/recorded_skills.txt` is real characters from a debug log;
  it reproduces the exact wrong point totals that older versions gave in the game.
- After a bug found in-game, first teach the mock the behaviour that caused it and see a test fail.

## After a game patch
1. `python -m pytest` in `twwh3_tools` (the pack format) and in each mod.
2. Rerun the generators, look at `git diff`, then test: `twwh3_auto_equip/tools/gen_item_data.py` and
   `twwh3_one_click_respec/tools/gen_skill_data.py`. They need `reference/schema_wh3.ron`; delete it to download
   a newer one when a table no longer decodes.

## Finishing
Follow the release steps at the top of the mod's `CHANGELOG.md`. Put what you learned about the engine in
`references/engine-findings.md` if another mod could use it, otherwise in the mod's `CLAUDE.md`. Never in both.
Findings need a date and "in-game", "read in the game's files" or "assumed".
