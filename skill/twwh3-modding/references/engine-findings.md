# What is known about the engine

Status of each finding: **in-game** (seen or verified in the running game, with the date), **files** (read in
the game's own Lua, layouts or tables) or **assumed**. UI sizes are for 2560x1440; no other resolution was tried.
"(mod)" says which project found it.

## Script
- Files loaded with `require` don't see `core` or `find_uicomponent`; they do see `cm`, `cco`, `UIComponent` and
  `out`. Pass the missing ones in. In-game 2026-12-13 (auto_equip).
- `cm`, `core` and the other libraries are Lua files in `data_script.pack`, `script\_lib\`. Files.
- MCT reads settings files before the campaign's mod scripts run, so definitions both need must be loaded with
  `require`. In-game 2026-11-16 (camera_presets).
- `core:add_listener(name, event, condition, callback, persistent)`: on an event all conditions are checked
  first, then the callbacks run in the order they were added. A listener that isn't persistent is removed before
  its callback runs. Files 2026-12-14 (`lib_core.lua`).
- `cm:get_character_by_cqi` returns `false`, not nil, for an unknown character. Files 2026-12-14.
- Model changes from a UI click must go through `CampaignUI.TriggerCampaignScriptEvent(faction_cqi, text)` and a
  `UITrigger` listener, as vanilla's ritual dialogues do, to be safe in multiplayer. Check everything again on that
  side. Single player in-game; multiplayer **assumed**, never tried by any of the mods.
- `cm:callback(f, seconds)` follows the game's model, which stops when paused. `cm:real_callback` and
  `cm:repeat_real_callback(f, milliseconds, name)` run in real time, for UI work. Files 2026-12-14
  (`lib_timer_manager.lua`).
- Commands to the model (skills, items) are queued: reading right after still gives the old state. Skills
  in-game 2026-12-07 (respec), items in-game 2026-12-13 (auto_equip has the timing).
- `cm:add_skill(.., true, true)` can do nothing without an error. In-game 2026-12-07 (respec).
- `character_details():is_unique()` is false for legendary heroes (Ulrika). `cap` = 1 in `agent_subtypes` marks
  them. In-game 2026-12-13 (auto_equip).
- Saved values (`cm:set_saved_value`) are kept in the savegame. In-game 2026-12-13 (camera_presets).
- A lord in the recruit pool is in `character_list()` with `has_military_force()` false and logical position
  65535; `SelectAndShowDetailsForCharacter` does nothing for him. In-game 2026-12-15 (skill_point_queue).
- `PanelClosedCampaign` for `character_details_panel` fires twice when it's closed with its check button.
  In-game 2026-12-15 (skill_point_queue).
- Mod scripts run in their own environment: `get_mct` isn't a global for `loadstring`'d
  code. `core:get_env()` returns that environment. In-game 2026-12-15 (skill_point_queue).

## Context objects (`cco`)
- `Call` and `GetContextObjectId` return *no value*, not nil, when there is nothing. `tonumber(c:GetContextObjectId(..))`
  then throws. Assign to a local first, or wrap the call in parentheses. In-game 2026-12-12 (lore_replay) and
  2026-12-13 (auto_equip).
- A component passes its context on to its children, but a parent can keep an old one: the unit info panel's holder
  keeps the last selected army unit while the panel shows a recruitment card. Ask the component that draws the
  thing. In-game 2026-12-12 (lore_replay).

- A character's unit class as the unit panel shows it ("Melee Specialist", "Wizard Lord"):
  `AgentSubtypeRecordContext.AssociatedUnitOverride.CategoryName` on `CcoCampaignCharacter`. English text, sometimes
  `{{tr:<key>}}`; there's no language-free role key in the db. In-game 2026-12-15 (skill_point_queue).

## UI components
- `find_uicomponent(parent, ...)` searches all descendants for each name in turn and returns `false`, not nil, when
  one is missing. Files 2026-12-14 (`lib_common.lua`).
- A button must be a child of the component that draws the panel's background, otherwise it's drawn behind it. Some
  holders lay out their children again and move it. In-game 2026-12-12 (lore_replay) and 2026-12-13 (auto_equip).
  - Character screen: `character_details_subpanel` works; `equipment_holder` re-lays out its children.
  - Unit info panel: `info_panel`, or `agent_details` for a hero on their own.
- Docking points don't map the way you'd expect: `SetDockingPoint(3)` landed bottom-centre. Measure a vanilla
  component next to the spot and `MoveTo` beside it. In-game 2026-12-12 (lore_replay).
- Positions are stale while a component is hidden. Only move things while `Visible(true)`. In-game 2026-12-12.
- A layout can make a component visible again after `SetVisible(false)` (a `ContextVisibilitySetter`). To hide it
  for good, `Adopt` it into an invisible `script_dummy`. In-game 2026-12-13 (respec).
- `SimulateLClick` works on components of a hidden panel (2026-11-16) and makes the same sound as a real click
  (2026-12-13). In-game (camera_presets).
- `round_small_button` is 38x38 and stretches its icon to fit: use 38x38 icons with a clear background. In-game
  2026-12-13 (auto_equip; its `tools/make_icon.py` draws some).
- Confirmation: create `ui/common ui/dialogue_box` and listen for `button_tick` and `button_cancel`. Both mods
  that use it call `UnLockPriority` before `Destroy`; without it clicks are assumed to stay blocked. In-game
  2026-12-07 (respec).
- Windows from vanilla templates: `panel_frame`; `listview` (rows go in `list_clip > list_box`, the wheel just
  works); `parchment_divider_title`; `script_dummy` to hold a row. In-game 2026-12-13 (auto_equip).
- After `SetStateText` on a component that resizes to its text, call `ResizeTextResizingComponentToInitialSize`, or it
  shrinks to the old text. In-game 2026-12-13 (auto_equip).
- Text colours in `[[col:..]]` must be keys of the `ui_colours` table; `[[rgba:..]]` isn't supported. In-game
  2026-12-13 (auto_equip).
- Names can contain `{{tr:key}}`. `SetStateText` and tooltips resolve it. In-game 2026-12-13 (auto_equip).
- A mod can ship its own `.twui.xml` layout in its pack and create it with `CreateComponent(id, "<path without
  .twui.xml>")`: a copy of a vanilla component without its callbacks. `CopyComponent` keeps the callbacks
  (`ContextTextLabel` rewrote the text within 2 s). In-game 2026-12-15 (skill_point_queue badge).
- A non-interactive child lets the mouse through to the map, even over its parent button. Round button templates
  take the mouse only inside their circle. In-game 2026-12-15 (skill_point_queue).
- `round_extra_small_button` shows `icon_cross_small.png` (an X) until its image is replaced. In-game 2026-12-15.
- Tooltip lines lose their leading spaces. In-game 2026-12-15.

## Packs and db tables
- The pack format is described in `twwh3_tools/pack.py`. Files, every installed pack, 2026-12-14.
- Compressed files are zstd, or LZ4 for models and some terrain. The tools read zstd only. Files 2026-12-14.
- `character_skills_to_level_reached_criterias` counts ranks from 0: a 17 there is reached at rank 18, where
  `character:rank()` returns 18. In-game log 2026-12-13 (a Red Duke of rank 17 without his zombie dragon), and the
  RPFM schema says so. Check this for any other table with ranks.
- Skill points: one per rank after the first (`rank - 1`) for most characters; a few have less. In-game logs
  2026-12-07 to 14 (respec).
- A patch can rename keys and change scripts, so generated data goes stale. Patch of 2026-12-08: skills of the
  Nehekhara lore were renamed. Files 2026-12-14.
