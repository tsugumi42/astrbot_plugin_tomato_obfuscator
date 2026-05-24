from astrbot_plugin_tomato_obfuscator.triggers import parse_tomato_trigger


def test_parse_plain_encrypt_keyword():
    assert parse_tomato_trigger("混淆") == ("encrypt", "")


def test_parse_plain_decrypt_keyword():
    assert parse_tomato_trigger("解密") == ("decrypt", "")


def test_parse_plain_parse_keyword_as_decrypt():
    assert parse_tomato_trigger("解析") == ("decrypt", "")


def test_parse_parse_keyword_with_password():
    assert parse_tomato_trigger("解析 1234") == ("decrypt", "1234")


def test_parse_tomato_keyword_with_password():
    assert parse_tomato_trigger("番茄混淆 1234") == ("encrypt", "1234")


def test_ignore_unrelated_chat():
    assert parse_tomato_trigger("帮我混淆一下这个想法") is None
