#!/usr/bin/env python3
"""Offline mirror of RootCore.ContentValidator plus content-quality checks (run after build_content.py).

usage: python3 tools/check_content.py [RootMind/Resources/rootmind-content.json]
Exit 1 on any problem. Checks: schema, duplicates (words + looseWords), roots/wordIds sync, morphemes spell the word,
every root word has a root morpheme, prefix/suffix present in the affix list, meanings non-empty, example contains the
word, IPA present, tiers valid, no-root words have no morphemes, paragraph targets exist and length 60–120 words,
paragraph word ids known, root families ≥ 5 words.
"""
import json, re, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "RootMind", "Resources", "rootmind-content.json")
c = json.load(open(path, encoding="utf-8"))
p = []
if c["schema"] != "oioi-rootmind/content":
    p.append("schema")
loose = c.get("looseWords", [])
ids = set()
for w in c["words"] + loose:
    if w["id"] in ids:
        p.append(f"duplicate word {w['id']}")
    ids.add(w["id"])
rootIds = {r["id"] for r in c["roots"]}
tiers = {t["level"] for t in c["tiers"]}
affixKeys = {f"{a['kind']}:{a['text']}" for a in c["affixes"]}
for w in c["words"]:
    if w["rootId"] not in rootIds: p.append(f"{w['id']}: unknown root {w['rootId']}")
    if "".join(m["text"] for m in w["morphemes"]) != w["word"]: p.append(f"{w['id']}: morphemes do not spell the word")
    if not any(m["kind"] == "root" for m in w["morphemes"]): p.append(f"{w['id']}: no root morpheme")
    for m in w["morphemes"]:
        if m["kind"] != "link" and not (m["meaning"] or ""): p.append(f"{w['id']}: '{m['text']}' has no meaning")
        if m["kind"] in ("prefix", "suffix") and f"{m['kind']}:{m['text']}" not in affixKeys:
            p.append(f"{w['id']}: affix {m['text']} not in the affix list")
for w in c["words"] + loose:
    if w["word"].lower() not in w["example"]["en"].lower(): p.append(f"{w['id']}: example lacks the word")
    if not (w["example"]["zh"] and w["meaning"] and w["mnemonic"]["text"]): p.append(f"{w['id']}: empty field")
    if not (w["ipaUS"] and w["ipaUK"]): p.append(f"{w['id']}: missing IPA")
    if w["tier"] not in tiers: p.append(f"{w['id']}: tier {w['tier']}")
for w in c["words"] + loose:
    sp = w.get("spicyMnemonic")
    if sp is not None and (not isinstance(sp, str) or not sp.strip()): p.append(f"{w['id']}: empty spicyMnemonic")
for w in loose:
    if w["morphemes"] or w["rootId"]: p.append(f"{w['id']}: no-root word carries morphemes/root")
for r in c["roots"]:
    actual = [w["id"] for w in c["words"] if w["rootId"] == r["id"]]
    if actual != r["wordIds"]: p.append(f"root {r['id']}: wordIds out of sync")
    if len(actual) < 5: p.append(f"root {r['id']}: only {len(actual)} words")
for para in c["paragraphs"]:
    for wid in para["targetWordIds"]:
        if wid not in ids: p.append(f"paragraph {para['id']}: unknown word {wid}")
    n = len(re.findall(r"[A-Za-z']+", para["text"]))
    if not 60 <= n <= 120: p.append(f"paragraph {para['id']}: {n} words")
for x in p: print("check_content:", x)
tc = {t: sum(1 for w in c['words'] + loose if w['tier'] == t) for t in sorted(tiers)}
print(f"check_content: {len(c['words'])} root words + {len(loose)} no-root = {len(ids)}; roots {len(c['roots'])}; "
      f"prefixes {sum(a['kind']=='prefix' for a in c['affixes'])}; suffixes {sum(a['kind']=='suffix' for a in c['affixes'])}; "
      f"paragraphs {len(c['paragraphs'])}; spicy {sum(1 for w in c['words'] + loose if w.get('spicyMnemonic'))}; tiers {tc}; problems {len(p)}")
sys.exit(1 if p else 0)
