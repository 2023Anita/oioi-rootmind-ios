#!/usr/bin/env python3
"""Validate content/confusables/*.txt (易混词辨析) and emit build/confusables.json.

usage: python3 tools/build_confusables.py [--out build/confusables.json] [--app] [--quiet]
       --app also writes the compact copy the app bundles: RootMind/Resources/rootmind-confusables.json
       (no "file" field, no indentation; CI rebuilds it and compares byte for byte, then runs tools/check_confusables.py).

Line format (one group per line; blank lines and lines starting with # are ignored):

    w1,w2[,w3[,w4]] | 一句话口诀 | w1=区分点 ; w2=区分点 ... [| w1: English example ; w2: English example]

- 2–4 words per group. A word not in the word bank (content/words/*.txt) must be marked with a trailing '*'
  (an outside partner, e.g. `stationery*`); every group needs at least one bank word.
- Every listed word needs exactly one 区分点; the optional 4th field holds short English examples (≤12 words each).
- Lengths: 口诀 ≤30, 区分点 ≤25, counted as CJK/full-width characters + ceil(other non-space chars / 2)
  (so "ad- 向" ≈ 3). Errors also for duplicate groups (same word set) and for a word repeated inside one group.
- Group id = sorted words joined by '_' (stable across reordering). JSON: {"groups": [...], "wordToGroups": {wordId: [groupId]}}
  wordId = the bank headword (same as rootmind-content.json word ids); outside partners are listed in the group
  with "inBank": false and are not keys of wordToGroups.
Exit 1 on any error. Shown on the study card back (「易混词」) since 1.0.1 (8).
"""
import glob, json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
args = sys.argv[1:]
out = os.path.join(ROOT, "build", "confusables.json")
if "--out" in args:
    out = args[args.index("--out") + 1]
quiet = "--quiet" in args
app_out = os.path.join(ROOT, "RootMind", "Resources", "rootmind-confusables.json") if "--app" in args else None


def load_bank():
    bank = {}
    for path in sorted(glob.glob(os.path.join(ROOT, "content", "words", "*.txt"))):
        for raw in open(path, encoding="utf-8"):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            c = [x.strip() for x in line.split("|")]
            bank[c[0]] = {"pos": c[1], "meaning": c[2]}
    return bank


def zlen(s):
    cjk = sum(1 for ch in s if ord(ch) >= 0x2E80)
    other = sum(1 for ch in s if ord(ch) < 0x2E80 and not ch.isspace())
    return cjk + math.ceil(other / 2)


bank = load_bank()
errors, groups, seen = [], [], {}
files = sorted(glob.glob(os.path.join(ROOT, "content", "confusables", "*.txt")))
for path in files:
    fname = os.path.basename(path)
    for n, raw in enumerate(open(path, encoding="utf-8"), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        where = f"{fname}:{n}"
        parts = [p.strip() for p in line.split("|")]
        if len(parts) not in (3, 4):
            errors.append(f"{where}: want 3 or 4 '|' fields, got {len(parts)}")
            continue
        raw_words = [w.strip() for w in parts[0].split(",") if w.strip()]
        words = []
        for w in raw_words:
            ext = w.endswith("*")
            ww = w.rstrip("*")
            if ext and ww in bank:
                errors.append(f"{where}: '{ww}' is in the bank but marked external")
            if not ext and ww not in bank:
                errors.append(f"{where}: '{ww}' not in the bank (mark an outside partner with '*')")
            words.append((ww, ww in bank))
        names = [w for w, _ in words]
        if not 2 <= len(names) <= 4:
            errors.append(f"{where}: {len(names)} words (want 2–4)")
        if len(set(names)) != len(names):
            errors.append(f"{where}: repeated word")
        if not any(b for _, b in words):
            errors.append(f"{where}: no bank word")
        motto = parts[1]
        if not motto:
            errors.append(f"{where}: empty 口诀")
        elif zlen(motto) > 30:
            errors.append(f"{where}: 口诀 too long ({zlen(motto)}>30): {motto}")
        notes = {}
        for item in parts[2].split(";"):
            item = item.strip()
            if not item:
                continue
            k, sep, v = item.partition("=")
            k, v = k.strip(), v.strip()
            if not sep or not v:
                errors.append(f"{where}: bad 区分点 item '{item}'")
                continue
            if k in notes:
                errors.append(f"{where}: two 区分点 for {k}")
            notes[k] = v
            if zlen(v) > 25:
                errors.append(f"{where}: 区分点 of {k} too long ({zlen(v)}>25): {v}")
        if set(notes) != set(names):
            errors.append(f"{where}: 区分点 words {sorted(notes)} != group {sorted(names)}")
        examples = {}
        if len(parts) == 4 and parts[3]:
            for item in parts[3].split(";"):
                k, sep, v = item.strip().partition(":")
                k, v = k.strip(), v.strip()
                if not sep or k not in names:
                    errors.append(f"{where}: bad example item '{item.strip()}'")
                    continue
                if len(v.split()) > 12:
                    errors.append(f"{where}: example for {k} has {len(v.split())} words (>12)")
                examples[k] = v
        gid = "_".join(sorted(names))
        if gid in seen:
            errors.append(f"{where}: duplicate group {gid} (first at {seen[gid]})")
            continue
        seen[gid] = where
        groups.append({
            "id": gid,
            "file": fname,
            "mnemonic": motto,
            "words": [{"word": w, "inBank": b, "note": notes.get(w, ""),
                       **({"example": examples[w]} if w in examples else {})} for w, b in words],
        })

word_to = {}
for g in groups:
    for w in g["words"]:
        if w["inBank"]:
            word_to.setdefault(w["word"], []).append(g["id"])

# subset warnings (a group fully contained in another) — informational
warn = []
sets = [(g["id"], {w["word"] for w in g["words"]}) for g in groups]
for a, sa in sets:
    for b, sb in sets:
        if a != b and sa < sb:
            warn.append(f"note: {a} ⊂ {b}")

if errors:
    print("\n".join(errors[:200]))
    print(f"{len(errors)} error(s)")
    sys.exit(1)
os.makedirs(os.path.dirname(out), exist_ok=True)
json.dump({"schema": "oioi-rootmind/confusables", "version": 1, "groups": groups, "wordToGroups": word_to},
          open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if app_out:
    slim = [{"id": g["id"], "mnemonic": g["mnemonic"], "words": g["words"]} for g in groups]
    with open(app_out, "w", encoding="utf-8") as fh:
        json.dump({"schema": "oioi-rootmind/confusables", "version": 1, "groups": slim, "wordToGroups": word_to},
                  fh, ensure_ascii=False, separators=(",", ":"), sort_keys=False)
        fh.write("\n")
ext = sum(1 for g in groups for w in g["words"] if not w["inBank"])
if not quiet:
    for w in warn[:50]:
        print(w)
print(f"ok: {len(groups)} groups in {len(files)} files, {len(word_to)} bank words covered, {ext} outside partners → {os.path.relpath(out, ROOT)}")
