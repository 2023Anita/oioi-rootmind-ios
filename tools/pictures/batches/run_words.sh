#!/bin/sh
# usage: batches/run_words.sh NN [extra spec paths]  -> split words-batchNN.yaml, check,
# render to /tmp/wNN (one bad spec is reported, not fatal), labelled contact sheet
set -e
cd "$(dirname "$0")/.."
N=$1; shift
F="$(python3 batches/split_words.py batches/words-batch$N.yaml) $*"
python3 render.py --check $F | tail -5 || true
python3 - "$N" $F <<'PY'
import sys, pathlib, traceback
sys.path.insert(0, ".")
import render
n, specs = sys.argv[1], sys.argv[2:]
out = pathlib.Path(f"/tmp/w{n}/words"); out.mkdir(parents=True, exist_ok=True)
pngs = []
for p in specs:
    s = render.load_spec(p)
    try:
        img = render.render_spec(s)
    except BaseException as e:
        print("ERR", s["id"], repr(e)[:200]); continue
    img.save(out / f"{s['id']}.png")
    k, q = render.save_webp(img, out / f"{s['id']}.webp")
    pngs.append(str(out / f"{s['id']}.png"))
open(f"/tmp/w{n}.list", "w").write(" ".join(pngs))
PY
python3 sheet.py /workspace/work/toefl-app/pic-samples/words-batch$N.jpg $(cat /tmp/w$N.list)
