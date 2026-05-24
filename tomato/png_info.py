from __future__ import annotations

import base64
from io import BytesIO

from PIL import Image, PngImagePlugin


def encrypt_text(value: str, key: tuple[int, int, int], *, mode: str) -> str:
    plain = base64.b64encode(value.encode("utf-8")).decode("ascii") if mode == "new" else value
    return "".join(chr(ord(char) + key[index % len(key)]) for index, char in enumerate(plain))


def decrypt_text(value: str, key: tuple[int, int, int], *, mode: str) -> str:
    shifted = "".join(chr(ord(char) - key[index % len(key)]) for index, char in enumerate(value))
    if mode == "new":
        decoded = base64.b64decode(shifted.encode("ascii"))
        return decoded.decode("utf-8")
    return shifted


def extract_text_chunks(data: bytes) -> dict[str, str]:
    try:
        image = Image.open(BytesIO(data))
        image.load()
    except Exception:
        return {}
    return {str(key): str(value) for key, value in image.info.items() if isinstance(value, str)}


def rewrite_text_chunks(
    png_data: bytes,
    chunks: dict[str, str],
    *,
    key: tuple[int, int, int],
    mode: str,
    decrypt: bool,
) -> bytes:
    if not chunks:
        return png_data
    image = Image.open(BytesIO(png_data))
    image.load()
    png_info = PngImagePlugin.PngInfo()
    for name, value in chunks.items():
        try:
            text = decrypt_text(value, key, mode=mode) if decrypt else encrypt_text(value, key, mode=mode)
        except Exception:
            continue
        png_info.add_text(name, text)
    out = BytesIO()
    image.save(out, format="PNG", pnginfo=png_info)
    return out.getvalue()
