"""Extra objects for words batch 104 (picture audit, chunk 4). All names prefixed b104_.
Imported at the end of prims_obj.py. Same conventions as prims_obj (local frame ~ -50..50)."""
from __future__ import annotations
from prims import prim
from prims_obj import O, C, ring


@prim("b104_stomach")
def b104_stomach(cv, it):
    """J-shaped stomach organ (food pipe enters top-left, exits bottom-right)."""
    o = O(cv, it)
    b = [(-18, -50), (-8, -50), (-6, -30), (18, -34), (42, -18), (48, 10), (36, 36), (10, 48),
         (-18, 44), (-30, 30), (-22, 18), (-4, 24), (14, 18), (18, 2), (6, -10), (-14, -8), (-24, -24)]
    o.fill(b, col=o.col or "red", op=0.55)
    o.ink(b, closed=True)
    o.ink([(-30, 30), (-44, 40), (-50, 52)], 0.9)
    o.ink([(-18, -50), (-20, -64)], 0.9)
    o.ink([(-8, -50), (-6, -64)], 0.9)


@prim("b104_intestine")
def b104_intestine(cv, it):
    """Coiled intestine seen from the front, inside a rounded frame."""
    o = O(cv, it)
    pts = [(-40, -30), (40, -30), (44, -18), (-36, -14), (-40, 0), (40, 2), (44, 16), (-36, 18), (-40, 32), (40, 34)]
    o.fill([(-48, -40), (48, -40), (52, 44), (-52, 44)], col=o.col or "red", op=0.25)
    o.ink([(-48, -40), (-52, 44), (52, 44), (48, -40)], 1.0, smooth=True)
    o.ink(pts, 1.2, col="red")


@prim("b104_chili")
def b104_chili(cv, it):
    """Chili pepper, stem at -x, tip curling down at +x."""
    o = O(cv, it)
    b = [(-36, -8), (-10, -16), (20, -12), (40, 4), (46, 24), (36, 14), (14, 6), (-12, 8), (-36, 6)]
    o.fill(b, col="red", op=0.8)
    o.ink(b, closed=True)
    o.fill([(-36, -8), (-48, -14), (-50, 2), (-36, 6)], col="sage", op=0.8, smooth=False)
    o.ink([(-48, -6), (-60, -16)], 0.9)


@prim("b104_grin")
def b104_grin(cv, it):
    """Big front face with a wide toothy grin (mouth corners to the ears)."""
    o = O(cv, it)
    ring(o, (0, 0), 50, 1.1, fill="gold", op=0.3)
    for x in (-18, 18):
        o.ink(C((x, -12), 8, 200, 340, 10), 0.8)
    m = [(-36, 6), (36, 6), (24, 30), (0, 38), (-24, 30)]
    o.fill(m, col="paper", op=0.95)
    o.ink(m, closed=True, smooth=False)
    o.ink([(-32, 14), (32, 14)], 0.5, smooth=False)
    for x in (-20, -8, 4, 16):
        o.ink([(x, 6), (x, 14)], 0.4, smooth=False)
    o.ink([(-40, 4), (-46, -2)], 0.6)
    o.ink([(40, 4), (46, -2)], 0.6)
    for x in (-34, 34):
        o.fill(C((x, 12), 7, 0, 340, 10), col="red", op=0.4)


@prim("b104_toothbrush")
def b104_toothbrush(cv, it):
    """Toothbrush, head at +x, bristles up."""
    o = O(cv, it)
    h = [(-60, -4), (40, -4), (40, 4), (-60, 4)]
    o.fill(h, col=o.col or "sky", op=0.7, smooth=False)
    o.ink(h + [(-60, -4)], 0.8, smooth=False)
    for x in range(20, 42, 5):
        o.ink([(x, -4), (x, -16)], 0.6, smooth=False)


@prim("b104_multitool")
def b104_multitool(cv, it):
    """Pocket multitool: red body with knife, scissors, screwdriver fanned out."""
    o = O(cv, it)
    body = [(-40, -10), (30, -10), (36, 0), (30, 10), (-40, 10), (-46, 0)]
    o.fill(body, col="red", op=0.8)
    o.ink(body, closed=True, smooth=False)
    o.ink([(-30, -10), (-50, -50), (-38, -52), (-22, -10)], 0.8, smooth=False)  # blade
    o.ink([(0, -10), (6, -56)], 0.9)  # screwdriver
    o.ink([(2, -56), (10, -56)], 0.9, smooth=False)
    o.ink([(20, -10), (46, -40)], 0.8)  # scissors
    o.ink([(24, -10), (54, -30)], 0.8)
    ring(o, (-30, 0), 3, 0.5)


@prim("b104_icecream")
def b104_icecream(cv, it):
    """Ice-cream cone with two scoops."""
    o = O(cv, it)
    cone = [(-22, 0), (22, 0), (0, 60)]
    o.fill(cone, col="gold", op=0.7, smooth=False)
    o.ink(cone + [(-22, 0)], 0.9, smooth=False)
    o.ink([(-12, 10), (8, 40)], 0.4, smooth=False)
    o.ink([(12, 10), (-8, 40)], 0.4, smooth=False)
    ring(o, (0, -16), 22, 0.9, fill="red", op=0.6)
    ring(o, (0, -46), 18, 0.9, fill="paper", op=0.9)


@prim("b104_robe")
def b104_robe(cv, it):
    """Long gown/robe on a hanger reaching to the floor."""
    o = O(cv, it)
    o.ink([(-4, -96), (0, -104), (6, -98), (0, -90)], 0.6)
    o.ink([(-30, -78), (0, -90), (30, -78)], 0.8, smooth=False)
    b = [(-28, -80), (-10, -84), (0, -70), (10, -84), (28, -80), (40, -40), (32, -34), (26, -50),
         (36, 90), (-36, 90), (-26, -50), (-32, -34), (-40, -40)]
    o.fill(b, col=o.col or "sky", op=0.6, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.ink([(0, -70), (0, 90)], 0.4)
    o.ink([(-26, -40), (26, -40)], 0.5, col="gold")


@prim("b104_washer")
def b104_washer(cv, it):
    """Front-loading washing machine."""
    o = O(cv, it)
    b = [(-46, -56), (46, -56), (46, 56), (-46, 56)]
    o.fill(b, col="paper", op=0.9, smooth=False)
    o.ink(b + [(-46, -56)], 1.0, smooth=False)
    o.ink([(-46, -36), (46, -36)], 0.6, smooth=False)
    ring(o, (24, -46), 5, 0.5)
    ring(o, (0, 10), 30, 1.0, fill="sky", op=0.45)
    ring(o, (0, 10), 20, 0.5)


@prim("b104_wallet")
def b104_wallet(cv, it):
    """Folded wallet with a note sticking out."""
    o = O(cv, it)
    o.fill([(-30, -30), (20, -38), (24, -10), (-26, -4)], col="sage", op=0.8, smooth=False)
    b = [(-40, -20), (40, -20), (40, 26), (-40, 26)]
    o.fill(b, col="red", op=0.7, smooth=False)
    o.ink(b + [(-40, -20)], 1.0, smooth=False)
    o.ink([(10, -4), (40, -4), (40, 12), (10, 12), (10, -4)], 0.6, smooth=False)
    ring(o, (30, 4), 3, 0.5)


@prim("b104_arch")
def b104_arch(cv, it):
    """Stone arch of wedge blocks; keystone at the top drawn red (key: red|gap)."""
    o = O(cv, it)
    import math
    n = 9
    for i in range(n):
        a0, a1 = 180 + i * 180 / n, 180 + (i + 1) * 180 / n
        pts = []
        for a, r in ((a0, 90), (a1, 90), (a1, 60), (a0, 60)):
            pts.append((r * math.cos(math.radians(a)), 40 + r * math.sin(math.radians(a))))
        if i == n // 2:
            if it.get("key", "red") == "gap":
                o.dash(pts + [pts[0]], 0.6)
                continue
            o.fill(pts, col="red", op=0.75, smooth=False)
        else:
            o.fill(pts, col="gold", op=0.45, smooth=False)
        o.ink(pts + [pts[0]], 0.7, smooth=False)
    for x in (-90, 60):
        b = [(x, 40), (x + 30, 40), (x + 30, 110), (x, 110)]
        o.fill(b, col="gold", op=0.45, smooth=False)
        o.ink(b + [(x, 40)], 0.7, smooth=False)


@prim("b104_tie")
def b104_tie(cv, it):
    """Neck tie."""
    o = O(cv, it)
    b = [(-6, -40), (6, -40), (4, -30), (12, 30), (0, 44), (-12, 30), (-4, -30)]
    o.fill(b, col=o.col or "red", op=0.8, smooth=False)
    o.ink(b + [(-6, -40)], 0.7, smooth=False)
