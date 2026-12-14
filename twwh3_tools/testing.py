"""Run a mod's Lua outside the game, against mocks."""

import os
from typing import Any

MOCK_CORE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mock_core.lua")


def run_file(lua: Any, path: str) -> Any:
    with open(path, encoding="utf-8") as f:
        return lua.execute(f.read())


def new_lua(*mocks: str) -> Any:
    """A LuaJIT state, as in the game, with mock_core.lua and then the mod's own mock files loaded."""
    from lupa import luajit21  # only tests need lupa

    lua = luajit21.LuaRuntime(unpack_returned_tuples=True)
    for path in (MOCK_CORE, *mocks):
        run_file(lua, path)
    return lua
