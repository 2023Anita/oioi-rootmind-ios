"""Object library for 画面记忆 root pictures (stage 2a).

Every object is authored in a local frame of roughly -50..50 units around its
centre (y down) and placed with the common keys:

    at [x, y]   centre on the 600 canvas
    scale       size factor (1.0 ≈ 100 units across)
    ang         rotation in degrees
    flip        mirror horizontally
    w           ink width (scaled by sqrt(scale))
    col         main wash colour (ink | red | gold | sage | sky)

Registered into prims.REG by importing this module from prims.py.
"""
from __future__ import annotations

import math

import numpy as np

from ink import arc_pts, dot, fill_ink, lerp
from prims import REG, P, add, prim, tf, unit, person  # noqa: F401


# ----------------------------------------------------------------- helpers
class O:
    """Per-item drawing helper: local -> canvas transform + ink / wash calls."""

    def __init__(self, cv, it, w=4.4):
        self.cv = cv
        self.it = it
        self.at = P(it.get("at", (300, 300)))
        self.s = it.get("scale", 1.0)
        self.ang = it.get("ang", 0)
        self.flip = it.get("flip", False)
        self.w = it.get("w", w) * self.s ** 0.5
        self.col = it.get("col")

    def T(self, pts):
        return tf(pts, self.at, self.s, self.ang, self.flip)

    def ink(self, pts, k=1.0, closed=False, smooth=True, col="ink", **kw):
        pts = list(pts)
        if closed:
            pts = pts + [pts[0], pts[1]] if smooth else pts + [pts[0]]
        kw.setdefault("overshoot", 1.0 if closed else 2.0)
        self.cv.stroke(self.T(pts), w=self.w * k, col=col, smooth=smooth, **kw)

    def fill(self, pts, col=None, op=0.5, smooth=True, **kw):
        col = col or self.col or "gold"
        self.cv.wash(self.T(pts), col=col, opacity=op, smooth=smooth, **kw)

    def solid(self, pts, col="ink"):
        fill_ink(self.cv, self.T(pts), col)

    def dot(self, p, r, col="ink"):
        dot(self.cv, self.T([p])[0], r * self.s, col)

    def dash(self, pts, k=0.7, col="ink", **kw):
        self.cv.dashes(self.T(pts), w=self.w * k, col=col, **kw)


def C(c, r, a0=0, a1=360, n=28, ry=None):
    return arc_pts(c, r, a0, a1, n, ry)


def ring(o, c, r, k=1.0, ry=None, fill=None, op=0.5):
    if fill:
        o.fill(C(c, r, 0, 340, 20, ry)[:-1], col=fill, op=op)
    o.ink(C(c, r, -95, 272, 36, ry), k=k, smooth=False, overshoot=0)


# ================================================================= time & sky
@prim("clock")
def clock(cv, it):
    o = O(cv, it)
    ring(o, (0, 0), 50, 1.1, fill=o.col or "gold", op=0.3)
    for i in range(12):
        a = i * 30
        r0 = 40 if i % 3 else 36
        o.ink([add((0, 0), unit(a), r0), add((0, 0), unit(a), 46)], k=0.55 if i % 3 else 0.8, overshoot=0)
    h, m = it.get("time", [10, 10])
    o.ink([(0, 0), add((0, 0), unit(-90 + (h % 12 + m / 60) * 30), 24)], k=1.1, overshoot=0)
    o.ink([(0, 0), add((0, 0), unit(-90 + m * 6), 36)], k=0.8, overshoot=0, col="red")
    o.dot((0, 0), 4)


@prim("hourglass")
def hourglass(cv, it):
    o = O(cv, it)
    top = it.get("top", 0.35)
    o.ink([(-34, -52), (34, -52)], 1.2)
    o.ink([(-34, 52), (34, 52)], 1.2)
    L = [(-26, -48), (-24, -20), (-4, -3), (-4, 3), (-24, 20), (-26, 48)]
    R = [(x * -1, y) for x, y in L]
    # sand: upper remainder + lower pile
    yt = -3 - 40 * top
    o.fill([(-22 * top - 6, yt), (22 * top + 6, yt), (3, -4), (-3, -4)], col="gold", op=0.75, smooth=False)
    o.fill([(-25, 47), (25, 47), (14, 30), (0, 22), (-14, 30)], col="gold", op=0.75)
    o.dash([(0, 0), (0, 22)], k=0.4, col="gold", dash=4, gap=3)
    o.ink(L)
    o.ink(R)


@prim("sun")
def sun(cv, it):
    o = O(cv, it)
    r = 30
    if it.get("half"):
        o.fill(C((0, 0), r, 180, 360, 16), col=o.col or "gold", op=0.8)
        o.ink(C((0, 0), r, 178, 362, 20), 1.0, overshoot=0)
        n = it.get("rays", 9)
        for i in range(n):
            a = 180 + (i + 0.5) * 180 / n
            o.ink([add((0, 0), unit(a), r + 9), add((0, 0), unit(a), r + 22 + (6 if i % 2 else 0))], k=0.8, overshoot=0, taper=(0.8, 0.3))
        return
    ring(o, (0, 0), r, 1.0, fill=o.col or "gold", op=0.8)
    n = it.get("rays", 10)
    for i in range(n):
        a = i * 360 / n + 8
        o.ink([add((0, 0), unit(a), r + 9), add((0, 0), unit(a), r + 22 + (6 if i % 2 else 0))], k=0.8, overshoot=0, taper=(0.8, 0.3))


@prim("moon")
def moon(cv, it):
    o = O(cv, it)
    outer = C((0, 0), 40, 60, 300, 30)
    inner = C((16, -4), 32, 250, 110, 30)
    pts = outer + inner
    o.fill(pts, col=o.col or "gold", op=0.7)
    o.ink(outer + inner + [outer[0]], smooth=False, overshoot=0)


@prim("cloud")
def cloud(cv, it):
    o = O(cv, it)
    lobes = [(-36, 6, 20), (-14, -10, 24), (14, -12, 22), (36, 4, 20)]
    pts = []
    for (x, y, r), a0, a1 in zip(lobes, (120, 170, 200, 230), (260, 300, 330, 420)):
        pts += C((x, y), r, a0, a1, 10)
    pts += [(30, 24), (-30, 24)]
    dark = it.get("dark", False)
    o.fill(pts, col="ink" if dark else (o.col or "sky"), op=0.35 if dark else 0.3)
    o.ink(pts, closed=True, k=0.95)
    if it.get("rain"):
        for x in (-26, -8, 10, 28):
            o.ink([(x, 34), (x - 6, 52)], k=0.6, col="sky", overshoot=0)
            o.ink([(x + 4, 60), (x - 2, 76)], k=0.6, col="sky", overshoot=0)


@prim("bolt")
def bolt(cv, it):
    o = O(cv, it)
    pts = [(6, -50), (-18, 4), (2, 4), (-8, 50), (22, -10), (2, -10), (16, -50)]
    o.fill(pts, col=o.col or "gold", op=0.85, smooth=False)
    o.ink(pts, closed=True, smooth=False)


@prim("star_sky")
def star_sky(cv, it):
    """Small twinkle crosses scattered over pts."""
    for q in it["pts"]:
        c = P(q)
        r = it.get("r", 7)
        cv.stroke([(c[0] - r, c[1]), (c[0] + r, c[1])], w=2.4, overshoot=0, col=it.get("col", "gold"))
        cv.stroke([(c[0], c[1] - r), (c[0], c[1] + r)], w=2.4, overshoot=0, col=it.get("col", "gold"))


# ================================================================= plants & land
@prim("tree")
def tree(cv, it):
    o = O(cv, it)
    o.ink([(-6, 60), (-5, 20), (-10, -2)], 1.1)
    o.ink([(8, 60), (6, 22), (14, -4)], 1.1)
    o.ink([(-2, 22), (-20, 4)], 0.7)
    o.fill([(-6, 60), (-5, 20), (6, 22), (8, 60)], col="gold", op=0.4, smooth=False)
    crown = [(-46, -10), (-50, -36), (-30, -62), (-4, -70), (24, -64), (46, -42), (48, -14), (26, 6), (-20, 6)]
    o.fill(crown, col=o.col or "sage", op=0.5)
    o.ink(crown, closed=True, k=0.95)
    for f in it.get("fruit", []):
        c = (f[0], f[1])
        o.fill(C(c, 6, 0, 330, 10)[:-1], col="red", op=0.85)
        o.ink(C(c, 6, 0, 370, 12), k=0.45, smooth=False, overshoot=0)
    if it.get("roots"):
        for xs, xe in ((-6, -30), (0, -4), (8, 28)):
            o.ink([(xs, 58), (xs + (xe - xs) * 0.5, 70), (xe, 86)], k=0.6)


@prim("sprout")
def sprout(cv, it):
    o = O(cv, it)
    o.fill([(-46, 40), (-30, 24), (0, 18), (30, 24), (46, 40)], col="gold", op=0.45)
    o.ink([(-50, 40), (-30, 25), (0, 19), (30, 25), (50, 40)], 0.9)
    stage = it.get("stage", 1)
    if stage == 0:
        sd = C((0, 30), 7, 0, 340, 10, 5)
        o.fill(sd[:-1], col="gold", op=0.8)
        o.ink(C((0, 30), 7, 0, 370, 12, 5), k=0.6, smooth=False, overshoot=0)
        return
    h = 30 + 30 * stage
    o.ink([(0, 20), (2, 0), (0, -h)], 0.9)
    for sg in (-1, 1):
        lf = [(0, -h + 10), (sg * 16, -h - 6), (sg * 34, -h - 4), (sg * 18, -h + 10)]
        o.fill(lf, col="sage", op=0.65)
        o.ink(lf, closed=True, k=0.7)
    if it.get("seed", True) and stage <= 1:
        o.fill(C((0, 30), 7, 0, 340, 10, 5)[:-1], col="gold", op=0.8)
    if stage >= 2:
        for sg, yy in ((-1, -h * 0.45), (1, -h * 0.65)):
            lf = [(0, yy), (sg * 14, yy - 12), (sg * 28, yy - 10), (sg * 14, yy + 2)]
            o.fill(lf, col="sage", op=0.6)
            o.ink(lf, closed=True, k=0.6)


@prim("flower")
def flower(cv, it):
    o = O(cv, it)
    o.ink([(0, 70), (2, 30), (0, 12)], 0.9)
    lf = [(1, 46), (18, 34), (30, 32), (16, 46)]
    o.fill(lf, col="sage", op=0.6)
    o.ink(lf, closed=True, k=0.6)
    n = it.get("petals", 6)
    for i in range(n):
        a = i * 360 / n
        c = add((0, -10), unit(a), 18)
        pet = C(c, 13, 0, 340, 12, 11)[:-1]
        o.fill(pet, col=o.col or "red", op=0.6)
        o.ink(C(c, 13, a + 100, a + 300, 12, 11), k=0.6, overshoot=0)
    o.fill(C((0, -10), 10, 0, 330, 10)[:-1], col="gold", op=0.9)
    o.ink(C((0, -10), 10, 0, 370, 14), k=0.6, smooth=False, overshoot=0)


@prim("grass")
def grass(cv, it):
    """Tufts of grass/crop along a row: at = left end, n, gap, h."""
    x0, y0 = P(it["at"])
    for i in range(it.get("n", 6)):
        x = x0 + i * it.get("gap", 30)
        h = it.get("h", 26) * cv.rng.uniform(0.8, 1.15)
        for dx in (-6, 0, 6):
            cv.stroke([(x + dx * 0.3, y0), (x + dx, y0 - h * (1 - abs(dx) / 20))], w=2.6, col=it.get("col", "sage"), overshoot=0, taper=(0.9, 0.2))
        if it.get("ear"):
            cv.wash(arc_pts((x, y0 - h - 6), 4, 0, 330, 8, 9)[:-1], col="gold", opacity=0.9, offset=(0, 0))


@prim("mountain")
def mountain(cv, it):
    o = O(cv, it)
    pk = [(-80, 50), (-40, -10), (-20, 6), (10, -55), (40, -8), (55, 4), (85, 50)]
    o.fill(pk, col=o.col or "ink", op=0.22, smooth=False)
    o.ink(pk, smooth=False, overshoot=1)
    snow = [(-4, -36), (10, -55), (24, -32), (16, -36), (9, -30), (2, -38)]
    o.fill(snow, col="paper", op=0.9, smooth=False)
    o.ink([(-4, -36), (2, -38), (9, -30), (16, -36), (24, -32)], k=0.5, smooth=False, overshoot=0)
    if it.get("flag"):
        o.ink([(10, -55), (10, -82)], 0.6)
        fl = [(10, -82), (30, -76), (10, -70)]
        o.fill(fl, col="red", op=0.8, smooth=False)
        o.ink(fl, k=0.5, closed=True, smooth=False)


@prim("island")
def island(cv, it):
    o = O(cv, it)
    hill = [(-70, 10), (-40, -14), (0, -22), (40, -12), (70, 10)]
    o.fill(hill + [(0, 14)], col="gold", op=0.5)
    o.ink(hill, 1.0)
    o.ink([(-6, -20), (-2, -50), (4, -70)], 0.8)
    for a in (-165, -125, -55, -15):
        tip = add((4, -70), unit(a), 34)
        mid = add((4, -70), unit(a), 17)
        lf = [(4, -70), add(mid, unit(a - 90), 7), tip, add(mid, unit(a + 90), 3)]
        o.fill(lf, col="sage", op=0.7)
        o.ink(lf, 0.6, closed=True)
    for k in range(2):
        y = 16 + k * 14
        o.ink([(x, y + 3 * math.sin(x / 9)) for x in range(-110 + k * 15, 111 - k * 15, 10)], k=0.6, col="sky", overshoot=0)


@prim("volcano")
def volcano(cv, it):
    o = O(cv, it)
    body = [(-80, 50), (-26, -34), (-12, -30), (0, -36), (14, -30), (26, -34), (80, 50)]
    o.fill(body, col="ink", op=0.25, smooth=False)
    o.ink(body, smooth=False)
    lava = [(-12, -32), (-20, 0), (-10, 4), (-4, 26), (6, -2), (14, -32)]
    o.fill(lava, col="red", op=0.75)
    for (x, y, r) in ((-20, -60, 14), (2, -76, 18), (26, -62, 13)):
        o.fill(C((x, y), r, 0, 340, 12)[:-1], col="ink", op=0.18)
        o.ink(C((x, y), r, 100, 400, 14), k=0.55, overshoot=0)
    for a in (-120, -90, -60):
        o.ink([add((0, -36), unit(a), 14), add((0, -36), unit(a), 30)], k=0.7, col="red", overshoot=0)


@prim("river")
def river(cv, it):
    """Winding stream from `from` to `to` (canvas coords), width w0 -> w1."""
    a, b = P(it["from"]), P(it["to"])
    w0, w1 = it.get("w0", 10), it.get("w1", 60)
    n = 30
    bend = it.get("bend", 60)
    pts = []
    for i in range(n + 1):
        t = i / n
        x = a[0] + (b[0] - a[0]) * t
        y = a[1] + (b[1] - a[1]) * t
        d = (b[1] - a[1], -(b[0] - a[0]))
        L = math.hypot(*d) or 1
        off = math.sin(t * math.pi * 1.6) * bend
        pts.append((x + d[0] / L * off, y + d[1] / L * off, w0 + (w1 - w0) * t))
    nrm = []
    for i in range(len(pts)):
        p0 = pts[max(0, i - 1)]
        p1 = pts[min(len(pts) - 1, i + 1)]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy) or 1
        nrm.append((-dy / L, dx / L))
    Lft = [(p[0] + nv[0] * p[2] / 2, p[1] + nv[1] * p[2] / 2) for p, nv in zip(pts, nrm)]
    Rgt = [(p[0] - nv[0] * p[2] / 2, p[1] - nv[1] * p[2] / 2) for p, nv in zip(pts, nrm)]
    cv.wash(Lft + Rgt[::-1], col="sky", opacity=0.45, smooth=False, jitter=1.0)
    cv.stroke(Lft, w=3.6)
    cv.stroke(Rgt, w=3.6)
    for i in range(4, n - 2, 6):
        p = pts[i]
        cv.stroke([(p[0] - 8, p[1]), (p[0] + 8, p[1] + 2)], w=2.0, col="sky", overshoot=0)


@prim("wave")
def wave(cv, it):
    """One big curling wave."""
    o = O(cv, it)
    crest = [(-80, 40), (-50, 10), (-10, -36), (30, -50), (58, -36), (60, -12), (44, -4), (36, -20), (20, -18), (14, 4), (30, 40)]
    o.fill(crest, col="sky", op=0.5)
    o.ink(crest, 1.1)
    o.ink([(-60, 14), (-30, -10), (0, -30)], 0.5)
    o.ink([(-90, 42), (80, 42)], 0.9)


@prim("drop")
def drop(cv, it):
    o = O(cv, it)
    pts = [(0, -40), (14, -14), (24, 8), (20, 26), (0, 36), (-20, 26), (-24, 8), (-14, -14)]
    o.fill(pts, col=o.col or "sky", op=0.6)
    o.ink(pts, closed=True)
    o.ink([(-10, 10), (-8, 22), (2, 28)], k=0.5, col="paper", overshoot=0)


@prim("fire")
def fire(cv, it):
    o = O(cv, it)
    outer = [(0, -60), (16, -30), (30, -38), (34, -6), (26, 26), (0, 36), (-26, 26), (-34, -2), (-24, -30), (-12, -18)]
    inner = [(0, -26), (12, -4), (14, 16), (0, 28), (-14, 16), (-10, -6)]
    o.fill(outer, col="red", op=0.7)
    o.fill(inner, col="gold", op=0.85)
    o.ink(outer, closed=True)
    o.ink(inner, closed=True, k=0.55)
    if it.get("logs", True):
        o.ink([(-38, 46), (36, 30)], 1.6)
        o.ink([(-36, 30), (38, 46)], 1.6)


@prim("candle")
def candle(cv, it):
    o = O(cv, it)
    body = [(-14, -20), (14, -20), (14, 50), (-14, 50)]
    o.fill(body, col="paper", op=0.9, smooth=False)
    o.fill(body, col="gold", op=0.2, smooth=False)
    o.ink(body, closed=True, smooth=False)
    o.ink([(-14, -20), (-6, -12), (0, -20)], k=0.6)
    o.ink([(0, -20), (0, -30)], 0.6)
    fl = [(0, -64), (9, -42), (6, -32), (0, -28), (-6, -32), (-9, -42)]
    o.fill(fl, col="gold", op=0.9)
    o.fill([(0, -52), (4, -38), (0, -32), (-4, -38)], col="red", op=0.6)
    o.ink(fl, closed=True, k=0.6)
    if it.get("glow", True):
        for a in range(-160, -10, 30):
            o.ink([add((0, -44), unit(a), 26), add((0, -44), unit(a), 38)], k=0.5, col="gold", overshoot=0)
    o.ink([(-28, 50), (28, 50)], 1.0)


@prim("bulb")
def bulb(cv, it):
    o = O(cv, it)
    g = C((0, -14), 30, 140, 400, 30)
    o.fill(g + [(12, 24), (-12, 24)], col="gold", op=0.55 if it.get("on", True) else 0.1)
    o.ink([(-12, 24), (-14, 12)] + g + [(14, 12), (12, 24)], 1.0)
    o.ink([(-12, 26), (12, 26)], 0.8)
    o.ink([(-11, 33), (11, 33)], 0.8)
    o.ink([(-6, 40), (6, 40)], 0.8)
    o.ink([(-6, 22), (-6, 0), (0, -8), (6, 0), (6, 22)], k=0.45)
    if it.get("on", True):
        for a in range(-170, 10, 30):
            o.ink([add((0, -14), unit(a), 40), add((0, -14), unit(a), 54)], k=0.7, col="red", overshoot=0)


# ================================================================= things in hand
@prim("key")
def key(cv, it):
    o = O(cv, it)
    ring(o, (-38, 0), 16, 1.0, fill="gold", op=0.6)
    o.ink(C((-38, 0), 6, 0, 370, 12), k=0.6, smooth=False, overshoot=0)
    o.ink([(-22, -4), (50, -4)], 0.9)
    o.ink([(-22, 4), (50, 4)], 0.9)
    o.ink([(50, -4), (50, 4)], 0.8)
    o.ink([(34, 4), (34, 18), (40, 18), (40, 4)], k=0.8, smooth=False)
    o.ink([(22, 4), (22, 14), (28, 14), (28, 4)], k=0.8, smooth=False)
    o.fill([(-22, -4), (50, -4), (50, 4), (-22, 4)], col="gold", op=0.55, smooth=False)


@prim("lock")
def lock(cv, it):
    o = O(cv, it)
    open_ = it.get("open", False)
    sh = C((0, -10), 22, 180, 360, 16)
    if open_:
        sh = [(x + 0, y - 18) for x, y in C((0, -10), 22, 180, 360, 16)]
        sh = [(-22, -28)] + sh[1:] + [(22, -10)]
        o.ink([(-22, -28), (-22, -22)], 0.9)
    o.ink([(-22, -2)] + sh + [(22, -2)] if not open_ else sh, 1.1)
    body = [(-34, -4), (34, -4), (34, 44), (-34, 44)]
    o.fill(body, col=o.col or "gold", op=0.6, smooth=False)
    o.ink(body, closed=True, smooth=False)
    o.dot((0, 14), 5)
    o.ink([(0, 16), (0, 30)], 0.8)


@prim("coin")
def coin(cv, it):
    """Stack of coins (cylinder) seen slightly from above."""
    o = O(cv, it)
    n = it.get("stack", 1)
    h = 8 * n
    top = -h
    side = [(-30, top)] + [(x, y + h) for x, y in C((0, top), 30, 180, 0, 16, 11)] + [(30, top)]
    o.fill([(-30, top), (-30, 0)] + C((0, 0), 30, 180, 0, 16, 11) + [(30, top)], col="gold", op=0.7, smooth=False)
    o.ink([(-30, top), (-30, 0)], 0.8)
    o.ink([(30, top), (30, 0)], 0.8)
    for i in range(n + 1):
        o.ink(C((0, top + i * 8), 30, 0, 180, 16, 11), k=0.8 if i == n else 0.45, overshoot=0)
    o.fill(C((0, top), 30, 0, 340, 16, 11)[:-1], col="gold", op=0.85)
    o.ink(C((0, top), 30, -5, 365, 30, 11), k=0.85, smooth=False, overshoot=0)
    o.ink([(-6, top - 4), (6, top - 4), (6, top + 4), (-6, top + 4), (-6, top - 4)], k=0.4, smooth=False, overshoot=0)


@prim("coin_face")
def coin_face(cv, it):
    """Single coin seen face-on."""
    o = O(cv, it)
    ring(o, (0, 0), 30, 1.0, fill="gold", op=0.85)
    ring(o, (0, 0), 22, 0.45)
    sq = [(-8, -8), (8, -8), (8, 8), (-8, 8)]
    o.fill(sq, col="paper", op=0.95, smooth=False)
    o.ink(sq + [sq[0]], k=0.55, smooth=False, overshoot=0)


@prim("moneybag")
def moneybag(cv, it):
    o = O(cv, it)
    bag = [(-12, -34), (-26, -10), (-40, 20), (-34, 44), (0, 52), (34, 44), (40, 20), (26, -10), (12, -34)]
    o.fill(bag, col="gold", op=0.6)
    o.ink(bag, 1.1)
    o.ink([(-16, -36), (-4, -30), (8, -36), (18, -32)], 0.9)
    o.ink([(-12, -46), (-12, -34)], 0.7)
    o.ink([(12, -46), (12, -34)], 0.7)
    o.ink([(-20, -50), (-12, -46), (0, -44), (12, -46), (20, -50)], 0.8)
    coin_face(cv, {"at": tf([(0, 16)], o.at, o.s, o.ang, o.flip)[0], "scale": o.s * 0.6})


@prim("tag")
def tag(cv, it):
    o = O(cv, it)
    pts = [(-40, -20), (24, -20), (44, 0), (24, 20), (-40, 20)]
    o.fill(pts, col=o.col or "gold", op=0.6, smooth=False)
    o.ink(pts, closed=True, smooth=False)
    ring(o, (24, 0), 5, 0.5)
    o.ink([(24, 0), (40, -16), (56, -40)], 0.55)
    for y in it.get("lines", [-6, 6]):
        o.ink([(-30, y), (6, y)], 0.45, overshoot=0)


@prim("gift")
def gift(cv, it):
    o = O(cv, it)
    box = [(-38, -14), (38, -14), (38, 40), (-38, 40)]
    lid = [(-44, -30), (44, -30), (44, -14), (-44, -14)]
    o.fill(box, col=o.col or "gold", op=0.55, smooth=False)
    o.fill(lid, col=o.col or "gold", op=0.65, smooth=False)
    o.fill([(-7, -30), (7, -30), (7, 40), (-7, 40)], col="red", op=0.7, smooth=False)
    o.ink(box, closed=True, smooth=False)
    o.ink(lid, closed=True, smooth=False)
    o.ink([(-7, -30), (-7, 40)], 0.6)
    o.ink([(7, -30), (7, 40)], 0.6)
    for sg in (-1, 1):
        bow = [(0, -30), (sg * 14, -48), (sg * 28, -44), (sg * 18, -32), (0, -30)]
        o.fill(bow, col="red", op=0.7)
        o.ink(bow, 0.8)


@prim("bread")
def bread(cv, it):
    o = O(cv, it)
    loaf = [(-50, 20), (-54, -2), (-40, -22), (-10, -30), (24, -28), (48, -14), (54, 6), (48, 22)]
    o.fill(loaf, col="gold", op=0.75)
    o.ink(loaf + [(-50, 20)], 1.1)
    for x in (-28, -6, 16, 36):
        o.ink([(x - 8, -10), (x + 6, -20)], 0.6, col="red")
    if it.get("broken"):
        o.ink([(56, 12), (66, -6), (60, -20)], 0.8)


@prim("knife")
def knife(cv, it):
    o = O(cv, it)
    blade = [(-6, -6), (52, -6), (64, 0), (54, 6), (-6, 6)]
    o.fill(blade, col="sky", op=0.3, smooth=False)
    o.ink(blade, closed=True, smooth=False)
    h = [(-52, -8), (-6, -8), (-6, 8), (-52, 8)]
    o.fill(h, col="red", op=0.6, smooth=False)
    o.ink(h, closed=True, smooth=False)
    o.dot((-36, 0), 2.5)
    o.dot((-20, 0), 2.5)


@prim("sword")
def sword(cv, it):
    o = O(cv, it)
    blade = [(-20, -5), (70, -5), (84, 0), (70, 5), (-20, 5)]
    o.fill(blade, col="sky", op=0.3, smooth=False)
    o.ink(blade, closed=True, smooth=False)
    o.ink([(-20, -18), (-20, 18)], 1.4)
    o.ink([(-22, 0), (-50, 0)], 1.6)
    o.dot((-54, 0), 6)
    o.fill([(-20, -18), (-16, -18), (-16, 18), (-20, 18)], col="gold", op=0.8, smooth=False)


@prim("spear")
def spear(cv, it):
    o = O(cv, it)
    o.ink([(-90, 0), (64, 0)], 0.9)
    tip = [(60, -8), (92, 0), (60, 8)]
    o.fill(tip, col="sky", op=0.4, smooth=False)
    o.ink(tip, closed=True, smooth=False, k=0.8)


@prim("shield")
def shield(cv, it):
    o = O(cv, it)
    pts = [(-36, -40), (0, -48), (36, -40), (34, 4), (20, 30), (0, 46), (-20, 30), (-34, 4)]
    o.fill(pts, col=o.col or "red", op=0.6)
    o.ink(pts, closed=True, k=1.1)
    o.ink([(0, -44), (0, 42)], 0.6)
    o.ink([(-34, -6), (34, -6)], 0.6)


@prim("helmet")
def helmet(cv, it):
    o = O(cv, it)
    dome = C((0, 0), 26, 180, 360, 16)
    o.fill(dome + [(26, 6), (-26, 6)], col="gold", op=0.6)
    o.ink([(-30, 6)] + dome + [(30, 6)], 1.0)
    o.ink([(-30, 6), (30, 6)], 1.0)
    o.ink([(0, -26), (-4, -40), (6, -44)], 0.9, col="red")


@prim("hammer")
def hammer(cv, it):
    o = O(cv, it)
    o.fill([(-4, -20), (4, -20), (4, 56), (-4, 56)], col="gold", op=0.6, smooth=False)
    o.ink([(-4, -20), (-4, 56), (4, 56), (4, -20)], 0.9, smooth=False)
    head = [(-30, -38), (26, -38), (30, -30), (26, -20), (-30, -20)]
    o.fill(head, col="ink", op=0.45, smooth=False)
    o.ink(head, closed=True, smooth=False)


@prim("gavel")
def gavel(cv, it):
    o = O(cv, it)
    o.ink([(0, -6), (0, 56)], 1.1)
    head = [(-30, -30), (30, -30), (30, -6), (-30, -6)]
    o.fill(head, col="red", op=0.55, smooth=False)
    o.ink(head, closed=True, smooth=False)
    o.ink([(-22, -30), (-22, -6)], 0.5)
    o.ink([(22, -30), (22, -6)], 0.5)


@prim("nail")
def nail(cv, it):
    o = O(cv, it)
    o.ink([(-12, -40), (12, -40)], 1.4)
    o.ink([(0, -40), (0, 30), (0, 42)], 1.0)
    o.ink([(-3, 30), (0, 42), (3, 30)], 0.6)


@prim("stake")
def stake(cv, it):
    o = O(cv, it)
    pts = [(-8, -50), (8, -50), (8, 30), (0, 48), (-8, 30)]
    o.fill(pts, col="gold", op=0.6, smooth=False)
    o.ink(pts, closed=True, smooth=False)


@prim("pen")
def pen(cv, it):
    """Quill pen; tip at local (0, 50)."""
    o = O(cv, it)
    vane = [(0, 50), (-6, 20), (-18, -20), (-10, -60), (4, -40), (10, -6), (6, 26)]
    o.fill(vane, col="gold", op=0.4)
    o.ink(vane, closed=True, k=0.9)
    o.ink([(0, 50), (-4, 10), (-10, -50)], 0.6)
    for y in (-30, -14, 2):
        o.ink([(-6, y), (-16, y - 8)], 0.4, overshoot=0)


@prim("brush")
def brush(cv, it):
    o = O(cv, it)
    o.fill([(-3, -60), (3, -60), (4, 10), (-4, 10)], col="red", op=0.6, smooth=False)
    o.ink([(-3, -60), (-4, 10), (4, 10), (3, -60)], 0.8, smooth=False)
    tip = [(-6, 10), (6, 10), (4, 34), (0, 46), (-4, 34)]
    o.fill(tip, col="ink", op=0.7)
    o.ink(tip, closed=True, k=0.7)


@prim("paper")
def paper_sheet(cv, it):
    """Sheet with scribble lines (no text). lines: n; seal: true adds a red seal."""
    o = O(cv, it)
    pts = [(-40, -50), (40, -50), (40, 50), (-40, 50)]
    o.fill(pts, col=o.col or "paper", op=0.95, smooth=False)
    if o.col and o.col != "paper":
        pass
    else:
        o.fill(pts, col="gold", op=0.15, smooth=False)
    o.ink(pts, closed=True, smooth=False)
    for i in range(it.get("lines", 5)):
        y = -34 + i * 14
        xe = 28 - (14 if i == it.get("lines", 5) - 1 else 0)
        o.ink([(-28 + k * 4, y + (1.5 if k % 2 else -1.5)) for k in range(int((xe + 28) / 4) + 1)], k=0.38, overshoot=0, wobble=0.4)
    if it.get("seal"):
        o.fill(C((22, 34), 10, 0, 330, 10)[:-1], col="red", op=0.85)
    if it.get("fold"):
        o.ink([(-40, 0), (40, 0)], 0.45)


@prim("scroll")
def scroll(cv, it):
    o = O(cv, it)
    body = [(-44, -34), (44, -34), (44, 34), (-44, 34)]
    o.fill(body, col="gold", op=0.25, smooth=False)
    o.ink([(-44, -34), (44, -34)], 0.9)
    o.ink([(-44, 34), (44, 34)], 0.9)
    for x in (-44, 44):
        o.fill(C((x, 0), 9, 0, 340, 12, 38)[:-1], col="gold", op=0.6)
        o.ink(C((x, 0), 9, -90, 272, 20, 38), k=0.9, smooth=False, overshoot=0)
    for i in range(it.get("lines", 4)):
        y = -20 + i * 13
        o.ink([(-28, y), (28, y + 1)], 0.35, overshoot=0)


@prim("envelope")
def envelope(cv, it):
    o = O(cv, it)
    b = [(-46, -30), (46, -30), (46, 30), (-46, 30)]
    o.fill(b, col="paper", op=0.9, smooth=False)
    o.fill(b, col="gold", op=0.25, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.ink([(-46, -30), (0, 4), (46, -30)], 0.9, smooth=False)
    o.fill(C((0, 4), 7, 0, 330, 10)[:-1], col="red", op=0.9)


@prim("tablet")
def tablet(cv, it):
    """Stone tablet (laws) with rows of marks."""
    o = O(cv, it)
    pts = [(-40, 50), (-40, -30), (-30, -48), (0, -54), (30, -48), (40, -30), (40, 50)]
    o.fill(pts, col="ink", op=0.2)
    o.ink(pts + [(-40, 50)], 1.0)
    for i in range(5):
        y = -30 + i * 15
        o.ink([(-26, y), (26, y)], 0.4, overshoot=0)


@prim("flag")
def flag(cv, it):
    o = O(cv, it)
    o.ink([(-30, 60), (-30, -60)], 1.0)
    f = [(-30, -60), (0, -66), (24, -54), (50, -60), (50, -18), (24, -12), (0, -24), (-30, -18)]
    o.fill(f, col=o.col or "red", op=0.7)
    o.ink(f, closed=True, k=0.85)
    o.dot((-30, -62), 4)


@prim("signpost")
def signpost(cv, it):
    o = O(cv, it)
    o.ink([(0, 70), (0, -60)], 1.1)
    for y, d, col in ((-44, 1, "gold"), (-12, -1, "red")):
        b = [(0, y - 12), (d * 52, y - 12), (d * 66, y), (d * 52, y + 12), (0, y + 12)]
        o.fill(b, col=col, op=0.6, smooth=False)
        o.ink(b, closed=True, smooth=False, k=0.85)


@prim("wheel")
def wheel(cv, it):
    o = O(cv, it)
    ring(o, (0, 0), 46, 1.2)
    ring(o, (0, 0), 38, 0.6)
    o.fill(C((0, 0), 46, 0, 340, 20)[:-1], col=o.col or "gold", op=0.25)
    n = it.get("spokes", 8)
    for i in range(n):
        o.ink([add((0, 0), unit(i * 360 / n), 8), add((0, 0), unit(i * 360 / n), 38)], 0.7, overshoot=0)
    ring(o, (0, 0), 8, 0.8, fill="red", op=0.6)
    if it.get("spin"):
        o.ink(C((0, 0), 60, -60, 30, 12), 0.7, col="red")
        o.ink(C((0, 0), 60, 120, 210, 12), 0.7, col="red")


@prim("helm")
def helm(cv, it):
    """Ship's steering wheel."""
    o = O(cv, it)
    ring(o, (0, 0), 34, 1.1, fill="gold", op=0.35)
    ring(o, (0, 0), 8, 0.8, fill="red", op=0.6)
    for i in range(8):
        a = i * 45
        o.ink([add((0, 0), unit(a), 8), add((0, 0), unit(a), 52)], 0.9, overshoot=0)
        o.dot(add((0, 0), unit(a), 54), 4.5)


@prim("gear")
def gear(cv, it):
    o = O(cv, it)
    n = it.get("teeth", 10)
    pts = []
    for i in range(n):
        a = i * 360 / n
        for da, r in ((-9, 34), (-6, 44), (6, 44), (9, 34)):
            pts.append(add((0, 0), unit(a + da), r))
    o.fill(pts, col=o.col or "gold", op=0.55, smooth=False)
    o.ink(pts, closed=True, smooth=False, k=0.9)
    ring(o, (0, 0), 12, 0.8)


@prim("bridge")
def bridge(cv, it):
    o = O(cv, it)
    deck = [(-110, -20), (110, -20)]
    o.ink(deck, 1.1)
    o.ink([(-110, -10), (110, -10)], 0.8)
    arch = C((0, 50), 80, 180, 360, 20, 52)
    o.ink([(-110, -10), (-80, 50)], 0.9)
    o.ink([(110, -10), (80, 50)], 0.9)
    o.ink(arch, 1.0)
    o.fill([(-110, -20), (110, -20), (110, -10), (80, 50)] + arch[::-1] + [(-80, 50), (-110, -10)], col="gold", op=0.45, smooth=False)
    for x in range(-100, 101, 25):
        o.ink([(x, -20), (x, -36)], 0.5, overshoot=0)
    o.ink([(-104, -36), (104, -36)], 0.6)
    for k in range(2):
        y = 38 + k * 12
        o.ink([(x, y + 3 * math.sin(x / 8)) for x in range(-70 + k * 10, 71 - k * 10, 8)], 0.5, col="sky", overshoot=0)


@prim("cup")
def cup(cv, it):
    o = O(cv, it)
    body = [(-28, -30), (28, -30), (24, 30), (-24, 30)]
    o.fill(body, col=o.col or "red", op=0.55, smooth=False)
    o.ink([(-28, -30), (-24, 30), (24, 30), (28, -30)], smooth=False)
    o.ink(C((0, -30), 28, 0, 360, 20, 6), 0.8, smooth=False, overshoot=0)
    o.ink(C((32, 0), 14, -80, 80, 10), 0.9)
    if it.get("steam"):
        for x in (-10, 6):
            o.ink([(x, -42), (x - 6, -54), (x + 4, -66), (x - 2, -78)], 0.55)


@prim("pot")
def pot(cv, it):
    """Clay jar / pot with handles (pot = 罐)."""
    o = O(cv, it)
    body = [(-18, -46), (-16, -36), (-40, -10), (-42, 18), (-26, 44), (26, 44), (42, 18), (40, -10), (16, -36), (18, -46)]
    o.fill(body, col=o.col or "red", op=0.55)
    o.ink(body, 1.1)
    o.ink(C((0, -46), 18, 0, 360, 16, 5), 0.8, smooth=False, overshoot=0)
    o.ink([(-40, -2), (-52, -14), (-46, -30), (-26, -30)], 0.8)
    o.ink([(40, -2), (52, -14), (46, -30), (26, -30)], 0.8)
    o.ink([(-36, 4), (36, 4)], 0.45, col="gold")
    o.ink([(-32, 16), (32, 16)], 0.45, col="gold")
    if it.get("steam"):
        for x in (-8, 8):
            o.ink([(x, -56), (x - 6, -68), (x + 4, -80), (x - 2, -92)], 0.55)


@prim("bottle")
def bottle(cv, it):
    o = O(cv, it)
    b = [(-8, -50), (-8, -30), (-26, -14), (-26, 46), (26, 46), (26, -14), (8, -30), (8, -50)]
    o.fill(b, col="sky", op=0.35, smooth=False)
    o.ink(b, smooth=False)
    o.fill([(-10, -60), (10, -60), (10, -50), (-10, -50)], col="red", op=0.7, smooth=False)
    o.ink([(-10, -60), (10, -60), (10, -50), (-10, -50), (-10, -60)], 0.7, smooth=False)
    lab = [(-26, 0), (26, 0), (26, 30), (-26, 30)]
    o.fill(lab, col="paper", op=0.9, smooth=False)
    o.fill([(-4, 4), (4, 4), (4, 12), (12, 12), (12, 20), (4, 20), (4, 28), (-4, 28), (-4, 20), (-12, 20), (-12, 12), (-4, 12)], col="red", op=0.85, smooth=False)


@prim("bandage")
def bandage(cv, it):
    o = O(cv, it)
    b = [(-48, -14), (48, -14), (48, 14), (-48, 14)]
    o.fill(b, col="gold", op=0.5, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.fill([(-16, -14), (16, -14), (16, 14), (-16, 14)], col="paper", op=0.9, smooth=False)
    o.ink([(-16, -14), (-16, 14)], 0.6)
    o.ink([(16, -14), (16, 14)], 0.6)
    for x in (-36, -28, 28, 36):
        o.dot((x, -4), 1.6)
        o.dot((x, 5), 1.6)


@prim("eye_small")
def eye_small(cv, it):
    """Tiny almond eye symbol (for icons, bubbles)."""
    o = O(cv, it)
    o.ink([(-24, 0), (0, -14), (24, 0)], 0.8)
    o.ink([(-24, 0), (0, 14), (24, 0)], 0.8)
    ring(o, (0, 0), 8, 0.6, fill="gold", op=0.8)
    o.dot((0, 0), 3.5)


@prim("magnifier")
def magnifier(cv, it):
    o = O(cv, it)
    ring(o, (0, 0), 30, 1.2, fill="sky", op=0.25)
    o.ink([(-14, -10), (-6, -18)], 0.6, col="paper")
    h = [(20, 20), (54, 54)]
    o.ink(h, 2.2)
    o.ink([(22, 22), (52, 52)], 1.0, col="red")


@prim("telescope")
def telescope(cv, it):
    o = O(cv, it)
    tube = [(-46, 6), (40, -30), (46, -16), (-40, 20)]
    o.fill(tube, col="gold", op=0.6, smooth=False)
    o.ink(tube, closed=True, smooth=False)
    o.ink([(30, -26), (36, -12)], 0.7)
    o.ink([(-6, 4), (-30, 60)], 0.9)
    o.ink([(-6, 4), (0, 62)], 0.9)
    o.ink([(-6, 4), (22, 58)], 0.9)


@prim("ruler")
def ruler(cv, it):
    o = O(cv, it)
    b = [(-70, -12), (70, -12), (70, 12), (-70, 12)]
    o.fill(b, col=o.col or "gold", op=0.6, smooth=False)
    o.ink(b, closed=True, smooth=False)
    for i in range(15):
        x = -64 + i * 9.1
        o.ink([(x, -12), (x, -12 + (10 if i % 5 == 0 else 5))], 0.45, overshoot=0)


@prim("square_tool")
def square_tool(cv, it):
    """Carpenter's square (L)."""
    o = O(cv, it)
    pts = [(-40, -60), (-24, -60), (-24, 40), (60, 40), (60, 56), (-40, 56)]
    o.fill(pts, col="gold", op=0.6, smooth=False)
    o.ink(pts, closed=True, smooth=False)
    for i in range(1, 9):
        o.ink([(-24 + i * 9.5, 40), (-24 + i * 9.5, 46)], 0.4, overshoot=0)
        o.ink([(-24, 40 - i * 10), (-30, 40 - i * 10)], 0.4, overshoot=0)
    o.fill([(-20, 36), (-12, 36), (-12, 28), (-20, 28)], col="red", op=0.8, smooth=False)


@prim("thermometer")
def thermometer(cv, it):
    o = O(cv, it)
    lvl = it.get("level", 0.7)
    tube = [(-8, 36), (-8, -56)] + C((0, -56), 8, 180, 360, 8) + [(8, 36)]
    o.ink(tube, 0.9)
    ring(o, (0, 46), 14, 0.9, fill="red", op=0.85)
    top = 36 - lvl * 90
    o.fill([(-4, 38), (-4, top), (4, top), (4, 38)], col="red", op=0.85, smooth=False)
    for i in range(6):
        y = 26 - i * 15
        o.ink([(10, y), (18, y)], 0.4, overshoot=0)


@prim("tombstone")
def tombstone(cv, it):
    o = O(cv, it)
    pts = [(-34, 50), (-34, -10)] + C((0, -10), 34, 180, 360, 16) + [(34, 50)]
    o.fill(pts, col="ink", op=0.25)
    o.ink(pts, 1.1)
    o.ink([(-16, -12), (16, -12)], 0.5, overshoot=0)
    o.ink([(-18, 2), (18, 2)], 0.5, overshoot=0)
    o.ink([(-60, 50), (60, 50)], 0.9)
    flower(cv, {"at": tf([(-46, 34)], o.at, o.s, o.ang, o.flip)[0], "scale": o.s * 0.28})
    for x in (-50, 46):
        o.ink([(x, 50), (x - 4, 40)], 0.45, col="sage", overshoot=0)
        o.ink([(x + 4, 50), (x + 6, 42)], 0.45, col="sage", overshoot=0)


@prim("city")
def city(cv, it):
    o = O(cv, it)
    blds = it.get("blds", [(-110, 70, 70), (-62, 40, 110), (-26, 50, 80), (20, 36, 130), (54, 50, 90), (100, 40, 60)])
    for i, (x, bw, bh) in enumerate(blds):
        b = [(x, 50), (x, 50 - bh), (x + bw, 50 - bh), (x + bw, 50)]
        o.fill(b, col=("gold", "red", "sky")[i % 3], op=0.4, smooth=False)
        o.ink(b, smooth=False, k=0.9)
        for wy in range(int(50 - bh + 14), 40, 20):
            for wx in range(int(x + 8), int(x + bw - 10), 14):
                o.fill([(wx, wy), (wx + 7, wy), (wx + 7, wy + 9), (wx, wy + 9)], col="ink", op=0.35, smooth=False)
    o.ink([(-130, 50), (130, 50)], 1.0)


@prim("tent")
def tent(cv, it):
    o = O(cv, it)
    t = [(-70, 40), (0, -50), (70, 40)]
    o.fill(t, col=o.col or "red", op=0.55, smooth=False)
    o.ink(t, smooth=False)
    o.ink([(-70, 40), (70, 40)], 0.9)
    door = [(-18, 40), (0, -4), (18, 40)]
    o.fill(door, col="ink", op=0.4, smooth=False)
    o.ink(door, 0.7, smooth=False)
    o.ink([(0, -50), (-6, -66)], 0.7)
    o.fill([(-6, -66), (14, -62), (-4, -56)], col="gold", op=0.9, smooth=False)


@prim("temple")
def temple(cv, it):
    o = O(cv, it)
    roof = [(-70, -30), (0, -70), (70, -30)]
    o.fill(roof, col="gold", op=0.55, smooth=False)
    o.ink(roof + [(-70, -30)], smooth=False)
    o.ink([(-66, -22), (66, -22)], 1.0)
    for x in (-50, -24, 2, 28, 52):
        o.ink([(x - 4, -20), (x - 4, 38)], 0.8)
        o.ink([(x + 6, -20), (x + 6, 38)], 0.8)
    o.ink([(-70, 40), (70, 40)], 1.1)
    o.ink([(-78, 50), (78, 50)], 1.0)
    o.fill([(-78, 38), (78, 38), (78, 50), (-78, 50)], col="ink", op=0.15, smooth=False)


@prim("altar")
def altar(cv, it):
    o = O(cv, it)
    b = [(-40, -10), (40, -10), (34, 40), (-34, 40)]
    o.fill(b, col="gold", op=0.5, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.ink([(-48, -10), (48, -10)], 1.2)
    fire(cv, {"at": tf([(0, -36)], o.at, o.s, o.ang, o.flip)[0], "scale": o.s * 0.5, "logs": False})


@prim("chair")
def chair(cv, it):
    o = O(cv, it)
    o.ink([(-24, -60), (-24, 50)], 1.0)
    o.ink([(-24, 6), (30, 6)], 1.1)
    o.ink([(30, 6), (30, 50)], 1.0)
    o.ink([(-14, 6), (-14, 50)], 0.7)
    o.fill([(-26, -2), (32, -2), (32, 8), (-26, 8)], col="gold", op=0.7, smooth=False)
    o.fill([(-28, -60), (-20, -60), (-20, 6), (-28, 6)], col="gold", op=0.5, smooth=False)


@prim("bed")
def bed(cv, it):
    o = O(cv, it)
    o.ink([(-90, -30), (-90, 40)], 1.1)
    o.ink([(90, -6), (90, 40)], 1.1)
    o.ink([(-90, 20), (90, 20)], 1.0)
    m = [(-88, 0), (88, 0), (88, 20), (-88, 20)]
    o.fill(m, col="paper", op=0.6, smooth=False)
    pil = [(-82, -16), (-46, -18), (-42, 0), (-82, 0)]
    o.fill(pil, col="gold", op=0.4)
    o.ink(pil, closed=True, k=0.7)
    bl = [(-40, -10), (86, -8), (88, 20), (-40, 20)]
    o.fill(bl, col=o.col or "red", op=0.5)
    o.ink([(-40, 20), (-40, -10), (20, -14), (86, -8), (88, 20)], 0.9)


@prim("ladder")
def ladder(cv, it):
    o = O(cv, it)
    h = it.get("h", 120)
    o.ink([(-22, h / 2), (-22, -h / 2)], 1.0)
    o.ink([(22, h / 2), (22, -h / 2)], 1.0)
    for y in np.arange(-h / 2 + 12, h / 2, 22):
        o.ink([(-22, y), (22, y)], 0.8, overshoot=0)


@prim("stairs")
def stairs(cv, it):
    o = O(cv, it)
    n = it.get("n", 5)
    sw, sh = it.get("step", [34, 26])
    pts = [(-n * sw / 2, n * sh / 2)]
    x, y = -n * sw / 2, n * sh / 2
    for i in range(n):
        y -= sh
        pts.append((x, y))
        x += sw
        pts.append((x, y))
    pts.append((x, n * sh / 2))
    o.fill(pts, col=o.col or "gold", op=0.5, smooth=False)
    o.ink(pts[:-1], smooth=False)
    o.ink([pts[-1], pts[0]], 0.9)


@prim("target")
def target(cv, it):
    o = O(cv, it)
    for r, col in ((48, "paper"), (36, "red"), (24, "paper"), (12, "red")):
        o.fill(C((0, 0), r, 0, 340, 20)[:-1], col=col, op=0.6 if col == "red" else 0.9)
        ring(o, (0, 0), r, 0.7)
    if it.get("arrow", True):
        o.ink([(4, -4), (60, -58)], 0.9)
        o.ink([(52, -56), (62, -64), (66, -50)], 0.7, col="red")


@prim("ballot")
def ballot(cv, it):
    o = O(cv, it)
    paper_sheet(cv, {"at": tf([(0, -50)], o.at, o.s, o.ang, o.flip)[0], "scale": o.s * 0.55, "lines": 3})
    b = [(-44, -16), (44, -16), (44, 50), (-44, 50)]
    o.fill(b, col="gold", op=0.6, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.fill([(-24, -16), (24, -16), (24, -8), (-24, -8)], col="ink", op=0.7, smooth=False)
    o.fill([(-10, 10), (10, 10), (10, 30), (-10, 30)], col="red", op=0.6, smooth=False)


@prim("crown")
def crown(cv, it):
    o = O(cv, it)
    pts = [(-40, 20), (-44, -24), (-22, 0), (0, -34), (22, 0), (44, -24), (40, 20)]
    o.fill(pts, col="gold", op=0.8, smooth=False)
    o.ink(pts + [(-40, 20)], smooth=False)
    for x, y in ((-44, -28), (0, -38), (44, -28)):
        o.dot((x, y), 4.5, col="red")
    o.ink([(-40, 10), (40, 10)], 0.6)


@prim("chain")
def chain(cv, it):
    """Chain of links along a straight line from `a` to `b` (canvas); broken: index of missing link."""
    a, b = P(it["a"]), P(it["b"])
    n = it.get("n", 6)
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    step = L / n
    for i in range(n):
        if i == it.get("broken", -1):
            continue
        c = lerp(a, b, (i + 0.5) / n)
        o = O(cv, {"at": c, "ang": ang, "w": it.get("w", 4.2)})
        rx = step * 0.62
        ry = step * (0.32 if i % 2 == 0 else 0.12)
        o.fill(C((0, 0), rx, 0, 340, 16, ry + 3)[:-1], col=it.get("col", "gold"), op=0.45) if i % 2 == 0 else None
        o.ink(C((0, 0), rx, -90, 272, 30, ry + 3), smooth=False, overshoot=0)
        if i % 2 == 0:
            o.ink(C((0, 0), rx - 7, -90, 272, 26, max(2, ry - 4)), k=0.5, smooth=False, overshoot=0)


@prim("knot")
def knot(cv, it):
    o = O(cv, it)
    rope_ = lambda pts, c=None: REG["rope"](cv, {"pts": [list(q) for q in o.T(pts)], "thick": 9 * o.s ** 0.6, "col": c or it.get("col", "gold")})
    rope_([(-90, 6), (-40, 4), (-10, -6)])
    rope_([(-10, -6), (14, -30), (30, -6), (6, 14), (-20, 0)])
    rope_([(14, 6), (50, 4), (90, 8)], it.get("col2"))


@prim("thread")
def thread(cv, it):
    """Needle with thread trailing along pts (canvas)."""
    pts = [P(q) for q in it["pts"]]
    cv.stroke(pts, w=2.6, col=it.get("col", "red"))
    tip = pts[-1]
    a = math.atan2(tip[1] - pts[-2][1], tip[0] - pts[-2][0])
    d = (math.cos(a), math.sin(a))
    st = (tip[0] - d[0] * 10, tip[1] - d[1] * 10)
    en = (tip[0] + d[0] * 50, tip[1] + d[1] * 50)
    cv.stroke([st, en], w=3.4, overshoot=0, taper=(0.9, 0.1))
    cv.stroke(arc_pts((tip[0] - d[0] * 4, tip[1] - d[1] * 4), 4, 0, 370, 10), w=1.8, overshoot=0, smooth=False)


@prim("weave")
def weave(cv, it):
    """Woven cloth square: alternating over/under bands."""
    o = O(cv, it)
    n = it.get("n", 6)
    sz = 100 / n
    for i in range(n):
        y = -50 + i * sz
        o.fill([(-50, y + 2), (50, y + 2), (50, y + sz - 2), (-50, y + sz - 2)], col="gold", op=0.55, smooth=False)
        x = -50 + i * sz
        o.fill([(x + 2, -50), (x + sz - 2, -50), (x + sz - 2, 50), (x + 2, 50)], col="red", op=0.35, smooth=False)
    for i in range(n):
        for j in range(n):
            if (i + j) % 2 == 0:
                x, y = -50 + j * sz, -50 + i * sz
                o.ink([(x + 3, y + sz / 2), (x + sz - 3, y + sz / 2)], 0.35, overshoot=0)
            else:
                x, y = -50 + j * sz, -50 + i * sz
                o.ink([(x + sz / 2, y + 3), (x + sz / 2, y + sz - 3)], 0.35, overshoot=0)
    o.ink([(-50, -50), (50, -50), (50, 50), (-50, 50)], closed=True, smooth=False)


@prim("globe")
def globe(cv, it):
    o = O(cv, it)
    ring(o, (0, 0), 48, 1.1, fill=o.col or "sky", op=0.35)
    o.ink([(16 * math.cos(math.radians(a)), 48 * math.sin(math.radians(a))) for a in range(-90, 271, 15)], 0.5, smooth=True, overshoot=0)
    o.ink([(0, -48), (0, 48)], 0.5)
    for y in (-24, 0, 24):
        r = math.sqrt(48 ** 2 - y * y)
        o.ink([(-r, y), (r, y)], 0.45, overshoot=0)
    if it.get("land", True):
        land = [(-30, -20), (-8, -30), (4, -14), (-6, 6), (-26, 4)]
        o.fill(land, col="sage", op=0.55)
        o.fill([(14, 10), (34, 6), (30, 28), (14, 30)], col="sage", op=0.55)


@prim("sphere")
def sphere(cv, it):
    o = O(cv, it)
    ring(o, (0, 0), 48, 1.1, fill=o.col or "red", op=0.45)
    o.fill(C((14, 16), 30, 0, 340, 16)[:-1], col="ink", op=0.15)
    o.fill(C((-16, -18), 10, 0, 340, 10)[:-1], col="paper", op=0.8)


@prim("umbrella")
def umbrella(cv, it):
    o = O(cv, it)
    top = C((0, 0), 60, 180, 360, 24, 40)
    o.fill(top + [(0, 0)], col=o.col or "red", op=0.6)
    sc = [(-60, 0), (-40, -6), (-20, 0), (0, -6), (20, 0), (40, -6), (60, 0)]
    o.ink(top, 1.0)
    o.ink(sc, 0.8)
    o.ink([(0, -40), (0, 60), (6, 70), (14, 64)], 0.9)


@prim("mask")
def mask(cv, it):
    o = O(cv, it)
    pts = [(-36, -30), (0, -40), (36, -30), (34, 10), (16, 40), (0, 46), (-16, 40), (-34, 10)]
    o.fill(pts, col=o.col or "gold", op=0.6)
    o.ink(pts, closed=True, k=1.0)
    for sg in (-1, 1):
        o.solid(C((sg * 16, -10), 8, 0, 340, 10, 5)[:-1])
    if it.get("sad"):
        o.ink(C((0, 34), 14, 200, 340, 10), 0.8)
    else:
        o.ink(C((0, 12), 16, 20, 160, 10), 0.8)
    o.ink([(-36, -20), (-60, -16)], 0.5)
    o.ink([(36, -20), (60, -16)], 0.5)


@prim("die")
def die(cv, it):
    o = O(cv, it)
    f = [(-30, -20), (30, -20), (30, 40), (-30, 40)]
    t = [(-30, -20), (-14, -36), (46, -36), (30, -20)]
    sd = [(30, -20), (46, -36), (46, 24), (30, 40)]
    o.fill(f, col="paper", op=0.9, smooth=False)
    o.fill(t, col="gold", op=0.3, smooth=False)
    o.fill(sd, col="ink", op=0.2, smooth=False)
    for q in (f, t, sd):
        o.ink(q, closed=True, smooth=False, k=0.9)
    for p in ((-16, -6), (0, 10), (16, 26)):
        o.dot(p, 4.5, col="red")
    for p in ((38, -20), (38, 8)):
        o.dot(p, 3.5)
    o.dot((8, -28), 3)


@prim("gem")
def gem(cv, it):
    o = O(cv, it)
    pts = [(-40, -14), (-22, -34), (22, -34), (40, -14), (0, 40)]
    o.fill(pts, col=o.col or "red", op=0.6, smooth=False)
    o.ink(pts, closed=True, smooth=False)
    o.ink([(-40, -14), (40, -14)], 0.7)
    o.ink([(-22, -34), (-12, -14), (0, 40), (12, -14), (22, -34)], 0.55, smooth=False)
    o.ink([(-12, -14), (0, -34), (12, -14)], 0.5, smooth=False)
    for a in (-60, -30):
        o.ink([add((30, -40), unit(a), 6), add((30, -40), unit(a), 16)], 0.5, overshoot=0)


@prim("nut")
def nut(cv, it):
    """Nut cracked open showing its kernel."""
    o = O(cv, it)
    sh = C((0, 0), 40, 160, 380, 22, 34)
    o.fill(sh, col="gold", op=0.45)
    o.ink(sh, 1.0)
    o.ink(C((0, 0), 40, 20, 160, 14, 34), 0.6)
    k = C((0, 4), 22, 0, 340, 16, 18)[:-1]
    o.fill(k, col="red", op=0.6)
    o.ink(C((0, 4), 22, 0, 370, 20, 18), 0.8, smooth=False, overshoot=0)
    o.ink([(0, -12), (-2, 4), (0, 20)], 0.45)


@prim("bone")
def bone(cv, it):
    o = O(cv, it)
    o.fill([(-38, -7), (38, -7), (38, 7), (-38, 7)], col="gold", op=0.25, smooth=False)
    o.ink([(-36, -7), (36, -7)], 0.9)
    o.ink([(-36, 7), (36, 7)], 0.9)
    for x, a0, a1 in ((-44, 40, 320), (44, -140, 140)):
        for y in (-10, 10):
            o.fill(C((x, y), 11, 0, 340, 12)[:-1], col="gold", op=0.25)
        o.ink(C((x, -10), 11, a0 if x < 0 else -140, 270 if x < 0 else 90, 14), 0.85, overshoot=0)
        o.ink(C((x, 10), 11, 90 if x < 0 else -90, 320 if x < 0 else 140, 14), 0.85, overshoot=0)


@prim("spine")
def spine(cv, it):
    """Backbone: a column of vertebrae."""
    o = O(cv, it)
    n = it.get("n", 7)
    for i in range(n):
        y = -60 + i * 20
        x = 6 * math.sin(i / n * math.pi * 1.3)
        v = [(x - 16, y - 7), (x + 16, y - 7), (x + 14, y + 7), (x - 14, y + 7)]
        o.fill(v, col="gold", op=0.45)
        o.ink(v, closed=True, k=0.75)
        o.ink([(x + 16, y), (x + 28, y - 4)], 0.6)
        o.ink([(x - 16, y), (x - 28, y - 4)], 0.6)


@prim("ear")
def ear(cv, it):
    o = O(cv, it)
    outer = [(-10, 48), (-22, 30), (-24, 0), (-26, -26), (-12, -46), (12, -50), (30, -36), (34, -10), (24, 14), (10, 30), (8, 46), (-4, 54)]
    o.fill(outer, col="gold", op=0.35)
    o.ink(outer, 1.1)
    o.ink([(-10, -28), (6, -34), (18, -22), (16, -2), (4, 12), (-4, 8), (0, -6), (10, -10)], 0.7)


@prim("nose_breath")
def nose_breath(cv, it):
    """Curly puffs of breath/air going out along ang."""
    o = O(cv, it)
    for k, (dx, dy) in enumerate(((0, 0), (8, -16), (8, 16))):
        st = (dx, dy)
        pts = [st, (st[0] + 20, st[1] - 6), (st[0] + 36, st[1] + 4), (st[0] + 46, st[1] - 6), (st[0] + 40, st[1] - 14), (st[0] + 34, st[1] - 6)]
        o.ink(pts, 0.7, col=it.get("col", "sky"))


@prim("footprints")
def footprints(cv, it):
    """Left/right footprints along pts (canvas), pointing along the path."""
    pts = [P(q) for q in it["pts"]]
    n = it.get("n", 6)
    from ink import catmull, resample
    path_ = resample(catmull(pts, 12) if len(pts) > 2 else pts, 1.0)
    seg = np.hypot(*np.diff(path_, axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)])
    for i in range(n):
        t = s[-1] * (i + 0.5) / n
        j = int(np.searchsorted(s, t))
        j = min(max(j, 1), len(path_) - 1)
        c = path_[j]
        d = path_[j] - path_[j - 1]
        ang = math.degrees(math.atan2(d[1], d[0]))
        side = 1 if i % 2 else -1
        c = add(tuple(c), unit(ang + 90), side * it.get("gap", 9))
        o = O(cv, {"at": c, "ang": ang + 90, "scale": it.get("scale", 0.75), "flip": side < 0})
        sole = [(0, -26), (11, -20), (12, 0), (8, 14), (6, 28), (-6, 28), (-8, 12), (-11, -4), (-11, -18)]
        o.fill(sole, col=it.get("col", "ink"), op=it.get("opacity", 0.55))
        for k, (tx, ty, tr) in enumerate(((-8, -35, 5), (1, -39, 4.2), (9, -36, 3.6), (14, -30, 3))):
            o.dot((tx, ty), tr * 0.9, col="ink")


@prim("cane")
def cane(cv, it):
    """Walking stick from hand anchor `at` down to `to`."""
    a, b = P(it["at"]), P(it["to"])
    cv.stroke([(a[0] - 10, a[1] + 2), (a[0] - 6, a[1] - 8), (a[0], a[1] - 4), a, b], w=4.4, col="ink")


@prim("baby")
def baby(cv, it):
    """Swaddled baby lying down (head on the left)."""
    o = O(cv, it)
    body = [(-14, -18), (20, -22), (50, -14), (60, 0), (50, 14), (20, 22), (-14, 18)]
    o.fill(body, col=o.col or "red", op=0.45)
    o.ink(body, 1.0)
    for x in (10, 28):
        o.ink([(x, -20), (x + 6, 20)], 0.5)
    ring(o, (-30, -2), 20, 1.0, fill="gold", op=0.3)
    o.ink(C((-26, -2), 3, 10, 170, 6), 0.4)
    o.ink(C((-36, -2), 3, 10, 170, 6), 0.4)
    o.ink(C((-30, 8), 4, 20, 160, 6), 0.4)
    o.ink([(-34, -22), (-28, -28), (-24, -22)], 0.5)


@prim("egg")
def egg(cv, it):
    o = O(cv, it)
    cr = it.get("cracked", True)
    if cr:
        lo = [(-30, 0), (-20, 6), (-12, -4), (0, 6), (12, -4), (22, 6), (30, 0), (30, 14), (18, 36), (0, 42), (-18, 36), (-30, 14)]
        o.fill(lo, col="paper", op=0.9)
        o.fill(lo, col="gold", op=0.2)
        o.ink(lo, closed=True, smooth=False)
        # chick head
        ring(o, (0, -16), 18, 0.9, fill="gold", op=0.8)
        o.dot((7, -20), 2.4)
        o.fill([(16, -16), (26, -13), (16, -10)], col="red", op=0.9, smooth=False)
        top = [(-26, -46), (-14, -52), (0, -54), (14, -52), (26, -46), (20, -40), (8, -44), (-4, -38), (-16, -44)]
        o.fill(top, col="paper", op=0.9)
        o.ink(top, closed=True, k=0.8, smooth=False)
    else:
        e = C((0, 0), 30, 0, 340, 20, 40)[:-1]
        o.fill(e, col="gold", op=0.25)
        o.ink(C((0, 0), 30, -90, 272, 30, 40), smooth=False, overshoot=0)


@prim("crowd")
def crowd(cv, it):
    """Group of simple busts (heads + shoulders). at = centre, n, rows, gap."""
    o = O(cv, it)
    n = it.get("n", 7)
    rows = it.get("rows", 2)
    gap = it.get("gap", 46)
    per = math.ceil(n / rows)
    k = 0
    cols = it.get("cols", ["gold", "red", "sky", "gold", "sage"])
    for r in range(rows):
        y = -r * 30
        cnt = min(per, n - k)
        for i in range(cnt):
            x = (i - (cnt - 1) / 2) * gap + (gap / 2 if r % 2 else 0)
            sh = [(x - 22, y + 40), (x - 18, y + 16), (x, y + 10), (x + 18, y + 16), (x + 22, y + 40)]
            o.fill(sh, col=cols[(k + r) % len(cols)], op=0.5)
            o.ink(sh, 0.8)
            ring(o, (x, y - 6), 13, 0.8)
            if it.get("happy"):
                o.ink(C((x, y - 6), 6, 30, 150, 6), 0.35)
            k += 1
        if k >= n:
            break


@prim("sheep")
def sheep(cv, it):
    o = O(cv, it)
    body = []
    for i in range(9):
        a = i * 40
        c = add((0, 0), unit(a), 26)
        body += C((c[0] * 1.3, c[1]), 11, a - 70, a + 70, 6)
    o.fill(body, col="paper", op=0.95)
    o.fill(body, col="gold", op=0.15)
    o.ink(body, closed=True, k=0.8)
    for x in (-22, -8, 14, 26):
        o.ink([(x, 22), (x, 46)], 0.8, overshoot=0)
    h = C((44, -12), 12, 0, 340, 12, 14)[:-1]
    o.fill(h, col="ink", op=0.5)
    o.ink(C((44, -12), 12, 0, 370, 14, 14), 0.8, smooth=False, overshoot=0)
    o.ink([(36, -24), (30, -30)], 0.6)


@prim("wolf")
def wolf(cv, it):
    """Predator (wolf/fox) prowling right."""
    o = O(cv, it)
    body = [(-50, -10), (-20, -20), (20, -20), (40, -24), (54, -40), (58, -28), (72, -20), (80, -12), (64, -6), (46, -6), (36, 6), (-30, 8), (-50, 2)]
    o.fill(body, col=o.col or "ink", op=0.35)
    o.ink(body, closed=True, k=0.95)
    o.ink([(-50, -6), (-76, -24), (-86, -16), (-60, 2)], 0.9)
    for x, d in ((-34, -8), (-20, 8), (24, -6), (36, 10)):
        o.ink([(x, 6), (x + d * 0.5, 26), (x + d, 46)], 0.9)
    o.dot((60, -22), 2.6)
    o.ink([(70, -8), (78, -4)], 0.5, col="red")


@prim("mouse")
def mouse(cv, it):
    o = O(cv, it)
    body = [(-36, 10), (-30, -10), (-6, -22), (20, -18), (36, -6), (46, 4), (30, 12)]
    o.fill(body, col="ink", op=0.3)
    o.ink(body, closed=True, k=0.9)
    ring(o, (14, -22), 9, 0.7, fill="red", op=0.4)
    o.dot((36, -6), 2.2)
    o.ink([(-36, 10), (-60, 8), (-72, -6)], 0.6)
    for x in (-18, 16):
        o.ink([(x, 12), (x + 2, 18)], 0.6, overshoot=0)
    o.fill([(44, 4), (50, 8), (44, 10)], col="paper", op=0.95, smooth=False)


@prim("ox")
def ox(cv, it):
    o = O(cv, it)
    body = [(-60, -26), (30, -30), (44, -24), (46, 6), (36, 14), (-56, 14), (-64, -6)]
    o.fill(body, col="gold", op=0.5)
    o.ink(body, closed=True)
    for x in (-50, -36, 20, 34):
        o.ink([(x, 12), (x, 52)], 0.9, overshoot=0)
    head = [(40, -30), (66, -32), (78, -10), (72, 4), (56, 2), (44, -14)]
    o.fill(head, col="gold", op=0.6)
    o.ink(head, closed=True)
    o.ink([(52, -32), (46, -46), (56, -54)], 0.8)
    o.ink([(64, -32), (70, -46), (80, -48)], 0.8)
    o.dot((66, -18), 2.4)
    o.ink([(-64, -20), (-74, 0), (-70, 14)], 0.7)


@prim("bird")
def bird(cv, it):
    o = O(cv, it)
    o.ink([(-30, -4), (-14, -14), (0, 0)], 0.9)
    o.ink([(0, 0), (14, -14), (30, -4)], 0.9)


@prim("fish")
def fish(cv, it):
    o = O(cv, it)
    b = [(-30, 0), (-10, -16), (18, -12), (34, 0), (18, 12), (-10, 16)]
    o.fill(b, col=o.col or "red", op=0.6)
    o.ink(b + [(-30, 0)], 0.9)
    t = [(-30, 0), (-46, -14), (-44, 14)]
    o.fill(t, col=o.col or "red", op=0.6, smooth=False)
    o.ink(t + [(-30, 0)], 0.8, smooth=False)
    o.dot((22, -3), 2.4)


@prim("boat")
def boat(cv, it):
    o = O(cv, it)
    hull = [(-70, 0), (70, 0), (50, 26), (-50, 26)]
    o.fill(hull, col=o.col or "red", op=0.55, smooth=False)
    o.ink(hull, closed=True, smooth=False)
    if it.get("sail", True):
        o.ink([(0, 0), (0, -100)], 1.0)
        s = [(4, -96), (56, -12), (4, -12)]
        o.fill(s, col="paper", op=0.95, smooth=False)
        o.fill(s, col="gold", op=0.35, smooth=False)
        o.ink(s, closed=True, smooth=False, k=0.9)
        s2 = [(-4, -80), (-40, -12), (-4, -12)]
        o.fill(s2, col="gold", op=0.25, smooth=False)
        o.ink(s2, closed=True, smooth=False, k=0.8)
    if it.get("rudder"):
        o.ink([(-62, 4), (-84, 40)], 1.2)
        o.fill([(-80, 30), (-92, 52), (-80, 56), (-74, 36)], col="gold", op=0.7, smooth=False)


@prim("cart_wagon")
def cart_wagon(cv, it):
    """Open wagon with a load of sacks."""
    o = O(cv, it)
    b = [(-60, -16), (60, -16), (54, 20), (-54, 20)]
    o.fill(b, col="gold", op=0.55, smooth=False)
    o.ink(b, closed=True, smooth=False)
    for x in (-30, 0, 30):
        o.ink([(x, -16), (x, 20)], 0.4)
    for x, y in ((-30, -30), (2, -34), (30, -28)):
        s = C((x, y), 18, 0, 340, 12, 15)[:-1]
        o.fill(s, col="paper", op=0.8)
        o.ink(s, closed=True, k=0.7)
    for x in (-36, 36):
        wheel(cv, {"at": tf([(x, 30)], o.at, o.s, o.ang, o.flip)[0], "scale": o.s * 0.3, "spokes": 6})
    o.ink([(60, 0), (100, -6)], 1.0)


@prim("sack")
def sack(cv, it):
    o = O(cv, it)
    s = [(-14, -40), (-30, -16), (-36, 20), (-26, 40), (26, 40), (36, 20), (30, -16), (14, -40)]
    o.fill(s, col=o.col or "gold", op=0.55)
    o.ink(s, 1.0)
    o.ink([(-16, -42), (0, -36), (16, -42)], 0.8)
    o.ink([(-8, -48), (0, -38), (8, -48)], 0.6)


@prim("pile")
def pile(cv, it):
    """Heap of small stones/pebbles. at = bottom centre, n rows."""
    o = O(cv, it)
    rows = it.get("rows", 4)
    r = it.get("r", 12)
    for row in range(rows):
        cnt = rows - row
        for i in range(cnt):
            x = (i - (cnt - 1) / 2) * r * 2.1 + o.cv.rng.uniform(-2, 2)
            y = -r - row * r * 1.7
            pts = [(x + r * 1.1 * math.cos(math.radians(a)) * o.cv.rng.uniform(0.85, 1.1), y + r * 0.85 * math.sin(math.radians(a)) * o.cv.rng.uniform(0.85, 1.1)) for a in range(0, 360, 45)]
            o.fill(pts, col=it.get("col", "ink") if (i + row) % 3 else "gold", op=0.3)
            o.ink(pts, closed=True, k=0.65)


@prim("pickaxe")
def pickaxe(cv, it):
    o = O(cv, it)
    o.ink([(0, -30), (0, 60)], 1.1)
    o.fill([(-3, -26), (3, -26), (3, 60), (-3, 60)], col="gold", op=0.6, smooth=False)
    head = [(-56, -8), (-30, -34), (0, -42), (30, -34), (56, -8), (28, -26), (0, -30), (-28, -26)]
    o.fill(head, col="ink", op=0.4)
    o.ink(head, closed=True, k=0.9)


@prim("hoe")
def hoe(cv, it):
    o = O(cv, it)
    o.ink([(0, -70), (0, 50)], 1.0)
    bl = [(0, 44), (-26, 50), (-28, 62), (0, 58)]
    o.fill(bl, col="sky", op=0.4, smooth=False)
    o.ink(bl, closed=True, smooth=False, k=0.8)


@prim("bow")
def bow(cv, it):
    """Archery bow (string on the left, arrow pointing right)."""
    o = O(cv, it)
    arc = C((-30, 0), 60, -70, 70, 20)
    o.ink(arc, 1.4)
    o.ink([arc[0], (-20, 0), arc[-1]], 0.45, smooth=False)
    if it.get("arrow", True):
        o.ink([(-20, 0), (70, 0)], 0.8)
        o.ink([(60, -6), (72, 0), (60, 6)], 0.8, col="red")
        o.ink([(-20, 0), (-30, -8)], 0.5)
        o.ink([(-20, 0), (-30, 8)], 0.5)


@prim("megaphone")
def megaphone(cv, it):
    o = O(cv, it)
    pts = [(-30, -10), (30, -34), (30, 34), (-30, 10)]
    o.fill(pts, col=o.col or "red", op=0.6, smooth=False)
    o.ink(pts, closed=True, smooth=False)
    o.ink(C((30, 0), 8, -90, 90, 10, 34), 0.8)
    o.ink([(-20, 10), (-24, 28), (-14, 28)], 0.8, smooth=False)


@prim("trumpet")
def trumpet(cv, it):
    o = O(cv, it)
    o.ink([(-60, -2), (20, -2)], 0.9)
    o.ink([(-60, 4), (20, 4)], 0.9)
    bell = [(20, -2), (50, -22), (54, 0), (50, 22), (20, 4)]
    o.fill(bell, col="gold", op=0.75, smooth=False)
    o.ink(bell, 0.9, smooth=False)
    o.fill([(-60, -2), (20, -2), (20, 4), (-60, 4)], col="gold", op=0.7, smooth=False)


@prim("note")
def note(cv, it):
    """Musical note(s)."""
    o = O(cv, it)
    for dx, dy in it.get("heads", [(0, 0), (30, -8)]):
        o.solid(C((dx, dy), 9, 0, 340, 10, 7)[:-1])
        o.ink([(dx + 8, dy - 2), (dx + 8, dy - 42)], 0.7, overshoot=0)
    hs = it.get("heads", [(0, 0), (30, -8)])
    if len(hs) > 1:
        o.ink([(hs[0][0] + 8, hs[0][1] - 42), (hs[-1][0] + 8, hs[-1][1] - 42)], 1.2, overshoot=0)


@prim("easel")
def easel(cv, it):
    o = O(cv, it)
    o.ink([(-40, 80), (0, -70), (40, 80)], 1.0, smooth=False)
    o.ink([(0, -70), (0, 80)], 0.7)
    cvs = [(-50, -50), (50, -50), (50, 30), (-50, 30)]
    o.fill(cvs, col="paper", op=0.95, smooth=False)
    o.ink(cvs, closed=True, smooth=False)
    o.ink([(-60, 30), (60, 30)], 0.9)
    pict = it.get("picture", "mountain")
    if pict:
        o.fill([(-40, 20), (-16, -20), (0, 0), (16, -30), (40, 20)], col="sage", op=0.5, smooth=False)
        o.ink([(-40, 20), (-16, -20), (0, 0), (16, -30), (40, 20)], 0.6, smooth=False)
        o.fill(C((-26, -34), 8, 0, 340, 10)[:-1], col="red", op=0.8)


@prim("stamp")
def stamp(cv, it):
    """Seal stamp (handle up) above its red print."""
    o = O(cv, it)
    o.fill(C((0, -60), 14, 0, 340, 12)[:-1], col="gold", op=0.6)
    o.ink(C((0, -60), 14, -90, 272, 16), 0.9, smooth=False, overshoot=0)
    o.ink([(-6, -46), (-8, -20)], 0.9)
    o.ink([(6, -46), (8, -20)], 0.9)
    b = [(-28, -20), (28, -20), (28, 0), (-28, 0)]
    o.fill(b, col="gold", op=0.6, smooth=False)
    o.ink(b, closed=True, smooth=False)
    if it.get("print", True):
        pr = [(-30, 24), (30, 24), (30, 48), (-30, 48)]
        o.fill(pr, col="red", op=0.8, smooth=False)
        o.ink(C((0, 36), 7, 0, 370, 12), 0.5, col="paper", smooth=False, overshoot=0)


@prim("fence")
def fence(cv, it):
    o = O(cv, it)
    n = it.get("n", 6)
    gap = it.get("gap", 30)
    x0 = -(n - 1) * gap / 2
    for i in range(n):
        x = x0 + i * gap
        p = [(x - 7, 40), (x - 7, -26), (x, -36), (x + 7, -26), (x + 7, 40)]
        o.fill(p, col="gold", op=0.5, smooth=False)
        o.ink(p, smooth=False, k=0.8)
    o.ink([(x0 - 12, -10), (-x0 + 12, -10)], 0.8)
    o.ink([(x0 - 12, 20), (-x0 + 12, 20)], 0.8)


@prim("well")
def well(cv, it):
    o = O(cv, it)
    b = [(-46, -10), (46, -10), (46, 50), (-46, 50)]
    o.fill(b, col="ink", op=0.2, smooth=False)
    o.ink(b, closed=True, smooth=False)
    for y in (10, 30):
        o.ink([(-46, y), (46, y)], 0.45)
    o.ink(C((0, -10), 46, 0, 360, 24, 10), 0.8, smooth=False, overshoot=0)
    o.ink([(-40, -10), (-40, -90)], 1.0)
    o.ink([(40, -10), (40, -90)], 1.0)
    o.ink([(-50, -86), (50, -86)], 1.0)
    o.ink([(0, -86), (0, -40)], 0.5)
    bk = [(-12, -40), (12, -40), (9, -20), (-9, -20)]
    o.fill(bk, col="sky", op=0.6, smooth=False)
    o.ink(bk, closed=True, smooth=False, k=0.7)


@prim("channel")
def channel(cv, it):
    """Pipe / water channel segment carrying water left->right."""
    o = O(cv, it)
    o.fill([(-90, -14), (90, -14), (90, 14), (-90, 14)], col="sky", op=0.45, smooth=False)
    o.ink([(-90, -14), (90, -14)], 1.0)
    o.ink([(-90, 14), (90, 14)], 1.0)
    for x in (-60, -10, 40):
        o.ink([(x, 0), (x + 20, 0), (x + 26, 0)], 0.5, col="ink")
        o.ink([(x + 16, -5), (x + 26, 0), (x + 16, 5)], 0.5)


@prim("orbit")
def orbit(cv, it):
    """Dashed ring/ellipse with an arrow and a small body moving on it."""
    c = P(it["at"])
    rx, ry = it.get("rx", 120), it.get("ry", 60)
    pts = arc_pts(c, rx, it.get("a0", 0), it.get("a1", 330), 40, ry)
    cv.dashes(pts, w=it.get("w", 3.0), col=it.get("col", "ink"))
    tip = pts[-1]
    pre = pts[-3]
    from prims import arrowhead
    arrowhead(cv, tip, math.degrees(math.atan2(tip[1] - pre[1], tip[0] - pre[0])), 14, 3.6, it.get("col", "ink"))


@prim("ringshape")
def ringshape(cv, it):
    o = O(cv, it)
    ring(o, (0, 0), it.get("r", 50), it.get("k", 1.2), fill=it.get("fill"), op=it.get("opacity", 0.4))


@prim("poly")
def poly(cv, it):
    """Free closed polygon (straight edges): pts canvas, fill colour."""
    pts = [P(q) for q in it["pts"]]
    if it.get("fill"):
        cv.wash(pts, col=it["fill"], opacity=it.get("opacity", 0.5), smooth=False)
    cv.stroke(pts + [pts[0]], w=it.get("w", 4.4), smooth=False, overshoot=1.5)


@prim("curtain")
def curtain(cv, it):
    """Veil/curtain hanging from a rod; open 0..1 pulls it aside to the left."""
    o = O(cv, it)
    op_ = it.get("open", 0)
    o.ink([(-80, -70), (80, -70)], 1.1)
    right = 80 - 150 * op_
    folds = 6
    xs = np.linspace(-80, right, folds + 1)
    pts = [(-80, -70), (right, -70), (right + (10 if op_ else 0), 70)]
    bot = [(x, 70 + (6 if i % 2 else -2)) for i, x in enumerate(xs[::-1])]
    o.fill(pts + bot[1:], col=o.col or "red", op=0.5, smooth=False)
    for x in xs[1:-1]:
        o.ink([(x, -66), (x + 4, 0), (x, 66)], 0.45)
    o.ink([(right, -70), (right + (10 if op_ else 0), 70)], 0.9)
    o.ink([(-80, -70), (-80, 70)], 0.9)
    o.ink(bot, 0.8)


@prim("cell_room")
def cell_room(cv, it):
    """Small bare room seen from the front with a tiny window."""
    o = O(cv, it)
    b = [(-60, -60), (60, -60), (60, 60), (-60, 60)]
    o.fill(b, col="gold", op=0.2, smooth=False)
    o.ink(b, closed=True, smooth=False, k=1.1)
    o.ink([(-60, 60), (-40, 40), (40, 40), (60, 60)], 0.6, smooth=False)
    o.ink([(-40, 40), (-40, -40), (40, -40), (40, 40)], 0.5, smooth=False)
    o.ink([(-60, -60), (-40, -40)], 0.5)
    o.ink([(60, -60), (40, -40)], 0.5)
    w_ = [(-14, -30), (14, -30), (14, -10), (-14, -10)]
    o.fill(w_, col="sky", op=0.5, smooth=False)
    o.ink(w_, closed=True, smooth=False, k=0.6)
    o.ink([(0, -30), (0, -10)], 0.4)


@prim("pillar")
def pillar(cv, it):
    o = O(cv, it)
    o.fill([(-20, -60), (20, -60), (20, 60), (-20, 60)], col="gold", op=0.35, smooth=False)
    o.ink([(-20, -56), (-20, 56)], 1.0)
    o.ink([(20, -56), (20, 56)], 1.0)
    for x in (-8, 6):
        o.ink([(x, -50), (x, 50)], 0.4)
    o.ink([(-30, -60), (30, -60)], 1.2)
    o.ink([(-28, -68), (28, -68)], 0.9)
    o.ink([(-30, 60), (30, 60)], 1.2)
    o.ink([(-34, 68), (34, 68)], 1.0)


@prim("rings")
def rings(cv, it):
    """Two interlocked wedding rings."""
    o = O(cv, it)
    for x, col in ((-16, "gold"), (16, "gold")):
        o.fill(C((x, 0), 28, 0, 340, 18)[:-1], col=col, op=0.25)
        ring(o, (x, 0), 28, 1.2)
        ring(o, (x, 0), 22, 0.5)
    gem(cv, {"at": tf([(-16, -36)], o.at, o.s, o.ang, o.flip)[0], "scale": o.s * 0.25, "col": "sky"})


@prim("fist")
def fist(cv, it):
    """Clenched fist seen from the side, knuckles pointing along +x."""
    o = O(cv, it)
    f = [(-20, -24), (14, -28), (30, -20), (34, 0), (30, 20), (6, 26), (-20, 22)]
    o.fill(f, col="gold", op=0.35)
    o.ink(f, 1.0)
    for y in (-14, -2, 10):
        o.ink([(12, y), (30, y + 1)], 0.5, overshoot=0)
    o.ink([(-10, -10), (8, -16), (16, -8)], 0.7)
    o.ink([(-20, -18), (-50, -16)], 1.0)
    o.ink([(-20, 18), (-50, 16)], 1.0)
    o.fill([(-50, -18), (-20, -20), (-20, 20), (-50, 18)], col=it.get("sleeve_col", "red"), op=0.45, smooth=False)


@prim("brain")
def brain(cv, it):
    o = O(cv, it)
    out = [(-46, 10), (-48, -14), (-34, -34), (-10, -42), (14, -42), (36, -32), (48, -12), (44, 12), (30, 24), (6, 26), (-20, 26), (-38, 22)]
    o.fill(out, col=o.col or "red", op=0.4)
    o.ink(out, closed=True)
    o.ink([(0, -40), (-4, -20), (4, 0), (0, 24)], 0.6)
    for p in ([(-34, -18), (-20, -24), (-14, -8)], [(-30, 8), (-16, 4), (-10, 14)], [(16, -28), (26, -18), (20, -6)], [(14, 8), (28, 4), (34, 14)]):
        o.ink(p, 0.5)


@prim("heart_organ")
def heart_organ(cv, it):
    """Anatomical-ish heart (cord: heart) with vessels."""
    o = O(cv, it)
    body = [(-6, 50), (-30, 26), (-40, -2), (-32, -24), (-10, -26), (6, -16), (24, -26), (40, -16), (40, 10), (24, 34)]
    o.fill(body, col="red", op=0.65)
    o.ink(body, closed=True)
    o.ink([(-8, -26), (-10, -46), (-2, -54)], 0.9)
    o.ink([(8, -20), (12, -44), (24, -52)], 0.9)
    o.ink([(-6, 44), (6, 4), (4, -14)], 0.45)


@prim("abacus")
def abacus(cv, it):
    o = O(cv, it)
    fr = [(-60, -44), (60, -44), (60, 44), (-60, 44)]
    o.fill(fr, col="gold", op=0.2, smooth=False)
    o.ink(fr, closed=True, smooth=False, k=1.1)
    beads = it.get("beads", [3, 1, 4, 2])
    for r, nb in enumerate(beads):
        y = -30 + r * 20
        o.ink([(-60, y), (60, y)], 0.4)
        for b in range(5):
            x = (-48 + b * 14) if b < nb else (6 + b * 10)
            o.fill(C((x, y), 6, 0, 340, 10, 7)[:-1], col="red" if b < nb else "gold", op=0.75)
            o.ink(C((x, y), 6, 0, 370, 12, 7), 0.45, smooth=False, overshoot=0)


@prim("tally")
def tally(cv, it):
    """Tally marks: groups of five."""
    o = O(cv, it)
    n = it.get("n", 7)
    for i in range(n):
        g, k = divmod(i, 5)
        x = g * 60 + k * 11 - 30
        if k < 4:
            o.ink([(x, -24), (x + 2, 24)], 0.8, overshoot=0)
        else:
            o.ink([(g * 60 - 36, 16), (g * 60 + 10, -14)], 0.8, col="red", overshoot=0)


@prim("seesaw")
def seesaw(cv, it):
    o = O(cv, it)
    t = it.get("tilt", 0)
    tri = [(-20, 40), (0, 0), (20, 40)]
    o.fill(tri, col="gold", op=0.6, smooth=False)
    o.ink(tri + [(-20, 40)], smooth=False)
    a, b = add((0, 0), unit(180 + t), 120), add((0, 0), unit(t), 120)
    o.ink([a, b], 1.4)


@prim("bowl")
def bowl(cv, it):
    o = O(cv, it)
    b = C((0, 0), 46, 0, 180, 16, 34)
    o.fill(b, col=o.col or "gold", op=0.55)
    o.ink([(-50, 0), (50, 0)], 0.9)
    o.ink(b, 1.0)
    if it.get("food", True):
        for x in (-24, -6, 12, 28):
            o.fill(C((x, -8), 10, 180, 360, 10), col="paper", op=0.9)
            o.ink(C((x, -8), 10, 190, 350, 10), 0.4)
    if it.get("steam"):
        for x in (-12, 10):
            o.ink([(x, -24), (x - 6, -38), (x + 4, -52), (x - 2, -64)], 0.55)


@prim("moon_phase")
def moon_phase(cv, it):
    """Moon disc with the lit part washed: phase 0 = new, 0.5 = half, 1 = full (lit on the right)."""
    o = O(cv, it)
    r = 40
    ph = it.get("phase", 0.5)
    k = math.cos(ph * math.pi)          # terminator x-radius factor (1 -> new, -1 -> full)
    right = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(-90, 91, 10)]
    term = [(r * k * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(90, -91, -10)]
    if ph > 0.02:
        o.fill(right + term, col=o.col or "gold", op=0.8)
    o.ink([(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(-95, 272, 10)], 1.0, smooth=True, overshoot=0)
    if 0.05 < ph < 0.95:
        o.ink(term, 0.5, overshoot=0)


@prim("hole")
def hole(cv, it):
    """Dark pit in the ground (ellipse)."""
    o = O(cv, it)
    o.fill(C((0, 0), 60, 0, 340, 20, 16)[:-1], col="ink", op=0.55)
    o.ink(C((0, 0), 60, 190, 350, 16, 16), 0.9, overshoot=0)
    o.ink(C((0, 0), 60, 10, 170, 16, 16), 0.5, overshoot=0)


@prim("pin")
def pin(cv, it):
    """Map pin; tip at `at`."""
    o = O(cv, it)
    pts = [(0, 0), (-14, -30), (-22, -52), (-16, -72), (0, -80), (16, -72), (22, -52), (14, -30)]
    o.fill(pts, col=o.col or "red", op=0.75)
    o.ink(pts, closed=True)
    ring(o, (0, -52), 8, 0.6, fill="paper", op=0.95)
    o.fill(C((0, 4), 24, 0, 340, 14, 6)[:-1], col="ink", op=0.15)


@prim("axe")
def axe(cv, it):
    """Axe; handle along local y, blade at the top pointing +x."""
    o = O(cv, it)
    o.fill([(-4, -44), (4, -44), (5, 60), (-5, 60)], col="gold", op=0.6, smooth=False)
    o.ink([(-4, -44), (-5, 60), (5, 60), (4, -44)], 0.9, smooth=False)
    bl = [(2, -48), (30, -58), (40, -40), (34, -20), (2, -26)]
    o.fill(bl, col="sky", op=0.45, smooth=False)
    o.ink(bl, closed=True, smooth=False)


@prim("cage")
def cage(cv, it):
    """Bird cage; open: door swung open on the right."""
    o = O(cv, it)
    dome = C((0, -20), 50, 180, 360, 20, 40)
    o.ink([(-50, 60), (-50, -20)] + dome + [(50, -20), (50, 60)], 1.0)
    o.ink([(-58, 60), (58, 60)], 1.2)
    o.fill([(-58, 52), (58, 52), (58, 66), (-58, 66)], col="gold", op=0.6, smooth=False)
    for x in (-30, -10, 10, 30):
        ytop = -20 - 40 * math.sqrt(max(0, 1 - (x / 50) ** 2))
        if it.get("open") and x == 30:
            continue
        o.ink([(x, ytop + 2), (x, 58)], 0.5, overshoot=0)
    ring(o, (0, -66), 8, 0.7)
    if it.get("open"):
        o.ink([(50, 0), (86, -14), (86, 50), (50, 56)], 0.8, smooth=False)
        o.ink([(68, -7), (68, 53)], 0.4)


@prim("bundle")
def bundle(cv, it):
    """Bundle of sticks tied with a rope band."""
    o = O(cv, it)
    for i, x in enumerate(range(-36, 37, 12)):
        a = (x / 36) * 8
        p = [add((x * 0.7, 0), unit(-90 + a), 70), add((x * 0.7, 0), unit(90 + a), 70)]
        o.fill([add(p[0], (-5, 0)), add(p[0], (5, 0)), add(p[1], (5, 0)), add(p[1], (-5, 0))], col="gold", op=0.55, smooth=False)
        o.ink(p, 0.8)
    for y in (-24, 24):
        band = [(-34, y - 4), (34, y - 4), (34, y + 6), (-34, y + 6)]
        o.fill(band, col=o.col or "red", op=0.75, smooth=False)
        o.ink([(-34, y - 4), (34, y - 4)], 0.6)
        o.ink([(-34, y + 6), (34, y + 6)], 0.6)
    o.ink([(30, 26), (44, 40), (40, 52)], 0.6, col="red")


@prim("shovel")
def shovel(cv, it):
    o = O(cv, it)
    o.ink([(0, -70), (0, 30)], 1.0)
    o.ink([(-10, -70), (10, -70)], 1.0)
    bl = [(-16, 30), (16, 30), (14, 62), (0, 74), (-14, 62)]
    o.fill(bl, col="sky", op=0.45, smooth=False)
    o.ink(bl, closed=True, smooth=False)


@prim("drops")
def drops(cv, it):
    """Little sweat / water drops at pts (canvas)."""
    for q in it["pts"]:
        drop(cv, {"at": q, "scale": it.get("scale", 0.25), "col": it.get("col", "sky")})


@prim("log")
def log(cv, it):
    """Wooden log lying on its side; end grain on the right."""
    o = O(cv, it)
    body = [(-60, -20), (50, -20), (50, 20), (-60, 20)]
    o.fill(body, col="gold", op=0.55, smooth=False)
    o.ink([(-60, -20), (50, -20)], 1.0)
    o.ink([(-60, 20), (50, 20)], 1.0)
    o.ink(C((-60, 0), 8, 90, 270, 10, 20), 0.9)
    o.fill(C((50, 0), 10, 0, 340, 14, 20)[:-1], col="gold", op=0.8)
    o.ink(C((50, 0), 10, -90, 272, 20, 20), 0.9, smooth=False, overshoot=0)
    o.ink(C((50, 0), 4, 0, 370, 10, 9), 0.4, smooth=False, overshoot=0)
    for x in (-30, 0, 24):
        o.ink([(x, -10), (x + 14, -8)], 0.4, overshoot=0)


@prim("sieve")
def sieve(cv, it):
    """Round sieve (tilted ellipse) with mesh; grains: falling dots below."""
    o = O(cv, it)
    ring(o, (0, 0), 60, 1.2, ry=20, fill="gold", op=0.35)
    o.ink([(-60, 0), (-56, 16), (0, 26), (56, 16), (60, 0)], 0.9)
    for x in range(-48, 49, 12):
        h = 20 * math.sqrt(max(0, 1 - (x / 60) ** 2))
        o.ink([(x, -h + 2), (x, h - 2)], 0.35, overshoot=0)
    for y in (-10, 0, 10):
        wdt = 60 * math.sqrt(max(0, 1 - (y / 20) ** 2))
        o.ink([(-wdt + 3, y), (wdt - 3, y)], 0.35, overshoot=0)
    if it.get("stones", True):
        for x, y in ((-20, -4), (10, -8), (28, 0)):
            o.fill(C((x, y - 6), 8, 0, 340, 8, 6)[:-1], col="ink", op=0.45)
    if it.get("grains", True):
        for k, (x, y) in enumerate(((-20, 40), (6, 52), (-8, 70), (18, 84), (-14, 96), (4, 108))):
            o.dot((x, y), 2.6, col="ink")


@prim("mirror")
def mirror(cv, it):
    o = O(cv, it)
    fr = [(-60, -90), (60, -90), (60, 90), (-60, 90)]
    o.fill(fr, col="sky", op=0.22, smooth=False)
    o.ink(fr, closed=True, smooth=False, k=1.3)
    o.ink([(-68, -98), (68, -98), (68, 98), (-68, 98), (-68, -98)], 0.7, smooth=False)
    o.ink([(30, -70), (50, -50)], 0.5, col="paper")
    o.ink([(20, -76), (52, -44)], 0.4, col="paper")


@prim("board")
def board(cv, it):
    """Teaching board on legs with a simple drawing (triangle + circle), no text."""
    o = O(cv, it)
    b = [(-90, -60), (90, -60), (90, 50), (-90, 50)]
    o.fill(b, col="sage", op=0.5, smooth=False)
    o.ink(b, closed=True, smooth=False, k=1.2)
    o.ink([(-70, 50), (-80, 110)], 1.0)
    o.ink([(70, 50), (80, 110)], 1.0)
    o.ink([(-60, 20), (-30, -30), (0, 20), (-60, 20)], 0.6, col="paper", smooth=False)
    o.ink(C((40, -6), 22, 0, 370, 16), 0.6, col="paper", smooth=False, overshoot=0)
    o.ink([(18, 30), (64, 30)], 0.5, col="paper")


@prim("lever")
def lever(cv, it):
    """Machine box with a lever on top and a gear on its side."""
    o = O(cv, it)
    b = [(-60, -30), (60, -30), (60, 50), (-60, 50)]
    o.fill(b, col="gold", op=0.45, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.ink([(0, -30), (-30, -90)], 1.2)
    o.dot((-32, -94), 8, col="red")
    o.dot((0, -30), 5)
    gear(cv, {"at": tf([(26, 14)], o.at, o.s, o.ang, o.flip)[0], "scale": o.s * 0.45, "col": "red"})
    ring(o, (-30, 14), 8, 0.6, fill="ink", op=0.5)


@prim("drum")
def drum(cv, it):
    o = O(cv, it)
    o.fill([(-50, -30), (50, -30), (50, 40), (-50, 40)], col=o.col or "red", op=0.5, smooth=False)
    o.fill(C((0, -30), 50, 0, 340, 20, 14)[:-1], col="paper", op=0.9)
    o.ink(C((0, -30), 50, -5, 365, 30, 14), 1.0, smooth=False, overshoot=0)
    o.ink([(-50, -30), (-50, 40)], 1.0)
    o.ink([(50, -30), (50, 40)], 1.0)
    o.ink(C((0, 40), 50, 0, 180, 16, 14), 1.0, overshoot=0)
    for x0, x1 in ((-50, -16), (-16, 18), (18, 50)):
        o.ink([(x0, -24), ((x0 + x1) / 2, 44), (x1, -24)], 0.45, smooth=False)


@prim("anchor")
def anchor(cv, it):
    o = O(cv, it)
    ring(o, (0, -50), 9, 0.9)
    o.ink([(0, -41), (0, 46)], 1.2)
    o.ink([(-22, -26), (22, -26)], 1.0)
    o.ink(C((0, 10), 40, 20, 160, 14), 1.2, overshoot=0)
    for sg in (-1, 1):
        tip = add((0, 10), unit(90 - sg * 70), 40)
        o.ink([tip, add(tip, (sg * 12, -8))], 0.9, overshoot=0)


@prim("castle")
def castle(cv, it):
    o = O(cv, it)
    wall = [(-70, 60), (-70, -10), (70, -10), (70, 60)]
    o.fill(wall + [(-70, 60)], col="gold", op=0.45, smooth=False)
    o.ink(wall, smooth=False)
    o.ink([(-90, 60), (90, 60)], 1.0)
    for tx in (-80, 80):
        t = [(tx - 18, 60), (tx - 18, -50), (tx + 18, -50), (tx + 18, 60)]
        o.fill(t, col="gold", op=0.6, smooth=False)
        o.ink(t, smooth=False)
        crn = [(tx - 18, -50), (tx - 18, -62), (tx - 8, -62), (tx - 8, -54), (tx + 2, -54), (tx + 2, -62), (tx + 12, -62), (tx + 12, -54), (tx + 18, -54), (tx + 18, -50)]
        o.ink(crn, 0.8, smooth=False)
    xs = list(range(-62, 63, 16))
    for x in xs:
        o.ink([(x, -10), (x, -20), (x + 8, -20), (x + 8, -10)], 0.7, smooth=False, overshoot=0)
    gate = [(-18, 60), (-18, 20)] + C((0, 20), 18, 180, 360, 10) + [(18, 60)]
    o.fill(gate, col="ink", op=0.5)
    o.ink(gate, 0.9)
    flag(cv, {"at": tf([(80, -90)], o.at, o.s, o.ang, o.flip)[0], "scale": o.s * 0.5})


@prim("rainbow")
def rainbow(cv, it):
    o = O(cv, it)
    for r, col in ((100, "red"), (86, "gold"), (72, "sage"), (58, "sky")):
        band = C((0, 0), r, 180, 360, 30) + C((0, 0), r - 13, 360, 180, 30)
        o.fill(band, col=col, op=0.6, smooth=False)
    o.ink(C((0, 0), 100, 180, 360, 30), 0.7, overshoot=0)
    o.ink(C((0, 0), 45, 180, 360, 20), 0.5, overshoot=0)


@prim("bell")
def bell(cv, it):
    o = O(cv, it)
    body = [(-40, 30), (-34, 10), (-30, -20), (-18, -40), (0, -46), (18, -40), (30, -20), (34, 10), (40, 30)]
    o.fill(body + [(0, 34)], col=o.col or "gold", op=0.7)
    o.ink(body, 1.0)
    o.ink([(-44, 30), (44, 30)], 1.1)
    ring(o, (0, -52), 7, 0.8)
    o.dot((6, 40), 7)


@prim("fan")
def fan(cv, it):
    """Folding fan opened over `spread` degrees (pivot at local 0,40)."""
    o = O(cv, it)
    sp = it.get("spread", 140)
    n = it.get("ribs", 9)
    piv = (0, 40)
    r = 90
    angs = [-90 - sp / 2 + sp * i / (n - 1) for i in range(n)]
    for i in range(n - 1):
        a0, a1 = angs[i], angs[i + 1]
        seg = [add(piv, unit(a0), 26), add(piv, unit(a0), r), add(piv, unit(a1), r), add(piv, unit(a1), 26)]
        o.fill(seg, col=("red" if i % 2 else "gold"), op=0.55, smooth=False)
    o.ink([add(piv, unit(a), r) for a in np.linspace(angs[0], angs[-1], 20)], 1.0, overshoot=0)
    for a in angs:
        o.ink([piv, add(piv, unit(a), r)], 0.5, overshoot=0)
    o.dot(piv, 5)


@prim("barbell")
def barbell(cv, it):
    o = O(cv, it)
    o.ink([(-110, 0), (110, 0)], 1.4)
    for x in (-80, 80):
        for dx, h in ((0, 40), (14 * (1 if x > 0 else -1), 32)):
            pl = [(x + dx - 6, -h), (x + dx + 6, -h), (x + dx + 6, h), (x + dx - 6, h)]
            o.fill(pl, col="ink", op=0.55, smooth=False)
            o.ink(pl, closed=True, smooth=False, k=0.7)


@prim("spool")
def spool(cv, it):
    o = O(cv, it)
    for y in (-44, 44):
        o.fill(C((0, y), 40, 0, 340, 16, 10)[:-1], col="gold", op=0.6)
        o.ink(C((0, y), 40, -5, 365, 26, 10), 0.9, smooth=False, overshoot=0)
    body = [(-28, -40), (28, -40), (28, 40), (-28, 40)]
    o.fill(body, col=o.col or "red", op=0.6, smooth=False)
    for y in range(-34, 36, 8):
        o.ink([(-28, y), (28, y + 3)], 0.35, overshoot=0)
    o.ink([(-28, -40), (-28, 40)], 0.9)
    o.ink([(28, -40), (28, 40)], 0.9)


@prim("trophy")
def trophy(cv, it):
    o = O(cv, it)
    cupb = [(-36, -50), (36, -50), (32, -20), (18, 4), (0, 10), (-18, 4), (-32, -20)]
    o.fill(cupb, col="gold", op=0.8)
    o.ink(cupb + [(-36, -50)], 1.1)
    o.ink(C((-38, -32), 14, 90, 270, 10), 0.9)
    o.ink(C((38, -32), 14, -90, 90, 10), 0.9)
    o.ink([(-6, 10), (-6, 34)], 0.9)
    o.ink([(6, 10), (6, 34)], 0.9)
    b = [(-26, 34), (26, 34), (30, 52), (-30, 52)]
    o.fill(b, col="red", op=0.6, smooth=False)
    o.ink(b, closed=True, smooth=False)
    REG["star"](cv, {"at": tf([(0, -28)], o.at, o.s, o.ang, o.flip)[0], "r": 12 * o.s, "sparkle": False, "col": "red"})


@prim("sponge")
def sponge(cv, it):
    o = O(cv, it)
    b = [(-50, -24), (50, -28), (54, 26), (-48, 28)]
    o.fill(b, col="gold", op=0.75)
    o.ink(b, closed=True, k=1.0)
    for x, y, r in ((-30, -8, 5), (-8, 8, 4), (16, -10, 6), (34, 12, 4), (-26, 14, 3), (4, -14, 3)):
        o.ink(C((x, y), r, 0, 370, 10), 0.4, smooth=False, overshoot=0)


@prim("factory")
def factory(cv, it):
    o = O(cv, it)
    b = [(-80, 50), (-80, -10), (-50, -30), (-50, -10), (-20, -30), (-20, -10), (10, -30), (10, 50)]
    o.fill(b, col="gold", op=0.45, smooth=False)
    o.ink(b + [(-80, 50)], smooth=False)
    ch = [(30, 50), (30, -90), (54, -90), (54, 50)]
    o.fill(ch, col="red", op=0.5, smooth=False)
    o.ink(ch, smooth=False)
    o.ink([(-90, 50), (70, 50)], 1.0)
    for x in (-66, -36, -6):
        o.fill([(x, 14), (x + 16, 14), (x + 16, 30), (x, 30)], col="ink", op=0.4, smooth=False)


@prim("jug")
def jug(cv, it):
    """Measuring jug with level marks; level 0..1."""
    o = O(cv, it)
    lv = it.get("level", 0.6)
    b = [(-40, -60), (40, -60), (40, 60), (-40, 60)]
    y = 60 - 120 * lv
    o.fill([(-40, y), (40, y), (40, 60), (-40, 60)], col="sky", op=0.5, smooth=False)
    o.ink([(-46, -66), (-40, -60), (-40, 60), (40, 60), (40, -60)], 1.0, smooth=False)
    o.ink([(40, -40), (62, -30), (62, 30), (40, 40)], 0.9)
    for k in range(5):
        yy = 40 - k * 22
        o.ink([(-40, yy), (-24 if k % 2 else -16, yy)], 0.5, overshoot=0)
    o.ink([(-40, y), (40, y)], 0.6, col="sky")


@prim("owl")
def owl(cv, it):
    o = O(cv, it)
    body = [(0, -50), (30, -42), (40, -10), (36, 26), (20, 48), (-20, 48), (-36, 26), (-40, -10), (-30, -42)]
    o.fill(body, col=o.col or "gold", op=0.55)
    o.ink(body, closed=True)
    o.ink([(-30, -42), (-34, -60), (-16, -48)], 0.8, smooth=False)
    o.ink([(30, -42), (34, -60), (16, -48)], 0.8, smooth=False)
    for x in (-16, 16):
        ring(o, (x, -22), 12, 0.8, fill="paper", op=0.95)
        o.dot((x, -22), 5)
    o.fill([(-5, -10), (5, -10), (0, 2)], col="red", op=0.9, smooth=False)
    for y in (12, 24):
        o.ink(C((0, y - 8), 16, 30, 150, 8), 0.4)
    o.ink([(-12, 48), (-12, 56)], 0.7)
    o.ink([(12, 48), (12, 56)], 0.7)


@prim("lyre")
def lyre(cv, it):
    """Lyre: sound box at the bottom, two curved horns rising, a crossbar, strings."""
    o = O(cv, it)
    box = [(-34, 40), (34, 40), (40, 66), (-40, 66)]
    o.fill(box, col="gold", op=0.6, smooth=False)
    o.ink(box, closed=True, smooth=False)
    for sg in (-1, 1):
        arm = [(sg * 26, 42), (sg * 46, 10), (sg * 40, -30), (sg * 52, -66), (sg * 66, -80)]
        o.ink(arm, 1.4)
    o.ink([(-48, -52), (48, -52)], 1.1)
    for x in (-24, -12, 0, 12, 24):
        o.ink([(x, -52), (x, 42)], 0.45, col="red" if x == 0 else "ink", overshoot=0)


@prim("scissors")
def scissors(cv, it):
    """Open scissors, blades pointing +x."""
    o = O(cv, it)
    for sg in (-1, 1):
        bl = [(0, 0), (70, sg * 22), (74, sg * 16), (6, -sg * 4)]
        o.fill(bl, col="sky", op=0.35, smooth=False)
        o.ink(bl, closed=True, smooth=False, k=0.8)
        o.ink([(0, 0), (-24, -sg * 14)], 1.0)
        ring(o, (-38, -sg * 22), 14, 0.9, fill="red", op=0.5)
    o.dot((0, 0), 3.5)


@prim("coat")
def coat(cv, it):
    """Coat on a hanger."""
    o = O(cv, it)
    o.ink([(0, -84), (0, -74), (6, -80), (2, -90), (-6, -88)], 0.7)
    o.ink([(-54, -46), (0, -74), (54, -46)], 0.9, smooth=False)
    body = [(-50, -48), (-20, -60), (0, -44), (20, -60), (50, -48), (76, 30), (56, 36), (44, -4), (44, 76), (-44, 76), (-44, -4), (-56, 36), (-76, 30)]
    o.fill(body, col=o.col or "red", op=0.55, smooth=False)
    o.ink(body, closed=True, smooth=False)
    o.ink([(0, -44), (0, 76)], 0.6)
    for y in (-14, 14, 42):
        o.dot((10, y), 3.5)


@prim("domino")
def domino(cv, it):
    o = O(cv, it)
    b = [(-14, -44), (14, -44), (14, 44), (-14, 44)]
    o.fill(b, col="paper", op=0.95, smooth=False)
    o.fill(b, col=o.col or "gold", op=0.3, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.ink([(-14, 0), (14, 0)], 0.5)
    for p in ((0, -22), (-6, 18), (6, 30)):
        o.dot(p, 3)


import prims_b98  # noqa: E402,F401  (batch 98 objects, prefixed b98_)


import prims_b97  # noqa: E402,F401  (batch 97 objects, all b97_*)


# ===================================================== batch 96 additions (P1 chunk 6)
@prim("b96_rocket")
def b96_rocket(cv, it):
    """Rocket pointing up (ang rotates), optional flame."""
    o = O(cv, it)
    body = [(0, -70), (18, -40), (18, 34), (-18, 34), (-18, -40)]
    o.fill(body, col=o.col or "paper", op=0.95)
    o.fill(body, col="gold", op=0.25)
    o.ink(body, closed=True)
    ring(o, (0, -16), 8, 0.8, fill="sky", op=0.6)
    for sg in (-1, 1):
        fin = [(sg * 18, 8), (sg * 36, 40), (sg * 18, 34)]
        o.fill(fin, col="red", op=0.6, smooth=False)
        o.ink(fin, closed=True, smooth=False, k=0.8)
    if it.get("flame", True):
        fl = [(-12, 36), (0, 80), (12, 36)]
        o.fill(fl, col="red", op=0.6)
        o.fill([(-6, 36), (0, 60), (6, 36)], col="gold", op=0.8)


@prim("b96_plane")
def b96_plane(cv, it):
    """Airliner seen from the side, nose to the right."""
    o = O(cv, it)
    body = [(-70, -6), (60, -10), (78, 0), (60, 10), (-66, 8)]
    o.fill(body, col=o.col or "paper", op=0.95)
    o.fill(body, col="sky", op=0.3)
    o.ink(body, closed=True)
    wing = [(-10, 2), (20, 2), (-24, 44), (-36, 44)]
    o.fill(wing, col="sky", op=0.5, smooth=False)
    o.ink(wing, closed=True, smooth=False, k=0.9)
    tail = [(-58, -6), (-72, -40), (-62, -40), (-40, -8)]
    o.fill(tail, col="red", op=0.6, smooth=False)
    o.ink(tail, closed=True, smooth=False, k=0.9)
    for x in range(-40, 50, 14):
        o.dot((x, -2), 2.4)


@prim("b96_heli")
def b96_heli(cv, it):
    """Helicopter, nose right."""
    o = O(cv, it)
    body = [(-30, -20), (24, -22), (46, 0), (30, 20), (-30, 18), (-40, 0)]
    o.fill(body, col=o.col or "red", op=0.55)
    o.ink(body, closed=True)
    o.fill([(10, -18), (30, -16), (40, -2), (10, -2)], col="sky", op=0.6, smooth=False)
    o.ink([(-40, -2), (-96, -8)], 1.1)
    o.ink([(-96, -20), (-96, 6)], 0.9)
    o.ink([(0, -22), (0, -34)], 1.0)
    o.ink([(-70, -36), (70, -34)], 1.1)
    o.ink([(-24, 20), (-24, 32)], 0.8)
    o.ink([(16, 20), (16, 32)], 0.8)
    o.ink([(-40, 34), (36, 34)], 1.0)


@prim("b96_satellite")
def b96_satellite(cv, it):
    o = O(cv, it)
    b = [(-16, -16), (16, -16), (16, 16), (-16, 16)]
    o.fill(b, col="gold", op=0.6, smooth=False)
    o.ink(b, closed=True, smooth=False)
    for sg in (-1, 1):
        pnl = [(sg * 22, -12), (sg * 70, -12), (sg * 70, 12), (sg * 22, 12)]
        o.fill(pnl, col="sky", op=0.6, smooth=False)
        o.ink(pnl, closed=True, smooth=False, k=0.8)
        for x in (38, 54):
            o.ink([(sg * x, -12), (sg * x, 12)], 0.5)
        o.ink([(sg * 16, 0), (sg * 22, 0)], 0.8)
    o.ink([(0, -16), (0, -34)], 0.8)
    o.ink(C((0, -40), 10, 200, 340, 10), 0.8)


@prim("b96_sofa")
def b96_sofa(cv, it):
    o = O(cv, it)
    back = [(-90, -50), (90, -50), (90, 10), (-90, 10)]
    o.fill(back, col=o.col or "red", op=0.5)
    o.ink(back, closed=True)
    seat = [(-80, 4), (80, 4), (80, 30), (-80, 30)]
    o.fill(seat, col=o.col or "red", op=0.4, smooth=False)
    o.ink(seat, closed=True, smooth=False)
    for sg in (-1, 1):
        arm = [(sg * 80, -14), (sg * 104, -14), (sg * 104, 34), (sg * 80, 34)]
        o.fill(arm, col=o.col or "red", op=0.6)
        o.ink(arm, closed=True)
        o.ink([(sg * 96, 34), (sg * 96, 48)], 1.0)
    o.ink([(0, 4), (0, 30)], 0.6)


@prim("b96_car")
def b96_car(cv, it):
    """Car, nose right; wheels at y=+20."""
    o = O(cv, it)
    body = [(-70, 20), (-72, -6), (-40, -12), (-22, -38), (26, -38), (46, -12), (72, -6), (72, 20)]
    o.fill(body, col=o.col or "red", op=0.55, smooth=False)
    o.ink(body, closed=True, smooth=False)
    o.fill([(-16, -32), (2, -32), (2, -14), (-32, -14)], col="sky", op=0.6, smooth=False)
    o.fill([(8, -32), (22, -32), (38, -14), (8, -14)], col="sky", op=0.6, smooth=False)
    for x in (-40, 42):
        ring(o, (x, 20), 14, 1.0, fill="ink", op=0.75)
        o.dot((x, 20), 4, col="paper")


@prim("b96_tube")
def b96_tube(cv, it):
    """Test tube with liquid (level 0..1)."""
    o = O(cv, it)
    lv = it.get("level", 0.5)
    y = 50 - 110 * lv
    o.fill([(-14, y), (14, y), (14, 50)] + C((0, 50), 14, 0, 180, 10)[1:] + [(-14, 50)], col=o.col or "sky", op=0.6, smooth=False)
    o.ink([(-14, -60), (-14, 50)] + C((0, 50), 14, 180, 0, 14)[1:] + [(14, -60)], 1.0, smooth=False)
    o.ink([(-20, -60), (20, -60)], 1.0)


@prim("b96_syringe")
def b96_syringe(cv, it):
    """Syringe pointing right (needle tip at +80)."""
    o = O(cv, it)
    b = [(-40, -12), (40, -12), (40, 12), (-40, 12)]
    o.fill([(0, -12), (40, -12), (40, 12), (0, 12)], col="sky", op=0.6, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.ink([(40, -6), (50, 0), (40, 6)], 0.9, smooth=False)
    o.ink([(50, 0), (82, 0)], 0.5)
    o.ink([(-40, 0), (-70, 0)], 1.0)
    o.ink([(-70, -14), (-70, 14)], 1.2)
    for x in (-20, 0, 20):
        o.ink([(x, -12), (x, -4)], 0.5)


@prim("b96_pill")
def b96_pill(cv, it):
    """Capsule pill."""
    o = O(cv, it)
    o.fill(C((-14, 0), 14, 90, 270, 10) + [(0, -14), (0, 14)], col="red", op=0.65)
    o.fill([(0, -14), (14, -14)] + C((14, 0), 14, -90, 90, 10) + [(0, 14)], col="paper", op=0.95)
    o.ink(C((-14, 0), 14, 90, 270, 12) + [(14, -14)] + C((14, 0), 14, -90, 90, 12) + [(-14, 14)], 0.8, smooth=False)
    o.ink([(0, -14), (0, 14)], 0.6)


@prim("b96_oven")
def b96_oven(cv, it):
    """Clay dome oven with an arched mouth and a glow."""
    o = O(cv, it)
    dome = C((0, 30), 70, 180, 360, 24) + [(70, 30), (-70, 30)]
    o.fill(dome, col=o.col or "gold", op=0.55)
    o.ink(C((0, 30), 70, 180, 360, 24), 1.1, smooth=False)
    o.ink([(-80, 30), (80, 30)], 1.0)
    mouth = C((0, 30), 26, 180, 360, 14)
    o.fill(mouth + [(26, 30)], col="red", op=0.6)
    o.ink(mouth, 0.9, smooth=False)


@prim("b96_barrel")
def b96_barrel(cv, it):
    o = O(cv, it)
    b = [(-34, -50), (34, -50), (44, 0), (34, 50), (-34, 50), (-44, 0)]
    o.fill(b, col=o.col or "gold", op=0.6)
    o.ink(b, closed=True)
    for y, x in ((-30, 38), (30, 38)):
        o.ink([(-x, y), (0, y + 4), (x, y)], 0.8)
    for x in (-14, 14):
        o.ink([(x, -50), (x * 1.3, 0), (x, 50)], 0.5)
    o.ink(C((0, -50), 34, 0, 360, 20, ry=8), 0.8, smooth=False)


@prim("b96_tank")
def b96_tank(cv, it):
    """Glass water tank (aquarium), local -80..80 x -50..50."""
    o = O(cv, it)
    o.fill([(-80, -30), (80, -30), (80, 50), (-80, 50)], col=o.col or "sky", op=0.4, smooth=False)
    o.ink([(-80, -50), (-80, 50), (80, 50), (80, -50)], 1.0, smooth=False)
    o.ink([(-80, -30), (80, -30)], 0.5, col="sky")


@prim("b96_corn")
def b96_corn(cv, it):
    """Ear of corn with husk leaves, pointing up."""
    o = O(cv, it)
    cob = [(0, -70), (18, -40), (18, 30), (0, 40), (-18, 30), (-18, -40)]
    o.fill(cob, col="gold", op=0.8)
    o.ink(cob, closed=True, k=0.9)
    for y in range(-48, 30, 12):
        o.ink([(-16, y), (16, y)], 0.35)
    for x in (-8, 0, 8):
        o.ink([(x, -60), (x, 34)], 0.35)
    for sg in (-1, 1):
        lf = [(0, 60), (sg * 34, 20), (sg * 30, -40), (sg * 16, 10)]
        o.fill(lf, col="sage", op=0.6)
        o.ink(lf, closed=True, k=0.8)


@prim("b96_pod")
def b96_pod(cv, it):
    """Open bean pod with beans."""
    o = O(cv, it)
    pod = [(-70, 0), (-40, -20), (40, -20), (74, -4), (40, 22), (-40, 22)]
    o.fill(pod, col="sage", op=0.55)
    o.ink(pod, closed=True)
    for x in (-36, -12, 12, 36):
        ring(o, (x, 0), 11, 0.7, fill="gold", op=0.8)


@prim("b96_pine")
def b96_pine(cv, it):
    """Pine tree (tiers), base at y=+90."""
    o = O(cv, it)
    o.fill([(-8, 60), (8, 60), (8, 90), (-8, 90)], col="gold", op=0.7, smooth=False)
    o.ink([(-8, 60), (-8, 90)], 0.8)
    o.ink([(8, 60), (8, 90)], 0.8)
    for k, (y0, hw) in enumerate(((-90, 30), (-50, 44), (-10, 58))):
        t = [(0, y0), (hw, y0 + 70), (-hw, y0 + 70)]
        o.fill(t, col=o.col or "sage", op=0.65, smooth=False)
        o.ink(t, closed=True, smooth=False, k=0.9)


@prim("b96_palm")
def b96_palm(cv, it):
    """Palm tree, base at y=+100, crown at top-ish."""
    o = O(cv, it)
    tr = [(-6, 100), (6, 100), (14, 0), (26, -70), (18, -72), (2, 0)]
    o.fill(tr, col="gold", op=0.7)
    o.ink([(-6, 100), (2, 0), (18, -72)], 1.0)
    o.ink([(6, 100), (14, 0), (26, -70)], 1.0)
    c = (22, -74)
    for a in (-170, -130, -60, -20, 30, 150):
        tip = add(c, unit(a), 70)
        mid = add(add(c, unit(a), 36), (0, -14))
        lf = [c, mid, tip, add(add(c, unit(a), 40), (0, 6))]
        o.fill(lf, col="sage", op=0.65)
        o.ink([c, mid, tip], 0.9)
    for p in ((10, -60), (30, -58)):
        ring(o, p, 8, 0.7, fill="gold", op=0.8)


@prim("b96_bush")
def b96_bush(cv, it):
    """Round leafy bush sitting on y=+40."""
    o = O(cv, it)
    pts = []
    for (cx, cy, r, a0, a1) in ((-50, 10, 32, 100, 250), (-20, -20, 36, 180, 300), (24, -22, 36, 230, 350), (54, 8, 30, 280, 430)):
        pts += C((cx, cy), r, a0, a1, 10)
    pts += [(60, 40), (-60, 40)]
    o.fill(pts, col=o.col or "sage", op=0.6)
    o.ink(pts, closed=True, k=1.0)
    for p in ((-30, 0), (10, -10), (30, 16), (-6, 20)):
        o.ink([p, add(p, (8, -6))], 0.5)


@prim("b96_cabinet")
def b96_cabinet(cv, it):
    """Two-door cabinet with shelves showing when open (open 0/1)."""
    o = O(cv, it)
    b = [(-60, -80), (60, -80), (60, 80), (-60, 80)]
    o.fill(b, col=o.col or "gold", op=0.55, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.ink([(0, -80), (0, 80)], 0.8)
    o.ink([(-60, 40), (60, 40)], 0.8)
    for x in (-10, 10):
        o.dot((x, -10), 4)
    for x in (-30, 30):
        o.ink([(x - 10, 60), (x + 10, 60)], 0.9)
    o.ink([(-56, 80), (-56, 92)], 1.0)
    o.ink([(56, 80), (56, 92)], 1.0)


@prim("b96_screen")
def b96_screen(cv, it):
    """Computer monitor/device on a stand; content: code|chart|none."""
    o = O(cv, it)
    b = [(-70, -50), (70, -50), (70, 40), (-70, 40)]
    o.fill(b, col="sky", op=0.35, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.ink([(0, 40), (0, 60)], 1.0)
    o.ink([(-30, 62), (30, 62)], 1.1)
    c = it.get("content", "code")
    if c == "code":
        for k, (x0, x1) in enumerate(((-56, -10), (-44, 20), (-44, 4), (-56, -24), (-44, 30))):
            o.ink([(x0, -34 + k * 14), (x1, -34 + k * 14)], 0.55, col="red" if k == 2 else "ink")
    elif c == "chart":
        o.ink([(-56, 28), (-30, 6), (-6, 14), (22, -18), (56, -32)], 0.8, col="red")


@prim("b96_switch")
def b96_switch(cv, it):
    """Wall light switch plate; on true = toggle up."""
    o = O(cv, it)
    b = [(-30, -44), (30, -44), (30, 44), (-30, 44)]
    o.fill(b, col="paper", op=0.95, smooth=False)
    o.fill(b, col="gold", op=0.25, smooth=False)
    o.ink(b, closed=True, smooth=False)
    tg = [(-10, -24), (10, -24), (10, 24), (-10, 24)]
    o.ink(tg, closed=True, smooth=False, k=0.8)
    y = -10 if it.get("on", True) else 10
    o.fill([(-10, y - 14), (10, y - 14), (10, y + 14), (-10, y + 14)], col="red", op=0.7, smooth=False)


@prim("b96_plug")
def b96_plug(cv, it):
    """Plug on a cable end; pins point right."""
    o = O(cv, it)
    b = [(-24, -18), (14, -18), (14, 18), (-24, 18)]
    o.fill(b, col="ink", op=0.6, smooth=False)
    o.ink(b, closed=True, smooth=False)
    for y in (-8, 8):
        o.ink([(14, y), (34, y)], 0.9)


@prim("b96_galaxy")
def b96_galaxy(cv, it):
    """Spiral galaxy with a bright core."""
    o = O(cv, it)
    for arm in (0, 180):
        pts = []
        for k in range(30):
            a = arm + k * 14
            r = 8 + k * 2.6
            pts.append((math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r * 0.55))
        o.ink(pts, 0.9, col="sky")
        for k in range(4, 30, 5):
            p = pts[k]
            o.dot(p, 2.4, col="gold")
    o.fill(C((0, 0), 16, 0, 340, 16, ry=10), col="gold", op=0.8)


@prim("b96_crystal")
def b96_crystal(cv, it):
    """Cluster of three prism crystals."""
    o = O(cv, it)
    for dx, h, w, a in ((-26, 60, 14, -16), (0, 90, 18, 0), (26, 56, 14, 16)):
        pts = [(-w, 40), (-w, 40 - h), (0, 40 - h - 20), (w, 40 - h), (w, 40)]
        pts = [add(_b96_rot2(p, a), (dx, 0)) for p in pts]
        o.fill(pts, col=o.col or "sky", op=0.55, smooth=False)
        o.ink(pts, closed=True, smooth=False, k=0.9)
        o.ink([pts[2], add(_b96_rot2((0, 40), a), (dx, 0))], 0.4)


def _b96_rot2(p, a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (p[0] * c - p[1] * s, p[0] * s + p[1] * c)


@prim("b96_lungs")
def b96_lungs(cv, it):
    o = O(cv, it)
    o.ink([(0, -70), (0, -30)], 1.2)
    for sg in (-1, 1):
        o.ink([(0, -30), (sg * 20, -14)], 1.0)
        lob = [(sg * 8, -30), (sg * 40, -50), (sg * 60, -10), (sg * 62, 50), (sg * 30, 60), (sg * 10, 40)]
        o.fill(lob, col=o.col or "red", op=0.5)
        o.ink(lob, closed=True)
        o.ink([(sg * 20, -14), (sg * 34, 10), (sg * 40, 30)], 0.5)


@prim("b96_needle")
def b96_needle(cv, it):
    """Sewing needle with thread (pointing right)."""
    o = O(cv, it)
    o.ink([(-60, 0), (60, 0)], 0.8)
    o.ink(C((-52, 0), 5, 0, 360, 10, ry=3), 0.5, smooth=False)
    o.ink([(-52, 0), (-70, 20), (-60, 40), (-80, 50)], 0.6, col="red")


@prim("b96_shell")
def b96_shell(cv, it):
    """Scallop seashell."""
    o = O(cv, it)
    pts = C((0, 20), 60, 190, 350, 20) + [(16, 40), (-16, 40)]
    o.fill(pts, col=o.col or "gold", op=0.6)
    o.ink(pts, closed=True)
    for a in (205, 235, 270, 305, 335):
        o.ink([(0, 40), add((0, 20), unit(a), 56)], 0.5)


@prim("b96_turtle")
def b96_turtle(cv, it):
    """Turtle facing right."""
    o = O(cv, it)
    sh = C((0, 10), 56, 180, 360, 20, ry=44)
    o.fill(sh + [(56, 10)], col=o.col or "sage", op=0.6)
    o.ink(sh + [(56, 10), (-56, 10)], 1.0, smooth=False)
    o.ink([(-30, 10), (-20, -18), (20, -18), (30, 10)], 0.6, smooth=False)
    o.ink([(-20, -18), (-10, -34)], 0.5)
    o.ink([(20, -18), (10, -34)], 0.5)
    ring(o, (72, 2), 14, 0.9, fill="sage", op=0.4)
    o.dot((76, -2), 2.4)
    for x in (-34, 30):
        o.ink([(x, 10), (x, 26)], 1.3)
    o.ink([(-56, 8), (-70, 14)], 0.9)


@prim("b96_window")
def b96_window(cv, it):
    """Window with frame and cross bars (no curtains)."""
    o = O(cv, it)
    b = [(-50, -60), (50, -60), (50, 60), (-50, 60)]
    o.fill(b, col="sky", op=0.35, smooth=False)
    o.ink(b, closed=True, smooth=False, k=1.1)
    o.ink([(0, -60), (0, 60)], 0.8)
    o.ink([(-50, 0), (50, 0)], 0.8)


@prim("b96_graph")
def b96_graph(cv, it):
    """Axes with a line: kind up|curve|steady|down|peak|bars."""
    o = O(cv, it)
    o.ink([(-70, -70), (-70, 60), (80, 60)], 1.0, smooth=False)
    k = it.get("kind", "up")
    pts = {"up": [(-60, 40), (-30, 30), (0, 10), (30, -10), (60, -50)],
           "curve": [(-60, 50), (-40, 10), (-20, -20), (10, -40), (40, -46), (70, -48)],
           "steady": [(-60, 40), (-30, 25), (0, 10), (30, -5), (60, -20)],
           "down": [(-60, -50), (-30, -40), (0, -10), (30, 20), (60, 40)],
           "peak": [(-60, 40), (-30, 10), (0, -50), (30, 10), (60, 40)]}.get(k)
    if pts:
        o.ink(pts, 1.1, col=it.get("line", "red"), smooth=k in ("curve", "peak"))
    if k == "bars":
        for i, h in enumerate(it.get("bars", [30, 60, 90])):
            x = -50 + i * 40
            b = [(x, 60), (x + 26, 60), (x + 26, 60 - h), (x, 60 - h)]
            o.fill(b, col="red" if i == len(it.get("bars", [30, 60, 90])) - 1 else "gold", op=0.6, smooth=False)
            o.ink(b, closed=True, smooth=False, k=0.7)


@prim("b96_pie")
def b96_pie(cv, it):
    """Pie chart with one slice (frac 0..1) in red."""
    o = O(cv, it)
    f = it.get("frac", 0.3)
    ring(o, (0, 0), 50, 1.0, fill="gold", op=0.4)
    sl = [(0, 0)] + C((0, 0), 50, -90, -90 + 360 * f, 16)
    o.fill(sl, col="red", op=0.65, smooth=False)
    o.ink([add((0, 0), unit(-90), 50), (0, 0), add((0, 0), unit(-90 + 360 * f), 50)], 0.9, smooth=False)


@prim("b96_cross_x")
def b96_cross_x(cv, it):
    """Red X mark (wrong / not allowed)."""
    o = O(cv, it)
    o.ink([(-30, -30), (30, 30)], 1.6, col=o.col or "red")
    o.ink([(30, -30), (-30, 30)], 1.6, col=o.col or "red")


@prim("b96_check")
def b96_check(cv, it):
    """Tick mark."""
    o = O(cv, it)
    o.ink([(-30, 0), (-8, 24), (34, -30)], 1.6, col=o.col or "sage", smooth=False)


@prim("b96_noentry")
def b96_noentry(cv, it):
    """Prohibition circle with slash."""
    o = O(cv, it)
    ring(o, (0, 0), 50, 1.4)
    o.ink(C((0, 0), 50, 0, 360, 30), 2.2, col="red", smooth=False)
    o.ink([(-35, -35), (35, 35)], 2.2, col="red")


@prim("b96_wing")
def b96_wing(cv, it):
    """Feathered wing (bird/angel style) pointing up-left."""
    o = O(cv, it)
    pts = [(0, 0), (-30, -40), (-70, -60), (-60, -30), (-74, -24), (-56, -6), (-64, 4), (-40, 10)]
    o.fill(pts, col=o.col or "paper", op=0.95)
    o.fill(pts, col="sky", op=0.3)
    o.ink(pts, closed=True, k=0.8)


@prim("b96_crack")
def b96_crack(cv, it):
    """Zig-zag crack line, length ~ 140 units along x."""
    o = O(cv, it)
    o.ink([(-70, 0), (-40, -10), (-20, 8), (6, -6), (30, 10), (50, -4), (70, 4)], 1.0, smooth=False)


@prim("b96_steam")
def b96_steam(cv, it):
    """Three rising steam curls."""
    o = O(cv, it)
    for x in (-24, 0, 24):
        o.ink([(x, 40), (x + 10, 20), (x - 6, 0), (x + 8, -20), (x - 4, -40)], 0.8, col=o.col or "sky")


@prim("b96_carpet")
def b96_carpet(cv, it):
    """Rug seen in perspective with a fringe."""
    o = O(cv, it)
    b = [(-80, -24), (80, -24), (100, 24), (-100, 24)]
    o.fill(b, col=o.col or "red", op=0.55, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.ink([(-60, -14), (60, -14), (74, 14), (-74, 14)] + [(-60, -14)], 0.5, smooth=False, col="gold")
    for x in range(-96, 100, 12):
        o.ink([(x, 24), (x, 32)], 0.4)
    for x in range(-78, 80, 12):
        o.ink([(x, -24), (x * 0.98, -32)], 0.4)
import prims_b102  # noqa: E402,F401  (batch 102 objects, all b102_*)
import prims_b101  # noqa: E402,F401  (batch 101 objects, all b101_*)


import prims_b103  # noqa: E402,F401  (batch 103 objects, all b103_*)
import prims_b107  # noqa: E402,F401  (batch 107 objects, all b107_*)
import prims_b104  # noqa: E402,F401  (batch 104 objects, all b104_*)
import prims_b108  # noqa: E402,F401  (batch 108 objects, all b108_*)
import prims_b105  # noqa: E402,F401  (batch 105 objects, all b105_*)
import prims_b106  # noqa: E402,F401  (batch 106 objects, all b106_*)
