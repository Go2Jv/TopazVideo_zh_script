#!/bin/bash
# Topaz Video 1.8.0 汉化一键脚本 (macOS)
# 用法: bash run.sh        # 执行全部汉化步骤
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"

echo "=== 1/4 备份 + JSON 文案汉化 (presets/models) ==="
python3 topaz_localize.py --apply

echo "=== 2/4 压缩 QML 块汉化 (UI 主体文案) ==="
python3 topaz_ui_localize.py --apply

echo "=== 3/4 明文 QML 块汉化 (等长替换) ==="
python3 topaz_plain_localize.py --apply

echo "=== 4/4 CloudModelCatalog 补丁 (云端目录文案) ==="
python3 topaz_catalog_localize.py --apply

echo "=== 重新签名 ==="
codesign --force --deep --sign - "/Applications/Topaz Video.app" || true
codesign --verify --deep "/Applications/Topaz Video.app" && echo "签名验证通过"
echo "=== 完成。请重启 Topaz Video ==="
