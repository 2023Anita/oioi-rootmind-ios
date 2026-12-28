"""Extra objects for words batch 108 (picture audit, chunk 8). All names prefixed b108_.
Imported at the end of prims_obj.py. Same conventions as prims_obj (local frame ~ -50..50)."""
from __future__ import annotations
from prims import prim
from prims_obj import O, C, ring


@prim("b108_solar")
def b108_solar(cv, it):
    """Solar panel on a short stand, tilted; 3x2 grid of cells."""
    o = O(cv, it)
    b = [(-60, -30), (50, -46), (60, 10), (-50, 26)]
    o.fill(b, col=o.col or "sky", op=0.7, smooth=False)
    o.ink(b, closed=True, smooth=False, k=1.1)
    for t in (1 / 3, 2 / 3):
        a = (-60 + 110 * t, -30 - 16 * t)
        c = (-50 + 110 * t, 26 - 16 * t)
        o.ink([a, c], 0.5, smooth=False)
    o.ink([(-55, -2), (55, -18)], 0.5, smooth=False)
    o.ink([(0, 18), (0, 56)], 1.0)
    o.ink([(-22, 56), (22, 56)], 1.0)


@prim("b108_leg")
def b108_leg(cv, it):
    """Lower leg standing, foot to +x; swollen=True puffs the ankle (red)."""
    o = O(cv, it)
    sw = it.get("swollen", False)
    if sw:
        pts = [(-16, -90), (16, -90), (18, -20), (34, 0), (34, 26), (70, 34), (72, 50), (-26, 50), (-34, 20), (-30, -6), (-18, -24)]
    else:
        pts = [(-16, -90), (16, -90), (14, -10), (16, 26), (62, 34), (66, 50), (-20, 50), (-18, 20), (-16, -10)]
    o.fill(pts, col="gold", op=0.35)
    o.ink(pts, closed=True)
    if sw:
        o.fill(C((2, 14), 34, 0, 340, 18, 28)[:-1], col="red", op=0.45)
        for a in (-150, -110, -30, 10):
            from prims_obj import unit, add
            p0 = add((2, 14), unit(a), 44)
            p1 = add((2, 14), unit(a), 56)
            o.ink([p0, p1], 0.6, col="red")


@prim("b108_banana")
def b108_banana(cv, it):
    """Banana cut into `parts` segments with gaps (for syllables)."""
    o = O(cv, it)
    n = it.get("parts", 3)
    gap = it.get("gap", 10)
    span = 240
    seg = (span - gap * (n - 1)) / n
    import math
    for i in range(n):
        a0 = -120 + i * (seg + gap)
        a1 = a0 + seg
        top, bot = [], []
        for k in range(9):
            x = a0 + (a1 - a0) * k / 8
            yc = -0.0028 * x * x + 20
            th = 30 - 0.0013 * x * x
            top.append((x, yc - th))
            bot.append((x, yc + th))
        poly = top + bot[::-1]
        o.fill(poly, col=o.col or "gold", op=0.7)
        o.ink(poly, closed=True, smooth=False)
        if i == 0:
            o.fill(poly[:2] + poly[-2:], col="ink", op=0.6, smooth=False)
        if i == n - 1:
            o.ink([top[-1], (top[-1][0] + 16, top[-1][1] - 22)], 1.2)


@prim("b108_piano")
def b108_piano(cv, it):
    """Upright piano facing viewer, keyboard band; at = floor centre."""
    o = O(cv, it)
    body = [(-90, 0), (-90, -150), (90, -150), (90, 0)]
    o.fill(body, col=o.col or "ink", op=0.35, smooth=False)
    o.ink(body, closed=True, smooth=False, k=1.1)
    kb = [(-96, -78), (96, -78), (96, -58), (-96, -58)]
    o.fill(kb, col="paper", op=0.95, smooth=False)
    o.ink(kb, closed=True, smooth=False)
    for i in range(1, 16):
        x = -96 + i * 12
        o.ink([(x, -78), (x, -58)], 0.4, smooth=False)
        if i % 7 not in (3, 0):
            o.solid([(x - 3, -78), (x + 3, -78), (x + 3, -68), (x - 3, -68)])
    o.ink([(-80, 0), (-80, -58)], 0.6)
    o.ink([(80, 0), (80, -58)], 0.6)


@prim("b108_cap")
def b108_cap(cv, it):
    """Baseball cap, peak to +x."""
    o = O(cv, it)
    crown = C((0, 0), 34, 180, 360, 14, 28) + [(34, 0)]
    o.fill(crown, col=o.col or "red", op=0.75)
    o.ink(crown + [(-34, 0)], 1.0, smooth=False)
    peak = [(30, 0), (62, 4), (60, 12), (28, 8)]
    o.fill(peak, col=o.col or "red", op=0.75, smooth=False)
    o.ink(peak, closed=True, smooth=False)
    o.dot((0, -28), 4)


@prim("b108_train")
def b108_train(cv, it):
    """Steam locomotive facing +x with chimney smoke."""
    o = O(cv, it)
    boiler = [(-40, -50), (70, -50), (70, 0), (-40, 0)]
    o.fill(boiler, col=o.col or "ink", op=0.4, smooth=False)
    o.ink(boiler, closed=True, smooth=False, k=1.1)
    cab = [(-90, -90), (-40, -90), (-40, 0), (-90, 0)]
    o.fill(cab, col="red", op=0.55, smooth=False)
    o.ink(cab, closed=True, smooth=False, k=1.1)
    o.ink([(-98, -92), (-32, -92)], 1.2)
    win = [(-78, -78), (-52, -78), (-52, -54), (-78, -54)]
    o.fill(win, col="paper", op=0.9, smooth=False)
    o.ink(win, closed=True, smooth=False, k=0.7)
    ch = [(40, -50), (40, -82), (58, -82), (58, -50)]
    o.fill(ch, col="ink", op=0.5, smooth=False)
    o.ink(ch, closed=True, smooth=False)
    o.ink([(70, 0), (92, 20), (70, 20)], 0.9, smooth=False)
    for x, r in ((-66, 22), (-10, 18), (36, 18)):
        ring(o, (x, 16), r, 1.0, fill="ink", op=0.6)
        o.dot((x, 16), 4, col="paper")
    o.ink([(-66, 16), (36, 16)], 0.8)
    for x, y, r in ((52, -100, 14), (34, -122, 18), (6, -138, 22)):
        ring(o, (x, y), r, 0.7, fill="paper", op=0.6)


@prim("b108_tobacco")
def b108_tobacco(cv, it):
    """Tall tobacco plant: stalk with broad long leaves, pink flower tuft on top."""
    o = O(cv, it)
    o.ink([(0, 120), (0, -110)], 1.0)
    for y, s in ((80, 1.0), (30, 0.9), (-20, 0.8), (-65, 0.6)):
        for d in (-1, 1):
            lf = [(0, y), (d * 40 * s, y - 34 * s), (d * 92 * s, y - 20 * s), (d * 60 * s, y + 6 * s)]
            o.fill(lf, col="sage", op=0.65)
            o.ink(lf + [(0, y)], 0.8)
            o.ink([(0, y), (d * 80 * s, y - 16 * s)], 0.4)
    for dx in (-10, 0, 10):
        o.fill(C((dx, -118), 7, 0, 340, 10)[:-1], col="red", op=0.6)


@prim("b108_cigar")
def b108_cigar(cv, it):
    """Rolled brown leaf (cigar) with glowing tip at +x and smoke."""
    o = O(cv, it)
    b = [(-50, -9), (44, -9), (50, 0), (44, 9), (-50, 9)]
    o.fill(b, col="gold", op=0.85, smooth=False)
    o.ink(b, closed=True, smooth=False)
    for x in (-30, -10, 10, 30):
        o.ink([(x, -9), (x + 6, 9)], 0.4)
    o.fill([(44, -9), (52, -6), (52, 6), (44, 9)], col="red", op=0.9, smooth=False)
    o.ink([(54, -10), (60, -28), (52, -46), (62, -66)], 0.6, col="sky")


@prim("b108_foot")
def b108_foot(cv, it):
    """Bare foot seen from above, toes to -y; mark = index of red toe (0 = big toe)."""
    o = O(cv, it)
    sole = [(-40, -40), (-34, 20), (-26, 70), (0, 86), (26, 70), (34, 20), (42, -40), (20, -58), (-20, -58)]
    o.fill(sole, col="gold", op=0.4)
    o.ink(sole, closed=True)
    toes = [((-28, -74), 16), ((-4, -82), 12), ((16, -78), 11), ((32, -70), 10), ((44, -58), 9)]
    mk = it.get("mark", 0)
    for i, (c, r) in enumerate(toes):
        ring(o, c, r, 0.9, ry=r * 1.25, fill="red" if i == mk else "gold", op=0.8 if i == mk else 0.4)


@prim("b108_cactus")
def b108_cactus(cv, it):
    """Saguaro cactus; at = base centre."""
    o = O(cv, it)
    trunk = [(-18, 0), (-18, -150), (0, -166), (18, -150), (18, 0)]
    o.fill(trunk, col="sage", op=0.75)
    o.ink(trunk, closed=True)
    la = [(-18, -70), (-48, -70), (-48, -116), (-36, -124), (-30, -116), (-30, -84), (-18, -84)]
    ra = [(18, -50), (48, -50), (48, -100), (36, -108), (30, -100), (30, -64), (18, -64)]
    for a in (la, ra):
        o.fill(a, col="sage", op=0.75, smooth=False)
        o.ink(a, closed=False, smooth=False)
    for y in range(-140, -10, 22):
        o.ink([(-6, y), (-6, y + 10)], 0.4)
        o.ink([(6, y + 8), (6, y + 18)], 0.4)
    o.fill(C((0, -170), 8, 0, 340, 10)[:-1], col="red", op=0.7)


@prim("b108_gut")
def b108_gut(cv, it):
    """Torso outline with the digestive tract (mouth -> gullet -> stomach -> coiled gut) in red."""
    o = O(cv, it)
    ring(o, (0, -150), 34, 1.0, fill="gold", op=0.3)
    body = [(-24, -116), (-70, -96), (-80, 60), (-60, 120), (60, 120), (80, 60), (70, -96), (24, -116)]
    o.fill(body, col="gold", op=0.25)
    o.ink(body, closed=False)
    tract = [(0, -136), (0, -100), (2, -60), (10, -40)]
    o.ink(tract, 2.0, col="red")
    st = [(4, -46), (36, -50), (44, -26), (24, -6), (-6, -10)]
    o.fill(st, col="red", op=0.45)
    o.ink(st + [(4, -46)], 1.0, col="red")
    coil = [(-6, -6), (-40, 6), (-40, 30), (36, 30), (36, 54), (-40, 54), (-40, 78), (30, 78), (30, 100), (0, 110)]
    o.ink(coil, 2.0, col="red")


@prim("b108_caterpillar")
def b108_caterpillar(cv, it):
    """Caterpillar crawling to +x: row of segments, head with antennae."""
    o = O(cv, it)
    for i in range(6):
        x = -60 + i * 20
        y = -6 if i % 2 else 0
        ring(o, (x, y), 13, 0.8, fill="sage", op=0.7)
    ring(o, (66, -10), 15, 0.9, fill="sage", op=0.8)
    o.dot((72, -14), 2.6)
    o.ink([(62, -24), (56, -40)], 0.6)
    o.ink([(70, -24), (76, -40)], 0.6)


@prim("b108_cocoon")
def b108_cocoon(cv, it):
    """Cocoon hanging from a twig."""
    o = O(cv, it)
    o.ink([(-40, -60), (40, -60)], 1.0)
    o.ink([(0, -60), (0, -44)], 0.6)
    b = C((0, 0), 22, 0, 360, 24, 44)
    o.fill(b, col="gold", op=0.6)
    o.ink(b, closed=True, k=0.9)
    for y in (-24, -8, 8, 24):
        o.ink([(-18, y), (18, y + 6)], 0.4)


@prim("b108_stomach")
def b108_stomach(cv, it):
    """Stomach organ (J shape) with gullet on top; sore=True adds a red ulcer crater."""
    o = O(cv, it)
    b = [(-20, -90), (-6, -90), (-4, -50), (30, -60), (70, -40), (80, 10), (50, 60), (-10, 70), (-60, 50), (-74, 20), (-50, 10), (-20, 30), (10, 20), (14, -10), (-18, -40)]
    o.fill(b, col="red", op=0.3)
    o.ink(b, closed=True)
    o.ink([(-60, 30), (-10, 50), (50, 30)], 0.4)
    if it.get("sore", True):
        ring(o, (40, 0), 16, 1.0, ry=12, fill="red", op=0.9)
        ring(o, (40, 0), 7, 0.6, ry=5, fill="ink", op=0.5)


@prim("b108_glasses")
def b108_glasses(cv, it):
    """Pair of round glasses."""
    o = O(cv, it)
    for x in (-24, 24):
        ring(o, (x, 0), 18, 1.0, fill="sky", op=0.25)
    o.ink([(-6, -2), (6, -2)], 0.8)
    o.ink([(-42, -2), (-56, -8)], 0.8)
    o.ink([(42, -2), (56, -8)], 0.8)


@prim("b108_bee")
def b108_bee(cv, it):
    """Bee flying to +x: striped body, two wings."""
    o = O(cv, it)
    b = C((0, 0), 26, 0, 360, 24, 17)
    o.fill(b, col="gold", op=0.9)
    for x in (-10, 4):
        o.solid([(x - 4, -16), (x + 4, -16), (x + 4, 16), (x - 4, 16)])
    o.ink(b, closed=True, k=0.9)
    o.dot((22, -3), 2.6, col="paper")
    o.ink([(-26, 0), (-36, 0)], 0.7)
    for dx in (-8, 8):
        w = C((dx, -26), 12, 0, 360, 16, 16)
        o.fill(w, col="sky", op=0.4)
        o.ink(w, closed=True, k=0.6)


@prim("b108_citrus")
def b108_citrus(cv, it):
    """Orange: whole fruit with leaf, or slice=True cut face with segments."""
    o = O(cv, it)
    if it.get("slice"):
        ring(o, (0, 0), 46, 1.1, fill="gold", op=0.85)
        ring(o, (0, 0), 38, 0.5)
        from prims_obj import unit, add
        for i in range(8):
            o.ink([(0, 0), add((0, 0), unit(i * 45), 36)], 0.5)
        o.dot((0, 0), 3)
    else:
        ring(o, (0, 0), 44, 1.1, fill="gold", op=0.85)
        lf = [(0, -44), (20, -62), (36, -60), (18, -46)]
        o.fill(lf, col="sage", op=0.8)
        o.ink(lf, closed=True, k=0.7)
        for p in ((-14, -10), (12, 8), (-6, 20), (18, -18)):
            o.dot(p, 2)


@prim("b108_angrycloud")
def b108_angrycloud(cv, it):
    """Big dark storm cloud with an angry face."""
    o = O(cv, it)
    pts = []
    for cx, cy, r, a0, a1 in ((-80, 10, 40, 90, 250), (-40, -26, 46, 180, 330), (20, -36, 52, 200, 350), (78, -4, 42, 250, 450)):
        pts += C((cx, cy), r, a0, a1, 10)
    pts += [(110, 30), (-110, 30)]
    o.fill(pts, col="ink", op=0.55)
    o.ink(pts, closed=True, k=1.1)
    for x in (-30, 30):
        ring(o, (x, -6), 9, 0.8, fill="paper", op=0.95)
        o.dot((x + 2, -4), 4)
    o.ink([(-48, -26), (-14, -16)], 1.3)
    o.ink([(48, -26), (14, -16)], 1.3)
    o.ink(C((0, 20), 18, 200, 340, 10), 1.0)


@prim("b108_saw")
def b108_saw(cv, it):
    """Hand saw, blade to +x."""
    o = O(cv, it)
    blade = [(-30, -16), (70, -6), (70, 10), (-30, 16)]
    o.fill(blade, col="sky", op=0.5, smooth=False)
    o.ink(blade, closed=True, smooth=False)
    for i in range(10):
        x = -26 + i * 10
        o.ink([(x, 15 - i * 0.6), (x + 5, 21 - i * 0.6), (x + 10, 14 - i * 0.6)], 0.4, smooth=False)
    h = [(-30, -20), (-62, -24), (-62, 22), (-30, 20)]
    o.fill(h, col="gold", op=0.75, smooth=False)
    o.ink(h, closed=True, smooth=False)
    ring(o, (-46, 0), 8, 0.6, fill="paper", op=0.9)


@prim("b108_statue")
def b108_statue(cv, it):
    """Stone statue of a standing figure with raised arm on a plinth; at = plinth bottom centre."""
    o = O(cv, it)
    pl = [(-50, 0), (-50, -50), (50, -50), (50, 0)]
    o.fill(pl, col="gold", op=0.5, smooth=False)
    o.ink(pl, closed=True, smooth=False)
    body = [(-18, -50), (-22, -170), (-10, -190), (10, -190), (22, -170), (18, -50)]
    o.fill(body, col="ink", op=0.25)
    o.ink(body, closed=True)
    ring(o, (0, -212), 20, 1.0, fill="ink", op=0.25)
    o.ink([(16, -180), (40, -230)], 1.6)
    o.ink([(-16, -180), (-30, -130)], 1.6)
