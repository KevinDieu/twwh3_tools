# Testing in the running game

Only when the user says the PC is free. Use a copy of a save.

## Starting
- Load a save directly: `Warhammer3.exe game_startup_mode campaign_load "<name>.save" ; <mods>.txt;`
  In-game 2026-12-13 (auto_equip). `<mods>.txt` is a copy of the launcher's `used_mods.txt` plus the new pack.
- Without a save: the same command with only `<mods>.txt;`, then Continue Campaign. Escape skips the intro.
- `twwh3_camera_presets/tools/screen.ps1` takes screenshots, clicks and sends keys (as scan codes, which the game
  needs). Used in-game 2026-11-16.

## Logs (in the game folder)
- Each mod's own `<name>_log.txt`, with "Debug log" on in its settings page. Write a file: `out()` is for the
  developers' console (assumed not readable in the release build).
- `lua_mod_log.txt`: which mod scripts loaded, and load errors.
- To find where something is in the UI, dump the component tree to a file: `dump_ui` in Lore Replay's script
  writes each component's path, visibility, position, priority and contexts.
- Old logs are test data: see `twwh3_one_click_respec/tests/recorded_skills.txt`. Leave out save and player names.

## Trying things without restarting
Pack a small console script separately (never in the mod's `src/`): it polls a file in the game folder, runs it with
`loadstring` and logs the result. Build it with `wh3.py deploy --build-only --src <folder>`, which writes over
`dist/<name>.pack`: rebuild the mod afterwards. In-game 2026-12-13 (auto_equip).

## Settings page (MCT)
`get_mct():open_panel()` from the console, then click the mod's row and its Settings entry (the list moves as rows
fold). Don't call `set_selected_mod` yourself: no page opens any more until the game restarts. In-game 2026-12-13.

## Turns
- End-turn tests write an auto-save and push out the oldest one: back up the campaign's saves first and restore them.
- Code that runs at the start of a turn can be run without ending one: call the callback of its listener in
  `core.event_listeners.FactionTurnStart`. In-game 2026-12-13 (auto_equip).

## Never tried by any mod
Multiplayer, other resolutions and UI scales.
