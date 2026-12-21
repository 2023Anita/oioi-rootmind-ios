#!/usr/bin/env python3
"""Normalises the RootMind app icon art for App Store / Xcode: 1024x1024, RGB, no alpha, full-bleed square
(iOS applies the rounded mask itself). Since 1.0.1 (8) the icon is a hand-drawn baby seal with round glasses hugging
a big pencil, riding a wave under a full moon on indigo seigaiha, with a red 'oioi' seal (b6–b7: the seal reading a
book) — OiOi character art, all rights reserved (see ART_LICENSE.md).
usage: make_icon.py SOURCE.png [OUT.png]   (OUT defaults to the AppIcon set)"""
from PIL import Image
import sys
src = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else "RootMind/Resources/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png"
im = Image.open(src)
if im.mode in ("RGBA", "LA", "P"):
    im = im.convert("RGBA")
    bg = Image.new("RGB", im.size, (29, 42, 68))  # navy, matches the art's background
    bg.paste(im, mask=im.split()[-1])
    im = bg
im = im.convert("RGB")
if im.size != (1024, 1024):
    side = min(im.size)
    l, t = (im.width - side) // 2, (im.height - side) // 2
    im = im.crop((l, t, l + side, t + side)).resize((1024, 1024), Image.LANCZOS)
im.save(out, "PNG", optimize=True)
print(out, im.size, im.mode)
