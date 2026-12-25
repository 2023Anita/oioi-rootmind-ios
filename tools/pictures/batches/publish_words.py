#!/usr/bin/env python3
"""Copy rendered word pictures into RootMind/Resources/Pictures/words/ and rebuild
words-manifest.json from every specs/words/*.yaml that has a picture.
usage: publish_words.py /tmp/wNN/words   (dir holding <id>.webp from run_words.sh)"""
import json, pathlib, shutil, sys, yaml
HERE = pathlib.Path(__file__).resolve().parent.parent
REPO = HERE.parent.parent
RES = REPO / "RootMind/Resources/Pictures"
dst = RES / "words"; dst.mkdir(parents=True, exist_ok=True)
for src in sys.argv[1:]:
    for f in pathlib.Path(src).glob("*.webp"):
        shutil.copy(f, dst / f.name)
d = json.loads((REPO / "RootMind/Resources/rootmind-content.json").read_text())
order = [w["id"] for w in d["words"] + d["looseWords"]]
words = {w["id"]: w for w in d["words"] + d["looseWords"]}
specs = {p.stem: yaml.safe_load(p.read_text()) for p in (HERE / "specs/words").glob("*.yaml")}
entries = []
for wid in order:
    s = specs.get(wid)
    if s and (dst / f"{wid}.webp").exists():
        e = {"id": wid, "file": f"words/{wid}.webp", "chain": s["chain"], "idea": s["idea"]}
        if words[wid]["rootId"]:
            e["root"] = words[wid]["rootId"]
        entries.append(e)
orphans = sorted(p.stem for p in dst.glob("*.webp") if p.stem not in specs)
man = {"version": 1, "kind": "word-pictures", "size": [600, 600], "count": len(entries),
       "note": "One hand-drawn picture per hard word, in rootmind-content.json order. chain = one-line 画面链 (本义画面 → 中间一步 → 今义, or 场景 → 含义 for rootless words) shown under the picture.",
       "words": entries}
(RES / "words-manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
tot = sum(p.stat().st_size for p in dst.glob("*.webp"))
mx = max((p.stat().st_size for p in dst.glob("*.webp")), default=0)
print(f"{len(entries)} words in manifest; {tot/1024/1024:.2f} MB total, max {mx/1024:.1f} KB; orphans: {orphans}")
