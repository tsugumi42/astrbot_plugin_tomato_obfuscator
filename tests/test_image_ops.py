from PIL import Image

from astrbot_plugin_tomato_obfuscator.tomato.image_ops import decrypt_image, encrypt_image, parse_password


def test_parse_empty_password_defaults():
    assert parse_password("") == (1, 0, 0)


def test_parse_four_digit_password():
    assert parse_password("1234") == (12, 3, 4)


def test_encrypt_then_decrypt_restores_pixels_without_password():
    img = Image.new("RGBA", (3, 2))
    img.putdata([(i, i + 1, i + 2, 255) for i in range(6)])
    encrypted = encrypt_image(img, "")
    decrypted = decrypt_image(encrypted, "")
    assert list(decrypted.getdata()) == list(img.getdata())


def test_password_padding_changes_size_and_decrypt_crops():
    img = Image.new("RGBA", (2, 2), (1, 2, 3, 255))
    encrypted = encrypt_image(img, "0101")
    assert encrypted.size == (2, 3)
    decrypted = decrypt_image(encrypted, "0101")
    assert decrypted.size == (2, 2)
