#!/usr/bin/env python3
"""Render RootMind 画面记忆 scene specs to PNG + WebP.

usage:
  python3 tools/pictures/render.py                      # every spec under specs/
  python3 tools/pictures/render.py specs/roots/spect.yaml --out /tmp/pics
  python3 tools/pictures/render.py --grid grid.jpg --cols 4 [specs...]
  python3 tools/pictures/render.py --check              # validate specs against rootmind-content.json

Output per spec: <out>/<kind>s/<id>.png (600x600) and <id>.webp (q tuned to stay <= 25 KB).
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import pathlib
import sys
import time

import yaml
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from ink import Canvas  # noqa: E402
from prims import REG  # noqa: E402

REPO = HERE.parent.parent
CONTENT = REPO / "RootMind" / "Resources" / "rootmind-content.json"
WEBP_MAX = 25 * 1024


def load_spec(path):
    spec = yaml.safe_load(pathlib.Path(path).read_text(encoding="utf-8"))
    spec.setdefault("kind", "root")
    spec.setdefault("file", spec["id"])
    spec.setdefault("seed", int(hashlib.md5(spec["file"].encode()).hexdigest()[:6], 16))
    return spec


def resolve(v, anchors):
    """Replace "@name.anchor" strings (published by earlier items) with points;
    "@p.hand_r+[dx,dy]" adds an offset."""
    if isinstance(v, str) and v.startswith("@"):
        key, _, off = v[1:].partition("+")
        if key not in anchors:
            raise SystemExit(f"unknown anchor {v}; have {sorted(anchors)}")
        x, y = anchors[key]
        if off:
            dx, dy = json.loads(off)
            x, y = x + dx, y + dy
        return [x, y]
    if isinstance(v, list):
        return [resolve(q, anchors) for q in v]
    if isinstance(v, dict):
        return {k: resolve(q, anchors) for k, q in v.items()}
    return v


def render_spec(spec, size=600):
    cv = Canvas(seed=spec["seed"])
    for i, it in enumerate(spec["items"]):
        it = resolve(it, cv.anchors)
        t = it["type"]
        if t not in REG:
            raise SystemExit(f"{spec['id']}: unknown primitive '{t}' (item {i})")
        REG[t](cv, it)
    return cv.render(size)


def save_webp(img, path, limit=WEBP_MAX):
    for q in (82, 76, 70, 64, 58, 50, 42):
        buf = io.BytesIO()
        img.save(buf, "WEBP", quality=q, method=6)
        if buf.tell() <= limit:
            break
    pathlib.Path(path).write_bytes(buf.getvalue())
    return buf.tell(), q


def check(specs):
    data = json.loads(CONTENT.read_text(encoding="utf-8"))
    roots = {}
    for r in data["roots"]:
        roots.setdefault(r["id"], []).append(r)
    seen = set()
    words = {w["id"]: w for w in data["words"] + data["looseWords"]}
    bad = 0
    nw = 0
    for p in specs:
        s = load_spec(p)
        if s["kind"] == "root":
            rs = roots.get(s["id"])
            if not rs:
                print(f"✗ {p}: root '{s['id']}' not in content"); bad += 1; continue
            if len(rs) > 1 and "sense" not in s:
                print(f"✗ {p}: root id '{s['id']}' is duplicated in content; spec needs sense/file"); bad += 1
            r = rs[s.get("sense", 0)]
            seen.add((s["id"], s.get("sense", 0)))
            if pathlib.Path(p).stem != s["file"]:
                print(f"✗ {p}: file name ≠ '{s['file']}'"); bad += 1
            if s.get("meaning") and s["meaning"] != r["meaning"]:
                print(f"✗ {p}: meaning '{s['meaning']}' ≠ content '{r['meaning']}'"); bad += 1
        else:
            w = words.get(s["id"])
            if not w:
                print(f"✗ {p}: word '{s['id']}' not in content"); bad += 1; continue
            nw += 1
            if pathlib.Path(p).stem != s["id"]:
                print(f"✗ {p}: file name ≠ word id '{s['id']}'"); bad += 1
            ch = (s.get("chain") or "").strip()
            if not ch:
                print(f"✗ {p}: hard word needs a text chain"); bad += 1
            else:
                if "→" not in ch:
                    print(f"✗ {p}: chain needs at least one '→' step"); bad += 1
                n_cjk = len(re.findall(r"[\u4e00-\u9fff]", ch))
                if n_cjk > 30:
                    print(f"✗ {p}: chain has {n_cjk} Chinese chars (> 30)"); bad += 1
            if (s.get("root") or "") != (w.get("rootId") or ""):
                print(f"✗ {p}: root '{s.get('root')}' ≠ content rootId '{w.get('rootId')}'"); bad += 1
            if not s.get("idea"):
                print(f"✗ {p}: word needs an idea"); bad += 1
        for it in s["items"]:
            if it["type"] not in REG:
                print(f"✗ {p}: unknown primitive {it['type']}"); bad += 1
    nroot = len(specs) - nw
    missing = [] if not nroot else [f"{rid}#{i}" if len(rs) > 1 else rid for rid, rs in roots.items() for i in range(len(rs)) if (rid, i) not in seen]
    print(f"{len(specs)} specs checked ({nw} words), {bad} problems; roots without a picture: {len(missing)}")
    if missing and len(missing) <= 40:
        print("  missing:", " ".join(missing))
    return bad


def grid(images, cols, path, cell=300, pad=10):
    rows = (len(images) + cols - 1) // cols
    W = cols * cell + (cols + 1) * pad
    H = rows * cell + (rows + 1) * pad
    sheet = Image.new("RGB", (W, H), (226, 220, 208))
    for i, im in enumerate(images):
        r, c = divmod(i, cols)
        sheet.paste(im.resize((cell, cell), Image.LANCZOS), (pad + c * (cell + pad), pad + r * (cell + pad)))
    sheet.save(path, quality=90)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("specs", nargs="*")
    ap.add_argument("--out", default=str(REPO / "build" / "pictures"))
    ap.add_argument("--grid")
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    specs = a.specs or sorted(str(p) for p in (HERE / "specs").rglob("*.yaml"))
    specs = [str(HERE / "specs" / p) if not pathlib.Path(p).exists() and (HERE / "specs" / p).exists() else p for p in specs]
    if a.check:
        sys.exit(1 if check(specs) else 0)
    out = pathlib.Path(a.out)
    imgs = []
    for p in specs:
        s = load_spec(p)
        t0 = time.time()
        img = render_spec(s)
        d = out / (s["kind"] + "s")
        d.mkdir(parents=True, exist_ok=True)
        img.save(d / f"{s['file']}.png", optimize=True)
        n, q = save_webp(img, d / f"{s['file']}.webp")
        print(f"{s['kind']:5} {s['file']:12} webp {n/1024:5.1f} KB (q{q})  {time.time()-t0:4.1f}s")
        imgs.append(img)
    if a.grid:
        grid(imgs, a.cols, a.grid)
        print("grid ->", a.grid)


if __name__ == "__main__":
    main()
