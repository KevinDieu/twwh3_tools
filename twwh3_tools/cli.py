"""The command line: deploy a mod, look inside packs."""

import argparse
import os
import tomllib

from . import pack
from .deploy import DEFAULT_GAME_DIR, build, copy_to_game

HERE = os.path.dirname(os.path.abspath(__file__))


def version() -> str:
    with open(os.path.join(HERE, "..", "pyproject.toml"), "rb") as f:
        return tomllib.load(f)["project"]["version"]


def list_files(path: str, text: str) -> None:
    with open(path, "rb") as f:
        for entry in pack.read_index(f):
            if text in entry.name.lower():
                print(f"{entry.size:>10} {'C' if entry.compressed else ' '} {entry.name}")


def extract(path: str, text: str, out_dir: str) -> None:
    root = os.path.abspath(out_dir)
    for name, data in pack.read_files(path, lambda name: text in name.lower()):
        out = os.path.abspath(os.path.join(root, name.replace("\\", "/")))
        if os.path.commonpath([root, out]) != root:
            raise SystemExit(f"refusing to write outside {root}: {name}")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "wb") as f:
            f.write(data)
        print("wrote", out)


def main(argv: list[str] | None = None, root: str | None = None) -> None:
    """`root` is the mod's folder; a mod's tools/wh3.py passes it. Without it, the current folder."""
    root = root or os.getcwd()
    ap = argparse.ArgumentParser(prog="wh3.py", description=__doc__)
    ap.add_argument("--version", action="version", version=f"twwh3_tools {version()}")
    commands = ap.add_subparsers(dest="command", required=True)

    sub = commands.add_parser(
        "deploy", help="build the mod's pack and copy it to the game (quit the game first)"
    )
    sub.add_argument("--build-only", action="store_true", help="don't copy, only write dist/")
    sub.add_argument("--src", help="folder to pack instead of the mod's src/")
    sub.add_argument("--game-dir", default=DEFAULT_GAME_DIR)

    sub = commands.add_parser("list", help="list a pack's files")
    sub.add_argument("pack")
    sub.add_argument("text", nargs="?", default="", help="only names that contain this")

    sub = commands.add_parser("extract", help="extract files from a pack, decompressed")
    sub.add_argument("pack")
    sub.add_argument("text", help="only names that contain this")
    sub.add_argument("out_dir")

    args = ap.parse_args(argv)
    if args.command == "deploy":
        built = build(root, args.src)
        if not args.build_only:
            copy_to_game(root, built, args.game_dir)
    elif args.command == "list":
        list_files(args.pack, args.text.lower())
    else:
        extract(args.pack, args.text.lower(), args.out_dir)
