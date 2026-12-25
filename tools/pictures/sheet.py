#!/usr/bin/env python3
"""Labelled contact sheet of rendered pictures (labels are on the sheet only).
usage: sheet.py out.jpg build/pictures/roots/a.png ... [--cols 6]"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
args = sys.argv[1:]
cols = 6
if "--cols" in args:
    i = args.index("--cols"); cols = int(args[i + 1]); del args[i:i + 2]
out, files = args[0], args[1:]
cell, pad, lab = 300, 10, 22
rows = (len(files) + cols - 1) // cols
sheet = Image.new("RGB", (cols * cell + (cols + 1) * pad, rows * (cell + lab) + (rows + 1) * pad), (226, 220, 208))
d = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
except Exception:
    font = ImageFont.load_default()
for k, f in enumerate(files):
    r, c = divmod(k, cols)
    x, y = pad + c * (cell + pad), pad + r * (cell + lab + pad)
    sheet.paste(Image.open(f).convert("RGB").resize((cell, cell), Image.LANCZOS), (x, y + lab))
    d.text((x + 4, y + 2), pathlib.Path(f).stem, fill=(30, 46, 82), font=font)
sheet.save(out, quality=88)
print(out)
