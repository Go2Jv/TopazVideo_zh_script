# Topaz Video 1.8.0 中文化脚本 (macOS)

适用于 macOS 版 **Topaz Video 1.8.0**（`/Applications/Topaz Video.app`）的汉化工具。
只替换**展示文案**，不动逻辑键；模型品牌名 / 编码格式 / 色彩标准（Starlight、Proteus、H.265、BT709…）保持原样。

## ⚠️ 使用前须知

- 仅支持 **Topaz Video 1.8.0**（其它版本结构可能不同，不保证可用）。
- 第一次执行前先跑 `backup.sh` 做备份（生成 `backup_topaz_180/` + `restore.sh` 回滚脚本）。
- 修改 App 内文件后必须**重新签名**（`codesign --force --deep --sign -`），脚本的 `run.sh` 会自动做。
- 修改后需**删除 QML 缓存**（脚本自动删）并**重启 App** 才生效。
- 需要 `sudo`/root 权限写 `/Applications`。

## 使用方法

```bash
# 0) 备份（仅首次）
bash backup.sh

# 1) 一键汉化（4 个步骤 + 重签）
bash run.sh

# 2) 重启 Topaz Video
```

## 各脚本说明

| 文件 | 作用 |
|---|---|
| `run.sh` | 一键入口：依次跑下面 4 个脚本 + 重签 |
| `backup.sh` | 备份原版 JSON + 二进制 + 生成 `restore.sh` |
| `topaz_localize.py` | 汉化 `Resources/presets/*.json` 与 `Resources/models/*.json` 的展示字段（preset 名/描述、模型 displayName/gui.name/gui.desc、参数名与描述…） |
| `topaz_ui_localize.py` | 汉化**二进制内 zlib 压缩的 QML 源码块**（UI 主体文案：标签页、面板、对话框…）——解压→中文替换→去掉缩进→重压缩→写回→更新长度字段；放不下的用贪心算法取最优子集 |
| `topaz_plain_localize.py` | 汉化**明文 QML 块**的文案（`[4字节长度][QML文本]`，等长替换，中文 ≤ 原文用空格填充，装不下用 `topaz_ui_short.json` 的短译） |
| `topaz_catalog_localize.py` | 给 `CloudModelCatalog.qml` 打补丁：云端模型目录（app.topazlabs.com）返回的英文描述在 `JSON.parse` 后经 `_zh()` 映射成中文（Astra/Starlight 模型描述等） |
| `topaz_ui_tr.json` | UI 文案翻译表（~820 条） |
| `topaz_ui_short.json` | 等长空间不足时的紧凑短译表 |
| `topaz_zh_CN_map.json` | presets/models JSON 的翻译表 |

每个 python 脚本都支持 `--dry-run` 先预览：

```bash
python3 topaz_ui_localize.py --dry-run
python3 topaz_ui_localize.py --apply
```

## 回滚

```bash
bash backup_topaz_180/restore.sh              # 还原 JSON + 原版二进制 + 清缓存 + 重签
bash backup_topaz_180/restore.sh --no-codesign
```

## 原理速览

Topaz Video 1.8.0 的 UI 用 QML 写成，但**没有本地化文件**（无 .qm/.ts/.strings）。
界面文本以三种形式嵌在主二进制 `Contents/MacOS/Topaz Video`（universal，x86_64+arm64，双份）里：

1. **明文 QML 块** `[4B len][qml text]`（含 `labelTexts` 等）
2. **zlib 压缩 QML 块** `[4B]+[4B uncompressed len][zlib stream]`（运行时主要读取）
3. **云端模型目录** API 返回的 description/subtitle（内存中，无缓存）→ 通过 patch `CloudModelCatalog.qml` 的 `_zh()` 映射

改完必须删 `~/Library/Caches/Topaz Labs LLC/Topaz Video/qmlcache/`（Qt QML 编译缓存）才能让新文案生效。

## 注意

- `run.sh` 调 `codesign --force --deep --sign -` 用的是本地 ad-hoc 签名；
  该 App 原本也是 ad-hoc 签名（无 TeamIdentifier），重签不影响授权（授权在
  `~/Library/Preferences/com.topazlabs.Topaz Video.plist`，与签名无关）。
- 汉化后 `codesign --verify --deep` 会通过（以新签名为准）。
- 需要 Python 3（系统自带 `/usr/bin/python3` 即可）。
