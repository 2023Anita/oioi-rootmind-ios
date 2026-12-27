"""Extra objects for words batch 97 (one-word-one-picture P1). All names prefixed b97_.
Imported at the end of prims_obj.py. Same conventions as prims_obj (local frame ~ -50..50)."""
from __future__ import annotations
from prims import prim
from prims_obj import O, C, ring


@prim("b97_car")
def b97_car(cv, it):
    """Side-view car facing +x. kind: car | pickup | cab | ambulance | van."""
    o = O(cv, it)
    k = it.get("kind", "car")
    col = o.col or ("paper" if k == "ambulance" else "gold" if k == "cab" else "sky")
    if k == "pickup":
        body = [(-70, 20), (-70, -6), (6, -6), (10, -36), (44, -36), (60, -8), (72, -4), (72, 20)]
    elif k in ("ambulance", "van"):
        body = [(-70, 20), (-70, -46), (36, -46), (52, -16), (72, -10), (72, 20)]
    else:
        body = [(-70, 20), (-70, -4), (-44, -8), (-28, -36), (30, -36), (48, -8), (72, -4), (72, 20)]
    o.fill(body, col=col, op=0.75 if k == "ambulance" else 0.55, smooth=False)
    o.ink(body, closed=True, smooth=False)
    if k == "pickup":
        o.ink([(14, -30), (40, -30), (52, -10), (14, -10)], 0.6, smooth=False)
        o.ink([(-70, -6), (-70, -18)], 0.8)
    elif k in ("ambulance", "van"):
        o.ink([(34, -40), (46, -16), (20, -16), (20, -40), (34, -40)], 0.6, smooth=False)
        if k == "ambulance":
            o.fill([(-46, -28), (-6, -28), (-6, -16), (-46, -16)], col="red", op=0.9, smooth=False)
            o.fill([(-32, -42), (-20, -42), (-20, -2), (-32, -2)], col="red", op=0.9, smooth=False)
            o.fill([(-4, -58), (10, -58), (10, -48), (-4, -48)], col="sky", op=0.9, smooth=False)
    else:
        o.ink([(-22, -30), (0, -30), (0, -10), (-36, -10), (-22, -30)], 0.6, smooth=False)
        o.ink([(8, -30), (26, -30), (40, -10), (8, -10), (8, -30)], 0.6, smooth=False)
        if k == "cab":
            o.fill([(-10, -48), (14, -48), (14, -38), (-10, -38)], col="red", op=0.9, smooth=False)
            o.ink([(-10, -48), (14, -48), (14, -38), (-10, -38), (-10, -48)], 0.5, smooth=False)
    for x in (-42, 44):
        ring(o, (x, 22), 15, 1.0, fill="ink", op=0.75)
        o.dot((x, 22), 4, col="paper")


@prim("b97_bucket")
def b97_bucket(cv, it):
    """Bucket with handle; level 0..1 of water (sky)."""
    o = O(cv, it)
    lv = it.get("level", 0)
    if lv:
        y = 40 - 70 * lv
        xw = 30 + 6 * (40 - y) / 70
        o.fill([(-xw, y), (xw, y), (30, 40), (-30, 40)], col="sky", op=0.6, smooth=False)
    b = [(-36, -30), (36, -30), (30, 40), (-30, 40)]
    o.fill(b, col=o.col or "gold", op=0.35, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.ink(C((0, -30), 36, 0, 360, 24, ry=8), 0.7)
    o.ink(C((0, -30), 38, 180, 360, 16, ry=40), 0.8)
    o.ink([(-33, -6), (33, -6)], 0.4)


@prim("b97_pump")
def b97_pump(cv, it):
    """Old hand water pump: column, spout to +x, handle to -x (down 0..1)."""
    o = O(cv, it)
    d = it.get("down", 0.5)
    col = [(-14, -60), (14, -60), (16, 60), (-16, 60)]
    o.fill(col, col=o.col or "sky", op=0.5, smooth=False)
    o.ink(col, closed=True, smooth=False)
    o.ink([(-20, -64), (20, -64)], 1.2)
    o.ink([(14, -30), (44, -26), (50, -14)], 1.3)
    o.ink([(-22, 60), (22, 60)], 1.4)
    hy = -60 - 30 + 60 * d
    o.ink([(-10, -64), (-80, hy)], 1.2)
    o.dot((-80, hy), 5)


@prim("b97_medal")
def b97_medal(cv, it):
    """Medal on a V ribbon."""
    o = O(cv, it)
    for sg in (-1, 1):
        rb = [(sg * 6, -70), (sg * 30, -70), (sg * 12, 0), (sg * -4, 0)]
        o.fill(rb, col="red" if sg < 0 else "sky", op=0.75, smooth=False)
        o.ink(rb, closed=True, smooth=False, k=0.7)
    ring(o, (0, 30), 34, 1.1, fill=o.col or "gold", op=0.85)
    pts = []
    import math
    for i in range(10):
        a = -90 + i * 36
        r = 16 if i % 2 == 0 else 7
        pts.append((r * math.cos(math.radians(a)), 30 + r * math.sin(math.radians(a))))
    o.ink(pts, closed=True, smooth=False, k=0.6)


@prim("b97_feather")
def b97_feather(cv, it):
    o = O(cv, it)
    vane = [(0, -60), (16, -40), (18, 0), (8, 40), (0, 48), (-10, 36), (-16, 0), (-14, -40)]
    o.fill(vane, col=o.col or "sky", op=0.5)
    o.ink(vane, closed=True, k=0.8)
    o.ink([(0, -56), (0, 70)], 0.9)
    for y in (-30, -10, 10, 28):
        o.ink([(0, y + 8), (12, y - 4)], 0.4)
        o.ink([(0, y + 8), (-11, y - 4)], 0.4)


@prim("b97_mushroom")
def b97_mushroom(cv, it):
    o = O(cv, it)
    cap = C((0, 0), 50, 180, 360, 18, ry=40) + [(50, 0), (-50, 0)]
    o.fill(cap, col=o.col or "red", op=0.6)
    o.ink(C((0, 0), 50, 180, 360, 18, ry=40) + [(50, 2), (-50, 2)], closed=False)
    o.ink([(-50, 2), (50, 2)], 0.9)
    st = [(-14, 2), (14, 2), (18, 56), (-18, 56)]
    o.fill(st, col="paper", op=0.9)
    o.ink(st, closed=True, smooth=False)
    for p in ((-24, -16), (12, -26), (28, -10)):
        o.dot(p, 6, col="paper")


@prim("b97_sock")
def b97_sock(cv, it):
    o = O(cv, it)
    s = [(-16, -60), (16, -60), (16, 20), (46, 32), (50, 50), (36, 60), (-6, 58), (-18, 44), (-16, -60)]
    o.fill(s, col=o.col or "red", op=0.6, smooth=False)
    o.ink(s, closed=False, smooth=True)
    o.ink([(-16, -44), (16, -44)], 0.6)
    o.ink([(-16, -36), (16, -36)], 0.6)


@prim("b97_pillow")
def b97_pillow(cv, it):
    o = O(cv, it)
    p = [(-60, -30), (0, -24), (60, -30), (56, 0), (60, 30), (0, 24), (-60, 30), (-56, 0)]
    o.fill(p, col=o.col or "sky", op=0.4)
    o.ink(p, closed=True)
    o.ink([(-20, -4), (0, 6), (20, -6)], 0.4)


@prim("b97_dolphin")
def b97_dolphin(cv, it):
    """Leaping dolphin, nose to +x."""
    o = O(cv, it)
    b = [(62, 4), (40, -10), (10, -22), (-6, -40), (-10, -22), (-40, -14), (-60, -2), (-74, -16), (-70, 6), (-80, 22), (-58, 10), (-30, 12), (0, 16), (30, 12), (50, 8)]
    o.fill(b, col=o.col or "sky", op=0.6)
    o.ink(b, closed=True)
    o.dot((38, -4), 3)
    o.ink([(10, 14), (4, 28), (-4, 14)], 0.7)


@prim("b97_skull")
def b97_skull(cv, it):
    o = O(cv, it)
    h = [(-40, 0), (-44, -30), (-24, -54), (0, -58), (24, -54), (44, -30), (40, 0), (26, 12), (24, 34), (-24, 34), (-26, 12)]
    o.fill(h, col="paper", op=0.9)
    o.fill(h, col=o.col or "gold", op=0.25)
    o.ink(h, closed=True)
    for x in (-18, 18):
        o.fill(C((x, -12), 11, 0, 340, 14)[:-1], col="ink", op=0.8)
    o.fill([(0, 2), (-6, 14), (6, 14)], col="ink", op=0.8, smooth=False)
    for x in (-12, 0, 12):
        o.ink([(x, 24), (x, 34)], 0.5)


@prim("b97_hook")
def b97_hook(cv, it):
    o = O(cv, it)
    o.ink([(0, -60), (0, 20)] + [(p[0], p[1]) for p in C((-18, 20), 18, 0, 200, 12)], 1.3)
    o.ink([(-36, 16), (-30, 6)], 1.0)
    ring(o, (0, -68), 8, 0.9)


@prim("b97_screw")
def b97_screw(cv, it):
    """Screw pointing down."""
    o = O(cv, it)
    o.fill([(-26, -60), (26, -60), (20, -44), (-20, -44)], col=o.col or "sky", op=0.6, smooth=False)
    o.ink([(-26, -60), (26, -60), (20, -44), (-20, -44), (-26, -60)], smooth=False)
    o.ink([(0, -60), (0, -50)], 0.6)
    sh = [(-12, -44), (12, -44), (10, 30), (0, 58), (-10, 30)]
    o.fill(sh, col="sky", op=0.4, smooth=False)
    o.ink(sh, closed=True, smooth=False, k=0.9)
    for y in range(-38, 30, 12):
        o.ink([(-12, y), (12, y - 7)], 0.5)


@prim("b97_bug")
def b97_bug(cv, it):
    """Beetle seen from above, head to -y."""
    o = O(cv, it)
    b = C((0, 6), 26, 0, 340, 20, ry=34)[:-1]
    o.fill(b, col=o.col or "red", op=0.7)
    o.ink(b, closed=True)
    o.ink([(0, -28), (0, 40)], 0.6)
    ring(o, (0, -36), 12, 0.8, fill="ink", op=0.7)
    for sg in (-1, 1):
        for y in (-10, 6, 22):
            o.ink([(sg * 24, y), (sg * 40, y - 8), (sg * 46, y + 4)], 0.6)
        o.ink([(sg * 4, -46), (sg * 12, -62), (sg * 20, -66)], 0.5)
    for p in ((-10, 0), (10, 14), (-8, 24)):
        o.dot(p, 4)


@prim("b97_shrimp")
def b97_shrimp(cv, it):
    o = O(cv, it)
    b = [(40, -20), (30, -36), (0, -40), (-30, -26), (-40, 0), (-30, 24), (-12, 30), (-18, 10), (-6, -10), (14, -18), (34, -10)]
    o.fill(b, col=o.col or "red", op=0.65)
    o.ink(b, closed=True)
    for a in (-30, -10, 10):
        o.ink([(a * 0.5 - 8, -36 + abs(a) * 0.3), (a * 0.5 - 20, -16)], 0.4)
    o.ink([(40, -20), (70, -50), (84, -40)], 0.4)
    o.ink([(38, -24), (60, -60)], 0.4)
    o.ink([(-12, 30), (-26, 44), (-4, 40)], 0.7)
    o.dot((30, -28), 3)


@prim("b97_seal")
def b97_seal(cv, it):
    """Seal (animal) lying, head up at +x."""
    o = O(cv, it)
    b = [(-70, 30), (-50, 10), (-10, 0), (20, -10), (34, -36), (50, -46), (64, -40), (64, -26), (50, -18), (46, 10), (30, 34), (-40, 36), (-74, 46), (-80, 34)]
    o.fill(b, col=o.col or "ink", op=0.3)
    o.ink(b, closed=True)
    o.dot((54, -36), 3)
    o.ink([(64, -30), (76, -34)], 0.4)
    o.ink([(64, -28), (76, -24)], 0.4)
    o.ink([(20, 20), (30, 44), (6, 40)], 0.7)


@prim("b97_eagle")
def b97_eagle(cv, it):
    """Eagle soaring seen from below/front: broad wings with fingered tips, white head, hooked beak to +x."""
    o = O(cv, it)
    for sg in (-1, 1):
        wing = [(0, -6), (sg * 30, -26), (sg * 70, -30), (sg * 96, -22), (sg * 92, -12), (sg * 100, -6), (sg * 90, 0), (sg * 94, 8), (sg * 80, 8), (sg * 50, 6), (sg * 16, 14)]
        o.fill(wing, col=o.col or "gold", op=0.6)
        o.ink(wing, closed=True, k=0.9)
        for x in (40, 60):
            o.ink([(sg * x, -16), (sg * (x + 12), -4)], 0.4)
    body = [(-12, -16), (12, -16), (14, 30), (0, 44), (-14, 30)]
    o.fill(body, col="ink", op=0.45)
    o.ink(body, closed=True, k=0.9)
    o.fill([(-18, 34), (18, 34), (10, 58), (-10, 58)], col="paper", op=0.95, smooth=False)
    o.ink([(-18, 34), (18, 34), (10, 58), (-10, 58), (-18, 34)], 0.8, smooth=False)
    head = C((0, -28), 13, 0, 340, 14)[:-1]
    o.fill(head, col="paper", op=0.95)
    o.ink(head, closed=True, k=0.9)
    o.fill([(10, -32), (24, -28), (18, -20), (10, -24)], col="gold", op=0.95, smooth=False)
    o.ink([(10, -32), (24, -28), (18, -20)], 0.6)
    o.dot((5, -31), 2.4)


@prim("b97_rocket")
def b97_rocket(cv, it):
    """Rocket / shuttle pointing -y."""
    o = O(cv, it)
    b = [(0, -70), (16, -40), (16, 40), (-16, 40), (-16, -40)]
    o.fill(b, col="paper", op=0.9)
    o.fill(b, col=o.col or "sky", op=0.3)
    o.ink(b, closed=True, smooth=False)
    for sg in (-1, 1):
        o.fill([(sg * 16, 10), (sg * 34, 40), (sg * 34, 52), (sg * 16, 40)], col="red", op=0.7, smooth=False)
        o.ink([(sg * 16, 10), (sg * 34, 40), (sg * 34, 52), (sg * 16, 40)], smooth=False, k=0.8)
    ring(o, (0, -24), 8, 0.7, fill="sky", op=0.8)
    if it.get("flame", True):
        f = [(-12, 42), (0, 90), (12, 42)]
        o.fill(f, col="gold", op=0.8)
        o.fill([(-6, 42), (0, 70), (6, 42)], col="red", op=0.8)


@prim("b97_peanut")
def b97_peanut(cv, it):
    o = O(cv, it)
    b = [(0, -50), (20, -40), (18, -10), (22, 20), (16, 46), (0, 54), (-16, 46), (-22, 20), (-18, -10), (-20, -40)]
    o.fill(b, col=o.col or "gold", op=0.6)
    o.ink(b, closed=True)
    for p in ((-6, -30), (6, -20), (-4, 24), (6, 34), (0, 0)):
        o.dot(p, 2.2)


@prim("b97_steak")
def b97_steak(cv, it):
    o = O(cv, it)
    b = [(-50, -10), (-30, -36), (10, -40), (44, -26), (54, 4), (36, 30), (-10, 34), (-44, 20)]
    o.fill(b, col=o.col or "red", op=0.65)
    o.ink(b, closed=True)
    o.ink([(-20, 14), (0, -6), (30, -10)], 0.6, col="paper")
    for x in (-24, -6, 12, 30):
        o.ink([(x, -24), (x + 14, 20)], 0.5)


@prim("b97_fridge")
def b97_fridge(cv, it):
    o = O(cv, it)
    open_ = it.get("open", 0)
    b = [(-36, -80), (36, -80), (36, 80), (-36, 80)]
    o.fill(b, col=o.col or "sky", op=0.35, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.ink([(-36, -24), (36, -24)], 0.8)
    o.ink([(24, -60), (24, -40)], 1.0)
    o.ink([(24, -6), (24, 24)], 1.0)
    o.ink([(-28, 84), (-28, 92)], 0.8)
    o.ink([(28, 84), (28, 92)], 0.8)


@prim("b97_radar")
def b97_radar(cv, it):
    """Dish on a stand, opening toward -x/-y."""
    o = O(cv, it)
    dish = C((0, 0), 50, 100, 280, 18, ry=24)
    o.fill(dish, col=o.col or "paper", op=0.9)
    o.ink(dish + [dish[0]], 1.0)
    o.ink([(-10, 0), (-50, -10)], 0.7)
    o.dot((-50, -10), 4)
    o.ink([(4, 8), (10, 50)], 1.2)
    o.ink([(-16, 70), (10, 50), (36, 70)], 1.1, smooth=False)


@prim("b97_drill")
def b97_drill(cv, it):
    """Power drill, bit to +x."""
    o = O(cv, it)
    b = [(-50, -24), (24, -24), (30, -14), (30, 6), (-10, 6), (-14, 50), (-40, 50), (-40, 6), (-50, 6)]
    o.fill(b, col=o.col or "red", op=0.6, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.ink([(30, -10), (74, -10)], 1.0)
    for x in (40, 52, 64):
        o.ink([(x, -16), (x + 6, -4)], 0.5)


@prim("b97_hut")
def b97_hut(cv, it):
    """Round thatched hut; at = bottom centre."""
    o = O(cv, it)
    w = [(-50, 0), (-50, -50), (50, -50), (50, 0)]
    o.fill(w, col="gold", op=0.4, smooth=False)
    o.ink(w + [(-50, 0)], smooth=False)
    roof = [(-66, -46), (0, -110), (66, -46)]
    o.fill(roof, col=o.col or "gold", op=0.75, smooth=False)
    o.ink(roof + [(-66, -46)], smooth=False)
    for x in (-40, -20, 0, 20, 40):
        o.ink([(x * 0.3, -100), (x, -50)], 0.35)
    d = [(-14, 0), (-14, -34), (14, -34), (14, 0)]
    o.fill(d, col="ink", op=0.6, smooth=False)


@prim("b97_mic")
def b97_mic(cv, it):
    o = O(cv, it)
    ring(o, (0, -40), 16, 1.0, fill="ink", op=0.5)
    o.ink([(0, -24), (0, 60)], 1.1)
    o.ink([(-24, 60), (24, 60)], 1.1)


@prim("b97_glass")
def b97_glass(cv, it):
    """Drinking glass with liquid level and optional straw."""
    o = O(cv, it)
    lv = it.get("level", 0.6)
    y = 50 - 100 * lv
    o.fill([(-30 + 4 * (50 - y) / 100, y), (30 - 4 * (50 - y) / 100, y), (26, 50), (-26, 50)], col=o.col or "sky", op=0.55, smooth=False)
    o.ink([(-30, -50), (-26, 50), (26, 50), (30, -50)], smooth=False)
    if it.get("straw"):
        o.fill([(4, -80), (12, -80), (2, 40), (-6, 40)], col="red", op=0.8, smooth=False)
        o.ink([(8, -80), (-2, 40)], 0.5)


@prim("b97_calendar")
def b97_calendar(cv, it):
    """Wall calendar page: binding rings, top band, 5x4 grid of day cells; mark = list of cell indexes circled red."""
    o = O(cv, it)
    b = [(-50, -56), (50, -56), (50, 56), (-50, 56)]
    o.fill(b, col="paper", op=0.95, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.fill([(-50, -56), (50, -56), (50, -32), (-50, -32)], col=o.col or "red", op=0.7, smooth=False)
    for x in (-26, 26):
        o.ink([(x, -66), (x, -48)], 1.0)
    for i in range(1, 5):
        o.ink([(-50 + 20 * i, -32), (-50 + 20 * i, 56)], 0.35)
    for j in range(1, 4):
        o.ink([(-50, -32 + 22 * j), (50, -32 + 22 * j)], 0.35)
    for m in it.get("mark", []):
        r, c = divmod(m, 5)
        ring(o, (-40 + 20 * c, -21 + 22 * r), 9, 0.7)
        o.fill(C((-40 + 20 * c, -21 + 22 * r), 8, 0, 340, 12)[:-1], col="red", op=0.6)


@prim("b97_elephant")
def b97_elephant(cv, it):
    """Elephant side view facing +x; trunk curls down (trunk: down|up)."""
    o = O(cv, it)
    body = [(-70, -20), (-60, -46), (-20, -56), (20, -50), (40, -30), (40, 20), (-70, 20)]
    o.fill(body, col=o.col or "sky", op=0.5)
    o.ink(body, closed=True)
    for x in (-60, -36, 8, 30):
        leg = [(x, 14), (x, 56), (x + 16, 56), (x + 16, 14)]
        o.fill(leg, col=o.col or "sky", op=0.5, smooth=False)
        o.ink(leg, smooth=False)
    head = [(30, -50), (58, -56), (74, -40), (72, -14), (60, 0), (40, 0)]
    o.fill(head, col=o.col or "sky", op=0.55)
    o.ink(head, closed=True)
    ear = [(30, -46), (44, -40), (48, -16), (32, -6), (24, -24)]
    o.fill(ear, col="red", op=0.35)
    o.ink(ear, closed=True, k=0.8)
    if it.get("trunk", "down") == "up":
        tr = [(70, -16), (86, -30), (90, -60), (100, -70)]
    else:
        tr = [(70, -16), (84, 10), (86, 40), (96, 50)]
    o.ink(tr, 2.6)
    o.dot((60, -36), 3)
    o.ink([(-70, -16), (-82, 4)], 0.6)


@prim("b97_lens")
def b97_lens(cv, it):
    """Convex lens: tall ellipse (ry 80, rx 18)."""
    o = O(cv, it)
    e = C((0, 0), 18, 0, 340, 24, ry=80)[:-1]
    o.fill(e, col=o.col or "sky", op=0.5)
    o.ink(C((0, 0), 18, -95, 272, 36, ry=80), smooth=False, overshoot=0)
    o.ink([(6, -50), (10, -20)], 0.5, col="paper")


@prim("b97_dog")
def b97_dog(cv, it):
    """Dog sitting, facing +x (pose: sit|stand)."""
    o = O(cv, it)
    col = o.col or "gold"
    if it.get("pose", "sit") == "stand":
        body = [(-50, -20), (30, -24), (40, 0), (-50, 4)]
        o.fill(body, col=col, op=0.55)
        o.ink(body, closed=True)
        for x in (-44, -28, 18, 32):
            o.ink([(x, 0), (x, 40)], 1.0)
        o.ink([(-50, -16), (-70, -40)], 0.9)
        hc = (44, -40)
    else:
        body = [(-30, 40), (-34, 0), (-16, -30), (10, -34), (20, 0), (24, 40)]
        o.fill(body, col=col, op=0.55)
        o.ink(body, closed=True)
        o.ink([(12, 0), (14, 40)], 0.7)
        o.ink([(-30, 38), (-56, 30), (-60, 16)], 0.9)
        hc = (16, -48)
    x, y = hc
    head = [(x - 18, y + 10), (x - 18, y - 12), (x, y - 18), (x + 16, y - 10), (x + 30, y - 2), (x + 30, y + 8), (x + 8, y + 12)]
    o.fill(head, col=col, op=0.6)
    o.ink(head, closed=True)
    ear = [(x - 10, y - 14), (x - 22, y + 4), (x - 12, y + 10)]
    o.fill(ear, col="ink", op=0.5)
    o.ink(ear, k=0.7)
    o.dot((x + 6, y - 6), 3)
    o.dot((x + 30, y + 2), 3.4)
    if it.get("collar"):
        o.ink([(x - 14, y + 14), (x + 6, y + 16)], 1.6, col="red")


@prim("b97_arena")
def b97_arena(cv, it):
    """Oval arena / stadium seen from above-front: outer stands with crowd dots, inner field."""
    o = O(cv, it)
    o.fill(C((0, 0), 120, 0, 350, 30, ry=60)[:-1], col=o.col or "gold", op=0.5)
    o.ink(C((0, 0), 120, -95, 272, 40, ry=60), smooth=False, overshoot=0)
    o.ink(C((0, 0), 100, 180, 360, 20, ry=48), 0.4)
    o.fill(C((0, 6), 76, 0, 350, 26, ry=34)[:-1], col=it.get("field", "sage"), op=0.55)
    o.ink(C((0, 6), 76, -95, 272, 36, ry=34), smooth=False, overshoot=0, k=0.9)
    import math
    for i in range(34):
        a = math.radians(i * 360 / 34)
        r = 0.5 + 0.5 * ((i * 7) % 3) / 2
        o.dot((109 * math.cos(a), 54 * math.sin(a)), 3.2, col=["red", "ink", "sky"][i % 3])


@prim("b97_thumbsup")
def b97_thumbsup(cv, it):
    """Fist with thumb raised (-y), sleeve below."""
    o = O(cv, it)
    fist = [(-34, -10), (30, -14), (40, 4), (38, 50), (-30, 54), (-40, 30)]
    o.fill(fist, col="gold", op=0.45)
    o.ink(fist, closed=True)
    for y in (6, 22, 38):
        o.ink([(4, y), (38, y)], 0.6)
    th = [(-34, -8), (-30, -60), (-20, -74), (-6, -70), (-4, -12)]
    o.fill(th, col="gold", op=0.45)
    o.ink(th, k=1.0)
    o.ink([(-24, -64), (-12, -64)], 0.4)
    sl = [(-30, 54), (34, 50), (36, 90), (-28, 92)]
    o.fill(sl, col=it.get("sleeve_col", "red"), op=0.55, smooth=False)
    o.ink(sl, closed=True, smooth=False, k=0.8)


@prim("b97_butterfly")
def b97_butterfly(cv, it):
    o = O(cv, it)
    for sg in (-1, 1):
        up = [(0, -4), (sg * 20, -40), (sg * 50, -50), (sg * 56, -26), (sg * 30, 0)]
        lo = [(0, 4), (sg * 30, 6), (sg * 40, 30), (sg * 22, 44), (sg * 6, 26)]
        o.fill(up, col=o.col or "red", op=0.55)
        o.ink(up, closed=True, k=0.7)
        o.fill(lo, col="gold", op=0.55)
        o.ink(lo, closed=True, k=0.7)
        o.dot((sg * 34, -30), 4)
        o.ink([(sg * 2, -30), (sg * 14, -54)], 0.4)
    o.ink([(0, -30), (0, 34)], 1.3)


@prim("b97_shaker")
def b97_shaker(cv, it):
    """Salt shaker, holes at top (-y)."""
    o = O(cv, it)
    b = [(-24, -20), (24, -20), (28, 50), (-28, 50)]
    o.fill(b, col="paper", op=0.9, smooth=False)
    o.fill(b, col=o.col or "sky", op=0.25, smooth=False)
    o.ink(b, closed=True, smooth=False)
    cap = [(-24, -20), (-20, -44), (20, -44), (24, -20)]
    o.fill(cap, col="ink", op=0.4, smooth=False)
    o.ink(cap, smooth=False)
    for x in (-8, 0, 8):
        o.dot((x, -36), 2.2, col="paper")


@prim("b97_palm")
def b97_palm(cv, it):
    """Palm tree; at = top of trunk area centre, trunk curves down to (+10, 120)."""
    o = O(cv, it)
    tr = [(-6, -40), (6, -40), (22, 60), (26, 120), (8, 120), (4, 60)]
    o.fill(tr, col="gold", op=0.55)
    o.ink([(-6, -40), (4, 60), (8, 120)], 1.0)
    o.ink([(6, -40), (22, 60), (26, 120)], 1.0)
    for y in (-10, 20, 50, 80):
        o.ink([(y * 0.15, y), (y * 0.15 + 14, y + 4)], 0.4)
    for a, l in ((-160, 70), (-120, 60), (-60, 60), (-20, 70), (160, 50), (20, 50)):
        import math
        ex, ey = l * math.cos(math.radians(a)), -40 + l * math.sin(math.radians(a)) * 0.6 + 20
        leaf = [(0, -40), (ex * 0.5, -40 + (ey + 40) * 0.5 - 14), (ex, ey), (ex * 0.5, -40 + (ey + 40) * 0.5 + 4)]
        o.fill(leaf, col="sage", op=0.7)
        o.ink(leaf, closed=True, k=0.6)
    for p in ((-6, -32), (6, -30)):
        o.fill(C(p, 7, 0, 340, 10)[:-1], col="ink", op=0.6)


@prim("b97_bin")
def b97_bin(cv, it):
    """Trash bin with lid (open: lid tilted)."""
    o = O(cv, it)
    b = [(-36, -40), (36, -40), (30, 56), (-30, 56)]
    o.fill(b, col=o.col or "sage", op=0.5, smooth=False)
    o.ink(b, closed=True, smooth=False)
    for x in (-16, 0, 16):
        o.ink([(x, -28), (x * 0.85, 46)], 0.5)
    if it.get("open"):
        o.ink([(-40, -44), (20, -80)], 1.1)
    else:
        o.ink([(-42, -44), (42, -44)], 1.2)
        o.ink([(-8, -50), (8, -50)], 1.0)


@prim("b97_camera")
def b97_camera(cv, it):
    o = O(cv, it)
    b = [(-50, -24), (-24, -24), (-16, -38), (16, -38), (24, -24), (50, -24), (50, 34), (-50, 34)]
    o.fill(b, col=o.col or "ink", op=0.35, smooth=False)
    o.ink(b, closed=True, smooth=False)
    ring(o, (0, 4), 22, 1.0, fill="sky", op=0.6)
    ring(o, (0, 4), 11, 0.7)
    o.fill([(-44, -18), (-32, -18), (-32, -10), (-44, -10)], col="red", op=0.8, smooth=False)


@prim("b97_jaws")
def b97_jaws(cv, it):
    """Open animal jaws with rows of teeth, opening to +x."""
    o = O(cv, it)
    up = [(-60, -10), (-20, -40), (40, -60), (70, -50), (40, -30), (-10, -10)]
    lo = [(-60, 0), (-10, 4), (40, 30), (70, 46), (40, 56), (-20, 34)]
    for sh in (up, lo):
        o.fill(sh, col=o.col or "sky", op=0.6)
        o.ink(sh, closed=True)
    import math
    for i in range(6):
        x = -6 + i * 12
        yu = -12 - i * 8
        o.fill([(x, yu + 2), (x + 10, yu - 2), (x + 6, yu + 14)], col="paper", op=0.95, smooth=False)
        o.ink([(x, yu + 2), (x + 6, yu + 14), (x + 10, yu - 2)], 0.4, smooth=False)
        yl = 8 + i * 7
        o.fill([(x, yl), (x + 10, yl + 4), (x + 4, yl - 12)], col="paper", op=0.95, smooth=False)
        o.ink([(x, yl), (x + 4, yl - 12), (x + 10, yl + 4)], 0.4, smooth=False)
    o.fill(C((-40, -20), 5, 0, 340, 10)[:-1], col="ink", op=0.9)


@prim("b97_snail")
def b97_snail(cv, it):
    o = O(cv, it)
    body = [(-56, 30), (40, 30), (60, 20), (58, 4), (44, 6), (36, 20), (-50, 22)]
    o.fill(body, col="paper", op=0.9)
    o.fill(body, col="sage", op=0.3)
    o.ink(body, closed=True)
    o.ink([(52, 6), (56, -20)], 0.6)
    o.ink([(46, 8), (44, -18)], 0.6)
    o.dot((56, -20), 3)
    o.dot((44, -18), 3)
    shell = C((-6, -6), 34, 0, 340, 20)[:-1]
    o.fill(shell, col=o.col or "gold", op=0.6)
    o.ink(shell, closed=True)
    import math
    sp = [(-6 + r * math.cos(math.radians(a)), -6 + r * math.sin(math.radians(a))) for a, r in zip(range(0, 720, 30), [i * 1.3 for i in range(24, 0, -1)])]
    o.ink(sp, 0.6)


@prim("b97_syringe")
def b97_syringe(cv, it):
    """Syringe, needle to +x."""
    o = O(cv, it)
    b = [(-50, -14), (30, -14), (30, 14), (-50, 14)]
    o.fill([(-20, -14), (30, -14), (30, 14), (-20, 14)], col=o.col or "sky", op=0.6, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.ink([(-50, -24), (-50, 24)], 1.0)
    o.ink([(-50, 0), (-76, 0)], 1.0)
    o.ink([(-78, -14), (-78, 14)], 1.0)
    o.ink([(30, -6), (42, -4), (42, 4), (30, 6)], 0.8, smooth=False)
    o.ink([(42, 0), (80, 0)], 0.6)
    for x in (-30, -10, 10):
        o.ink([(x, -14), (x, -4)], 0.4)


@prim("b97_can")
def b97_can(cv, it):
    o = O(cv, it)
    b = [(-28, -46), (28, -46), (30, 46), (-30, 46)]
    o.fill(b, col="sky", op=0.35, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.ink(C((0, -46), 28, 0, 360, 20, ry=7), 0.7)
    o.fill([(-29, -10), (29, -10), (29, 16), (-29, 16)], col=o.col or "red", op=0.7, smooth=False)
    o.ink([(-6, -50), (8, -48)], 0.8)


@prim("b97_whisk")
def b97_whisk(cv, it):
    """Whisk: handle to -y, wire loops to +y."""
    o = O(cv, it)
    o.fill([(-6, -80), (6, -80), (6, -20), (-6, -20)], col="gold", op=0.6, smooth=False)
    o.ink([(-6, -80), (6, -80), (6, -20), (-6, -20), (-6, -80)], 0.9, smooth=False)
    for k in (12, 24, 34):
        o.ink([(-3, -20), (-k, 20), (0, 50), (k, 20), (3, -20)], 0.6)


@prim("b97_puzzle")
def b97_puzzle(cv, it):
    """Jigsaw piece (square with knob on +x and -y, hole on +y)."""
    o = O(cv, it)
    pts = [(-40, -40), (-12, -40)] + C((0, -44), 12, 180, 360, 8) + [(12, -40), (40, -40), (40, -12)] + C((44, 0), 12, -90, 90, 8) + [(40, 12), (40, 40), (12, 40)] + C((0, 36), 12, 0, -180, 8) + [(-12, 40), (-40, 40)]
    o.fill(pts, col=o.col or "gold", op=0.6, smooth=False)
    o.ink(pts + [(-40, -40)], smooth=False)


@prim("b97_cake")
def b97_cake(cv, it):
    """Slice of layered cake on a plate with a berry."""
    o = O(cv, it)
    o.ink(C((0, 40), 60, 0, 360, 24, ry=12), 0.8)
    b = [(-44, 34), (-44, -10), (40, -24), (40, 26)]
    o.fill(b, col="gold", op=0.55, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.fill([(-44, -10), (40, -24), (44, -30), (-40, -20)], col="paper", op=0.95, smooth=False)
    o.ink([(-44, 12), (40, 2)], 0.7, col="red")
    o.fill(C((0, -32), 9, 0, 340, 10)[:-1], col="red", op=0.9)
    o.ink(C((0, -32), 9, 0, 370, 12), 0.5, smooth=False)


@prim("b97_panda")
def b97_panda(cv, it):
    """Sitting panda cub, front view."""
    o = O(cv, it)
    body = C((0, 30), 40, 0, 340, 20, ry=36)[:-1]
    o.fill(body, col="paper", op=0.95)
    o.ink(body, closed=True)
    for sg in (-1, 1):
        o.fill(C((sg * 30, 56), 14, 0, 340, 12)[:-1], col="ink", op=0.85)
        o.fill(C((sg * 34, 16), 12, 0, 340, 12, ry=20)[:-1], col="ink", op=0.85)
    head = C((0, -30), 34, 0, 340, 20, ry=30)[:-1]
    o.fill(head, col="paper", op=0.98)
    o.ink(head, closed=True)
    for sg in (-1, 1):
        o.fill(C((sg * 26, -56), 10, 0, 340, 10)[:-1], col="ink", op=0.9)
        o.fill(C((sg * 13, -32), 8, 0, 340, 10, ry=10)[:-1], col="ink", op=0.85)
        o.dot((sg * 12, -33), 2, col="paper")
    o.dot((0, -20), 3.5)
    o.ink([(-5, -12), (0, -9), (5, -12)], 0.5)


@prim("b97_tower")
def b97_tower(cv, it):
    """Tall lattice tower; at = bottom centre, height ~ 220."""
    o = O(cv, it)
    L = [(-60, 0), (-20, -110), (-6, -200), (0, -230)]
    R = [(60, 0), (20, -110), (6, -200), (0, -230)]
    o.ink(L, 1.1)
    o.ink(R, 1.1)
    o.ink([(-34, -70), (34, -70)], 0.9)
    o.ink([(-18, -120), (18, -120)], 0.9)
    o.ink(C((0, 0), 34, 180, 360, 12, ry=34), 0.8)
    for a, b in (((-34, -70), (18, -120)), ((34, -70), (-18, -120)), ((-18, -120), (6, -200)), ((18, -120), (-6, -200))):
        o.ink([a, b], 0.4)
    o.fill(L + R[::-1], col=o.col or "gold", op=0.3)


@prim("b97_magnet")
def b97_magnet(cv, it):
    """Horseshoe magnet, open end to +y, red/sky tips."""
    o = O(cv, it)
    outer = C((0, 0), 50, 180, 360, 16)
    inner = C((0, 0), 24, 360, 180, 12)
    shape = [(-50, 50)] + outer + [(50, 50), (24, 50)] + inner + [(-24, 50)]
    o.fill(shape, col="ink", op=0.25, smooth=False)
    o.fill([(-50, 30), (-24, 30), (-24, 56), (-50, 56)], col="red", op=0.8, smooth=False)
    o.fill([(24, 30), (50, 30), (50, 56), (24, 56)], col="sky", op=0.8, smooth=False)
    o.ink(shape + [(-50, 50)], smooth=False)


@prim("b97_socket")
def b97_socket(cv, it):
    """Wall power socket plate with two slots."""
    o = O(cv, it)
    b = [(-40, -50), (40, -50), (40, 50), (-40, 50)]
    o.fill(b, col="paper", op=0.95, smooth=False)
    o.ink(b, closed=True, smooth=False)
    ring(o, (0, 0), 26, 0.8, fill=o.col or "sky", op=0.3)
    for x in (-10, 10):
        o.fill([(x - 3, -10), (x + 3, -10), (x + 3, 8), (x - 3, 8)], col="ink", op=0.9, smooth=False)
