"""Read and build PFH5 packs, the archives Total War: Warhammer III loads its files from.

Layout, all little-endian (checked against every pack of the game and of my Workshop mods, 2026-12-14):
  header     "PFH5", then six u32: type and flags, number and size of the pack list, number of files,
             size of the index, build time
  pack list  names of the packs this one belongs to; only in some of the game's own packs
  index      per file: u32 size, u32 timestamp (only with flag 0x40), u8 "is compressed", name, zero byte
  data       the files one after the other, in index order
A compressed file is a u32 with its real size followed by a zstd frame or, for models and some terrain,
an LZ4 frame (not supported here).
"""

import os
import struct
import time
from collections.abc import Callable, Iterator
from typing import BinaryIO, NamedTuple

import zstandard

HEADER = struct.Struct("<4s6I")
HAS_TIMESTAMPS = 0x40
BIG_HEADER = 0x100  # other Total War games; none of Warhammer III's packs have it
MOD = 3  # pack type: loaded when the launcher enables it

ZSTD = b"\x28\xb5\x2f\xfd"
LZ4 = b"\x04\x22\x4d\x18"


class Entry(NamedTuple):
    name: str  # with backslashes, e.g. script\campaign\mod\auto_equip.lua
    offset: int
    size: int
    compressed: bool


def read_index(f: BinaryIO) -> list[Entry]:
    magic, flags, _, pack_list_size, count, index_size, _ = HEADER.unpack(f.read(HEADER.size))
    if magic != b"PFH5" or flags & BIG_HEADER:
        raise ValueError(f"not a Warhammer III pack: starts with {magic!r}, flags {flags:#x}")
    f.seek(HEADER.size + pack_list_size)
    index = f.read(index_size)
    offset = HEADER.size + pack_list_size + index_size
    pos = 0
    entries = []
    for _ in range(count):
        size = struct.unpack_from("<I", index, pos)[0]
        pos += 8 if flags & HAS_TIMESTAMPS else 4
        compressed = bool(index[pos])
        end = index.index(b"\0", pos + 1)
        entries.append(
            Entry(index[pos + 1 : end].decode("utf-8", "replace"), offset, size, compressed)
        )
        pos = end + 1
        offset += size
    return entries


def decompress(raw: bytes) -> bytes:
    size = struct.unpack_from("<I", raw)[0]
    frame = raw[4:]
    if frame[:4] == LZ4:
        raise ValueError("LZ4-compressed file (models, some terrain): not supported")
    if frame[:4] != ZSTD:
        raise ValueError(f"unknown compression, starts with {frame[:4].hex()}")
    return zstandard.ZstdDecompressor().decompress(frame, max_output_size=size)


def read_files(pack: str, wanted: Callable[[str], bool]) -> Iterator[tuple[str, bytes]]:
    """Yield (name, contents) of the files whose name `wanted` accepts."""
    with open(pack, "rb") as f:
        for entry in read_index(f):
            if wanted(entry.name):
                f.seek(entry.offset)
                raw = f.read(entry.size)
                yield entry.name, decompress(raw) if entry.compressed else raw


def build_pack(src: str, out: str, version: str) -> list[str]:
    """Pack the folder `src` as a mod, with @VERSION@ in Lua files filled in. Returns the file names."""
    files = []
    for folder, _, names in os.walk(src):
        for name in names:
            path = os.path.join(folder, name)
            files.append((os.path.relpath(path, src).replace("/", "\\"), path))
    files.sort(key=lambda file: file[0].lower())

    index = bytearray()
    contents = []
    for name, path in files:
        with open(path, "rb") as f:
            data = f.read()
        if name.endswith(".lua"):
            data = data.replace(b"@VERSION@", version.encode())
        index += struct.pack("<I", len(data)) + b"\0" + name.encode() + b"\0"
        contents.append(data)

    header = HEADER.pack(b"PFH5", MOD, 0, 0, len(files), len(index), int(time.time()))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "wb") as f:
        f.write(header + index + b"".join(contents))
    return [name for name, _ in files]
