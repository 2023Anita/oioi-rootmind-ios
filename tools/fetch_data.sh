#!/bin/sh
# Downloads the open data used by tools/build_content.py into ${1:-build/data} (not committed).
set -e
D=${1:-build/data}; mkdir -p "$D"
curl -fsSL -o "$D/cmudict.dict" https://raw.githubusercontent.com/cmusphinx/cmudict/master/cmudict.dict
curl -fsSL -o "$D/britfone.csv" https://raw.githubusercontent.com/JoseLlarena/Britfone/master/britfone.main.3.0.1.csv
curl -fsSL -o "$D/ecdict.csv" https://raw.githubusercontent.com/skywind3000/ECDICT/master/ecdict.csv
python3 - "$D" <<'PY'
import csv, re, sys, os
d = sys.argv[1]
with open(os.path.join(d, "ecdict.csv"), encoding="utf-8") as f, open(os.path.join(d, "ec.tsv"), "w", encoding="utf-8") as o:
    for row in csv.DictReader(f):
        w = row["word"]
        if re.fullmatch(r"[a-z]+", w):
            o.write("\t".join([w, row["phonetic"].replace("\t", " "), row["tag"], row["bnc"] or "0", row["frq"] or "0"]) + "\n")
PY
echo "data ready in $D"
