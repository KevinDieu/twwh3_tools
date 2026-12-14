"""Expected bytes are written out by hand from hex dumps of the game's own packs, never made with build_pack."""

import io

import pytest
import zstandard

from twwh3_tools.pack import build_pack, decompress, read_files, read_index

# data_3.pack starts like this: type 1, one entry of 10 bytes in the pack list, one file, then the list.
PATCH_PACK = (
    b"PFH5"
    b"\x01\0\0\0" b"\x01\0\0\0" b"\x0a\0\0\0" b"\x02\0\0\0" b"\x12\0\0\0" b"\xd4\x03\x14\x62"
    b"data.pack\0"
    b"\x03\0\0\0" b"\0" b"a\\b\0"
    b"\x02\0\0\0" b"\0" b"a\\c\0"
    b"one" b"22"
)  # fmt: skip
# boot.pack: flag 0x40, so every file has a timestamp between its size and the "compressed" byte.
BOOT_PACK = (
    b"PFH5"
    b"\x40\0\0\0" b"\0\0\0\0" b"\0\0\0\0" b"\x01\0\0\0" b"\x10\0\0\0" b"\xb9\0\x14\x62"
    b"\x05\0\0\0" b"\xfb\x07\x96\x6a" b"\0" b"fx\\a.b\0"
    b"hello"
)  # fmt: skip
# What the game loads for a mod (as in speedyCamera.pack from the Workshop): type 3, no pack list.
MOD_PACK = (
    b"PFH5"
    b"\x03\0\0\0" b"\0\0\0\0" b"\0\0\0\0" b"\x03\0\0\0" b"\x2b\0\0\0" b"TIME"
    b"\x05\0\0\0" b"\0" b"script\\a.lua\0"
    b"\x03\0\0\0" b"\0" b"script\\B.txt\0"
    b"\0\0\0\0" b"\0" b"z\0"
    b"1.2.3" b"two"
)  # fmt: skip


@pytest.mark.parametrize(
    "data, files",
    [
        (PATCH_PACK, {"a\\b": b"one", "a\\c": b"22"}),
        (BOOT_PACK, {"fx\\a.b": b"hello"}),
    ],
    ids=["pack list", "timestamps"],
)
def test_reads_the_variants_the_game_uses(tmp_path, data, files):
    pack = tmp_path / "x.pack"
    pack.write_bytes(data)
    assert dict(read_files(str(pack), lambda name: True)) == files


def test_builds_exactly_the_bytes_of_a_mod_pack(tmp_path):
    script = tmp_path / "src" / "script"
    script.mkdir(parents=True)
    (script / "B.txt").write_bytes(b"two")
    (script / "a.lua").write_bytes(b"@VERSION@")
    (tmp_path / "src" / "z").write_bytes(b"")
    out = tmp_path / "new folder" / "x.pack"
    build_pack(str(tmp_path / "src"), str(out), "1.2.3")
    built = out.read_bytes()
    assert built[:24] + b"TIME" + built[28:] == MOD_PACK  # bytes 24-27 are the build time


def test_version_is_only_filled_in_in_lua_files(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "notes.txt").write_bytes(b"@VERSION@")
    build_pack(str(tmp_path / "src"), str(tmp_path / "x.pack"), "1.2.3")
    assert (tmp_path / "x.pack").read_bytes().endswith(b"notes.txt\0@VERSION@")


def test_rejects_files_that_are_not_warhammer_3_packs():
    with pytest.raises(ValueError, match="not a Warhammer III pack"):
        read_index(io.BytesIO(b"PFH4" + PATCH_PACK[4:]))


def test_decompresses_zstd_and_names_what_it_cannot_read():
    frame = zstandard.ZstdCompressor().compress(b"hello " * 100)
    assert decompress(b"\x58\x02\0\0" + frame) == b"hello " * 100  # 600 bytes = 0x258
    with pytest.raises(ValueError, match="LZ4"):
        decompress(b"\xa1\x0b\0\0\x04\x22\x4d\x18...")
    with pytest.raises(ValueError, match="unknown compression"):
        decompress(b"\x05\0\0\0\x5d\0\0\x04\0")
