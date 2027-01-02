#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Topaz Video 1.8.0 UI 汉化（压缩 QML 块）
原理: 二进制里的 zlib 压缩 QML 文本块，是运行时真正加载的 QML 源码。
  1) 解压 -> 用中文替换英文 UI 文案
  2) 去掉缩进（QML 空白无意义）给压缩腾空间
  3) zlib level 9 重压 -> 若 <= 原压缩长度则原地写回 + 0 填充
  4) 更新记录里的解压后大小字段 (i-4)
  5) 删除 ~/Library/Caches/.../qmlcache 让 Qt 重新编译
  若全部翻译放不下: 用贪心算法挑代价最小的子集, 直到放不下为止。
用法:
  python3 topaz_ui_localize.py --dry-run
  python3 topaz_ui_localize.py --apply
"""
import json, re, sys, zlib, os

APP = os.environ.get("TOPAZ_APP") or "/Applications/Topaz Video.app"
BIN = os.path.join(APP, "Contents/MacOS/Topaz Video")
TR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "topaz_ui_tr.json")))
CACHE = os.path.expanduser("~/Library/Caches/Topaz Labs LLC/Topaz Video/qmlcache")

def find_blocks(data):
    """Find valid zlib blocks whose preceding (i-4) == decompressed length."""
    out = []
    for m in re.finditer(rb"\x78\xda", data):
        i = m.start()
        if i < 8: continue
        try:
            d = zlib.decompressobj()
            obj = d.decompress(data[i:i+400000])
            if not d.eof: continue
            if int.from_bytes(data[i-4:i], "big") != len(obj): continue
            consumed = 400000 - len(d.unused_data)
            out.append((i, consumed, obj))
        except Exception:
            continue
    return out

def collect_reps(block_text):
    """返回 [(old_b, new_b, src_str)]，old_b 为含引号的 QML 字面量字节。"""
    reps = []
    for m in re.finditer(rb'"((?:[^"\\]|\\.)*)"', block_text):
        raw = m.group(1)
        try:
            s = raw.decode("utf-8")
        except UnicodeDecodeError:
            continue
        un = s.replace('\\"', '"').replace("\\\\", "\\")
        if un in TR and TR[un] != un:
            new = TR[un].replace("\\", "\\\\").replace('"', '\\"')
            reps.append((b'"' + raw + b'"', b'"' + new.encode("utf-8") + b'"', un))
    return reps

def trim_light(t):
    """去缩进: 行首空白 -> 无"""
    return re.sub(rb"\n[ \t]+", b"\n", t)

def trim_mid(t):
    t = trim_light(t)
    return re.sub(rb"[ \t]+\n", b"\n", t)

def trim_heavy(t):
    t = trim_mid(t)
    return re.sub(rb"\n+", b"\n", t)

def trim_heavy_comments(t):
    t = trim_heavy(t)
    out = []
    for ln in t.split(b"\n"):
        s = ln.strip()
        if s.startswith(b"//") and b'"' not in s:
            continue
        out.append(ln)
    return b"\n".join(out)

TRIM_LEVELS = [None, trim_light, trim_mid, trim_heavy, trim_heavy_comments]

def try_fit(new_text, consumed):
    """尝试多级 trim，返回 (压缩结果, 展开文本) 或 None"""
    for fn in TRIM_LEVELS:
        cand = new_text if fn is None else fn(new_text)
        z = zlib.compress(cand, 9)
        if len(z) <= consumed:
            return z, cand
    return None

def apply_all(obj, reps):
    new = obj
    used = []
    seen = set()
    for old, newb, src in reps:
        if old in seen: continue
        seen.add(old)
        if old in new:
            new = new.replace(old, newb)
            used.append((old, newb, src))
    return new, used

def greedy_fit(obj, reps, consumed):
    """全部放不下: 贪心选子集 — 每次选让压缩后仍能塞进预算且代价最小的替换"""
    base = trim_heavy_comments(obj)
    base_z = zlib.compress(base, 9)
    if len(base_z) > consumed:
        return None  # 连 trim 后都装不下原文, 放弃改这个块
    cur_text = base
    cur_z = base_z
    chosen = []
    remaining = list(reps)
    while remaining:
        best = None
        for k, (old, newb, src) in enumerate(remaining):
            cand = cur_text.replace(old, newb)
            if cand == cur_text: continue
            z = zlib.compress(cand, 9)
            if len(z) <= consumed and (best is None or len(z) < best[0]):
                best = (len(z), k, cand, old, newb, src)
        if best is None:
            break
        _, k, cur_text, old, newb, src = best
        cur_z = zlib.compress(cur_text, 9)
        chosen.append(src)
        remaining.pop(k)
    if not chosen:
        return None
    # final: re-try lighter trims on the chosen text for better readability
    for fn in TRIM_LEVELS:
        cand = cur_text if fn is None else fn(cur_text)
        z = zlib.compress(cand, 9)
        if len(z) <= consumed:
            return z, cand, chosen
    return cur_z, cur_text, chosen

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--dry-run"
    data = open(BIN, "rb").read()
    blocks = find_blocks(data)
    print("blocks:", len(blocks))
    buf = bytearray(data)
    nchanged = 0
    nrepl = 0
    nfail = 0
    n_greedy = 0
    for (i, consumed, obj) in blocks:
        reps = collect_reps(obj)
        if not reps: continue
        new, used = apply_all(obj, reps)
        if new == obj: continue
        fit = try_fit(new, consumed)
        if fit is None:
            g = greedy_fit(obj, reps, consumed)
            if g is None:
                nfail += 1
                print("GIVEUP block", i, "consumed", consumed)
                continue
            z, cand, chosen = g
            n_greedy += 1
            nrepl += len(chosen)
            print("GREEDY block", i, "chose", len(chosen), "/", len(reps), "z", len(z), "/", consumed)
        else:
            z, cand = fit
            nrepl += len(used)
            # count actually-replaced occurrences
        buf[i:i+len(z)] = z
        buf[i+len(z):i+consumed] = b"\x00" * (consumed - len(z))
        buf[i-4:i] = len(cand).to_bytes(4, "big")
        nchanged += 1
    print("blocks changed:", nchanged, "reps:", nrepl, "greedy:", n_greedy, "giveup:", nfail)
    if mode == "--apply":
        open(BIN, "wb").write(buf)
        print("written", BIN)
        if os.path.isdir(CACHE):
            import shutil; shutil.rmtree(CACHE); print("cache cleared:", CACHE)
    else:
        print("dry-run only; use --apply")

if __name__ == "__main__":
    main()
