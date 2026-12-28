"""Extra objects for words batch 103 (picture audit redraw). All names prefixed b103_.
Imported at the end of prims_obj.py. Same conventions as prims_obj (local frame ~ -50..50)."""
from __future__ import annotations
from prims import prim
from prims_obj import O, C, ring


@prim("b103_battery")
def b103_battery(cv, it):
    """Battery lying on its side (terminal at +x) with `level` 0..1 of 5 cells filled."""
    o = O(cv, it)
    body = [(-60, -28), (52, -28), (52, 28), (-60, 28)]
    o.fill(body, col="paper", op=0.9, smooth=False)
    o.ink(body, closed=True, smooth=False)
    o.fill([(52, -12), (64, -12), (64, 12), (52, 12)], col="ink", op=0.6, smooth=False)
    o.ink([(52, -12), (64, -12), (64, 12), (52, 12)], 0.8, smooth=False)
    n = round(it.get("level", 0.2) * 5)
    for i in range(5):
        x0 = -54 + i * 21
        cell = [(x0, -21), (x0 + 17, -21), (x0 + 17, 21), (x0, 21)]
        if i < n:
            o.fill(cell, col=o.col or ("red" if n <= 1 else "sage"), op=0.8, smooth=False)
        else:
            o.dash(cell + [cell[0]], 0.4, dash=5, gap=4)


@prim("b103_smokealarm")
def b103_smokealarm(cv, it):
    """Round ceiling smoke detector seen from the side (dome hanging from y=-20), red light."""
    o = O(cv, it)
    dome = C((0, -20), 44, 0, 180, 18, ry=26)
    o.fill(dome, col="paper", op=0.95, smooth=False)
    o.fill(dome, col="sky", op=0.25, smooth=False)
    o.ink([(-48, -20), (48, -20)], 1.0, smooth=False)
    o.ink(dome, 1.0, smooth=False)
    for x in (-20, -6, 8, 22):
        o.ink([(x, -8), (x, -2)], 0.5)
    o.dot((0, 8), 5, col="red")


@prim("b103_kangaroo")
def b103_kangaroo(cv, it):
    """Kangaroo standing facing +x with a joey peeking from the pouch."""
    o = O(cv, it)
    body = [(-30, 40), (-40, 0), (-26, -40), (0, -60), (14, -70), (30, -92), (46, -90), (52, -80),
            (36, -70), (28, -48), (26, -10), (20, 30), (10, 48), (-20, 50)]
    o.fill(body, col="gold", op=0.55)
    o.ink(body, closed=True)
    o.ink([(30, -92), (22, -112), (34, -96)], 0.8, smooth=False)
    o.dot((40, -84), 3)
    o.ink([(-30, 40), (-80, 56), (-110, 50)], 1.2)
    o.ink([(-10, 50), (-16, 70), (30, 72)], 1.0)
    o.ink([(26, -40), (44, -26), (52, -30)], 0.8)
    o.ink([(0, -10), (26, -6), (20, 20), (0, 18)], 0.8)
    o.fill(C((12, -16), 12, 0, 340, 14)[:-1], col="gold", op=0.7)
    ring(o, (12, -16), 12, 0.8)
    o.dot((16, -18), 2)
    o.ink([(6, -28), (2, -38), (10, -30)], 0.6, smooth=False)


@prim("b103_bedx")
def b103_bedx(cv, it):
    """Placeholder-free helper: red X cross drawn large (k = thickness)."""
    o = O(cv, it)
    k = it.get("k", 1.4)
    o.ink([(-40, -40), (40, 40)], k, col="red")
    o.ink([(40, -40), (-40, 40)], k, col="red")


@prim("b103_monkey")
def b103_monkey(cv, it):
    """Chimp sitting, facing +x, long arms, round face."""
    o = O(cv, it)
    body = [(-30, 50), (-40, 10), (-30, -24), (0, -34), (26, -20), (30, 20), (20, 50)]
    o.fill(body, col="ink", op=0.35)
    o.ink(body, closed=True)
    o.fill(C((10, -58), 26, 0, 340, 18)[:-1], col="ink", op=0.35)
    ring(o, (10, -58), 26, 1.0)
    face = C((18, -54), 14, 0, 340, 16, ry=16)[:-1]
    o.fill(face, col="gold", op=0.8)
    o.dot((14, -60), 2.5)
    o.dot((26, -60), 2.5)
    o.ink([(16, -46), (24, -46)], 0.5)
    ring(o, (-14, -62), 7, 0.7)
    o.ink([(20, -18), (46, 10), (40, 44)], 1.1)
    o.ink([(-30, -10), (-50, 20), (-40, 50)], 1.1)
    o.ink([(-20, 50), (10, 56), (34, 52)], 1.0)


@prim("b103_pixels")
def b103_pixels(cv, it):
    """Blocky pixel picture of a tree (grid of filled squares) inside a frame, cell = 12."""
    o = O(cv, it)
    rows = ["..ggg..", ".ggggg.", "ggggggg", ".ggggg.", "...b...", "...b...", "sssssss"]
    s = 14
    x0, y0 = -len(rows[0]) * s / 2, -len(rows) * s / 2
    cols = {"g": "sage", "b": "gold", "s": "sky"}
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in cols:
                x, y = x0 + i * s, y0 + j * s
                q = [(x, y), (x + s - 2, y), (x + s - 2, y + s - 2), (x, y + s - 2)]
                o.fill(q, col=cols[ch], op=0.85, smooth=False)
                o.ink(q + [q[0]], 0.25, smooth=False)


@prim("b103_embryo_egg")
def b103_embryo_egg(cv, it):
    """Egg in cross-section; stage 0..2: tiny red dot, curled embryo with vessels, almost-chick."""
    o = O(cv, it)
    shell = C((0, 0), 46, 0, 340, 22, ry=60)[:-1]
    o.fill(shell, col="paper", op=0.95)
    o.fill(C((4, 10), 26, 0, 340, 18)[:-1], col="gold", op=0.55)
    ring(o, (0, 0), 46, 1.1, ry=60)
    st = it.get("stage", 1)
    if st == 0:
        o.dot((4, 4), 5, col="red")
    elif st == 1:
        o.ink([(-8, 18), (-14, 4), (-4, -8), (10, -6), (14, 6), (4, 14)], 1.4, col="red")
        o.dot((10, -4), 4, col="red")
        for a in ((-20, -20), (24, -16), (22, 26), (-22, 28)):
            o.ink([(2, 6), (a[0] * 0.6, a[1] * 0.6), a], 0.4, col="red")
    else:
        body = [(-24, 26), (-30, 4), (-16, -18), (8, -24), (24, -10), (24, 14), (8, 30)]
        o.fill(body, col="gold", op=0.8)
        o.ink(body, closed=True, k=0.8)
        o.dot((10, -12), 3)
        o.fill([(22, -10), (32, -6), (22, -2)], col="red", op=0.9, smooth=False)


@prim("b103_newspaper")
def b103_newspaper(cv, it):
    """Folded newspaper page: masthead band, picture box, columns of lines; `hi` column index washed red."""
    o = O(cv, it)
    b = [(-80, -100), (80, -100), (80, 100), (-80, 100)]
    o.fill(b, col="paper", op=0.95, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.fill([(-70, -90), (70, -90), (70, -70), (-70, -70)], col="ink", op=0.55, smooth=False)
    hi = it.get("hi", 2)
    for c in range(3):
        x0 = -70 + c * 48
        if c == hi:
            o.fill([(x0 - 3, -62), (x0 + 43, -62), (x0 + 43, 92), (x0 - 3, 92)], col="red", op=0.25, smooth=False)
        for j in range(12):
            y = -56 + j * 12
            o.ink([(x0, y), (x0 + 40 - (8 if j % 4 == 3 else 0), y)], 0.35)


@prim("b103_burst")
def b103_burst(cv, it):
    """Explosion burst: jagged star (red outer, gold inner) with flying debris specks."""
    import math
    o = O(cv, it)
    n = it.get("n", 12)
    outer, inner = [], []
    for i in range(2 * n):
        a = math.radians(i * 180 / n)
        r1 = 60 if i % 2 == 0 else 30
        r2 = 34 if i % 2 == 0 else 18
        outer.append((r1 * math.cos(a), r1 * math.sin(a)))
        inner.append((r2 * math.cos(a), r2 * math.sin(a)))
    o.fill(outer, col="red", op=0.75, smooth=False)
    o.ink(outer, 0.9, closed=True, smooth=False)
    o.fill(inner, col="gold", op=0.9, smooth=False)
    for k in range(8):
        a = math.radians(k * 45 + 20)
        p = (78 * math.cos(a), 78 * math.sin(a))
        o.fill([(p[0] - 4, p[1] - 4), (p[0] + 5, p[1] - 2), (p[0] + 2, p[1] + 5)], col="ink", op=0.8, smooth=False)


@prim("b103_dynamite")
def b103_dynamite(cv, it):
    """Bundle of three red dynamite sticks tied with a band, fuse curling up with a spark."""
    o = O(cv, it)
    for x in (-22, 0, 22):
        b = [(x - 10, -40), (x + 10, -40), (x + 10, 40), (x - 10, 40)]
        o.fill(b, col="red", op=0.8, smooth=False)
        o.ink(b, 0.8, closed=True, smooth=False)
    o.fill([(-34, -6), (34, -6), (34, 8), (-34, 8)], col="ink", op=0.6, smooth=False)
    o.ink([(0, -40), (6, -60), (-6, -76), (10, -92)], 0.7)
    for a in ((10, -108), (26, -92), (-6, -104), (24, -108)):
        o.ink([(10, -92), a], 0.5, col="gold")
    o.dot((10, -92), 4, col="red")
