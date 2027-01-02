#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Topaz Video 1.8.0 界面文案中文化（仅 JSON 展示字段）
用法:
  python3 topaz_localize.py --dry-run   # 只报告将改动的字段
  python3 topaz_localize.py --apply     # 应用翻译（写回 JSON）
  python3 topaz_localize.py --restore   # 从 backup_topaz_180 还原
"""
import json, os, sys, glob, shutil

APP = os.environ.get("TOPAZ_APP") or "/Applications/Topaz Video.app"
BK  = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backup_topaz_180")
MAP_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "topaz_zh_CN_map.json")

M = json.load(open(MAP_PATH, encoding="utf-8"))

def _t(sec, v):
    """查表; 若译文==原文或不在表内则返回 None (不改)"""
    if not isinstance(v, str) or not v:
        return None
    out = M.get(sec, {}).get(v)
    if out is None or out == v:
        return None
    return out

def transform(model_json):
    """就地修改一个 dict, 返回 (changed_list)"""
    changed = []
    # displayName
    nv = _t("model_display_name", model_json.get("displayName"))
    if nv: changed.append(("displayName", model_json["displayName"], nv)); model_json["displayName"] = nv
    g = model_json.get("gui")
    if isinstance(g, dict):
        nv = _t("model_gui_name", g.get("name"))
        if nv: changed.append(("gui.name", g["name"], nv)); g["name"] = nv
        nv = _t("model_desc", g.get("desc"))
        if nv: changed.append(("gui.desc", g["desc"], nv)); g["desc"] = nv
        gp = g.get("parameters")
        if isinstance(gp, dict):
            for k, v in gp.items():
                if not isinstance(v, dict): continue
                nv = _t("param_name", v.get("name"))
                if nv: changed.append((f"gui.parameters[{k}].name", v["name"], nv)); v["name"] = nv
                nv = _t("param_desc", v.get("description"))
                if nv: changed.append((f"gui.parameters[{k}].description", v["description"], nv)); v["description"] = nv
    for key in ("parameters", "extraParameters"):
        ps = model_json.get(key)
        if isinstance(ps, list):
            for i, p in enumerate(ps):
                if not isinstance(p, dict): continue
                nv = _t("param_name", p.get("guiName"))
                if nv: changed.append((f"{key}[{i}].guiName", p["guiName"], nv)); p["guiName"] = nv
                # extraParameters[].name: 同 guiName, 但可能被用作识别键 -> 只改 guiName 已够? 见下
    # plugin.displayName
    pl = model_json.get("plugin")
    if isinstance(pl, dict):
        nv = _t("model_gui_name", pl.get("displayName"))
        if nv: changed.append(("plugin.displayName", pl["displayName"], nv)); pl["displayName"] = nv
    return changed

def transform_preset(d):
    changed = []
    nv = _t("preset_name", d.get("name"))
    if nv: changed.append(("name", d["name"], nv)); d["name"] = nv
    nv = _t("preset_description", d.get("description"))
    if nv: changed.append(("description", d["description"], nv)); d["description"] = nv
    return changed

def load_raw(path):
    raw = open(path, "rb").read()
    data = json.loads(raw)
    return raw, data

def roundtrip_matches(raw, obj):
    """该文件的原始格式是否与 indent=4 dump 完全一致(忽略尾部换行)"""
    out = json.dumps(obj, ensure_ascii=False, indent=4).encode()
    return out.rstrip(b"\n") == raw.rstrip(b"\n")

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--dry-run"
    if mode == "--restore":
        print("使用 backup: bash %s/restore.sh --no-codesign" % BK); return
    all_changes = []
    skipped_format = []
    files = sorted(glob.glob(os.path.join(APP, "Contents/Resources/presets/*.json"))) + \
            sorted(glob.glob(os.path.join(APP, "Contents/Resources/models/*.json")))
    for f in files:
        raw, data = load_raw(f)
        # 先用原始数据验证该文件能被 indent=4 精确往返（避免改坏未知格式）
        if not roundtrip_matches(raw, data):
            skipped_format.append(f)
            print("SKIP (format not indent=4 round-trip):", f)
            continue
        if "/presets/" in f:
            ch = transform_preset(data)
        elif isinstance(data, dict):
            ch = transform(data)
        else:
            continue
        if not ch: continue
        # 引号/编码完整性: 重新 dump 后必须 JSON 可解析
        newraw = json.dumps(data, ensure_ascii=False, indent=4).encode()
        assert json.loads(newraw) is not None
        all_changes.append((f, ch))
        print("%s: %d 处" % (os.path.basename(f), len(ch)))
        for field, old, new in ch:
            print("    %s | %r -> %r" % (field, old[:60], new[:60]))
        if mode == "--apply":
            open(f, "wb").write(newraw)
    print("\n--- %s: %d 文件, %d 处; 跳过 %d ---" % (mode, len(all_changes), sum(len(c) for _, c in all_changes), len(skipped_format)))
    if mode == "--dry-run":
        print("dry-run 未写入. 用 --apply 应用")

if __name__ == "__main__":
    main()
