#!/usr/bin/env python3
"""Split a multi-document YAML batch file into specs/roots/<id>.yaml, filling
kind/meaning/gloss from rootmind-content.json (so the meaning check is exact).
A doc may set `file:` to override the file name (e.g. pot-power) and `content_id:`
for the root id it depicts.  usage: split.py batches/batchNN.yaml"""
import json, pathlib, sys, yaml
HERE = pathlib.Path(__file__).resolve().parent.parent
CONTENT = HERE.parent.parent / "RootMind/Resources/rootmind-content.json"
roots = json.loads(CONTENT.read_text())["roots"]
out = HERE / "specs" / "roots"
written = []
for doc in yaml.safe_load_all(open(sys.argv[1], encoding="utf-8")):
    if not doc:
        continue
    fname = doc.pop("file", doc["id"])
    sense = doc.pop("sense", None)  # index among duplicate ids
    cands = [r for r in roots if r["id"] == doc["id"]]
    r = cands[sense or 0]
    lines = [f"id: {doc['id']}", "kind: root", f"meaning: {r['meaning']}", f"gloss: {r['gloss']}"]
    if fname != doc["id"]:
        lines.append(f"file: {fname}")
        lines.append(f"sense: {sense or 0}")
    lines.append(f"idea: {doc['idea']}")
    if "seed" in doc:
        lines.append(f"seed: {doc['seed']}")
    lines.append("items:")
    for it in doc["items"]:
        lines.append("  - " + yaml.safe_dump(it, default_flow_style=True, allow_unicode=True, width=10000, sort_keys=False).strip())
    (out / f"{fname}.yaml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    written.append(str(out / f"{fname}.yaml"))
print(" ".join(written))
