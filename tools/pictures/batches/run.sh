#!/bin/sh
# usage: batches/run.sh NN  -> split, check, render to /tmp/bNN, contact sheet
set -e
cd "$(dirname "$0")/.."
F=$(python3 batches/split.py batches/batch$1.yaml)
python3 render.py --check $F | tail -2
python3 render.py --out /tmp/b$1 $F > /tmp/b$1.log
P=$(for f in $F; do echo /tmp/b$1/roots/$(basename $f .yaml).png; done)
python3 sheet.py /workspace/work/toefl-app/pic-samples/roots-batch$1.jpg $P
