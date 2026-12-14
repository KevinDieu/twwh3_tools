"""What my mods' launcher thumbnails have in common. Each mod's tools/make_thumbnail.py draws its own."""

import os

from PIL import Image, ImageDraw, ImageFont

S = 4  # drawn at 4x size, then shrunk for smooth edges
W = 256 * S
GOLD = (222, 178, 92)
GOLD_DARK = (110, 76, 30)


def font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for name in ("georgiab.ttf", "timesbd.ttf", "arialbd.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def border(d: ImageDraw.ImageDraw) -> None:
    edge = (6 * S, 6 * S, W - 6 * S, W - 6 * S)
    d.rounded_rectangle(edge, radius=24 * S, outline=GOLD_DARK, width=6 * S)


def save(img: Image.Image, out: str) -> None:
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.resize((256, 256), Image.Resampling.LANCZOS).save(out)
    print("wrote", out)
