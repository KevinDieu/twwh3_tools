"""Decode Total War: Warhammer III binary db tables with the RPFM schema (schema_wh3.ron).

Only the field types my mods' tables use are supported; others raise ValueError.
"""

import os
import re
import struct
import urllib.request
from typing import Any

from .pack import read_files

SCHEMA_URL = "https://raw.githubusercontent.com/Frodo45127/rpfm-schemas/master/schema_wh3.ron"

FieldList = list[tuple[str, str]]


def load_schema_fields(ron_text: str, table: str) -> dict[int, FieldList]:
    """Return {version: [(field_name, field_type), ...]} for one table (binary fields only)."""
    start = ron_text.index(f'"{table}": [')
    nxt = re.compile(r'\n        "[a-z0-9_]+": \[').search(ron_text, start + 10)
    block = ron_text[start : nxt.start() if nxt else len(ron_text)]
    versions: dict[int, FieldList] = {}
    for vb in re.split(r"\n            \(\n", block)[1:]:
        vm = re.search(r"version: (\d+)", vb)
        if not vm:
            continue
        binary_part = vb.split("localised_fields:")[0]
        versions[int(vm.group(1))] = re.findall(
            r'name: "([^"]+)",\s*\n\s*field_type: ([A-Za-z0-9]+)', binary_part
        )
    return versions


class _Reader:
    def __init__(self, data: bytes) -> None:
        self.b = data
        self.p = 0

    def take(self, fmt: str) -> Any:
        v = struct.unpack_from(fmt, self.b, self.p)[0]
        self.p += struct.calcsize(fmt)
        return v

    def string8(self) -> str:
        n = self.take("<H")
        v = self.b[self.p : self.p + n].decode("utf-8", "replace")
        self.p += n
        return v

    def string16(self) -> str:
        n = self.take("<H")
        v = self.b[self.p : self.p + 2 * n].decode("utf-16-le", "replace")
        self.p += 2 * n
        return v

    def field(self, t: str) -> Any:
        if t == "StringU8":
            return self.string8()
        if t == "OptionalStringU8":
            return self.string8() if self.take("<B") else ""
        if t == "StringU16":
            return self.string16()
        if t == "OptionalStringU16":
            return self.string16() if self.take("<B") else ""
        if t == "Boolean":
            return bool(self.take("<B"))
        if t in ("I32", "ColourRGB"):
            return self.take("<i")
        if t == "I16":
            return self.take("<h")
        if t == "I64":
            return self.take("<q")
        if t == "F32":
            return self.take("<f")
        if t == "F64":
            return self.take("<d")
        raise ValueError(f"unsupported field type {t}")


def read_table(data: bytes, versions: dict[int, FieldList]) -> list[dict[str, Any]]:
    r = _Reader(data)
    if data[:4] == b"\xfd\xfe\xfc\xff":  # GUID marker
        r.p = 4
        r.p += 2 + 2 * r.take("<H")
    version = 0
    if data[r.p : r.p + 4] == b"\xfc\xfd\xfe\xff":
        r.p += 4
        version = r.take("<I")
    r.p += 1
    count = r.take("<I")
    fields = versions[version]
    rows = [{name: r.field(t) for name, t in fields} for _ in range(count)]
    if r.p != len(data):
        raise ValueError(f"table decode ended at {r.p}, size {len(data)}: schema mismatch")
    return rows


def read_game_tables(
    game_dir: str, schema_path: str, tables: list[str]
) -> dict[str, list[dict[str, Any]]]:
    """Read whole tables from the game's db.pack. Downloads the schema if `schema_path` is missing."""
    if not os.path.exists(schema_path):
        os.makedirs(os.path.dirname(schema_path), exist_ok=True)
        print("downloading", SCHEMA_URL)
        urllib.request.urlretrieve(SCHEMA_URL, schema_path)
    with open(schema_path, encoding="utf-8") as f:
        schema = f.read()

    out: dict[str, list[dict[str, Any]]] = {table: [] for table in tables}

    def is_wanted(name: str) -> bool:
        parts = name.split("\\")
        return len(parts) == 3 and parts[0] == "db" and parts[1] in out

    for name, data in read_files(os.path.join(game_dir, "data", "db.pack"), is_wanted):
        table = name.split("\\")[1]
        out[table] += read_table(data, load_schema_fields(schema, table))
    return out
