"""Extra objects for words batch 107 (picture audit, chunk 7). All names prefixed b107_.
Imported at the end of prims_obj.py. Same conventions as prims_obj (local frame ~ -50..50)."""
from __future__ import annotations
from prims import prim
from prims_obj import O, C, ring


@prim("b107_rifle")
def b107_rifle(cv, it):
    """Long hunting rifle, side view, barrel to +x (target-practice object)."""
    o = O(cv, it)
    stock = [(-110, -6), (-60, -10), (-40, -4), (-40, 10), (-60, 8), (-112, 26), (-118, 20)]
    o.fill(stock, col=o.col or "gold", op=0.7, smooth=False)
    o.ink(stock, closed=True, smooth=False)
    body = [(-40, -10), (20, -10), (20, 4), (-40, 4)]
    o.fill(body, col="ink", op=0.35, smooth=False)
    o.ink(body, closed=True, smooth=False)
    o.ink([(20, -6), (120, -6)], 1.4, smooth=False)
    o.ink([(20, 0), (100, 0)], 0.9, smooth=False)
    o.ink([(112, -6), (112, -14)], 0.8, smooth=False)
    o.ink([(-10, 4), (-8, 18), (4, 18), (6, 4)], 0.8, smooth=False)
    o.ink([(-2, 6), (-4, 14)], 0.6)


@prim("b107_fork")
def b107_fork(cv, it):
    """Table fork, tines pointing +y (down) in the local frame."""
    o = O(cv, it)
    o.ink([(0, -80), (0, 0)], 1.4, smooth=False)
    o.ink([(-16, 0), (16, 0)], 1.2, smooth=False)
    for x in (-16, -5, 5, 16):
        o.ink([(x, 0), (x, 34)], 0.9, smooth=False)


@prim("b107_train")
def b107_train(cv, it):
    """Steam locomotive facing +x with a smoke puff."""
    o = O(cv, it)
    boiler = [(-30, -30), (60, -30), (66, -22), (66, 14), (-30, 14)]
    o.fill(boiler, col=o.col or "red", op=0.6, smooth=False)
    o.ink(boiler, closed=True, smooth=False)
    cab = [(-80, -60), (-30, -60), (-30, 14), (-80, 14)]
    o.fill(cab, col="gold", op=0.6, smooth=False)
    o.ink(cab, closed=True, smooth=False)
    o.ink([(-70, -50), (-42, -50), (-42, -26), (-70, -26), (-70, -50)], 0.7, smooth=False)
    o.ink([(-88, -64), (-22, -64)], 1.2, smooth=False)
    chim = [(30, -30), (30, -54), (24, -62), (50, -62), (44, -54), (44, -30)]
    o.fill(chim, col="ink", op=0.4, smooth=False)
    o.ink(chim, closed=True, smooth=False)
    o.ink([(66, 14), (84, 26), (66, 26)], 0.8, smooth=False)
    for x, r in ((-60, 16), (-6, 16), (40, 16)):
        ring(o, (x, 28), r, 1.0, fill="ink", op=0.6)
        o.dot((x, 28), 4, col="paper")
    o.ink([(-60, 28), (40, 28)], 0.8, smooth=False)
    for cx, cy, r in ((40, -78, 12), (60, -96, 16), (88, -110, 20)):
        ring(o, (cx, cy), r, 0.7, fill="sky", op=0.25)


@prim("b107_snakeskin")
def b107_snakeskin(cv, it):
    """Empty, pale shed snake skin: hollow wavy tube with scale marks."""
    o = O(cv, it)
    top = [(-100, 0), (-70, -20), (-40, -6), (-10, -22), (20, -8), (50, -24), (80, -10), (100, -14)]
    bot = [(100, 2), (80, 6), (50, -6), (20, 10), (-10, -4), (-40, 12), (-70, -2), (-100, 8)]
    o.fill(top + bot, col=o.col or "paper", op=0.9)
    o.ink(top, 0.7)
    o.ink(bot, 0.7)
    for i in range(len(top) - 1):
        a, b = top[i], bot[len(bot) - 1 - i]
        o.ink([((a[0] + b[0]) / 2 - 4, (a[1] + b[1]) / 2 - 3), ((a[0] + b[0]) / 2 + 4, (a[1] + b[1]) / 2 + 3)], 0.4)


@prim("b107_sandcastle")
def b107_sandcastle(cv, it):
    """Small block-tower / sand castle; broken=True draws it toppled into pieces."""
    o = O(cv, it)
    col = o.col or "gold"
    if it.get("broken"):
        for (x, y, a) in ((-50, 30, 0), (-10, 34, 0), (30, 28, 1), (60, 36, 0), (0, 10, 1)):
            b = [(x - 16, y - 12), (x + 16, y - 12 + a * 6), (x + 16, y + 12), (x - 16, y + 12)]
            o.fill(b, col=col, op=0.7, smooth=False)
            o.ink(b, closed=True, smooth=False, k=0.8)
        return
    base = [(-50, 0), (50, 0), (50, 46), (-50, 46)]
    mid = [(-30, -40), (30, -40), (30, 0), (-30, 0)]
    for b in (base, mid):
        o.fill(b, col=col, op=0.7, smooth=False)
        o.ink(b, closed=True, smooth=False)
    o.ink([(-30, -40), (-30, -52), (-16, -52), (-16, -44), (-6, -44), (-6, -52), (6, -52), (6, -44),
           (16, -44), (16, -52), (30, -52), (30, -40)], 0.8, smooth=False)
    o.ink([(0, -52), (0, -80)], 0.8)
    o.fill([(0, -80), (22, -72), (0, -64)], col="red", op=0.9, smooth=False)


@prim("b107_pipe")
def b107_pipe(cv, it):
    """Horizontal pipe/tube with a bulge, a crack and a spray (burst=True)."""
    o = O(cv, it)
    col = o.col or "sky"
    top = [(-130, -16), (-40, -16), (-20, -30), (20, -30), (40, -16), (130, -16)]
    bot = [(130, 16), (40, 16), (20, 30), (-20, 30), (-40, 16), (-130, 16)]
    o.fill(top + bot, col=col, op=0.5, smooth=False)
    o.ink(top, 1.0)
    o.ink(bot, 1.0)
    o.ink([(-130, -16), (-130, 16)], 0.8)
    o.ink([(130, -16), (130, 16)], 0.8)
    if it.get("burst", True):
        o.ink([(-14, -30), (-6, -20), (2, -32), (8, -22), (14, -30)], 1.1, smooth=False, col="red")
        for a, l in ((-120, 60), (-100, 76), (-80, 70), (-60, 58)):
            import math
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            o.ink([(ca * 36, sa * 36 - 8), (ca * l, sa * l - 8)], 0.6, col=col)


@prim("b107_worm")
def b107_worm(cv, it):
    """Earthworm made of n ring segments along x (head at +x); `hi` = index of a red segment."""
    import math
    o = O(cv, it)
    n = it.get("n", 11)
    hi = it.get("hi", -1)
    for i in range(n):
        x = -100 + i * 200 / (n - 1)
        y = 10 * math.sin(i * 0.9)
        r = 13 if 0 < i < n - 1 else 10
        c = "red" if i == hi else (o.col or "gold")
        pts = [(x + 9 * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))) for a in range(0, 360, 30)]
        o.fill(pts, col=c, op=0.85 if i == hi else 0.55)
        o.ink(pts, closed=True, k=0.7)
    o.dot((100 + 4, 10 * math.sin((n - 1) * 0.9) - 3), 2.5)
