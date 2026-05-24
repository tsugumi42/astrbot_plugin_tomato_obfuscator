# AstrBot 大番茄图片混淆

在聊天中主动触发“大番茄图片混淆/解密”，适合降低 QQ 发图被识别或拦截的概率。插件优先面向中文 AstrBot 社区和 QQ 小号 + NapCat/OneBot v11 使用环境。

仓库描述建议：

```text
AstrBot 大番茄图片混淆插件：主动命令混淆/解密图片，优先适配 QQ 小号 + NapCat/OneBot v11。
```

## 命令

- `番茄混淆`
- `番茄解密`
- `番茄混淆 1234`
- `番茄解密 1234`
- `解析`
- `解析 1234`

密码可选。不填时使用站点默认参数。

## 图片输入

- 命令和图片放在同一条消息。
- 或回复一条图片消息发送命令。
- 在 QQ/OneBot 下，回复一条“文字 + 图片”的消息也会尝试通过 `get_msg` 读取原消息图片。

推荐 QQ 接入方式：

```text
QQ 小号 -> NapCat -> OneBot v11 反向 WebSocket -> AstrBot aiocqhttp 适配器
```

## 配置

- `max_pixels`: 最大处理像素数，防止超大图拖慢机器人。
- `max_file_size_mb`: 最大图片文件大小。
- `png_info_mode`: PNG Info 文本块算法，支持 `new` 和 `old`。
- `send_status_text`: 是否发送简短状态说明。
- `send_processing_status`: 是否在开始处理前发送处理状态；群聊优先添加表情回应，私聊或回应失败时发送文字提示。
- `group_mode` / `group_ids`: 群聊权限和群号名单。
- `private_mode` / `private_whitelist` / `private_blacklist`: 私聊权限和 QQ 号名单。
- `custom_encrypt_keywords`: 自定义混淆关键词，单行空格分隔。
- `custom_decrypt_keywords`: 自定义解密关键词，单行空格分隔。

自定义关键词只做完整匹配，不会在一长串聊天文字里找关键词。比如配置了 `打码 处理`，只有 `打码`、`处理` 或 `打码 1234` 会触发，`帮我打码一下` 不会触发。

## 说明

- 这不是强加密工具，主要用途是图像混淆。
- 解密时如果混淆时用了 4 位数字密码，需要使用同一个密码参数。
- 第一版不支持图片 URL 输入和批量 zip。
- 官方 QQ 机器人不是第一验证目标。
