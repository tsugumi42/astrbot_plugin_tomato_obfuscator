from io import BytesIO

from PIL import Image, PngImagePlugin

from astrbot_plugin_tomato_obfuscator.tomato.png_info import (
    decrypt_text,
    encrypt_text,
    extract_text_chunks,
    rewrite_text_chunks,
)


def test_new_text_algorithm_round_trip_unicode():
    encrypted = encrypt_text("番茄测试", (1, 0, 0), mode="new")
    assert decrypt_text(encrypted, (1, 0, 0), mode="new") == "番茄测试"


def test_old_text_algorithm_round_trip():
    encrypted = encrypt_text("abc", (1, 2, 3), mode="old")
    assert decrypt_text(encrypted, (1, 2, 3), mode="old") == "abc"


def test_extract_and_rewrite_png_text_chunks():
    info = PngImagePlugin.PngInfo()
    info.add_text("comment", "hello")
    src = BytesIO()
    Image.new("RGB", (1, 1), (1, 2, 3)).save(src, format="PNG", pnginfo=info)

    chunks = extract_text_chunks(src.getvalue())
    assert chunks == {"comment": "hello"}

    dst = BytesIO()
    Image.new("RGB", (1, 1), (4, 5, 6)).save(dst, format="PNG")
    rewritten = rewrite_text_chunks(dst.getvalue(), chunks, key=(1, 0, 0), mode="new", decrypt=False)
    encrypted_comment = extract_text_chunks(rewritten)["comment"]
    restored = rewrite_text_chunks(rewritten, {"comment": encrypted_comment}, key=(1, 0, 0), mode="new", decrypt=True)
    assert extract_text_chunks(restored)["comment"] == "hello"
