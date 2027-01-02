#!/bin/bash
# 一键汉化 Topaz Video 1.8.0
# 双击本文件即可（会打开终端窗口，按提示输入开机密码）。
# 也可以在终端里执行: bash 一键汉化.command
cd "$(dirname "$0")" || exit 1

echo "============ Topaz Video 一键汉化 ============"
echo

bash ./run.sh "$@"
rc=$?

echo
if [ "$rc" -ne 0 ]; then
  echo "❌ 出错了（退出码 ${rc}）。请把上面的提示复制或截图反馈。"
else
  echo "✅ 已结束。"
fi
if [ "${TOPAZ_NO_PAUSE:-}" != "1" ]; then
  echo
  read -n 1 -s -r -p "按任意键关闭这个窗口… "
  echo
fi
exit "$rc"
