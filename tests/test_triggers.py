from astrbot_plugin_tomato_obfuscator.triggers import parse_tomato_trigger


def test_parse_plain_encrypt_keyword():
    assert parse_tomato_trigger("混淆") == ("encrypt", "")


def test_parse_plain_decrypt_keyword():
    assert parse_tomato_trigger("解密") == ("decrypt", "")


def test_parse_plain_parse_keyword_as_decrypt():
    assert parse_tomato_trigger("解析") == ("decrypt", "")


def test_parse_parse_keyword_with_password():
    assert parse_tomato_trigger("解析 1234") == ("decrypt", "1234")


def test_parse_custom_encrypt_keyword_from_spaces():
    assert parse_tomato_trigger("打码", custom_encrypt_keywords="打码 处理") == ("encrypt", "")


def test_parse_custom_decrypt_keyword_from_spaces_with_password():
    assert parse_tomato_trigger("还原 1234", custom_decrypt_keywords="还原 恢复") == ("decrypt", "1234")


def test_custom_keyword_does_not_match_inside_long_text():
    assert parse_tomato_trigger("帮我打码一下", custom_encrypt_keywords="打码") is None


def test_custom_keyword_allows_exact_phrase():
    assert parse_tomato_trigger("帮我打码", custom_encrypt_keywords="帮我打码") == ("encrypt", "")


def test_parse_tomato_keyword_with_password():
    assert parse_tomato_trigger("番茄混淆 1234") == ("encrypt", "1234")


def test_ignore_unrelated_chat():
    assert parse_tomato_trigger("帮我混淆一下这个想法") is None
