from __future__ import annotations

from collections.abc import Iterable


DEFAULT_ENCRYPT_KEYWORDS = frozenset({"混淆", "番茄混淆", "大番茄混淆"})
DEFAULT_DECRYPT_KEYWORDS = frozenset({"解密", "解码", "解析", "番茄解密", "番茄解码", "大番茄解密", "大番茄解码"})


def _normalize_custom_keywords(value: object) -> set[str]:
    if isinstance(value, str):
        candidates: Iterable[object] = value.split()
    elif isinstance(value, Iterable):
        candidates = value
    else:
        return set()

    keywords = set()
    for candidate in candidates:
        if not isinstance(candidate, str):
            continue
        keyword = candidate.strip()
        if not keyword:
            continue
        keywords.add(keyword)
    return keywords


def _match_keywords(text: str, keywords: set[str], action: str) -> tuple[str, str] | None:
    if text in keywords:
        return action, ""
    for keyword in sorted(keywords, key=len, reverse=True):
        if not text.startswith(keyword) or len(text) <= len(keyword):
            continue
        if not text[len(keyword)].isspace():
            continue
        password = text[len(keyword) :].strip()
        if password and len(password.split()) == 1 and password.isdigit():
            return action, password
    return None


def parse_tomato_trigger(
    text: str,
    *,
    custom_encrypt_keywords: object = None,
    custom_decrypt_keywords: object = None,
) -> tuple[str, str] | None:
    stripped = text.strip()
    if not stripped:
        return None
    encrypt_keywords = DEFAULT_ENCRYPT_KEYWORDS | _normalize_custom_keywords(custom_encrypt_keywords)
    decrypt_keywords = DEFAULT_DECRYPT_KEYWORDS | _normalize_custom_keywords(custom_decrypt_keywords)
    matched = _match_keywords(stripped, encrypt_keywords, "encrypt")
    if matched:
        return matched
    matched = _match_keywords(stripped, decrypt_keywords, "decrypt")
    if matched:
        return matched
    return None
