#!/usr/bin/env python3
"""Fold 辣味记巧 drafts into the 11th column of content/words/*.txt.

usage: python3 tools/merge_spicy.py FILE...   (each line of FILE: "word | 辣味记巧")
Existing spicy text is replaced. Unknown words are reported. Pipes inside the text are not allowed.
"""
import glob, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sp = {}
for f in sys.argv[1:]:
    for line in open(f, encoding="utf-8"):
        if "|" in line and not line.startswith("#"):
            w, _, t = line.partition("|")
            sp[w.strip()] = t.strip()
done = set()
for path in sorted(glob.glob(os.path.join(ROOT, "content", "words", "*.txt"))):
    out = []
    for line in open(path, encoding="utf-8").read().split("\n"):
        if line.strip() and not line.startswith("#"):
            f = [x.strip() for x in line.split("|")]
            if f[0] in sp:
                f = (f + [""] * (11 - len(f)))[:11]
                f[10] = sp[f[0]]
                done.add(f[0])
                line = " | ".join(f)
        out.append(line)
    open(path, "w", encoding="utf-8").write("\n".join(out))
missing = sorted(set(sp) - done)
print(f"merged {len(done)}; unknown {missing}")
