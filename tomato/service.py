from __future__ import annotations

from io import BytesIO

from PIL import Image

from ..errors import TomatoUserError
from .image_ops import decrypt_image, encrypt_image, parse_password
from .png_info import extract_text_chunks, rewrite_text_chunks


def process_image_bytes(
    data: bytes,
    *,
    action: str,
    password: str,
    png_info_mode: str,
    max_pixels: int,
) -> bytes:
    try:
        key = parse_password(password)
        image = Image.open(BytesIO(data))
        image.load()
    except ValueError as exc:
        raise TomatoUserError(str(exc)) from exc
    except Exception as exc:
        raise TomatoUserError("图片格式无法读取，可能不是有效图片。") from exc

    width, height = image.size
    if width * height > max_pixels:
        raise TomatoUserError(f"图片过大：{width}x{height}，超过当前像素限制。")

    if action == "encrypt":
        output = encrypt_image(image, password)
    elif action == "decrypt":
        output = decrypt_image(image, password)
    else:
        raise TomatoUserError("未知操作。")

    buf = BytesIO()
    output.save(buf, format="PNG")
    output_data = buf.getvalue()
    chunks = extract_text_chunks(data)
    try:
        return rewrite_text_chunks(output_data, chunks, key=key, mode=png_info_mode, decrypt=(action == "decrypt"))
    except Exception:
        return output_data
