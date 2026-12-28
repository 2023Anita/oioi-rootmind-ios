"""Batch 102 objects (词图打磨 audit chunk 2). Same conventions as prims_obj.py:
local frame ~ -50..50, keys at/scale/ang/flip/w/col. All names prefixed b102_."""
from __future__ import annotations

from prims import prim
from prims_obj import O, C, ring


@prim("b102_chefhat")
def b102_chefhat(cv, it):
    """Tall puffy chef's toque; at = bottom centre of the band."""
    o = O(cv, it)
    puff = [(-22, -6), (-30, -30), (-22, -52), (-6, -56), (6, -62), (20, -54), (32, -40), (24, -14), (22, -6)]
    o.fill(puff, col="paper", op=0.95)
    o.ink(puff, closed=False)
    band = [(-22, -8), (22, -8), (22, 6), (-22, 6)]
    o.fill(band, col="paper", op=0.95, smooth=False)
    o.ink(band + [(-22, -8)], 0.9, smooth=False)
    o.ink([(-8, -24), (-6, -40)], 0.4)
    o.ink([(8, -24), (10, -42)], 0.4)


@prim("b102_broom")
def b102_broom(cv, it):
    """Broom: handle from (0,-80) to (0,30), straw head at the bottom (+y)."""
    o = O(cv, it)
    o.ink([(0, -80), (0, 30)], 1.0)
    head = [(-6, 28), (6, 28), (26, 70), (-26, 70)]
    o.fill(head, col=o.col or "gold", op=0.7, smooth=False)
    o.ink(head + [(-6, 28)], 0.9, smooth=False)
    for x in (-16, -6, 4, 14):
        o.ink([(x * 0.4, 34), (x, 68)], 0.35)
    o.ink([(-12, 40), (12, 40)], 0.7, col="red")


@prim("b102_passport")
def b102_passport(cv, it):
    """Small booklet (passport) with a round emblem; no text."""
    o = O(cv, it)
    b = [(-30, -42), (30, -42), (30, 42), (-30, 42)]
    o.fill(b, col=o.col or "red", op=0.75, smooth=False)
    o.ink(b + [(-30, -42)], 1.0, smooth=False)
    ring(o, (0, -6), 14, 0.7, fill="gold", op=0.7)
    o.ink([(-14, -6), (14, -6)], 0.4)
    o.ink([(0, -20), (0, 8)], 0.4)
    o.ink([(-16, 24), (16, 24)], 0.5)


@prim("b102_frame")
def b102_frame(cv, it):
    """Empty rectangle frame (panel / window) of size w x h centred on at."""
    o = O(cv, it)
    w, h = it.get("size", [100, 80])
    b = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2)]
    if it.get("fill"):
        o.fill(b[:-1], col=it["fill"], op=it.get("opacity", 0.35), smooth=False)
    o.ink(b, it.get("k", 1.0), smooth=False, col=it.get("line", "ink"))


@prim("b102_planks")
def b102_planks(cv, it):
    """Two boards nailed in an X (boarded-up), span ~ size."""
    o = O(cv, it)
    w, h = it.get("size", [100, 100])
    for a, b in (((-w / 2, -h / 2), (w / 2, h / 2)), ((w / 2, -h / 2), (-w / 2, h / 2))):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = (dx * dx + dy * dy) ** 0.5
        nx, ny = -dy / L * 9, dx / L * 9
        p = [(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)]
        o.fill(p, col=o.col or "gold", op=0.85, smooth=False)
        o.ink(p + [p[0]], 0.8, smooth=False)
        for t in (0.12, 0.88):
            o.dot((a[0] + dx * t, a[1] + dy * t), 2.5)


@prim("b102_epaulette")
def b102_epaulette(cv, it):
    """Gold shoulder board with fringe."""
    o = O(cv, it)
    b = [(-16, -6), (16, -6), (18, 4), (-18, 4)]
    o.fill(b, col="gold", op=0.9, smooth=False)
    o.ink(b + [(-16, -6)], 0.7, smooth=False)
    for x in range(-16, 18, 6):
        o.ink([(x, 4), (x, 14)], 0.4, col="gold")


@prim("b102_curl")
def b102_curl(cv, it):
    """A ribbon of hair curling into a spiral (curl)."""
    o = O(cv, it)
    import math
    pts = []
    for i in range(70):
        t = i / 69
        r = 46 * (1 - t) + 6
        a = math.radians(-90 + t * 720)
        pts.append((r * math.cos(a), r * math.sin(a)))
    o.ink([(-70, -60), (-40, -54), (-10, -48), pts[0]] + pts[1:], it.get("k", 2.2), col=o.col or "ink")


@prim("b102_train")
def b102_train(cv, it):
    """Metro / train car side view, nose to +x; local x -90..90, wheels at y=+30."""
    o = O(cv, it)
    body = [(-90, 26), (-90, -30), (60, -30), (88, -6), (90, 26)]
    o.fill(body, col=o.col or "sky", op=0.6, smooth=False)
    o.ink(body + [(-90, 26)], 1.0, smooth=False)
    for x in (-74, -44, -14, 16):
        w = [(x, -20), (x + 22, -20), (x + 22, -2), (x, -2)]
        o.fill(w, col="paper", op=0.9, smooth=False)
        o.ink(w + [(x, -20)], 0.5, smooth=False)
    o.ink([(46, -20), (66, -20), (80, -4), (46, -4), (46, -20)], 0.5, smooth=False)
    o.ink([(-90, 12), (90, 12)], 0.6, col="red")
    for x in (-60, -30, 40, 70):
        ring(o, (x, 30), 8, 0.8, fill="ink", op=0.7)
    o.ink([(-100, 40), (100, 40)], 0.6)


@prim("b102_tap")
def b102_tap(cv, it):
    """Wall tap: pipe from -x, spout pointing down at (34, 20); cross handle on top."""
    o = O(cv, it)
    p = [(-60, -8), (20, -8), (38, 4), (38, 24), (28, 24), (28, 10), (18, 6), (-60, 6)]
    o.fill(p, col=o.col or "sky", op=0.6, smooth=False)
    o.ink(p + [(-60, -8)], 0.9, smooth=False)
    o.ink([(4, -8), (4, -24)], 0.9)
    o.ink([(-12, -26), (20, -26)], 1.1)


@prim("b102_lattice")
def b102_lattice(cv, it):
    """Crystal lattice: 3x3 front grid of balls + offset back grid, joined by sticks."""
    o = O(cv, it)
    g = it.get("gap", 40)
    pts_f = [(x * g - g, y * g - g) for x in range(3) for y in range(3)]
    pts_b = [(x + g * 0.5, y - g * 0.5) for x, y in pts_f]
    for (x, y), (u, v) in zip(pts_f, pts_b):
        o.ink([(x, y), (u, v)], 0.5)
    for pts in (pts_b, pts_f):
        for x, y in pts:
            if x < max(p[0] for p in pts) - 1:
                o.ink([(x, y), (x + g, y)], 0.6)
            if y < max(p[1] for p in pts) - 1:
                o.ink([(x, y), (x, y + g)], 0.6)
    for x, y in pts_b:
        ring(o, (x, y), 8, 0.6, fill="sky", op=0.6)
    for x, y in pts_f:
        ring(o, (x, y), 10, 0.8, fill=o.col or "red", op=0.7)


@prim("b102_mortarboard")
def b102_mortarboard(cv, it):
    """Square academic cap with tassel; at = centre of the skull cap."""
    o = O(cv, it)
    top = [(-40, -10), (0, -26), (40, -10), (0, 6)]
    o.fill(top, col=o.col or "ink", op=0.85, smooth=False)
    o.ink(top + [(-40, -10)], 0.9, smooth=False)
    cap = [(-20, -2), (20, -2), (18, 14), (-18, 14)]
    o.fill(cap, col=o.col or "ink", op=0.85, smooth=False)
    o.ink([(0, -10), (30, -4), (32, 18)], 0.6, col="gold")
    o.dot((32, 20), 3, col="gold")


@prim("b102_bee")
def b102_bee(cv, it):
    """Honey bee, head to +x, two wings up."""
    o = O(cv, it)
    body = [(-30, 0), (-18, -16), (14, -16), (28, 0), (14, 16), (-18, 16)]
    o.fill(body, col="gold", op=0.85)
    o.ink(body, closed=True)
    for x in (-12, 2):
        o.fill([(x, -16), (x + 7, -16), (x + 7, 16), (x, 16)], col="ink", op=0.8, smooth=False)
    ring(o, (34, -2), 9, 0.8, fill="ink", op=0.8)
    o.ink([(-30, 0), (-42, 2)], 0.8)
    for dx in (-6, 8):
        w = C((dx, -30), 14, 0, 360, 16, ry=10)
        o.fill(w, col="sky", op=0.35)
        o.ink(w, 0.5)
    o.ink([(38, -10), (46, -22)], 0.4)


@prim("b102_card")
def b102_card(cv, it):
    """Bank card with a chip and a stripe; no text."""
    o = O(cv, it)
    b = [(-48, -30), (48, -30), (48, 30), (-48, 30)]
    o.fill(b, col=o.col or "sky", op=0.7, smooth=False)
    o.ink(b + [(-48, -30)], 1.0, smooth=False)
    chip = [(-34, -12), (-14, -12), (-14, 4), (-34, 4)]
    o.fill(chip, col="gold", op=0.9, smooth=False)
    o.ink(chip + [(-34, -12)], 0.5, smooth=False)
    o.ink([(-34, 16), (30, 16)], 0.5)
    ring(o, (30, -14), 7, 0.5, fill="red", op=0.8)
