from astrbot_plugin_tomato_obfuscator.image_refs import image_ref_from_onebot_message
from astrbot_plugin_tomato_obfuscator.image_refs import reply_id_from_components


def test_reply_id_from_components():
    reply = type("Reply", (), {"id": "12345"})()
    assert reply_id_from_components([object(), reply]) == "12345"


def test_image_ref_from_onebot_message_with_text_and_image():
    payload = {
        "message": [
            {"type": "text", "data": {"text": "hello"}},
            {"type": "image", "data": {"url": "https://example.test/a.png"}},
        ]
    }
    assert image_ref_from_onebot_message(payload) == "https://example.test/a.png"
