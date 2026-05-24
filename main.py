from __future__ import annotations

import asyncio
import tempfile
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

import astrbot.api.message_components as Comp
from astrbot.api.event import AstrMessageEvent, filter
from astrbot.api.star import Context, Star, register

from .access_control import access_allowed
from .errors import TomatoUserError
from .image_refs import image_ref_from_component
from .image_refs import image_ref_from_onebot_message
from .image_refs import image_ref_from_raw
from .image_refs import reply_id_from_components
from .status import send_processing_status
from .tomato.service import process_image_bytes
from .triggers import parse_tomato_trigger


@register("astrbot_plugin_tomato_obfuscator", "local", "大番茄图片混淆和解密", "0.1.0")
class TomatoObfuscatorPlugin(Star):
    def __init__(self, context: Context, config: dict[str, Any] | None = None):
        super().__init__(context)
        self.config = config or {}

    def _cfg(self, key: str, default: Any) -> Any:
        if key in self.config:
            return self.config.get(key, default)
        for group in self.config.values():
            if isinstance(group, dict) and key in group:
                return group.get(key, default)
        return default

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
        parsed = parse_tomato_trigger(
            event.message_str or "",
            custom_encrypt_keywords=self._cfg("custom_encrypt_keywords", ""),
            custom_decrypt_keywords=self._cfg("custom_decrypt_keywords", ""),
        )
        if not parsed:
            return
        action, password = parsed
        async for result in self._handle(event, action, password):
            yield result

    async def _handle(self, event: AstrMessageEvent, action: str, password: str):
        try:
            if not access_allowed(
                event,
                group_mode=str(self._cfg("group_mode", "all")),
                group_ids=self._cfg("group_ids", ""),
                private_mode=str(self._cfg("private_mode", "all")),
                private_whitelist=self._cfg("private_whitelist", ""),
                private_blacklist=self._cfg("private_blacklist", ""),
            ):
                return
            if bool(self._cfg("send_processing_status", True)):
                action_text = "混淆" if action == "encrypt" else "解密"
                await send_processing_status(event, f"已收到图片，正在{action_text}。")
            image_ref = await self._find_image_ref(event)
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

    async def _find_image_ref(self, event: AstrMessageEvent) -> str:
        components = list(getattr(event.message_obj, "message", []))
        for component in components:
            ref = image_ref_from_component(component)
            if ref:
                return ref
        raw = getattr(event.message_obj, "raw_message", None)
        ref = image_ref_from_raw(raw)
        if ref:
            return ref
        reply_id = reply_id_from_components(components)
        if not reply_id:
            return ""
        bot = getattr(event, "bot", None)
        if not bot:
            return ""
        try:
            payload = await bot.call_action("get_msg", message_id=int(reply_id))
        except Exception:
            return ""
        ref = image_ref_from_onebot_message(payload)
        if ref:
            return ref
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
