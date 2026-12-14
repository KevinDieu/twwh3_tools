import pytest

from twwh3_tools import cli, deploy


@pytest.fixture
def mod(tmp_path):
    """A minimal mod called my_mod, next to an empty game folder."""
    root = tmp_path / "my_mod"
    (root / "src").mkdir(parents=True)
    (root / "src" / "a.lua").write_text('local V = "@VERSION@"')
    (root / "pyproject.toml").write_text(
        '[project]\nversion = "1.2.3"\n[tool.twwh3]\npack = "my_mod.pack"\n'
    )
    (tmp_path / "game" / "data").mkdir(parents=True)
    return root


def run(mod, *args):
    cli.main(["deploy", "--game-dir", str(mod.parent / "game"), *args], root=str(mod))


def in_game(mod):
    return sorted(path.name for path in (mod.parent / "game" / "data").iterdir())


def test_build_only_never_touches_the_game(mod):
    run(mod, "--build-only")
    assert (mod / "dist" / "my_mod.pack").read_bytes().endswith(b'local V = "1.2.3"')
    assert in_game(mod) == []


def test_deploy_copies_the_pack_and_its_thumbnail(mod):
    run(mod)
    assert in_game(mod) == ["my_mod.pack"]
    (mod / "assets").mkdir()
    (mod / "assets" / "my_mod.png").write_bytes(b"png")
    run(mod)
    assert in_game(mod) == ["my_mod.pack", "my_mod.png"]


def test_src_packs_another_folder(mod, tmp_path):
    (tmp_path / "other").mkdir()
    (tmp_path / "other" / "b.txt").write_text("other")
    run(mod, "--build-only", "--src", str(tmp_path / "other"))
    assert (mod / "dist" / "my_mod.pack").read_bytes().endswith(b"b.txt\0other")


def test_running_game_locks_the_pack_and_says_so(mod, monkeypatch):
    def locked(src, dest):  # what Windows does while the game has the pack open
        raise PermissionError(13, "Permission denied")

    monkeypatch.setattr(deploy.shutil, "copy2", locked)
    with pytest.raises(SystemExit, match="Quit the game"):
        run(mod)


def test_wrong_game_folder_is_an_error_not_a_new_folder(mod):
    with pytest.raises(SystemExit, match="game data folder not found"):
        cli.main(["deploy", "--game-dir", str(mod / "nope")], root=str(mod))
    assert not (mod / "nope").exists()


def test_missing_source_folder_does_not_build_an_empty_pack(mod):
    with pytest.raises(SystemExit, match="nothing to pack"):
        run(mod, "--src", str(mod / "scr"))
    assert not (mod / "dist").exists()


def test_mod_without_a_pack_name_is_told_what_is_missing(mod):
    (mod / "pyproject.toml").write_text('[project]\nversion = "1.2.3"\n')
    with pytest.raises(SystemExit, match="'tool' is missing"):
        run(mod, "--build-only")


def test_version_comes_from_pyproject(capsys):
    with pytest.raises(SystemExit) as stopped:
        cli.main(["--version"])
    assert stopped.value.code == 0
    assert capsys.readouterr().out == "twwh3_tools 0.1.0\n"


def test_extract_writes_matching_files_and_stays_in_its_folder(tmp_path):
    # One file called script\a.lua and one that tries to climb out of the folder.
    pack = tmp_path / "x.pack"
    pack.write_bytes(
        b"PFH5\x03\0\0\0" + bytes(8) + b"\x02\0\0\0\x26\0\0\0" + bytes(4)
        + b"\x02\0\0\0\0script\\a.lua\0" + b"\x02\0\0\0\0..\\..\\evil.txt\0" + b"okno"
    )  # fmt: skip
    cli.main(["extract", str(pack), "SCRIPT", str(tmp_path / "out")])
    assert (tmp_path / "out" / "script" / "a.lua").read_bytes() == b"ok"
    with pytest.raises(SystemExit, match="refusing to write outside"):
        cli.main(["extract", str(pack), "evil", str(tmp_path / "out")])
