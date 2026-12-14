"""Checks against the installed game (read only). Skipped on a computer without it."""

import os

import pytest

from twwh3_tools.deploy import DEFAULT_GAME_DIR
from twwh3_tools.pack import build_pack, read_files, read_index

DATA = os.path.join(DEFAULT_GAME_DIR, "data")
pytestmark = pytest.mark.skipif(not os.path.isdir(DATA), reason="the game isn't installed")

ZSTD, TIMESTAMPS, UNCOMPRESSED, PACK_LIST = "db.pack", "boot.pack", "ui3.pack", "data_3.pack"


@pytest.mark.parametrize("name", [ZSTD, TIMESTAMPS, UNCOMPRESSED, PACK_LIST])
def test_the_files_in_the_index_fill_the_pack_exactly(name):
    path = os.path.join(DATA, name)
    with open(path, "rb") as f:
        entries = read_index(f)
    assert entries[-1].offset + entries[-1].size == os.path.getsize(path)


def test_vanilla_script_is_readable_after_decompressing():
    name = "script\\_lib\\lib_core.lua"
    files = dict(read_files(os.path.join(DATA, "data_script.pack"), lambda n: n == name))
    assert b"function core_object:add_listener(" in files[name]


def test_rebuilding_a_vanilla_pack_gives_the_same_bytes(tmp_path):
    original = os.path.join(DATA, "models5.pack")  # 83 uncompressed files
    for name, data in read_files(original, lambda n: True):
        path = tmp_path / "src" / name.replace("\\", "/")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    build_pack(str(tmp_path / "src"), str(tmp_path / "x.pack"), "unused")
    with open(original, "rb") as f:
        vanilla = f.read()
    rebuilt = (tmp_path / "x.pack").read_bytes()
    assert (vanilla[4], rebuilt[4]) == (1, 3)  # release pack, mod pack
    assert rebuilt[5:24] == vanilla[5:24]  # then 4 bytes of build time
    assert rebuilt[28:] == vanilla[28:]
