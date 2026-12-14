"""Build a mod's pack and copy it into the game's data folder.

What differs per mod comes from its pyproject.toml: the version, and the pack's name:
  [tool.twwh3]
  pack = "my_mod.pack"
The rest is the same for every mod: src/ is the pack's contents, the pack is built in dist/, and
assets/my_mod.png is the launcher thumbnail (copied along if it exists).
"""

import os
import shutil
import tomllib

from .pack import build_pack

DEFAULT_GAME_DIR = os.environ.get(
    "TWWH3_DIR", r"H:\SteamLibrary\steamapps\common\Total War WARHAMMER III"
)


def build(root: str, src: str | None = None) -> str:
    """Build the pack of the mod in `root` (from `src` if given) and return its path."""
    config_path = os.path.join(root, "pyproject.toml")
    try:
        with open(config_path, "rb") as f:
            config = tomllib.load(f)
        version, pack_name = config["project"]["version"], config["tool"]["twwh3"]["pack"]
    except FileNotFoundError:
        raise SystemExit(f"{root} is not a mod: it has no pyproject.toml") from None
    except KeyError as e:
        raise SystemExit(f"{config_path}: {e} is missing, see {__file__}") from None
    src = src or os.path.join(root, "src")
    if not os.path.isdir(src):
        raise SystemExit(f"nothing to pack: {src} doesn't exist")

    pack = os.path.join(root, "dist", pack_name)
    for name in build_pack(src, pack, version):
        print("  ", name)
    print(f"built {pack} (v{version})")
    return pack


def copy_to_game(root: str, pack: str, game_dir: str) -> None:
    data_dir = os.path.join(game_dir, "data")
    if not os.path.isdir(data_dir):
        raise SystemExit(f"game data folder not found: {data_dir} (use --game-dir or TWWH3_DIR)")
    thumbnail = os.path.join(root, "assets", os.path.basename(pack).replace(".pack", ".png"))
    for path in [pack, thumbnail] if os.path.exists(thumbnail) else [pack]:
        dest = os.path.join(data_dir, os.path.basename(path))
        try:
            shutil.copy2(path, dest)
        except PermissionError:
            raise SystemExit(
                f"can't write {dest}: the game probably has the pack open. Quit the game and rerun."
            ) from None
        print(f"copied -> {dest}")
