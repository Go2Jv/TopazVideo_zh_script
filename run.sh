#!/bin/bash
# Topaz Video 1.8.0 一键汉化 (macOS)
#
# 用法:
#   小白:  双击「一键汉化.command」
#   终端:  bash run.sh
#
# 流程: 环境检查 -> 首次自动备份 -> 预检 -> 4 步汉化 -> 重新签名
APP="${TOPAZ_APP:-/Applications/Topaz Video.app}"
BIN="$APP/Contents/MacOS/Topaz Video"
PLIST="$APP/Contents/Info.plist"
REQUIRED_VERSION="1.8.0"
DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR" || exit 1
BACKUP="$DIR/backup_topaz_180"

step() { echo; echo "== $* =="; }
die()  { echo; echo "❌ $*"; echo; exit 1; }

# ---------- 1) 环境检查 ----------
[ -d "$APP" ] || die "没找到「${APP}」。请确认已安装 Topaz Video ${REQUIRED_VERSION}（装在别处可用环境变量 TOPAZ_APP 指定）。"
[ -f "$BIN" ] || die "「${APP}」里没有主程序，App 可能不完整。"

VER="$(/usr/libexec/PlistBuddy -c 'Print :CFBundleShortVersionString' "$PLIST" 2>/dev/null || true)"
if [ "$VER" != "$REQUIRED_VERSION" ]; then
  die "当前 Topaz Video 版本是「${VER:-未知}」，本工具只支持 ${REQUIRED_VERSION} 版。为避免改坏 App，已中止（未做任何改动）。"
fi

if pgrep -f "$BIN" >/dev/null 2>&1; then
  die "Topaz Video 正在运行。请先完全退出它（在 App 里按 ⌘Q），再重新运行。"
fi

PY="$(command -v python3 2>/dev/null || true)"
if [ -z "$PY" ] && [ -x /usr/bin/python3 ]; then PY=/usr/bin/python3; fi
[ -n "$PY" ] || die "找不到 python3。请在终端运行「xcode-select --install」安装后重试。"

# ---------- 2) 首次运行: 自动备份原版 ----------
if [ ! -f "$BACKUP/manifest.json" ] || [ ! -f "$BACKUP/Contents/MacOS/Topaz Video" ]; then
  step "首次运行：备份原版（以后可随时「一键还原」）"
  bash "$DIR/backup.sh" || die "备份失败，已中止（App 没有做任何改动）。"
fi

# ---------- 3) 管理员权限 ----------
if [ "$(id -u)" -ne 0 ] && [ ! -w "$BIN" ]; then
  echo
  echo "🔒 修改 App 需要管理员权限"
  echo "   接下来请输入你的开机密码（输入时屏幕不会显示任何字符，输完按回车）"
  SELF="$DIR/$(basename "$0")"
  exec sudo -p "开机密码: " /usr/bin/env "PATH=$PATH" "HOME=$HOME" "TOPAZ_APP=$APP" bash "$SELF" "$@"
fi

# ---------- 4) 预检: 确认 App 内部结构和 1.8.0 一致 ----------
step "预检 App 内部结构（只读，不改动）"

NJSON=$(ls "$APP/Contents/Resources/presets/"*.json "$APP/Contents/Resources/models/"*.json 2>/dev/null | wc -l | tr -d ' ')
[ "$NJSON" -gt 0 ] || die "没找到预设/模型 JSON 文件 —— App 结构可能和 ${REQUIRED_VERSION} 不同，已中止（未做任何改动）。"

TMP="$(mktemp -t topaz_hanhua)" || die "创建临时文件失败。"
trap 'rm -f "$TMP"' EXIT

if ! "$PY" topaz_ui_localize.py --dry-run >"$TMP" 2>&1; then cat "$TMP"; die "预检失败，请看上面输出。"; fi
BLOCKS=$(sed -nE 's/^blocks: ([0-9]+)$/\1/p' "$TMP" | head -n 1)
[ "${BLOCKS:-0}" -gt 0 ] || die "没找到压缩 QML 界面块 —— App 结构和 ${REQUIRED_VERSION} 不同，已中止（未做任何改动）。"

if ! "$PY" topaz_plain_localize.py --dry-run >"$TMP" 2>&1; then cat "$TMP"; die "预检失败，请看上面输出。"; fi
PBLOCKS=$(sed -nE 's/^plain blocks: ([0-9]+)$/\1/p' "$TMP" | head -n 1)
[ "${PBLOCKS:-0}" -gt 0 ] || die "没找到明文 QML 界面块 —— App 结构和 ${REQUIRED_VERSION} 不同，已中止（未做任何改动）。"

if ! "$PY" topaz_catalog_localize.py --dry-run >"$TMP" 2>&1; then cat "$TMP"; die "预检失败，请看上面输出。"; fi
if grep -q '^catalog blocks: \[\]$' "$TMP"; then
  die "没找到云端模型目录块 —— App 结构和 ${REQUIRED_VERSION} 不同，已中止（未做任何改动）。"
fi
echo "✓ 结构预检通过（压缩 QML 块 ${BLOCKS} 个，明文 QML 块 ${PBLOCKS} 个）"

# ---------- 5) 汉化 4 步 ----------
step "1/4 汉化 预设/模型 JSON 文案"
if ! "$PY" topaz_localize.py --apply >"$TMP" 2>&1; then cat "$TMP"; die "第 1 步失败，请看上面输出。可用「一键还原」恢复。"; fi
cat "$TMP"
N1=$(sed -nE 's/^--- .*: [0-9]+ 文件, ([0-9]+) 处.*/\1/p' "$TMP" | tail -n 1); N1=${N1:-0}

step "2/4 汉化 界面文案（压缩 QML 块）"
if ! "$PY" topaz_ui_localize.py --apply >"$TMP" 2>&1; then cat "$TMP"; die "第 2 步失败，请看上面输出。可用「一键还原」恢复。"; fi
cat "$TMP"
N2=$(sed -nE 's/^blocks changed: [0-9]+ reps: ([0-9]+).*/\1/p' "$TMP" | tail -n 1); N2=${N2:-0}

step "3/4 汉化 界面文案（明文 QML 块）"
if ! "$PY" topaz_plain_localize.py --apply >"$TMP" 2>&1; then cat "$TMP"; die "第 3 步失败，请看上面输出。可用「一键还原」恢复。"; fi
cat "$TMP"
N3=$(sed -nE 's/^replacements: ([0-9]+) .*/\1/p' "$TMP" | tail -n 1); N3=${N3:-0}

step "4/4 汉化 云端模型目录文案"
if ! "$PY" topaz_catalog_localize.py --apply >"$TMP" 2>&1; then cat "$TMP"; die "第 4 步失败，请看上面输出。可用「一键还原」恢复。"; fi
cat "$TMP"
N4=$(sed -nE 's/^catalog blocks patched: ([0-9]+)$/\1/p' "$TMP" | tail -n 1); N4=${N4:-0}

TOTAL=$((N1 + N2 + N3 + N4))
echo
echo "本次改动: JSON ${N1} 处, 压缩 QML ${N2} 处, 明文 QML ${N3} 处, 云端目录 ${N4} 个块"

if [ "$TOTAL" -eq 0 ]; then
  echo
  echo "✅ 看起来已经汉化过了，本次没有任何改动。"
  echo "   如果界面仍是英文：请完全退出 Topaz Video（按 ⌘Q）后重新打开（首次会重建缓存，稍等几秒）。"
  exit 0
fi

# ---------- 6) 重新签名 ----------
step "重新签名 App（修改后必须做，通常需要几秒到十几秒）"
if ! codesign --force --deep --sign - "$APP" 2>/dev/null; then
  die "重新签名失败。可双击「一键还原.command」恢复原版。"
fi
if ! codesign --verify --deep "$APP" 2>/dev/null; then
  die "签名校验失败。可双击「一键还原.command」恢复原版。"
fi
echo "✓ 签名验证通过"

echo
echo "🎉 汉化完成！本次共替换 ${TOTAL} 处文案。"
echo
echo "最后一步：请完全退出 Topaz Video（在 App 里按 ⌘Q），再重新打开，界面即为中文。"
echo "想恢复英文原版：双击「一键还原.command」（或终端执行 bash restore.sh）。"
exit 0
