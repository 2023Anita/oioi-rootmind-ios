#!/usr/bin/env python3
"""Draws the original RootMind app icon (OiOi colours: coral #ff6b4a, navy #1d2a44, cream #f6f3ee).
A word tree: one root block in the middle, a family of words (circles) above, roots below the ground line."""
from PIL import Image, ImageDraw
import sys
S = 4096
CORAL, NAVY, CREAM, ORANGE, GREEN, BLUE = (255, 107, 74), (29, 42, 68), (246, 243, 238), (255, 138, 61), (43, 182, 115), (74, 124, 240)
img = Image.new("RGB", (S, S), CREAM)
d = ImageDraw.Draw(img)
cx = S // 2
ground = int(S * 0.60)
# soil
d.rectangle([0, ground, S, S], fill=NAVY)
# roots (curved polylines) below ground
def curve(p0, p1, p2, w, col):
    pts = []
    for i in range(41):
        t = i / 40
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    d.line(pts, fill=col, width=w, joint="curve")
    r = w // 2
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)
for dx, dy, w in ((-900, 700, 150), (900, 700, 150), (-420, 1050, 120), (420, 1050, 120), (0, 1150, 130)):
    curve((cx, ground - 40), (cx + dx * 0.25, ground + dy * 0.55), (cx + dx, ground + dy), w, ORANGE)
# trunk
d.rounded_rectangle([cx - 150, int(S * 0.36), cx + 150, ground + 60], radius=120, fill=NAVY)
# branches to word nodes
nodes = [(cx - 980, int(S * 0.30), GREEN), (cx + 980, int(S * 0.30), GREEN), (cx - 600, int(S * 0.15), BLUE),
         (cx + 600, int(S * 0.15), CORAL), (cx, int(S * 0.10), GREEN)]
for x, y, _ in nodes:
    curve((cx, int(S * 0.42)), ((cx + x) / 2, int(S * 0.40)), (x, y), 120, NAVY)
for x, y, col in nodes:
    r = 330
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=CREAM, width=60)
# root block on the trunk (the 'root' morpheme)
bw, bh = 1100, 560
by = int(S * 0.43)
d.rounded_rectangle([cx - bw // 2, by - bh // 2, cx + bw // 2, by + bh // 2], radius=170, fill=ORANGE, outline=CREAM, width=70)
# three letter strokes inside the block (abstract "spect")
for i, wdt in enumerate((260, 300, 260)):
    x0 = cx - 400 + i * 300
    d.rounded_rectangle([x0, by - 40, x0 + wdt - 60, by + 40], radius=40, fill=CREAM)
img = img.resize((1024, 1024), Image.LANCZOS)
img.save(sys.argv[1] if len(sys.argv) > 1 else "AppIcon-1024.png")
