#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Topaz Video 1.8.0 UI 汉化 — 明文 QML 块 (等长替换)
运行时两套资源都生效: [len][明文 qml] 和 zlib 压缩 qml 块。
压缩块已由 topaz_ui_localize.py 处理; 这里处理明文块: 引号内英文 -> 中文,
必须保持字节长度不变 (块内文本总长 = 长度字段)。
凑不满时用空格填充; 中文装不下时跳过。
"""
import json, re, sys, os

APP = os.environ.get("TOPAZ_APP") or "/Applications/Topaz Video.app"
BIN = os.path.join(APP, "Contents/MacOS/Topaz Video")
TR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "topaz_ui_tr.json")))
SHORT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "topaz_ui_short.json")))

CACHE = os.path.expanduser("~/Library/Caches/Topaz Labs LLC/Topaz Video/qmlcache")


def find_plain_blocks(data):
    blocks = []
    i = 0
    while True:
        j = data.find(b"import ", i)
        if j < 0:
            break
        if j >= 4:
            L = int.from_bytes(data[j - 4:j], "big")
            if 200 < L < 300000 and j + L <= len(data):
                blocks.append((j, L))
                i = j + L
                continue
        i = j + 1
    return blocks


def fit_zh(zh, nbytes):
    """把中文塞进 nbytes 字节: 若正好或不足, 用空格补; 若超出, 返回 None"""
    b = zh.encode("utf-8")
    if len(b) > nbytes:
        return None
    return b + b" " * (nbytes - len(b))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--dry-run"
    data = open(BIN, "rb").read()
    buf = bytearray(data)
    blocks = find_plain_blocks(data)
    print("plain blocks:", len(blocks))
    nrep = 0
    nskip = 0
    for j, L in blocks:
        seg = data[j:j + L]
        new = bytearray(seg)
        # quoted strings only
        for m in re.finditer(rb'"((?:[^"\\]|\\.)*)"', seg):
            raw = m.group(1)
            try:
                s = raw.decode("utf-8")
            except UnicodeDecodeError:
                continue
            un = s.replace('\\"', '"').replace("\\\\", "\\")
            if un not in TR or TR[un] == un:
                continue
            # 先试主译(完整), 装不下再试紧凑短译
            repl = fit_zh(TR[un].replace("\\", "\\\\").replace('"', '\\"'), len(raw))
            if repl is None:
                zh = SHORT.get(un)
                if zh:
                    repl = fit_zh(zh.replace("\\", "\\\\").replace('"', '\\"'), len(raw))
            if repl is None:
                nskip += 1
                continue
            new[m.start(1):m.end(1)] = repl
            nrep += 1
        if new != seg:
            buf[j:j + L] = new
    print("replacements:", nrep, "skipped(didn't fit):", nskip)
    if mode == "--apply":
        open(BIN, "wb").write(buf)
        print("written")
        if os.path.isdir(CACHE):
            import shutil
            shutil.rmtree(CACHE)
            print("cache cleared")
    else:
        print("dry-run")


if __name__ == "__main__":
    main()
