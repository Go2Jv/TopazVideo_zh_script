#!/bin/bash
# Topaz Video 1.8.0 一键还原 (macOS)
#
# 用法:
#   小白:  双击「一键还原.command」
#   终端:  bash restore.sh
#
# 把 App 还原为汉化前的英文原版（备份在 backup_topaz_180/，首次汉化时自动生成）
APP="${TOPAZ_APP:-/Applications/Topaz Video.app}"
BIN="$APP/Contents/MacOS/Topaz Video"
DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR" || exit 1
BACKUP="$DIR/backup_topaz_180"

die() { echo; echo "❌ $*"; echo; exit 1; }

[ -d "$APP" ] || die "没找到「${APP}」。"
if [ ! -f "$BACKUP/manifest.json" ] || [ ! -f "$BACKUP/restore.sh" ] || [ ! -f "$BACKUP/Contents/MacOS/Topaz Video" ]; then
  die "找不到完整备份（backup_topaz_180 目录）。备份会在第一次「一键汉化」时自动生成；没有备份就无法还原。"
fi

if pgrep -f "$BIN" >/dev/null 2>&1; then
  die "Topaz Video 正在运行。请先完全退出它（在 App 里按 ⌘Q），再重新运行。"
fi

if [ "$(id -u)" -ne 0 ] && [ ! -w "$BIN" ]; then
  echo "🔒 还原 App 需要管理员权限"
  echo "   接下来请输入你的开机密码（输入时屏幕不会显示任何字符，输完按回车）"
  SELF="$DIR/$(basename "$0")"
  exec sudo -p "开机密码: " /usr/bin/env "PATH=$PATH" "HOME=$HOME" "TOPAZ_APP=$APP" bash "$SELF" "$@"
fi

echo "== 正在从备份还原原版 =="
bash "$BACKUP/restore.sh" || die "还原过程中出错，请看上面的提示（修好问题后重试同一命令即可）。"

echo
echo "🎉 还原完成！App 已恢复成汉化前的英文原版。"
echo "最后一步：请完全退出 Topaz Video（在 App 里按 ⌘Q），再重新打开。"
exit 0
