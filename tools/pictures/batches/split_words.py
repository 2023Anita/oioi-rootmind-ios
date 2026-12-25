#!/usr/bin/env python3
"""Split a multi-document word batch (batches/words-batchNN.yaml) into
specs/words/<id>.yaml; `root` is filled from rootmind-content.json (blank for
rootless words).  Each doc needs id, chain, idea, items.
usage: split_words.py batches/words-batchNN.yaml"""
import json, pathlib, sys, yaml
HERE = pathlib.Path(__file__).resolve().parent.parent
CONTENT = HERE.parent.parent / "RootMind/Resources/rootmind-content.json"
d = json.loads(CONTENT.read_text())
words = {w["id"]: w for w in d["words"] + d["looseWords"]}
out = HERE / "specs" / "words"
out.mkdir(parents=True, exist_ok=True)
written = []
for doc in yaml.safe_load_all(open(sys.argv[1], encoding="utf-8")):
    if not doc:
        continue
    w = words.get(doc["id"])
    if w is None:
        sys.exit(f"word '{doc['id']}' not in content")
    lines = [f"id: {doc['id']}", "kind: word"]
    if w["rootId"]:
        lines.append(f"root: {w['rootId']}")
    lines.append(f"chain: {doc['chain']}")
    lines.append(f"idea: {doc['idea']}")
    if "seed" in doc:
        lines.append(f"seed: {doc['seed']}")
    lines.append("items:")
    for it in doc["items"]:
        lines.append("  - " + yaml.safe_dump(it, default_flow_style=True, allow_unicode=True, width=10000, sort_keys=False).strip())
    (out / f"{doc['id']}.yaml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    written.append(str(out / f"{doc['id']}.yaml"))
print(" ".join(written))
