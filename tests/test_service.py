from io import BytesIO

from PIL import Image

from astrbot_plugin_tomato_obfuscator.tomato.service import process_image_bytes


def _png_bytes() -> bytes:
    image = Image.new("RGB", (3, 2), (10, 20, 30))
    buf = BytesIO()
    image.save(buf, format="PNG")
    return buf.getvalue()


def test_process_encrypt_outputs_png_bytes():
    output = process_image_bytes(_png_bytes(), action="encrypt", password="", png_info_mode="new", max_pixels=100)
    assert output.startswith(b"\x89PNG\r\n\x1a\n")


def test_encrypt_then_decrypt_outputs_png_bytes():
    encrypted = process_image_bytes(_png_bytes(), action="encrypt", password="", png_info_mode="new", max_pixels=100)
    decrypted = process_image_bytes(encrypted, action="decrypt", password="", png_info_mode="new", max_pixels=100)
    assert decrypted.startswith(b"\x89PNG\r\n\x1a\n")
