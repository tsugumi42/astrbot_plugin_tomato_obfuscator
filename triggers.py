from __future__ import annotations


def parse_tomato_trigger(text: str) -> tuple[str, str] | None:
    parts = text.strip().split()
    if not parts:
        return None
    keyword = parts[0]
    password = parts[1] if len(parts) == 2 else ""
    if len(parts) > 2:
        return None
    if keyword in {"混淆", "番茄混淆", "大番茄混淆"}:
        return "encrypt", password
    if keyword in {"解密", "解码", "解析", "番茄解密", "番茄解码", "大番茄解密", "大番茄解码"}:
        return "decrypt", password
    return None
