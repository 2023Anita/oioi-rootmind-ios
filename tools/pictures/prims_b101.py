"""Extra objects for words batch 101 (picture audit, chunk 1). All names prefixed b101_.
Imported at the end of prims_obj.py. Same conventions as prims_obj (local frame ~ -50..50)."""
from __future__ import annotations
from prims import prim
from prims_obj import O, C, ring


@prim("b101_cigarette")
def b101_cigarette(cv, it):
    """Cigarette lying along +x, lit end on the right with smoke curls (smoke: false to hide)."""
    o = O(cv, it)
    body = [(-50, -7), (40, -7), (40, 7), (-50, 7)]
    o.fill(body, col="paper", op=0.95, smooth=False)
    o.ink(body, closed=True, smooth=False)
    filt = [(-50, -7), (-26, -7), (-26, 7), (-50, 7)]
    o.fill(filt, col="gold", op=0.8, smooth=False)
    o.ink([(-26, -7), (-26, 7)], 0.6)
    o.fill([(40, -7), (48, -5), (48, 5), (40, 7)], col="red", op=0.9, smooth=False)
    if it.get("smoke", True):
        for k, dx in enumerate((0, 12)):
            o.ink([(46 + dx, -12), (40 + dx, -26), (50 + dx, -40), (42 + dx, -54)], 0.5, col="ink", wobble=0.8)


@prim("b101_bat")
def b101_bat(cv, it):
    """Bat with spread wings, open eyes (eyes: true)."""
    o = O(cv, it)
    wing = [(0, -6), (-20, -22), (-46, -26), (-70, -12), (-58, -6), (-50, 6), (-36, 0), (-26, 12), (-14, 2), (0, 10)]
    for f in (1, -1):
        w = [(x * f, y) for x, y in wing]
        o.fill(w, col="ink", op=0.55, smooth=False)
        o.ink(w, smooth=False)
    body = C((0, 0), 13, 0, 360, 20, ry=17)
    o.fill(body, col="ink", op=0.8)
    o.ink(body)
    o.ink([(-9, -14), (-12, -26), (-3, -16)], 0.7, smooth=False)
    o.ink([(9, -14), (12, -26), (3, -16)], 0.7, smooth=False)
    if it.get("eyes", True):
        for x in (-5, 5):
            o.dot((x, -4), 3.4, col="paper")
            o.dot((x, -4), 1.4, col="ink")


@prim("b101_washer")
def b101_washer(cv, it):
    """Front-loading washing machine / dishwasher-like appliance with round window and plug cord."""
    o = O(cv, it)
    box = [(-45, -55), (45, -55), (45, 55), (-45, 55)]
    o.fill(box, col="paper", op=0.95, smooth=False)
    o.fill(box, col="sky", op=0.15, smooth=False)
    o.ink(box, closed=True, smooth=False)
    o.ink([(-45, -36), (45, -36)], 0.6)
    for x in (-30, -18):
        o.dot((x, -46), 3.5, col="red")
    ring(o, (24, -46), 5, 0.6)
    ring(o, (0, 10), 30, 1.0, fill="sky", op=0.5)
    ring(o, (0, 10), 21, 0.6)
    o.ink([(-10, 16), (-2, 8), (8, 18)], 0.5, col="ink")
    if it.get("cord", True):
        o.ink([(45, 40), (62, 44), (70, 58), (86, 56)], 0.6)
        o.fill([(86, 50), (96, 50), (96, 62), (86, 62)], col="ink", op=0.8, smooth=False)


@prim("b101_atom")
def b101_atom(cv, it):
    """Atom: nucleus with three elliptical electron orbits and electrons."""
    o = O(cv, it)
    import math
    for k, a in enumerate((0, 60, 120)):
        pts = []
        for i in range(41):
            t = math.radians(i * 9)
            x, y = 52 * math.cos(t), 18 * math.sin(t)
            r = math.radians(a)
            pts.append((x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)))
        o.ink(pts, 0.6, smooth=False)
        t = math.radians(40 + k * 110)
        x, y = 52 * math.cos(t), 18 * math.sin(t)
        r = math.radians(a)
        o.dot((x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)), 5, col="sky")
    for (x, y, c) in ((-5, -4, "red"), (5, -3, "gold"), (0, 5, "red"), (6, 6, "gold"), (-6, 6, "gold")):
        o.dot((x, y), 6, col=c)


@prim("b101_liver")
def b101_liver(cv, it):
    """Liver (wedge-shaped organ) with a small green gall bladder hanging under it."""
    o = O(cv, it)
    lv = [(-58, -18), (-30, -36), (20, -34), (56, -26), (50, -14), (20, 6), (-20, 22), (-50, 18), (-62, 0)]
    o.fill(lv, col="red", op=0.6)
    o.ink(lv, closed=True)
    o.ink([(-4, -32), (2, -4), (-6, 16)], 0.5)
    gb = C((14, 22), 9, 0, 360, 16, ry=13)
    o.fill(gb, col="sage", op=0.9)
    o.ink(gb, 0.7)


@prim("b101_gut")
def b101_gut(cv, it):
    """Torso outline (front view) with coiled intestines inside."""
    o = O(cv, it)
    torso = [(-40, -60), (40, -60), (46, 0), (40, 56), (-40, 56), (-46, 0)]
    o.fill(torso, col="paper", op=0.9, smooth=False)
    o.ink(torso, closed=True)
    big = [(-28, -10), (-28, 40), (28, 40), (28, -10), (-24, -10)]
    o.fill([(-30, -14), (30, -14), (30, 44), (-30, 44)], col="red", op=0.25)
    o.ink(big, 1.6, col="red")
    coil = [(-18, 0), (16, 0), (16, 8), (-16, 8), (-16, 16), (16, 16), (16, 24), (-16, 24), (-16, 32), (12, 32)]
    o.ink(coil, 1.2, col="red")


@prim("b101_bike")
def b101_bike(cv, it):
    """Side-view bicycle."""
    o = O(cv, it)
    for x in (-34, 34):
        ring(o, (x, 14), 22, 0.9)
        o.dot((x, 14), 3)
    o.ink([(-34, 14), (-6, -16), (24, -16), (34, 14)], 0.9, smooth=False, col="red")
    o.ink([(-6, -16), (2, 14), (-34, 14)], 0.9, smooth=False, col="red")
    o.ink([(2, 14), (24, -16)], 0.9, smooth=False, col="red")
    o.ink([(-10, -24), (2, -24)], 1.0)
    o.ink([(24, -16), (20, -30), (30, -32)], 0.9, smooth=False)


@prim("b101_podium")
def b101_podium(cv, it):
    """Speaker's podium (lectern) with a microphone."""
    o = O(cv, it)
    b = [(-36, -30), (36, -30), (28, 50), (-28, 50)]
    o.fill(b, col=o.col or "gold", op=0.5, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.ink([(-44, -38), (44, -38), (36, -30), (-36, -30), (-44, -38)], 0.8, smooth=False)
    o.ink([(20, -38), (28, -56)], 0.6)
    o.dot((28, -58), 5)


@prim("b101_newspaper")
def b101_newspaper(cv, it):
    """Folded newspaper: headline bar, a small picture box, scribble columns (no text)."""
    o = O(cv, it)
    pg = [(-50, -40), (50, -40), (50, 40), (-50, 40)]
    o.fill(pg, col="paper", op=0.95, smooth=False)
    o.ink(pg, closed=True, smooth=False)
    o.fill([(-42, -32), (42, -32), (42, -20), (-42, -20)], col="ink", op=0.75, smooth=False)
    o.fill([(-42, -12), (-4, -12), (-4, 18), (-42, 18)], col="sky", op=0.4, smooth=False)
    o.ink([(-42, -12), (-4, -12), (-4, 18), (-42, 18), (-42, -12)], 0.5, smooth=False)
    for y in range(-10, 34, 8):
        o.ink([(4, y), (42, y)], 0.35)
    o.ink([(-42, 28), (-4, 28)], 0.35)


@prim("b101_ski")
def b101_ski(cv, it):
    """Pair of skis (long red planks curled at the front, facing +x)."""
    o = O(cv, it)
    for dy in (0, 6):
        o.ink([(-60, dy), (50, dy), (60, dy - 8)], 1.4, col="red")


@prim("b101_cane_stalks")
def b101_cane_stalks(cv, it):
    """Sugar cane stalks with joints and a few leaves."""
    o = O(cv, it)
    for x in (-20, 0, 20):
        o.ink([(x, 50), (x, -50)], 1.3, col="sage")
        for y in range(-40, 50, 18):
            o.ink([(x - 4, y), (x + 4, y)], 0.7)
        o.ink([(x, -44), (x + 18, -60)], 0.6, col="sage")
        o.ink([(x, -36), (x - 18, -52)], 0.6, col="sage")


@prim("b101_vase_flowers")
def b101_vase_flowers(cv, it):
    """Ikebana-like arrangement: low vase with flowers at different heights and a branch."""
    o = O(cv, it)
    v = [(-30, 20), (30, 20), (24, 50), (-24, 50)]
    o.fill(v, col="sky", op=0.6, smooth=False)
    o.ink(v, closed=True, smooth=False)
    stems = [((-6, 20), (-30, -40)), ((0, 20), (4, -56)), ((6, 20), (34, -20))]
    for a, b in stems:
        o.ink([a, b], 0.6, col="sage")
    for (x, y), c in (((-30, -40), "red"), ((4, -56), "red"), ((34, -20), "gold")):
        for k in range(5):
            import math
            t = math.radians(k * 72)
            o.dot((x + 7 * math.cos(t), y + 7 * math.sin(t)), 5, col=c)
        o.dot((x, y), 3.5, col="gold" if c == "red" else "red")
    o.ink([(-10, 20), (-44, -8), (-52, -22)], 0.6)
    o.ink([(-30, -2), (-40, -18)], 0.5, col="sage")


@prim("b101_bald_head")
def b101_bald_head(cv, it):
    """Front-view bald head with a shiny scalp (shine arcs), ears, closed-smile face."""
    o = O(cv, it)
    head = C((0, 0), 46, 0, 360, 36, ry=52)
    o.fill(head, col="paper", op=0.95)
    o.fill(C((0, 6), 44, 0, 360, 30, ry=46), col="gold", op=0.18)
    o.ink(head, closed=True)
    for x in (-1, 1):
        o.ink(C((x * 48, 4), 8, 90 - x * 90 - 80, 90 - x * 90 + 80, 10), 0.8)
    o.ink(C((-12, -30), 14, 200, 290, 10), 0.6, col="paper")
    o.ink(C((-14, -32), 18, 200, 280, 10), 0.4, col="gold")
    for x in (-16, 16):
        o.dot((x, 4), 3.2)
    o.ink(C((0, 18), 12, 20, 160, 10), 0.6)


@prim("b101_slit_eye")
def b101_slit_eye(cv, it):
    """An eye that is barely open: two lids almost touching, a thin dark slit and lashes."""
    o = O(cv, it)
    o.ink([(-50, 0), (-20, -8), (20, -8), (50, 0)], 1.0)
    o.ink([(-50, 0), (-20, 6), (20, 6), (50, 0)], 0.8)
    o.fill([(-30, -3), (30, -3), (30, 3), (-30, 3)], col="ink", op=0.8, smooth=False)
    for x in (-30, -10, 10, 30):
        o.ink([(x, 6), (x * 1.2, 18)], 0.5)
