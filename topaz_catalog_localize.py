#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CloudModelCatalog.qml 云端目录文案汉化补丁"""
import json, re, sys, os

APP = os.environ.get("TOPAZ_APP") or "/Applications/Topaz Video.app"
BIN = os.path.join(APP, "Contents/MacOS/Topaz Video")
CACHE = os.path.expanduser("~/Library/Caches/Topaz Labs LLC/Topaz Video/qmlcache")

TR = json.loads(r'''{"Creative upscaling": "创意放大", "Generative upscaling that adds new detail, guided by creativity, sharpness and an optional prompt.": "生成式放大：增添新细节，由创造力、锐度和可选提示词引导。", "Best realism": "最佳真实感", "Newest Precise model for GenAI & archival, with improved faces, textures, motion blur and depth of field.": "最新 Precise 模型，用于 GenAI 与档案修复，改进人脸、纹理、运动模糊和景深。", "2nd-gen model with adjustable sharpness, delivers best realism especially for faces & skin texture.": "第二代模型，可调锐度，对人脸和皮肤纹理效果最佳。", "Nearly the performance of Starlight 2.6, but 4 times faster.": "性能接近 Starlight 2.6，快 4 倍。", "Fast realism": "快速真实", "Fast quality": "快速优质", "Delivers faster renders with more realistic look and sharper details.": "渲染更快，更真实、细节更锐利。", "For most videos": "适合大多数视频", "For all-purpose enhancement, sharpening, and cleanup.": "通用增强、锐化与清理。", "Creatively reimagines & enhances details (2nd-gen)": "创意重构并增强细节(二代)", "Creativity": "创造力", "How strongly the model enhances detail": "模型增强细节的强度", "How much to sharpen the generated detail.": "锐化生成细节的程度。", "Prompt": "提示词", "Describe the footage to steer the detail the model generates.": "描述素材以引导模型生成的细节。", "Sharpness": "锐度", "How sharp the enhanced detail is rendered.": "增强细节的渲染锐度。", "Speed Boost": "速度提升", "Renders on the model's faster path, so clips finish sooner. Costs additional credits.": "走更快的渲染路径，片段更快完成。消耗额外点数。", "Banding Reduction": "色带减少", "Compression Removal": "压缩伪影去除", "Noise Removal": "噪点去除", "Highlight Range": "高光范围", "Shadow Range": "阴影范围", "Convert 8-bit footage to 10-bit or 16-bit.": "8 位素材转 10/16 位。", "Convert SDR footage to HDR.": "将 SDR 素材转换为 HDR。", "Expands the brightest values outside the SDR range.": "将最亮值扩展到 SDR 范围外。", "Expands the darkest values outside the SDR range.": "将最暗值扩展到 SDR 范围外。", "The amount of banding to remove.": "要移除的色带量。", "The amount of compression artifacts to remove.": "要移除的压缩伪影量。", "The amount of noise and grain to remove.": "要移除的噪点和颗粒量。"}''')

def find_catalog_blocks(data):
    out = []
    i = 0
    while True:
        j = data.find(b"import QtQuick", i)
        if j < 0: break
        if j >= 4:
            L = int.from_bytes(data[j - 4:j], "big")
            if 2000 < L < 20000 and j + L <= len(data):
                seg = data[j:j + L]
                # 未打补丁: 开头注释里带文件名; 已打补丁: 块内含 _zh() 函数(可重复运行)
                if b"CloudModelCatalog.qml" in seg[:300] or b"function _zh(" in seg:
                    out.append((j, L)); i = j + L; continue
        i = j + 1
    return out

def make_patched(content):
    if "function _zh(" in content:
        return content  # 已经打过补丁, 保持原样(幂等)
    js = json.dumps(TR, ensure_ascii=False, separators=(",", ":"))
    c = re.sub(r"/\*\*.*?\*/", "", content, flags=re.S, count=1)
    c = "\n".join(ln for ln in c.split("\n") if not ln.strip().startswith("//"))
    c = re.sub(r"(?m)^[ \t]+", "", c)
    c = re.sub(r"\n+", "\n", c)
    insert = ("function _zh(c){var t=" + js + ",K=['subtitle','description'],L=['label','description'];"
              "for(const f of c.families||[])for(const k of K)if(t[f[k]])f[k]=t[f[k]];"
              "for(const m of c.models||[]){for(const k of K)if(t[m[k]])m[k]=t[m[k]];"
              "for(const x of m.controls||[])for(const k of L)if(t[x[k]])x[k]=t[x[k]];}"
              "return c;}\n")
    k = c.rfind("\n}")
    c = c[:k] + "\n" + insert + c[k:]
    old = "_top._catalog = Object.assign({}, _top._emptyCatalog, parsed)"
    new = "_top._catalog = _top._zh(Object.assign({}, _top._emptyCatalog, parsed))"
    assert old in c, "没找到 catalog 赋值语句, App 版本可能不是 1.8.0"
    return c.replace(old, new)

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--dry-run"
    data = open(BIN, "rb").read()
    blocks = find_catalog_blocks(data)
    print("catalog blocks:", [(hex(j), L) for j, L in blocks])
    buf = bytearray(data)
    n_patched = 0
    for j, L in blocks:
        content = data[j:j + L].decode("utf-8")
        patched = make_patched(content)
        if patched == content:
            print("  block", hex(j), "已打过补丁, 跳过")
            continue
        b = patched.encode("utf-8")
        print("patched bytes:", len(b), "budget:", L, "headroom:", L - len(b))
        assert len(b) <= L, "patched too large!"
        buf[j:j + L] = b + b" " * (L - len(b))
        n_patched += 1
    print("catalog blocks patched:", n_patched)
    if mode == "--apply" and n_patched:
        open(BIN, "wb").write(buf)
        print("written")
        if os.path.isdir(CACHE):
            import shutil
            shutil.rmtree(CACHE)
            print("cache cleared")
    elif mode != "--apply":
        print("dry-run")

if __name__ == "__main__":
    main()
