"""Extra objects for words batch 105 (picture audit, chunk 5). All names prefixed b105_.
Imported at the end of prims_obj.py. Same conventions as prims_obj (local frame ~ -50..50)."""
from __future__ import annotations
from prims import prim
from prims_obj import O, C, ring


@prim("b105_icecream")
def b105_icecream(cv, it):
    """Ice-cream cone, scoop on top (scoop colour = col, default red)."""
    o = O(cv, it)
    cone = [(-22, -6), (22, -6), (0, 60)]
    o.fill(cone, col="gold", op=0.7, smooth=False)
    o.ink(cone + [cone[0]], smooth=False)
    for k in (-12, 0, 12):
        o.ink([(k - 6, -2), (k + 8, 22)], 0.35)
        o.ink([(k + 6, -2), (k - 8, 22)], 0.35)
    sc = C((0, -24), 26, 180, 360, 20) + [(26, -8), (14, -2), (4, -8), (-8, -2), (-20, -8), (-26, -8)]
    o.fill(sc, col=o.col or "red", op=0.6)
    o.ink(sc + [sc[0]], 0.9)


@prim("b105_tongue")
def b105_tongue(cv, it):
    """Tongue sticking out to +x (base at local origin)."""
    o = O(cv, it)
    t = [(0, -10), (24, -12), (40, -6), (44, 4), (36, 12), (16, 12), (0, 8)]
    o.fill(t, col="red", op=0.75)
    o.ink(t, 0.7, closed=True)
    o.ink([(6, 0), (30, 0)], 0.4)


@prim("b105_lipstick")
def b105_lipstick(cv, it):
    """Lipstick standing upright."""
    o = O(cv, it)
    base = [(-14, 10), (14, 10), (14, 50), (-14, 50)]
    o.fill(base, col="ink", op=0.55, smooth=False)
    o.ink(base + [base[0]], smooth=False)
    mid = [(-11, -12), (11, -12), (11, 10), (-11, 10)]
    o.fill(mid, col="gold", op=0.7, smooth=False)
    o.ink(mid + [mid[0]], 0.8, smooth=False)
    tip = [(-9, -12), (-9, -38), (9, -50), (9, -12)]
    o.fill(tip, col="red", op=0.9, smooth=False)
    o.ink(tip + [tip[0]], 0.8, smooth=False)


@prim("b105_shopbag")
def b105_shopbag(cv, it):
    """Shopping bag with rope handle."""
    o = O(cv, it)
    b = [(-30, -20), (30, -20), (36, 40), (-36, 40)]
    o.fill(b, col=o.col or "red", op=0.6, smooth=False)
    o.ink(b + [b[0]], smooth=False)
    o.ink(C((0, -20), 16, 180, 360, 14), 0.7)


@prim("b105_solar")
def b105_solar(cv, it):
    """Solar panel on a post, tilted; on: True draws a small spark."""
    o = O(cv, it)
    p = [(-60, -10), (50, -40), (66, 10), (-44, 40)]
    o.fill(p, col="sky", op=0.7, smooth=False)
    o.ink(p + [p[0]], smooth=False)
    for t in (0.33, 0.66):
        a = (p[0][0] + (p[1][0] - p[0][0]) * t, p[0][1] + (p[1][1] - p[0][1]) * t)
        b = (p[3][0] + (p[2][0] - p[3][0]) * t, p[3][1] + (p[2][1] - p[3][1]) * t)
        o.ink([a, b], 0.5)
    o.ink([(-52, 15), (58, -15)], 0.5)
    o.ink([(4, 25), (4, 80)], 1.0)
    o.ink([(-20, 80), (28, 80)], 1.0)


@prim("b105_bike")
def b105_bike(cv, it):
    """Bicycle facing +x."""
    o = O(cv, it)
    for x in (-40, 40):
        ring(o, (x, 20), 24, 0.9)
        o.dot((x, 20), 3)
    fr = [(-40, 20), (-10, -14), (28, -14), (40, 20)]
    o.ink(fr, 0.9, smooth=False)
    o.ink([(-10, -14), (2, 20), (28, -14)], 0.8, smooth=False)
    o.ink([(-40, 20), (2, 20)], 0.8)
    o.ink([(-14, -14), (-20, -26), (-4, -26)], 0.8, smooth=False)
    o.ink([(28, -14), (24, -30), (36, -32)], 0.8, smooth=False)


@prim("b105_acorn")
def b105_acorn(cv, it):
    """Acorn: nut with a hatched cap."""
    o = O(cv, it)
    nut = C((0, 8), 20, 0, 180, 16) + [(-20, -4), (20, -4)]
    nut = [(-20, -4)] + C((0, 4), 20, 180, 0, 16)[::-1] + [(20, -4)]
    body = [(-18, -6), (-20, 10), (-12, 28), (0, 36), (12, 28), (20, 10), (18, -6)]
    o.fill(body, col="gold", op=0.75)
    o.ink(body, 0.9)
    cap = [(-24, -4), (-20, -18), (0, -24), (20, -18), (24, -4), (-24, -4)]
    o.fill(cap, col="ink", op=0.45)
    o.ink(cap, 0.9)
    for x in (-12, 0, 12):
        o.ink([(x - 4, -18), (x + 4, -6)], 0.35)
    o.ink([(0, -24), (4, -34)], 0.8)


@prim("b105_oakleaf")
def b105_oakleaf(cv, it):
    """Lobed oak leaf, stem at bottom."""
    o = O(cv, it)
    lf = [(0, 50), (-10, 36), (-26, 34), (-18, 20), (-32, 8), (-20, -2), (-30, -18), (-14, -24),
          (-14, -40), (0, -50), (14, -40), (14, -24), (30, -18), (20, -2), (32, 8), (18, 20),
          (26, 34), (10, 36)]
    o.fill(lf, col=o.col or "sage", op=0.65)
    o.ink(lf, 0.85, closed=True)
    o.ink([(0, 62), (0, -42)], 0.6)


@prim("b105_liver")
def b105_liver(cv, it):
    """Liver organ (big wedge)."""
    o = O(cv, it)
    lv = [(-60, -10), (-40, -34), (10, -36), (56, -26), (64, -10), (40, 4), (0, 22), (-36, 30), (-58, 14)]
    o.fill(lv, col=o.col or "red", op=0.7)
    o.ink(lv, 1.0, closed=True)
    o.ink([(4, -34), (-6, 18)], 0.5)


@prim("b105_lips")
def b105_lips(cv, it):
    """Big front-view lips."""
    o = O(cv, it)
    up = [(-60, 4), (-30, -18), (-10, -14), (0, -8), (10, -14), (30, -18), (60, 4), (0, 2)]
    lo = [(-60, 4), (0, 6), (60, 4), (30, 26), (0, 32), (-30, 26)]
    o.fill(up, col="red", op=0.8)
    o.fill(lo, col="red", op=0.65)
    o.ink(up[:7], 1.0)
    o.ink(lo[2:] + [lo[0]], 1.0)
    o.ink([(-60, 4), (0, 6), (60, 4)], 0.8)


@prim("b105_passport")
def b105_passport(cv, it):
    """Passport booklet with a globe emblem."""
    o = O(cv, it)
    b = [(-34, -46), (34, -46), (34, 46), (-34, 46)]
    o.fill(b, col=o.col or "red", op=0.75, smooth=False)
    o.ink(b + [b[0]], smooth=False)
    ring(o, (0, -6), 18, 0.8, fill="gold", op=0.6)
    o.ink([(-18, -6), (18, -6)], 0.5)
    o.ink([(0, -24), (0, 12)], 0.5)
    o.ink(C((0, -6), 18, 270, 450, 12, ry=None), 0.4)
    o.ink([(-16, 30), (16, 30)], 0.6)


@prim("b105_ion")
def b105_ion(cv, it):
    """Charged ball with a plus or minus sign (sign: plus|minus)."""
    o = O(cv, it)
    pos = it.get("sign", "plus") == "plus"
    ring(o, (0, 0), 22, 0.9, fill=o.col or ("red" if pos else "sky"), op=0.7)
    o.ink([(-11, 0), (11, 0)], 1.0, smooth=False)
    if pos:
        o.ink([(0, -11), (0, 11)], 1.0, smooth=False)


@prim("b105_awning")
def b105_awning(cv, it):
    """Striped shop awning (width ~120)."""
    o = O(cv, it)
    for k in range(6):
        x0 = -60 + k * 20
        p = [(x0, -12), (x0 + 20, -12), (x0 + 22, 14), (x0 - 2, 14)]
        o.fill(p, col=(o.col or "red") if k % 2 == 0 else "paper", op=0.8, smooth=False)
    o.ink([(-60, -12), (60, -12), (62, 14), (-62, 14), (-60, -12)], 0.9, smooth=False)
    for k in range(7):
        o.ink(C((-62 + k * 20 + 10, 14), 10, 0, 180, 8), 0.5)


@prim("b105_tap")
def b105_tap(cv, it):
    """Water tap/faucet, spout pointing down at +x."""
    o = O(cv, it)
    o.ink([(-50, -10), (-10, -10), (24, -10), (34, 0), (34, 14)], 1.4)
    o.ink([(-50, 4), (-10, 4), (20, 4), (22, 14)], 1.4)
    o.ink([(-10, -10), (-10, -26)], 1.2)
    o.ink([(-24, -28), (4, -28)], 1.4)
    o.ink([(-50, -14), (-50, 8)], 1.4)
