from __future__ import annotations

from typing import Any


def image_ref_from_component(component: object) -> str:
    if component.__class__.__name__.lower() != "image":
        return ""
    return (
        str(getattr(component, "url", "") or "")
        or str(getattr(component, "file", "") or "")
        or str(getattr(component, "path", "") or "")
    )


def reply_id_from_components(components: list[object]) -> str:
    for component in components:
        if component.__class__.__name__.lower() != "reply":
            continue
        reply_id = str(getattr(component, "id", "") or "")
        if reply_id:
            return reply_id
    return ""


def image_ref_from_onebot_message(payload: Any) -> str:
    if not isinstance(payload, dict):
        return ""
    segments = payload.get("message")
    if not isinstance(segments, list):
        return ""
    for segment in segments:
        if not isinstance(segment, dict) or segment.get("type") != "image":
            continue
        data = segment.get("data", {})
        if not isinstance(data, dict):
            continue
        ref = data.get("url") or data.get("file") or data.get("path")
        if ref:
            return str(ref)
    return ""


def image_ref_from_raw(raw: object) -> str:
    if not isinstance(raw, dict):
        return ""
    candidates = []
    for key in ("reply", "source"):
        value = raw.get(key)
        if isinstance(value, dict):
            candidates.append(value)
    if isinstance(raw.get("message"), list):
        candidates.append(raw)
    for payload in candidates:
        ref = image_ref_from_onebot_message(payload)
        if ref:
            return ref
    return ""
