"""The mock must behave like the game's lib_core.lua and lib_common.lua, or every mod's tests mislead."""

import pytest

from twwh3_tools.testing import new_lua


@pytest.fixture
def lua():
    lua = new_lua()
    lua.execute("log = {}; function note(text) return function() table.insert(log, text) end end")
    return lua


def log(lua):
    return list(lua.globals().log.values())


def test_listeners_run_in_the_order_they_were_added(lua):
    lua.execute("""
        core:add_listener("1", "E", true, note("first"), true)
        core:add_listener("2", "E", function(c) return c.ok end, note("second"), true)
        fire("E", { ok = true }); fire("E", { ok = false }); fire("Other", {})
    """)
    assert log(lua) == ["first", "second", "first"]


def test_one_shot_listener_waits_for_its_condition_then_runs_once(lua):
    lua.execute("""
        core:add_listener("1", "E", function(c) return c.ok end, note("once"), false)
        fire("E", { ok = false }); fire("E", { ok = true }); fire("E", { ok = true })
    """)
    assert log(lua) == ["once"]


def test_listener_added_by_a_callback_does_not_hear_the_same_event(lua):
    lua.execute("""
        core:add_listener("1", "E", true, function()
            core:add_listener("2", "E", true, note("later"), false)
        end, false)
        fire("E", {})
    """)
    assert log(lua) == []
    lua.execute('fire("E", {})')
    assert log(lua) == ["later"]


def test_find_uicomponent_skips_levels_and_returns_false_when_missing(lua):
    lua.execute("""
        button = { id = "button", kids = {} }
        panel = { id = "panel", kids = { { id = "holder", kids = { button } } } }
        function core:get_ui_root() return { id = "root", kids = { panel } } end
    """)
    assert lua.eval('find_uicomponent(panel, "button") == button')
    assert lua.eval('find_uicomponent("panel", "button") == button')  # from the UI root
    assert lua.eval('find_uicomponent(panel, "nope", "button")') is False
    assert lua.eval('find_uicomponent(nil, "button")') is False
