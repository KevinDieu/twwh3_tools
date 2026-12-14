"""Table bytes are written by hand after a hex dump of db.pack: character_skills_to_level_reached_criterias."""

import pytest

from twwh3_tools.dbtable import load_schema_fields, read_table

# Trimmed from schema_wh3.ron: same nesting and indentation, fewer attributes per field.
SCHEMA = """{
        "level_reached_tables": [
            (
                version: 2,
                fields: [
                    (
                        name: "skill",
                        field_type: StringU8,
                        is_key: true,
                    ),
                    (
                        name: "level",
                        field_type: I32,
                    ),
                    (
                        name: "note",
                        field_type: OptionalStringU8,
                    ),
                ],
                localised_fields: [
                    (
                        name: "onscreen",
                        field_type: StringU8,
                    ),
                ],
            ),
            (
                version: 0,
                fields: [
                    (
                        name: "skill",
                        field_type: StringU8,
                    ),
                    (
                        name: "level",
                        field_type: I32,
                    ),
                ],
                localised_fields: [],
            ),
        ],
        "another_table": [
            (
                version: 2,
                fields: [
                    (
                        name: "not_ours",
                        field_type: F32,
                    ),
                ],
                localised_fields: [],
            ),
        ],
}"""
GUID = b"\xfd\xfe\xfc\xff" + b"\x02\0" + "3e".encode("utf-16-le")
VERSION_2 = b"\xfc\xfd\xfe\xff" + b"\x02\0\0\0"
ROW = b"\x05\0steed" + b"\x03\0\0\0"


def fields():
    return load_schema_fields(SCHEMA, "level_reached_tables")


def test_schema_keeps_binary_fields_of_this_table_only():
    assert fields() == {
        2: [("skill", "StringU8"), ("level", "I32"), ("note", "OptionalStringU8")],
        0: [("skill", "StringU8"), ("level", "I32")],
    }


def test_reads_a_table_without_a_version_as_version_0():
    data = GUID + b"\x01" + b"\x02\0\0\0" + ROW + ROW
    assert read_table(data, fields()) == [{"skill": "steed", "level": 3}] * 2


def test_reads_the_version_and_optional_strings():
    data = GUID + VERSION_2 + b"\x01" + b"\x02\0\0\0" + ROW + b"\0" + ROW + b"\x01\x02\0hi"
    assert [row["note"] for row in read_table(data, fields())] == ["", "hi"]


def test_leftover_bytes_mean_the_schema_is_wrong():
    with pytest.raises(ValueError, match="schema mismatch"):
        read_table(GUID + b"\x01" + b"\x01\0\0\0" + ROW + b"\0", fields())
