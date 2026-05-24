from __future__ import annotations

import math

from PIL import Image

from .curve import gilbert2d


def parse_password(password: str) -> tuple[int, int, int]:
    if not password:
        return 1, 0, 0
    if len(password) != 4 or not password.isdigit():
        raise ValueError("密码必须是 4 位数字")
    return max(1, int(password[:2])), int(password[2]), int(password[3])


def encrypt_image(image: Image.Image, password: str = "") -> Image.Image:
    step, v, h = parse_password(password)
    rgba = image.convert("RGBA")
    width, height = rgba.size
    pixels = list(rgba.getdata())
    for _ in range(step):
        pixels = _shuffle_pixels(pixels, width, height, reverse=False)
    shuffled = Image.new("RGBA", (width, height))
    shuffled.putdata(pixels)
    return _add_padding(shuffled, v, h)


def decrypt_image(image: Image.Image, password: str = "") -> Image.Image:
    step, v, h = parse_password(password)
    rgba = image.convert("RGBA")
    if v or h:
        width, height = rgba.size
        rgba = rgba.crop((0, 0, width - v, height - h))
    width, height = rgba.size
    pixels = list(rgba.getdata())
    for _ in range(step):
        pixels = _shuffle_pixels(pixels, width, height, reverse=True)
    restored = Image.new("RGBA", (width, height))
    restored.putdata(pixels)
    return restored


def _shuffle_pixels(
    pixels: list[tuple[int, int, int, int]],
    width: int,
    height: int,
    *,
    reverse: bool,
) -> list[tuple[int, int, int, int]]:
    total = width * height
    curve = gilbert2d(width, height)
    offset = round(((math.sqrt(5) - 1) / 2) * total)
    out = [pixels[0]] * total
    for i, old_xy in enumerate(curve):
        new_xy = curve[(i + offset) % total]
        old_index = old_xy[0] + old_xy[1] * width
        new_index = new_xy[0] + new_xy[1] * width
        if reverse:
            out[old_index] = pixels[new_index]
        else:
            out[new_index] = pixels[old_index]
    return out


def _add_padding(image: Image.Image, extra_cols: int, extra_rows: int) -> Image.Image:
    if extra_cols == 0 and extra_rows == 0:
        return image
    width, height = image.size
    out = Image.new("RGBA", (width + extra_cols, height + extra_rows))
    source = image.load()
    target = out.load()
    for y in range(height + extra_rows):
        for x in range(width + extra_cols):
            sx = min(x, width - 1)
            sy = min(y, height - 1)
            target[x, y] = source[sx, sy]
    return out
