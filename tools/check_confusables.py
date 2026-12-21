#!/usr/bin/env python3
"""Offline mirror of RootCore.ConfusableValidator: the bundled confusables JSON against the bundled word bank.

usage: python3 tools/check_confusables.py [RootMind/Resources/rootmind-confusables.json] [RootMind/Resources/rootmind-content.json]
Checks: schema; group ids unique and = sorted words joined by '_'; 2–4 distinct words per group; ≥1 bank word;
inBank matches the word bank (bank words are word ids, outside partners are not); every word has a 区分点; mnemonic
non-empty; wordToGroups keys are bank words and list exactly the groups each bank word appears in. Exit 1 on any problem.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
a = sys.argv[1:]
cpath = a[0] if a else os.path.join(ROOT, "RootMind", "Resources", "rootmind-confusables.json")
wpath = a[1] if len(a) > 1 else os.path.join(ROOT, "RootMind", "Resources", "rootmind-content.json")
f = json.load(open(cpath, encoding="utf-8"))
c = json.load(open(wpath, encoding="utf-8"))
ids = {w["id"] for w in c["words"] + c.get("looseWords", [])}
p = []
if f.get("schema") != "oioi-rootmind/confusables":
    p.append("schema")
seen, expect = set(), {}
for g in f["groups"]:
    names = [w["word"] for w in g["words"]]
    if g["id"] in seen: p.append(f"duplicate group {g['id']}")
    seen.add(g["id"])
    if g["id"] != "_".join(sorted(names)): p.append(f"{g['id']}: id != sorted words")
    if not 2 <= len(names) <= 4 or len(set(names)) != len(names): p.append(f"{g['id']}: bad word list")
    if not g["mnemonic"].strip(): p.append(f"{g['id']}: empty mnemonic")
    if not any(w["inBank"] for w in g["words"]): p.append(f"{g['id']}: no bank word")
    for w in g["words"]:
        if w["inBank"] != (w["word"] in ids): p.append(f"{g['id']}: {w['word']} inBank={w['inBank']} disagrees with the bank")
        if not w["note"].strip(): p.append(f"{g['id']}: {w['word']} has no 区分点")
        if w["inBank"]: expect.setdefault(w["word"], []).append(g["id"])
w2g = f["wordToGroups"]
for k in w2g:
    if k not in ids: p.append(f"wordToGroups: {k} not in the bank")
if {k: sorted(v) for k, v in w2g.items()} != {k: sorted(v) for k, v in expect.items()}:
    p.append("wordToGroups out of sync with groups")
for x in p[:100]: print("check_confusables:", x)
ext = sum(1 for g in f["groups"] for w in g["words"] if not w["inBank"])
print(f"check_confusables: {len(f['groups'])} groups, {len(w2g)} bank words covered of {len(ids)}, {ext} outside partners; problems {len(p)}")
sys.exit(1 if p else 0)
