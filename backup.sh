#!/bin/bash
# Topaz Video 1.8.0 — 汉化前备份脚本
# 用法: bash backup.sh     # 在「第一次运行汉化脚本之前」执行
# 生成 ./backup_topaz_180/ : JSON 原版 + 原版二进制 + manifest.json + restore.sh
set -euo pipefail

APP="${TOPAZ_APP:-/Applications/Topaz Video.app}"
BK="$(cd "$(dirname "$0")" && pwd)/backup_topaz_180"

if [ -f "$BK/manifest.json" ] && [ -f "$BK/Contents/MacOS/Topaz Video" ]; then
  echo "已存在备份: $BK  (跳过)"
  exit 0
fi

mkdir -p "$BK/Contents/Resources/presets" "$BK/Contents/Resources/models" "$BK/Contents/MacOS"
cp -p "$APP/Contents/Resources/presets/"*.json "$BK/Contents/Resources/presets/"
cp -p "$APP/Contents/Resources/models/"*.json  "$BK/Contents/Resources/models/"
cp -p "$APP/Contents/MacOS/Topaz Video"        "$BK/Contents/MacOS/"

/usr/bin/python3 - "$APP" "$BK" <<'PY'
import json, os, hashlib, sys, time
app, bk = sys.argv[1], sys.argv[2]
files = {}
for sub in ("Contents/Resources/presets", "Contents/Resources/models"):
    d = os.path.join(app, sub)
    for fn in sorted(os.listdir(d)):
        if fn.endswith(".json"):
            p = os.path.join(app, sub, fn)
            st = os.stat(p)
            files[os.path.join(sub, fn)] = {
                "mode": oct(st.st_mode & 0o7777), "uid": st.st_uid, "gid": st.st_gid,
                "mtime": int(st.st_mtime), "size": st.st_size,
                "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(),
            }
binp = os.path.join(app, "Contents/MacOS/Topaz Video")
m = {"app": app, "backup": bk, "created": time.strftime("%Y-%m-%d %H:%M:%S"),
     "files": files,
     "binary": {"path": "Contents/MacOS/Topaz Video",
                "sha256": hashlib.sha256(open(binp, "rb").read()).hexdigest(),
                "size": os.path.getsize(binp)}}
json.dump(m, open(os.path.join(bk, "manifest.json"), "w"), indent=1)
print("manifest 已生成: %d 个 JSON + binary" % len(files))
PY

# 生成 restore.sh
cat > "$BK/restore.sh" <<'RESTORE'
#!/bin/bash
# Topaz Video 1.8.0 汉化回滚脚本
# 用法: bash restore.sh            # 还原 + 重签
#       bash restore.sh --no-codesign
set -euo pipefail
APP="${TOPAZ_APP:-/Applications/Topaz Video.app}"
BK="$(cd "$(dirname "$0")" && pwd)"
/usr/bin/python3 - "$APP" "$BK" "$BK/manifest.json" <<'PY'
import json, os, shutil, sys
app, bk, man = sys.argv[1], sys.argv[2], sys.argv[3]
m = json.load(open(man))
n = 0
for rel, meta in m["files"].items():
    src, dst = os.path.join(bk, rel), os.path.join(app, rel)
    if not os.path.exists(src): continue
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst); os.chmod(dst, int(meta["mode"], 8))
    try: os.chown(dst, meta["uid"], meta["gid"])
    except PermissionError: pass
    os.utime(dst, (meta["mtime"], meta["mtime"])); n += 1
print("已还原 %d 个 JSON 文件" % n)
PY
ORIG_BIN="$BK/Contents/MacOS/Topaz Video"
[ -f "$ORIG_BIN" ] && cp -p "$ORIG_BIN" "$APP/Contents/MacOS/Topaz Video" && echo "已还原原版二进制"
QMLCACHE="$HOME/Library/Caches/Topaz Labs LLC/Topaz Video/qmlcache"
[ -d "$QMLCACHE" ] && rm -rf "$QMLCACHE" && echo "已清 qmlcache"
if [ "${1:-}" != "--no-codesign" ]; then
  xattr -rd com.apple.quarantine "$APP" 2>/dev/null || true
  codesign --force --deep --sign - "$APP"
  codesign --verify --deep "$APP" && echo "签名验证通过"
fi
echo "已完成回滚: $APP"
RESTORE
chmod +x "$BK/restore.sh"
echo "备份完成: $BK"
echo "回滚: bash $BK/restore.sh"
