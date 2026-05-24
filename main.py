from __future__ import annotations

import asyncio
import tempfile
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

import astrbot.api.message_components as Comp
from astrbot.api.event import AstrMessageEvent, filter
from astrbot.api.star import Context, Star, register

from .errors import TomatoUserError
from .tomato.service import process_image_bytes
from .triggers import parse_tomato_trigger


@register("astrbot_plugin_tomato_obfuscator", "local", "大番茄图片混淆和解密", "0.1.0")
class TomatoObfuscatorPlugin(Star):
    def __init__(self, context: Context, config: dict[str, Any] | None = None):
        super().__init__(context)
        self.config = config or {}

    def _cfg(self, key: str, default: Any) -> Any:
        return self.config.get(key, default)

    @filter.command("番茄混淆")
    async def encode(self, event: AstrMessageEvent, password: str = ""):
        async for result in self._handle(event, "encrypt", password):
            yield result

    @filter.command("番茄解密")
    async def decode(self, event: AstrMessageEvent, password: str = ""):
        async for result in self._handle(event, "decrypt", password):
            yield result

    @filter.command("tomato_enc")
    async def encode_alias(self, event: AstrMessageEvent, password: str = ""):
        async for result in self._handle(event, "encrypt", password):
            yield result

    @filter.command("tomato_dec")
    async def decode_alias(self, event: AstrMessageEvent, password: str = ""):
        async for result in self._handle(event, "decrypt", password):
            yield result

    @filter.event_message_type(filter.EventMessageType.ALL)
    async def on_keyword_message(self, event: AstrMessageEvent):
        parsed = parse_tomato_trigger(event.message_str or "")
        if not parsed:
            return
        action, password = parsed
        async for result in self._handle(event, action, password):
            yield result

    async def _handle(self, event: AstrMessageEvent, action: str, password: str):
        try:
            image_ref = self._find_image_ref(event)
            if not image_ref:
                raise TomatoUserError("没有找到图片。请把命令和图片放在同一条消息，或回复图片消息触发。")
            data = await asyncio.to_thread(self._read_image_ref, image_ref)
            max_size = int(self._cfg("max_file_size_mb", 20)) * 1024 * 1024
            if len(data) > max_size:
                raise TomatoUserError("图片文件超过当前大小限制。")
            output = await asyncio.to_thread(
                process_image_bytes,
                data,
                action=action,
                password=password,
                png_info_mode=str(self._cfg("png_info_mode", "new")),
                max_pixels=int(self._cfg("max_pixels", 8000000)),
            )
            path = self._write_temp_png(output)
            status = "已混淆" if action == "encrypt" else "已解密"
            suffix = f"，密码参数 {password}。" if password else "，未使用密码。"
            chain = []
            if bool(self._cfg("send_status_text", True)):
                chain.append(Comp.Plain(status + suffix))
            chain.append(Comp.Image.fromFileSystem(str(path)))
            yield event.chain_result(chain)
        except TomatoUserError as exc:
            yield event.plain_result(str(exc))

    def _find_image_ref(self, event: AstrMessageEvent) -> str:
        for component in getattr(event.message_obj, "message", []):
            ref = self._image_ref_from_component(component)
            if ref:
                return ref
        raw = getattr(event.message_obj, "raw_message", None)
        return self._image_ref_from_raw(raw)

    def _image_ref_from_component(self, component: object) -> str:
        if component.__class__.__name__.lower() != "image":
            return ""
        return (
            str(getattr(component, "url", "") or "")
            or str(getattr(component, "file", "") or "")
            or str(getattr(component, "path", "") or "")
        )

    def _image_ref_from_raw(self, raw: object) -> str:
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
            for segment in payload.get("message", []):
                if not isinstance(segment, dict) or segment.get("type") != "image":
                    continue
                data = segment.get("data", {})
                if isinstance(data, dict):
                    ref = data.get("url") or data.get("file") or data.get("path")
                    if ref:
                        return str(ref)
        return ""

    def _read_image_ref(self, ref: str) -> bytes:
        if ref.startswith("http://") or ref.startswith("https://"):
            request = Request(ref, headers={"User-Agent": "Mozilla/5.0 AstrBotTomato/0.1"})
            with urlopen(request, timeout=20) as response:
                return response.read()
        return Path(ref).read_bytes()

    def _write_temp_png(self, data: bytes) -> Path:
        temp_dir = Path(tempfile.gettempdir()) / "astrbot_tomato_obfuscator"
        temp_dir.mkdir(parents=True, exist_ok=True)
        handle = tempfile.NamedTemporaryFile(delete=False, suffix=".png", dir=temp_dir)
        with handle:
            handle.write(data)
        return Path(handle.name)
