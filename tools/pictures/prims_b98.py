"""Batch 98 objects (一词一画 P1, chunk 8). Same conventions as prims_obj.py:
local frame ≈ -50..50, keys at/scale/ang/flip/w/col. All names prefixed b98_."""
from __future__ import annotations

import math

from prims import REG, add, prim, tf, unit
from prims_obj import O, C, ring


def _sub(cv, o, name, local, **kw):
    """Draw another registered primitive at a local point of o."""
    d = {"at": list(tf([local], o.at, o.s, o.ang, o.flip)[0]), "scale": o.s * kw.pop("scale", 1.0)}
    d.update(kw)
    REG[name](cv, d)


# ---------------------------------------------------------------- shapes
@prim("b98_cylinder")
def b98_cylinder(cv, it):
    o = O(cv, it)
    h = it.get("h", 50)
    side = [(-40, -h)] + C((0, h), 40, 180, 0, 16, 12) + [(40, -h)]
    o.fill(side, col=o.col or "gold", op=0.5, smooth=False)
    o.fill(C((0, -h), 40, 0, 340, 18, 12)[:-1], col="paper", op=0.8)
    ring(o, (0, -h), 40, 0.9, ry=12)
    o.ink([(-40, -h), (-40, h)], 1.0, smooth=False)
    o.ink([(40, -h), (40, h)], 1.0, smooth=False)
    o.ink(C((0, h), 40, 180, 0, 18, 12), 1.0)
    o.dash(C((0, h), 40, 180, 360, 18, 12), 0.5)


@prim("b98_cone3d")
def b98_cone3d(cv, it):
    o = O(cv, it)
    body = [(0, -60)] + C((0, 40), 44, 0, 180, 16, 12)
    o.fill(body, col=o.col or "gold", op=0.55, smooth=False)
    o.ink([(-44, 40), (0, -60), (44, 40)], 1.0, smooth=False)
    o.ink(C((0, 40), 44, 0, 180, 18, 12), 1.0)
    o.dash(C((0, 40), 44, 180, 360, 18, 12), 0.5)


@prim("b98_pyramid")
def b98_pyramid(cv, it):
    o = O(cv, it)
    l = [(-60, 40), (0, -50), (10, 50)]
    r = [(10, 50), (0, -50), (62, 34)]
    o.fill(l, col=o.col or "gold", op=0.6, smooth=False)
    o.fill(r, col=o.col or "gold", op=0.9, smooth=False)
    o.ink(l + [(62, 34), (0, -50)], 1.0, smooth=False)
    for k in range(1, 5):
        y = -50 + k * 18
        o.ink([(-60 * (y + 50) / 90 * 1.0 + 0, y), (10 * (y + 50) / 100, y + 2)], 0.3, smooth=False, overshoot=0)


# ---------------------------------------------------------------- clothing & cloth
@prim("b98_shirt")
def b98_shirt(cv, it):
    o = O(cv, it)
    b = [(-20, -44), (-8, -36), (8, -36), (20, -44), (50, -26), (40, -6), (28, -12), (28, 46), (-28, 46), (-28, -12), (-40, -6), (-50, -26)]
    o.fill(b, col=o.col or "red", op=0.55, smooth=False)
    o.ink(b, closed=True, smooth=False)


@prim("b98_ribbon")
def b98_ribbon(cv, it):
    """Long ribbon across with a bow in the middle; cut=True leaves a gap."""
    o = O(cv, it)
    cut = it.get("cut", False)
    L = it.get("len", 220)
    for sg in (-1, 1):
        a = 18 if cut else 0
        band = [(sg * a, -8), (sg * L / 2, -10), (sg * L / 2, 8), (sg * a, 8)]
        o.fill(band, col=o.col or "red", op=0.7, smooth=False)
        o.ink([(sg * a, -8), (sg * L / 2, -10)], 0.6)
        o.ink([(sg * a, 8), (sg * L / 2, 8)], 0.6)
    if not cut:
        for sg in (-1, 1):
            loop = [(0, 0), (sg * 30, -22), (sg * 36, 0), (sg * 30, 18)]
            o.fill(loop, col=o.col or "red", op=0.8)
            o.ink(loop + [(0, 0)], 0.8)
        o.dot((0, 0), 6, col="red")


@prim("b98_banner")
def b98_banner(cv, it):
    o = O(cv, it)
    o.ink([(-90, -50), (-90, 70)], 1.2)
    o.ink([(90, -50), (90, 70)], 1.2)
    b = [(-90, -44), (0, -36), (90, -44), (90, 4), (0, 12), (-90, 4)]
    o.fill(b, col=o.col or "red", op=0.6)
    o.ink(b, closed=True, k=0.8)
    for x in (-50, -10, 30, 60):
        o.ink([(x, -20), (x + 14, -20)], 0.5, col="paper")


@prim("b98_quilt")
def b98_quilt(cv, it):
    o = O(cv, it)
    cols = ["red", "gold", "sky", "sage"]
    k = 0
    for i in range(4):
        for j in range(3):
            x, y = -60 + i * 30, -45 + j * 30
            sq = [(x, y), (x + 30, y), (x + 30, y + 30), (x, y + 30)]
            o.fill(sq, col=cols[(i + j * 2) % 4], op=0.5, smooth=False)
            k += 1
    o.ink([(-60, -45), (60, -45), (60, 45), (-60, 45)], closed=True, smooth=False)
    for i in range(1, 4):
        o.dash([(-60 + i * 30, -45), (-60 + i * 30, 45)], 0.35)
    for j in range(1, 3):
        o.dash([(-60, -45 + j * 30), (60, -45 + j * 30)], 0.35)


@prim("b98_yarn")
def b98_yarn(cv, it):
    o = O(cv, it)
    ring(o, (0, 0), 36, 1.0, fill=o.col or "red", op=0.55)
    for a in (-30, 10, 50, 90):
        o.ink(C((0, 0), 36, a, a + 150, 12, 14), 0.4)
    o.ink([(30, 22), (60, 40), (90, 30), (120, 46)], 0.6, col=o.col or "red")


@prim("b98_shoe")
def b98_shoe(cv, it):
    o = O(cv, it)
    b = [(-50, 20), (-48, -14), (-20, -18), (0, -6), (40, 4), (56, 14), (54, 24), (-50, 26)]
    o.fill(b, col=o.col or "gold", op=0.55)
    o.ink(b, closed=True)
    for x in (-14, -4, 6):
        o.ink([(x - 6, -14 + (x + 14) * 0.3), (x + 8, -10 + (x + 14) * 0.3)], 0.6, col="red")
    o.ink([(6, -6), (20, -26), (30, -18)], 0.6, col="red")
    o.ink([(6, -6), (-6, -30)], 0.6, col="red")


@prim("b98_rag")
def b98_rag(cv, it):
    o = O(cv, it)
    b = [(-40, -20), (-10, -30), (30, -24), (44, 0), (36, 24), (10, 30), (-20, 22), (-44, 8)]
    o.fill(b, col=o.col or "gold", op=0.5)
    o.ink(b, closed=True, k=0.7)
    o.ink([(-20, -10), (10, 6)], 0.4)
    o.ink([(4, -18), (20, 10)], 0.4)


@prim("b98_lace")
def b98_lace(cv, it):
    """Lace doily: scalloped circle with holes."""
    o = O(cv, it)
    pts = []
    for i in range(16):
        a = i * 22.5
        pts += C(add((0, 0), unit(a), 44), 9, a - 80, a + 80, 5)
    o.fill(pts, col="paper", op=0.95)
    o.ink(pts, closed=True, k=0.7)
    for r, n in ((28, 10), (14, 6)):
        for i in range(n):
            ring(o, add((0, 0), unit(i * 360 / n), r), 4, 0.4)
    o.dot((0, 0), 4)


# ---------------------------------------------------------------- devices
@prim("b98_camera")
def b98_camera(cv, it):
    """CCTV camera on a wall arm, lens pointing +x, tilted down."""
    o = O(cv, it)
    o.fill([(-60, -40), (-50, -40), (-50, 10), (-60, 10)], col="ink", op=0.5, smooth=False)
    o.ink([(-50, -16), (-20, -16), (-10, -4)], 0.9)
    b = [(-24, -30), (36, -22), (34, 4), (-26, -4)]
    o.fill(b, col="paper", op=0.9, smooth=False)
    o.fill(b, col="gold", op=0.3, smooth=False)
    o.ink(b, closed=True, smooth=False)
    ring(o, (40, -9), 9, 0.8, fill="ink", op=0.6)
    o.dot((-14, -20), 3, col="red")


@prim("b98_laptop")
def b98_laptop(cv, it):
    o = O(cv, it)
    scr = [(-46, -50), (46, -50), (46, 10), (-46, 10)]
    o.fill(scr, col="sky", op=0.35, smooth=False)
    o.ink(scr, closed=True, smooth=False)
    base = [(-46, 10), (46, 10), (64, 30), (-64, 30)]
    o.fill(base, col="gold", op=0.4, smooth=False)
    o.ink(base, closed=True, smooth=False)
    for y in (-36, -26, -16):
        o.ink([(-32, y), (20 - (y + 36), y)], 0.4)


@prim("b98_phone")
def b98_phone(cv, it):
    o = O(cv, it)
    b = [(-26, -50), (26, -50), (26, 50), (-26, 50)]
    o.fill(b, col="ink", op=0.15, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.ink([(-20, -40), (20, -40), (20, 36), (-20, 36), (-20, -40)], 0.4, smooth=False)
    o.dot((0, 43), 3)


@prim("b98_kettle")
def b98_kettle(cv, it):
    o = O(cv, it)
    b = [(-36, 40), (-40, 0), (-28, -28), (28, -28), (40, 0), (36, 40)]
    o.fill(b, col=o.col or "red", op=0.55)
    o.ink(b, closed=True)
    o.ink([(-22, -28), (-18, -50), (18, -50), (22, -28)], 1.0)
    o.ink([(38, 0), (62, -20), (70, -30)], 1.2)
    o.ink([(-8, -36), (8, -36)], 0.8)
    if it.get("steam", True):
        for dx in (0, 12):
            o.ink([(70 + dx, -40), (64 + dx, -54), (74 + dx, -68), (68 + dx, -82)], 0.5, col="sky")


@prim("b98_suitcase")
def b98_suitcase(cv, it):
    o = O(cv, it)
    b = [(-50, -30), (50, -30), (50, 40), (-50, 40)]
    o.fill(b, col=o.col or "red", op=0.5, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.ink([(-16, -30), (-14, -46), (14, -46), (16, -30)], 1.0, smooth=False)
    for x in (-26, 26):
        o.ink([(x, -30), (x, 40)], 0.6)
    o.ink([(-42, 40), (-42, 48)], 0.8)
    o.ink([(42, 40), (42, 48)], 0.8)


@prim("b98_tub")
def b98_tub(cv, it):
    o = O(cv, it)
    b = [(-70, -10), (70, -10), (60, 30), (-60, 30)]
    if it.get("water", True):
        o.fill([(-66, -2), (66, -2), (60, 30), (-60, 30)], col="sky", op=0.4, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.fill(b, col="paper", op=0.4, smooth=False)
    for x in (-52, 52):
        o.ink([(x, 30), (x * 1.1, 46)], 0.9)


@prim("b98_microwave")
def b98_microwave(cv, it):
    o = O(cv, it)
    b = [(-60, -36), (60, -36), (60, 36), (-60, 36)]
    o.fill(b, col="paper", op=0.9, smooth=False)
    o.ink(b, closed=True, smooth=False)
    d = [(-50, -26), (24, -26), (24, 26), (-50, 26)]
    o.fill(d, col="sky", op=0.35, smooth=False)
    o.ink(d, closed=True, smooth=False, k=0.7)
    for y in (-16, 0, 16):
        o.dot((42, y), 4)
    if it.get("on", True):
        o.fill([(-40, 8), (-4, 8), (-10, 18), (-34, 18)], col="gold", op=0.8, smooth=False)
        for x in (-32, -22, -12):
            o.ink([(x, 4), (x - 3, -4), (x + 2, -14)], 0.4, col="red")


@prim("b98_mattress")
def b98_mattress(cv, it):
    o = O(cv, it)
    top = [(-90, -10), (70, -10), (90, -24), (-70, -24)]
    front = [(-90, -10), (70, -10), (70, 20), (-90, 20)]
    side = [(70, -10), (90, -24), (90, 6), (70, 20)]
    o.fill(front, col=o.col or "sky", op=0.45, smooth=False)
    o.fill(top, col="paper", op=0.9, smooth=False)
    o.fill(side, col=o.col or "sky", op=0.7, smooth=False)
    for p in (front, top, side):
        o.ink(p, closed=True, smooth=False, k=0.8)
    for x in (-60, -20, 20, 50):
        o.dot((x, 5), 2.5)


@prim("b98_cushion")
def b98_cushion(cv, it):
    o = O(cv, it)
    b = [(-50, -24), (0, -30), (50, -24), (56, 0), (50, 24), (0, 30), (-50, 24), (-56, 0)]
    o.fill(b, col=o.col or "red", op=0.55)
    o.ink(b, closed=True)
    o.dot((0, 0), 4)
    for a in (-50, 50):
        o.ink([(a, -24), (a * 1.25, -34)], 0.5)
        o.ink([(a, 24), (a * 1.25, 34)], 0.5)


@prim("b98_stool")
def b98_stool(cv, it):
    o = O(cv, it)
    o.fill(C((0, -40), 36, 0, 340, 16, 9)[:-1], col=o.col or "gold", op=0.7)
    ring(o, (0, -40), 36, 0.9, ry=9)
    for x0, x1 in ((-30, -40), (30, 40), (-8, -10), (8, 10)):
        o.ink([(x0, -34), (x1, 50)], 1.0 if abs(x0) > 10 else 0.6)
    o.ink([(-36, 20), (36, 20)], 0.5)


@prim("b98_bin")
def b98_bin(cv, it):
    o = O(cv, it)
    b = [(-36, -36), (36, -36), (28, 50), (-28, 50)]
    o.fill(b, col=o.col or "sky", op=0.5, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.fill([(-42, -48), (42, -48), (42, -36), (-42, -36)], col=o.col or "sky", op=0.8, smooth=False)
    o.ink([(-42, -48), (42, -48), (42, -36), (-42, -36)], closed=True, smooth=False, k=0.8)
    for x in (-14, 0, 14):
        o.ink([(x, -24), (x * 0.8, 40)], 0.5)


@prim("b98_trolley")
def b98_trolley(cv, it):
    """Airport luggage trolley, handle on the left."""
    o = O(cv, it)
    o.ink([(-60, -60), (-50, 30), (60, 30)], 1.1, smooth=False)
    o.ink([(-70, -60), (-50, -60)], 1.1)
    ring(o, (-40, 44), 10, 0.8)
    ring(o, (50, 44), 10, 0.8)


@prim("b98_plug")
def b98_plug(cv, it):
    o = O(cv, it)
    b = [(-20, -24), (20, -24), (24, 20), (-24, 20)]
    o.fill(b, col="paper", op=0.9, smooth=False)
    o.fill(b, col="gold", op=0.3, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.ink([(-10, -24), (-10, -48)], 1.2)
    o.ink([(10, -24), (10, -48)], 1.2)
    o.ink([(0, 20), (0, 40), (-20, 60), (-60, 64)], 0.8)


@prim("b98_socket")
def b98_socket(cv, it):
    o = O(cv, it)
    b = [(-30, -30), (30, -30), (30, 30), (-30, 30)]
    o.fill(b, col="paper", op=0.9, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.dot((-10, 0), 4)
    o.dot((10, 0), 4)


@prim("b98_hose")
def b98_hose(cv, it):
    """Garden hose along pts (absolute), spraying at the end."""
    pts = [list(p) for p in it["pts"]]
    cv.stroke(pts, w=9, col="sage")
    cv.stroke(pts, w=3, col="paper")
    if it.get("spray", True):
        a, b = pts[-2], pts[-1]
        ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        for d in (-16, 0, 16):
            p = add(b, unit(ang + d), 60)
            cv.dashes([b, add(b, unit(ang + d), 30), p], w=2.6, col="sky")


@prim("b98_dial")
def b98_dial(cv, it):
    """Round dial / gauge; needle angle `val` 0..1 over 240 degrees."""
    o = O(cv, it)
    ring(o, (0, 0), 44, 1.0, fill="paper", op=0.95)
    for i in range(9):
        a = 150 + i * 30
        o.ink([add((0, 0), unit(a), 34), add((0, 0), unit(a), 42)], 0.5, overshoot=0)
    v = it.get("val", 0.6)
    a = 150 + 240 * v
    o.ink([(0, 0), add((0, 0), unit(a), 34)], 1.0, col="red")
    o.dot((0, 0), 5)


@prim("b98_radio")
def b98_radio(cv, it):
    o = O(cv, it)
    b = [(-60, -30), (60, -30), (60, 40), (-60, 40)]
    o.fill(b, col=o.col or "gold", op=0.5, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.ink([(40, -30), (70, -80)], 0.8)
    ring(o, (-26, 6), 22, 0.8, fill="ink", op=0.3)
    ring(o, (32, 6), 14, 0.8, fill="paper", op=0.9)
    o.ink([(32, 6), (40, -4)], 0.7, col="red")


@prim("b98_speaker")
def b98_speaker(cv, it):
    o = O(cv, it)
    b = [(-28, -50), (28, -50), (28, 50), (-28, 50)]
    o.fill(b, col="ink", op=0.35, smooth=False)
    o.ink(b, closed=True, smooth=False)
    ring(o, (0, -24), 12, 0.7, fill="paper", op=0.9)
    ring(o, (0, 18), 20, 0.8, fill="paper", op=0.9)
    o.dot((0, 18), 5)


@prim("b98_spotlight")
def b98_spotlight(cv, it):
    """Lamp at `at` throwing a beam to `to` (absolute), width `spread` at the far end."""
    a, b = it["at"], it["to"]
    sp = it.get("spread", 90)
    ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    l = add(b, unit(ang + 90), sp)
    r = add(b, unit(ang - 90), sp)
    cv.wash([a, l, r], col="gold", opacity=0.28, smooth=False)
    o = O(cv, {"at": a, "ang": ang, "scale": it.get("scale", 1.0)})
    body = [(-30, -16), (10, -22), (10, 22), (-30, 16)]
    o.fill(body, col="ink", op=0.55, smooth=False)
    o.ink(body, closed=True, smooth=False)


@prim("b98_valve")
def b98_valve(cv, it):
    """Pipe across with a hand-wheel valve on top."""
    o = O(cv, it)
    for y in (-12, 12):
        o.ink([(-90, y), (90, y)], 1.0)
    o.fill([(-90, -12), (90, -12), (90, 12), (-90, 12)], col="sky", op=0.3, smooth=False)
    b = [(-18, -20), (18, -20), (18, 20), (-18, 20)]
    o.fill(b, col="gold", op=0.7, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.ink([(0, -20), (0, -46)], 1.0)
    ring(o, (0, -50), 22, 0.9, ry=7, fill="red", op=0.5)


@prim("b98_pipeline")
def b98_pipeline(cv, it):
    """Long pipe on supports along pts (absolute)."""
    pts = [list(p) for p in it["pts"]]
    cv.stroke(pts, w=18, col="ink")
    cv.stroke(pts, w=11, col="gold")
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        for t in (0.3, 0.7):
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            cv.stroke([(x, y + 9), (x, y + 40)], w=4)
            cv.stroke([(x - 10, y + 40), (x + 10, y + 40)], w=4)


@prim("b98_magnet")
def b98_magnet(cv, it):
    o = O(cv, it)
    outer = C((0, 0), 46, 180, 360, 18)
    inner = C((0, 0), 20, 360, 180, 14)
    u = [(-46, 50)] + outer + [(46, 50), (20, 50)] + inner + [(-20, 50)]
    o.fill(u, col="red", op=0.6, smooth=False)
    for x in (-33, 33):
        o.fill([(x - 13, 34), (x + 13, 34), (x + 13, 50), (x - 13, 50)], col="paper", op=0.95, smooth=False)
    o.ink(u + [(-46, 50)], 1.0, smooth=False)


@prim("b98_screwbolt")
def b98_screwbolt(cv, it):
    o = O(cv, it)
    hd = [(-22, -60), (22, -60), (22, -40), (-22, -40)]
    o.fill(hd, col="ink", op=0.45, smooth=False)
    o.ink(hd, closed=True, smooth=False)
    o.fill([(-10, -40), (10, -40), (10, 56), (-10, 56)], col="ink", op=0.2, smooth=False)
    o.ink([(-10, -40), (-10, 56), (10, 56), (10, -40)], 0.9, smooth=False)
    for y in range(-34, 54, 9):
        o.ink([(-10, y), (10, y + 5)], 0.4, overshoot=0)


@prim("b98_wedge")
def b98_wedge(cv, it):
    o = O(cv, it)
    b = [(-14, -50), (14, -50), (0, 50)]
    o.fill(b, col=o.col or "gold", op=0.75, smooth=False)
    o.ink(b, closed=True, smooth=False)


@prim("b98_bracket")
def b98_bracket(cv, it):
    """Wall shelf bracket holding a shelf; wall on the left."""
    o = O(cv, it)
    o.fill([(-60, -70), (-50, -70), (-50, 70), (-60, 70)], col="ink", op=0.3, smooth=False)
    br = [(-50, -30), (40, -30), (40, -22), (-42, 50), (-50, 50)]
    o.fill(br, col="ink", op=0.45, smooth=False)
    o.ink(br, closed=True, smooth=False, k=0.8)
    sh = [(-50, -42), (70, -42), (70, -30), (-50, -30)]
    o.fill(sh, col="gold", op=0.7, smooth=False)
    o.ink(sh, closed=True, smooth=False)


@prim("b98_gauge")
def b98_gauge(cv, it):
    """Rain gauge: tall measuring tube with water level."""
    o = O(cv, it)
    lv = it.get("level", 0.4)
    o.ink([(-30, -70), (-16, -56), (-16, 60), (16, 60), (16, -56), (30, -70)], 1.0, smooth=False)
    y = 60 - 116 * lv
    o.fill([(-16, y), (16, y), (16, 60), (-16, 60)], col="sky", op=0.6, smooth=False)
    for k in range(7):
        yy = 50 - k * 16
        o.ink([(-16, yy), (-6, yy)], 0.4, overshoot=0)


@prim("b98_saddle")
def b98_saddle(cv, it):
    o = O(cv, it)
    b = [(-44, -10), (-30, 0), (20, 0), (36, -16), (40, 8), (20, 20), (-30, 20), (-48, 6)]
    o.fill(b, col=o.col or "red", op=0.6)
    o.ink(b, closed=True)
    o.ink([(0, 20), (0, 50)], 0.6)
    o.ink([(-10, 50), (10, 50)], 0.9)


@prim("b98_pistol")
def b98_pistol(cv, it):
    """Antique flintlock pistol, barrel to +x (museum piece)."""
    o = O(cv, it)
    o.fill([(-10, -10), (60, -10), (60, 0), (-10, 2)], col="ink", op=0.5, smooth=False)
    o.ink([(-10, -10), (60, -10), (60, 0), (-10, 2)], closed=True, smooth=False, k=0.8)
    g = [(-14, -12), (0, -6), (-6, 14), (-30, 40), (-44, 34), (-30, 6)]
    o.fill(g, col="gold", op=0.7)
    o.ink(g, closed=True, k=0.9)
    o.ink(C((2, 10), 8, 0, 180, 8), 0.6)


@prim("b98_gem_case")
def b98_gem_case(cv, it):
    """Glass museum case on a plinth (draw the object inside first)."""
    o = O(cv, it)
    o.ink([(-70, -50), (70, -50), (70, 30), (-70, 30), (-70, -50)], 0.7, smooth=False)
    o.fill([(-70, -50), (70, -50), (70, 30), (-70, 30)], col="sky", op=0.12, smooth=False)
    o.ink([(-50, -40), (-30, -20)], 0.4, col="paper")
    p = [(-60, 30), (60, 30), (60, 90), (-60, 90)]
    o.fill(p, col="gold", op=0.45, smooth=False)
    o.ink(p, closed=True, smooth=False)


@prim("b98_backpack")
def b98_backpack(cv, it):
    o = O(cv, it)
    b = [(-36, -40), (36, -40), (40, 50), (-40, 50)]
    o.fill(b, col=o.col or "red", op=0.55)
    o.ink(b, closed=True)
    o.ink(C((0, -40), 18, 180, 360, 10), 0.9)
    p = [(-26, 10), (26, 10), (26, 40), (-26, 40)]
    o.ink(p, closed=True, smooth=False, k=0.6)
    o.ink([(-30, -36), (-50, 0), (-40, 46)], 1.3, col="ink")


@prim("b98_eraser")
def b98_eraser(cv, it):
    o = O(cv, it)
    b = [(-36, -14), (36, -14), (36, 14), (-36, 14)]
    o.fill([(-36, -14), (0, -14), (0, 14), (-36, 14)], col="red", op=0.6, smooth=False)
    o.fill([(0, -14), (36, -14), (36, 14), (0, 14)], col="sky", op=0.5, smooth=False)
    o.ink(b, closed=True, smooth=False)


@prim("b98_razor")
def b98_razor(cv, it):
    o = O(cv, it)
    o.ink([(0, 0), (0, 70)], 1.4)
    h = [(-30, -12), (30, -12), (30, 6), (-30, 6)]
    o.fill(h, col="sky", op=0.5, smooth=False)
    o.ink(h, closed=True, smooth=False)


@prim("b98_cocktail")
def b98_cocktail(cv, it):
    o = O(cv, it)
    g = [(-40, -40), (40, -40), (0, 6)]
    o.fill([(-30, -30), (30, -30), (0, 6)], col=o.col or "red", op=0.6, smooth=False)
    o.ink(g, closed=True, smooth=False)
    o.ink([(0, 6), (0, 44)], 0.9)
    o.ink([(-20, 46), (20, 46)], 1.0)
    o.ink([(10, -30), (34, -66)], 0.7)
    ring(o, (-26, -44), 8, 0.6, fill="gold", op=0.8)


@prim("b98_flask")
def b98_flask(cv, it):
    o = O(cv, it)
    lv = [(-26, 10), (26, 10), (40, 44), (-40, 44)]
    o.fill(lv, col=o.col or "sage", op=0.55, smooth=False)
    o.ink([(-10, -50), (-10, -10), (-40, 44), (40, 44), (10, -10), (10, -50)], 1.0, smooth=False)
    o.ink([(-16, -50), (16, -50)], 1.0)
    if it.get("bubbles", True):
        for p in ((0, 0), (8, -20), (-4, -36)):
            ring(o, p, 4, 0.4)


@prim("b98_pill")
def b98_pill(cv, it):
    o = O(cv, it)
    a = C((-14, 0), 14, 90, 270, 8) + [(0, -14), (0, 14)]
    b = [(0, -14)] + C((14, 0), 14, -90, 90, 8) + [(0, 14)]
    o.fill(a, col="red", op=0.7, smooth=False)
    o.fill(b, col="paper", op=0.95, smooth=False)
    o.ink(C((-14, 0), 14, 90, 270, 10) + C((14, 0), 14, -90, 90, 10) + [(-14, 14)], 0.8)
    o.ink([(0, -14), (0, 14)], 0.6)


@prim("b98_germ")
def b98_germ(cv, it):
    o = O(cv, it)
    b = C((0, 0), 26, 0, 340, 16, 16)[:-1]
    o.fill(b, col=o.col or "sage", op=0.6)
    o.ink(C((0, 0), 26, 0, 370, 20, 16), 0.8, smooth=False, overshoot=0)
    for a in range(0, 360, 45):
        o.ink([add((0, 0), unit(a), 24), add((0, 0), unit(a + 10), 36)], 0.5)
    o.dot((-8, -2), 2.5)
    o.dot((8, -2), 2.5)
    if it.get("dead"):
        o.ink([(-20, -20), (20, 20)], 0.9, col="red")
        o.ink([(20, -20), (-20, 20)], 0.9, col="red")


@prim("b98_cell")
def b98_cell(cv, it):
    """Cell with a double membrane (gold band), nucleus."""
    o = O(cv, it)
    o.fill(C((0, 0), 50, 0, 340, 24, 42)[:-1], col="gold", op=0.55)
    o.fill(C((0, 0), 42, 0, 340, 24, 34)[:-1], col="paper", op=0.9)
    ring(o, (0, 0), 50, 1.0, ry=42)
    ring(o, (0, 0), 42, 0.5, ry=34)
    ring(o, (-6, 4), 14, 0.7, fill="sky", op=0.5)


@prim("b98_kidney")
def b98_kidney(cv, it):
    o = O(cv, it)
    b = [(0, -50), (26, -44), (36, -10), (30, 30), (6, 50), (-14, 40), (-10, 20), (-20, 6), (-10, -10), (-18, -34)]
    o.fill(b, col="red", op=0.55)
    o.ink(b, closed=True)
    o.ink([(-16, 4), (-40, 10), (-46, 60)], 0.9, col="gold")


@prim("b98_tooth")
def b98_tooth(cv, it):
    o = O(cv, it)
    t = [(-24, -20), (-12, -30), (0, -24), (12, -30), (24, -20), (22, 10), (14, 40), (6, 40), (0, 14), (-6, 40), (-14, 40), (-22, 10)]
    o.fill(t, col="paper", op=0.95)
    o.ink(t, closed=True)
    gum = [(-40, 0), (-24, -6), (0, -2), (24, -6), (40, 0), (40, 24), (-40, 24)]
    o.fill(gum, col="red", op=0.5)
    o.ink([(-40, 0), (-24, -6), (0, -2), (24, -6), (40, 0)], 0.8, col="red")


@prim("b98_skeleton")
def b98_skeleton(cv, it):
    """Lying skeleton, head on the right."""
    o = O(cv, it)
    ring(o, (78, 0), 16, 0.9, fill="paper", op=0.95)
    o.dot((84, -4), 3)
    o.ink([(-40, 0), (60, 0)], 0.8)
    for x in range(10, 56, 10):
        o.ink(C((x, 0), 14, 200, 340, 6, 14), 0.6)
    o.ink([(40, -4), (10, -30), (-20, -24)], 0.7)
    o.ink([(40, 4), (14, 28), (-14, 30)], 0.7)
    o.ink(C((-48, 0), 12, 0, 360, 10, 10), 0.7)
    o.ink([(-56, -6), (-90, -16), (-120, -10)], 0.7)
    o.ink([(-56, 6), (-90, 16), (-120, 12)], 0.7)


@prim("b98_artery")
def b98_artery(cv, it):
    """Blood vessel tube along pts (absolute) with flowing cells; blocked=True plugs it."""
    pts = [list(p) for p in it["pts"]]
    cv.stroke(pts, w=40, col="ink")
    cv.stroke(pts, w=32, col="red")
    cv.stroke(pts, w=20, col="paper")
    cv.stroke(pts, w=20, col="red", alpha=0.45)
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        for t in (0.25, 0.65):
            c = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            cv.wash(C(c, 6, 0, 340, 10, 4)[:-1], col="red", opacity=0.9)
    if it.get("blocked"):
        m = pts[len(pts) // 2]
        cv.wash(C(m, 13, 0, 340, 12)[:-1], col="gold", opacity=0.9)


# ---------------------------------------------------------------- food & plants
@prim("b98_fruit")
def b98_fruit(cv, it):
    """kind: peach | cherry | olive | apple."""
    o = O(cv, it)
    k = it.get("kind", "peach")
    if k == "cherry":
        for x, c in ((-18, (-18, 20)), (18, (18, 24))):
            ring(o, c, 16, 0.9, fill="red", op=0.8)
            o.ink([(c[0], c[1] - 14), (4, -40)], 0.6)
        o.fill([(4, -40), (30, -50), (20, -36)], col="sage", op=0.7, smooth=False)
    elif k == "olive":
        for c in ((-14, 10), (16, 4)):
            ring(o, c, 14, 0.8, ry=10, fill="sage", op=0.8)
        o.ink([(-40, -20), (0, -16), (40, -30)], 0.7)
        o.fill([(-30, -22), (-14, -34), (-6, -20)], col="sage", op=0.6, smooth=False)
    else:
        ring(o, (0, 4), 36, 1.0, fill=o.col or ("red" if k == "apple" else "gold"), op=0.7)
        if k == "peach":
            o.fill(C((10, 6), 22, 0, 340, 14)[:-1], col="red", op=0.4)
            o.ink([(0, -30), (-4, 30)], 0.4)
        o.ink([(0, -30), (4, -44)], 0.8)
        lf = [(4, -40), (24, -52), (34, -40), (14, -36)]
        o.fill(lf, col="sage", op=0.7)
        o.ink(lf, closed=True, k=0.6)


@prim("b98_pumpkin")
def b98_pumpkin(cv, it):
    o = O(cv, it)
    for x, r in ((-22, 24), (22, 24), (0, 26)):
        o.fill(C((x, 4), r, 0, 340, 16, 30)[:-1], col="gold", op=0.6)
        o.ink(C((x, 4), r, -90, 270, 20, 30), 0.8, smooth=False, overshoot=0)
    o.fill(C((0, 4), 44, 0, 340, 20, 32)[:-1], col="red", op=0.25)
    o.ink([(0, -26), (4, -44), (12, -46)], 1.2, col="sage")


@prim("b98_leaf")
def b98_leaf(cv, it):
    """Maple leaf."""
    o = O(cv, it)
    pts = [(0, -50), (10, -26), (30, -34), (24, -12), (46, -8), (30, 8), (36, 22), (10, 16), (4, 34), (0, 30), (-4, 34), (-10, 16), (-36, 22), (-30, 8), (-46, -8), (-24, -12), (-30, -34), (-10, -26)]
    o.fill(pts, col=o.col or "red", op=0.65, smooth=False)
    o.ink(pts, closed=True, smooth=False, k=0.8)
    o.ink([(0, 30), (0, 60)], 0.8)
    for p in ((0, -40), (36, -6), (-36, -6), (24, 18), (-24, 18)):
        o.ink([(0, 14), p], 0.35, overshoot=0)


@prim("b98_vine")
def b98_vine(cv, it):
    """Grape vine on a post with bunches."""
    o = O(cv, it)
    o.ink([(-70, -40), (70, -40)], 1.0)
    o.ink([(-60, -40), (-60, 60)], 1.1)
    o.ink([(-60, 60), (-50, 0), (-20, -30), (10, -36), (40, -30), (60, -44)], 0.8, col="sage")
    for x in (-30, 20):
        for i, (dx, dy) in enumerate(((0, 0), (-10, 0), (10, 0), (-5, 10), (5, 10), (0, 20), (-10, -10), (10, -10), (0, -10))):
            ring(o, (x + dx, -10 + dy + 10), 6, 0.4, fill="red", op=0.7)
        lf = [(x + 10, -38), (x + 30, -44), (x + 26, -26)]
        o.fill(lf, col="sage", op=0.7, smooth=False)


@prim("b98_shrub")
def b98_shrub(cv, it):
    o = O(cv, it)
    b = []
    for i, a in enumerate(range(180, 361, 30)):
        c = add((0, 10), unit(a), 34)
        b += C((c[0] * 1.3, c[1]), 16, a - 70, a + 70, 5)
    b += [(50, 30), (-50, 30)]
    o.fill(b, col="sage", op=0.6)
    o.ink(b, closed=True, k=0.8)
    if it.get("roots"):
        for x in (-10, 0, 10):
            o.ink([(x, 30), (x * 2, 70), (x * 3, 110)], 0.5)


@prim("b98_coral")
def b98_coral(cv, it):
    o = O(cv, it)
    br = [[(0, 50), (0, 0), (-20, -30), (-26, -50)], [(0, 0), (20, -26), (18, -50)], [(-10, -14), (-36, -16), (-44, -34)], [(10, -12), (38, -10), (44, -30)]]
    for b in br:
        o.ink(b, 2.2, col=o.col or "red")
    for p in ((-26, -50), (18, -50), (-44, -34), (44, -30)):
        o.dot(p, 7, col=o.col or "red")


@prim("b98_oyster")
def b98_oyster(cv, it):
    o = O(cv, it)
    lo = C((0, 0), 50, 0, 180, 14, 22)
    o.fill(lo, col="gold", op=0.5)
    o.ink(lo + [lo[0]], 0.9)
    up = [(-50, 0), (-40, -34), (0, -46), (40, -34), (50, 0)]
    o.fill(up + [(0, -10)], col="ink", op=0.25)
    o.ink(up, 0.9)
    for x in (-30, -10, 10, 30):
        o.ink([(x * 0.3, -6), (x, -36)], 0.35)
    ring(o, (0, 10), 10, 0.7, fill="paper", op=0.95)


@prim("b98_comet")
def b98_comet(cv, it):
    """Comet: head at local (40,0), tail streaming to -x."""
    o = O(cv, it)
    for dy, k in ((-14, 0.6), (0, 1.0), (14, 0.6)):
        o.fill([(40, dy * 0.4 - 6), (-90, dy * 2.4 - 4), (-90, dy * 2.4 + 4), (40, dy * 0.4 + 6)], col="gold", op=0.35 * k, smooth=False)
    ring(o, (40, 0), 14, 0.9, fill="gold", op=0.9)


@prim("b98_fountain")
def b98_fountain(cv, it):
    o = O(cv, it)
    basin = [(-80, 20), (80, 20), (70, 50), (-70, 50)]
    o.fill(basin, col="gold", op=0.55, smooth=False)
    o.ink(basin, closed=True, smooth=False)
    o.fill([(-74, 18), (74, 18), (74, 26), (-74, 26)], col="sky", op=0.5, smooth=False)
    o.ink([(-8, 20), (-8, -30), (8, -30), (8, 20)], 0.9, smooth=False)
    o.ink(C((0, -30), 30, 180, 360, 10, 8) + [(30, -30)], 0.9)
    for sg in (-1, 1):
        o.dash([(0, -40), (sg * 30, -80), (sg * 60, -50), (sg * 70, 10)], 0.6, col="sky")
    o.ink([(0, -40), (0, -96)], 0.6, col="sky")


@prim("b98_iceberg")
def b98_iceberg(cv, it):
    o = O(cv, it)
    top = [(-50, 0), (-30, -40), (-6, -30), (10, -70), (40, -20), (60, 0)]
    o.fill(top, col="sky", op=0.3, smooth=False)
    o.ink(top, 1.0, smooth=False)
    bot = [(-50, 0), (-70, 40), (-30, 90), (40, 80), (70, 30), (60, 0)]
    o.fill(bot, col="sky", op=0.15, smooth=False)
    o.dash(bot, 0.5)


@prim("b98_fog")
def b98_fog(cv, it):
    """Bands of fog across x[a,b] starting at y, `rows` bands."""
    x0, x1 = it.get("x", [40, 560])
    y = it["y"]
    for i in range(it.get("rows", 4)):
        yy = y + i * it.get("gap", 30)
        sh = 30 * (i % 2)
        pts = [(x0 + sh, yy), (x1 - 60 + sh, yy), (x1 - 40 + sh, yy + 14), (x0 + 20 + sh, yy + 14)]
        cv.wash(pts, col="ink", opacity=0.12, jitter=4)
        cv.stroke([(x0 + 10 + sh, yy + 7), (x1 - 50 + sh, yy + 7)], w=2, col="ink", alpha=0.35)


@prim("b98_layers")
def b98_layers(cv, it):
    """Rock strata block: x[a,b], y0 top, rows, each `h` thick."""
    x0, x1 = it.get("x", [40, 560])
    y = it["y"]
    h = it.get("h", 40)
    cols = it.get("cols", ["gold", "ink", "gold", "red"])
    for i in range(it.get("rows", 4)):
        yy = y + i * h
        pts = [(x0, yy), (x1, yy + 6 * (-1) ** i), (x1, yy + h), (x0, yy + h)]
        cv.wash(pts, col=cols[i % len(cols)], opacity=0.3 if cols[i % len(cols)] != "ink" else 0.15, smooth=False)
        cv.stroke([(x0, yy), (x1, yy + 6 * (-1) ** i)], w=3)
    cv.stroke([(x0, y + it.get("rows", 4) * h), (x1, y + it.get("rows", 4) * h)], w=3)


@prim("b98_dune")
def b98_dune(cv, it):
    o = O(cv, it)
    b = [(-120, 30), (-60, -20), (0, -30), (60, -10), (120, 30)]
    o.fill(b, col="gold", op=0.55)
    o.ink(b, 1.0)
    for p in ((-40, 0), (10, -10), (50, 10), (-80, 20), (80, 20), (0, 14)):
        o.dot(p, 1.8)


# ---------------------------------------------------------------- animals
@prim("b98_cat")
def b98_cat(cv, it):
    """Cat facing +x; pose sit|crouch."""
    o = O(cv, it)
    if it.get("pose", "sit") == "crouch":
        b = [(-50, 10), (-30, -12), (20, -14), (36, -8), (40, 12), (-46, 16)]
        head = (50, -6)
        o.ink([(-50, 10), (-76, 6), (-90, -6)], 0.8)
        legs = [((-36, 14), (-44, 22)), ((30, 14), (44, 22))]
    else:
        b = [(-30, 40), (-34, 0), (-16, -24), (10, -24), (22, 0), (24, 40)]
        head = (18, -40)
        o.ink([(-30, 40), (-54, 36), (-60, 16)], 0.8)
        legs = [((10, 30), (16, 42))]
    o.fill(b, col=o.col or "gold", op=0.55)
    o.ink(b, closed=True, k=0.9)
    for a, z in legs:
        o.ink([a, z], 0.7)
    hc = C(head, 16, 0, 340, 14)[:-1]
    o.fill(hc, col=o.col or "gold", op=0.6)
    o.ink(C(head, 16, 0, 370, 16), 0.9, smooth=False, overshoot=0)
    o.ink([(head[0] - 12, head[1] - 10), (head[0] - 10, head[1] - 28), (head[0] - 2, head[1] - 15)], 0.8, smooth=False)
    o.ink([(head[0] + 2, head[1] - 15), (head[0] + 10, head[1] - 28), (head[0] + 13, head[1] - 9)], 0.8, smooth=False)
    o.dot((head[0] + 7, head[1] - 2), 2.4)
    for dy in (2, 6):
        o.ink([(head[0] + 12, head[1] + dy), (head[0] + 30, head[1] + dy - 3)], 0.3)


@prim("b98_dog")
def b98_dog(cv, it):
    """Dog facing +x; nose_down for sniffing; mouth open with `bark`."""
    o = O(cv, it)
    nd = it.get("nose_down", False)
    body = [(-46, -16), (24, -18), (30, 8), (-46, 10)]
    o.fill(body, col=o.col or "gold", op=0.55)
    o.ink(body, closed=True, k=0.9)
    for x in (-38, -24, 14, 26):
        o.ink([(x, 8), (x, 40)], 0.9, overshoot=0)
    o.ink([(-46, -12), (-62, -30)], 0.8)
    hy = 26 if nd else -30
    hx = 50 if nd else 40
    o.ink([(24, -14), (hx - 10, hy)], 1.6)
    h = [(hx - 16, hy - 12), (hx + 4, hy - 14), (hx + 24, hy - 2), (hx + 22, hy + 8), (hx - 14, hy + 10)]
    o.fill(h, col=o.col or "gold", op=0.6)
    o.ink(h, closed=True, k=0.9)
    o.fill([(hx - 12, hy - 12), (hx - 2, hy - 12), (hx - 8, hy + 10)], col="ink", op=0.5, smooth=False)
    o.dot((hx + 6, hy - 4), 2.4)
    o.dot((hx + 24, hy + 2), 3)
    if it.get("bark"):
        o.fill([(hx + 10, hy + 6), (hx + 24, hy + 6), (hx + 16, hy + 14)], col="red", op=0.8, smooth=False)


@prim("b98_horse")
def b98_horse(cv, it):
    """Horse facing +x, standing (or galloping=True)."""
    o = O(cv, it)
    gal = it.get("gallop", False)
    body = [(-56, -20), (34, -24), (44, 0), (36, 16), (-50, 16), (-62, -2)]
    o.fill(body, col=o.col or "gold", op=0.55)
    o.ink(body, closed=True)
    if gal:
        legs = [[(-44, 14), (-70, 30), (-90, 40)], [(-34, 14), (-50, 36), (-62, 52)], [(26, 14), (50, 30), (70, 26)], [(36, 12), (56, 40), (70, 48)]]
    else:
        legs = [[(-48, 14), (-50, 66)], [(-36, 14), (-34, 66)], [(24, 14), (24, 66)], [(36, 12), (38, 66)]]
    for l in legs:
        o.ink(l, 1.0)
    neck = [(26, -22), (50, -66), (66, -70), (86, -48), (78, -40), (60, -50), (44, -4)]
    o.fill(neck, col=o.col or "gold", op=0.6)
    o.ink(neck, closed=True)
    o.ink([(48, -64), (34, -50), (28, -30)], 1.2)
    o.ink([(60, -70), (62, -80)], 0.7)
    o.dot((66, -60), 2.6)
    o.ink([(-62, -12), (-80, 6), (-78, 30)], 1.0)


@prim("b98_rabbit")
def b98_rabbit(cv, it):
    o = O(cv, it)
    b = C((-6, 10), 30, 0, 340, 16, 22)[:-1]
    o.fill(b, col=o.col or "paper", op=0.9)
    o.fill(b, col="gold", op=0.2)
    o.ink(C((-6, 10), 30, 0, 370, 18, 22), 0.9, smooth=False, overshoot=0)
    h = C((26, -14), 14, 0, 340, 12)[:-1]
    o.fill(h, col="paper", op=0.95)
    o.ink(C((26, -14), 14, 0, 370, 14), 0.9, smooth=False, overshoot=0)
    for dx in (0, 10):
        e = [(18 + dx, -24), (12 + dx, -60), (22 + dx, -60), (26 + dx, -26)]
        o.ink(e, 0.8)
    o.dot((32, -16), 2.4)
    ring(o, (-36, 6), 7, 0.6, fill="paper", op=0.95)
    o.ink([(10, 28), (24, 32)], 0.8)


@prim("b98_lion")
def b98_lion(cv, it):
    o = O(cv, it)
    body = [(-60, -10), (10, -16), (16, 16), (-56, 16)]
    o.fill(body, col="gold", op=0.6)
    o.ink(body, closed=True)
    for x in (-50, -36, 0, 12):
        o.ink([(x, 14), (x, 46)], 1.0, overshoot=0)
    o.ink([(-60, -6), (-80, -20), (-86, -36)], 0.8)
    mane = []
    for i in range(12):
        a = i * 30
        mane += C(add((30, -24), unit(a), 26), 9, a - 80, a + 80, 4)
    o.fill(mane, col="red", op=0.5)
    o.ink(mane, closed=True, k=0.7)
    ring(o, (34, -24), 17, 0.9, fill="gold", op=0.8)
    o.dot((38, -30), 2.4)
    if it.get("roar", True):
        o.fill([(36, -18), (52, -20), (48, -8)], col="red", op=0.9, smooth=False)


@prim("b98_deer")
def b98_deer(cv, it):
    o = O(cv, it)
    body = [(-44, -16), (30, -18), (36, 6), (-44, 8)]
    o.fill(body, col="gold", op=0.55)
    o.ink(body, closed=True)
    jump = it.get("jump", False)
    legs = [[(-36, 6), (-60, 30), (-74, 40)], [(-26, 6), (-46, 30), (-56, 44)], [(22, 4), (44, 24), (60, 20)], [(32, 4), (52, 30), (66, 36)]] if jump else [[(x, 6), (x, 60)] for x in (-38, -26, 20, 32)]
    for l in legs:
        o.ink(l, 0.9)
    o.ink([(28, -16), (44, -50)], 1.4)
    h = [(38, -58), (60, -56), (66, -48), (44, -44)]
    o.fill(h, col="gold", op=0.6)
    o.ink(h, closed=True, k=0.8)
    o.ink([(44, -58), (36, -80), (26, -88)], 0.7)
    o.ink([(36, -80), (46, -92)], 0.7)
    o.ink([(50, -58), (54, -82), (64, -90)], 0.7)
    o.dot((52, -52), 2.2)
    o.ink([(-44, -14), (-54, -24)], 0.7)


@prim("b98_elephant")
def b98_elephant(cv, it):
    o = O(cv, it)
    b = [(-60, 0), (-50, -40), (0, -50), (40, -36), (50, 0), (40, 20), (-56, 20)]
    o.fill(b, col="ink", op=0.3)
    o.ink(b, closed=True)
    for x in (-46, -26, 14, 34):
        o.fill([(x - 7, 14), (x + 7, 14), (x + 7, 56), (x - 7, 56)], col="ink", op=0.3, smooth=False)
        o.ink([(x - 7, 14), (x - 7, 56), (x + 7, 56), (x + 7, 14)], 0.8, smooth=False)
    o.ink([(44, -30), (66, -24), (72, 10), (64, 40), (72, 50)], 1.6)
    ear = [(34, -40), (20, -40), (16, -10), (34, 0)]
    o.fill(ear, col="red", op=0.3)
    o.ink(ear, k=0.8)
    o.dot((50, -30), 2.6)
    o.ink([(-60, -10), (-70, 10)], 0.7)


@prim("b98_whale")
def b98_whale(cv, it):
    o = O(cv, it)
    b = [(60, 0), (40, -26), (-10, -30), (-50, -14), (-70, -6), (-88, -24), (-84, 0), (-90, 22), (-70, 6), (-40, 16), (20, 20)]
    o.fill(b, col="sky", op=0.6)
    o.ink(b, closed=True)
    o.dot((40, -6), 3)
    o.ink([(30, 8), (56, 6)], 0.6)
    if it.get("spout"):
        for d in (-20, 0, 20):
            o.ink([(20, -30), (20 + d, -60)], 0.6, col="sky")


@prim("b98_snake")
def b98_snake(cv, it):
    o = O(cv, it)
    pts = [(-80, 30), (-50, 10), (-20, 30), (10, 10), (34, -10), (44, -30)]
    o.ink(pts, 3.0, col="sage")
    o.ink(pts, 1.0)
    ring(o, (50, -36), 12, 0.8, fill="sage", op=0.7)
    o.dot((54, -40), 2)
    o.ink([(60, -32), (72, -30), (78, -36)], 0.4, col="red")
    if it.get("rattle", True):
        for i in range(4):
            ring(o, (-86 - i * 9, 34 - i * 6), 5, 0.6, fill="gold", op=0.8)


@prim("b98_crab")
def b98_crab(cv, it):
    o = O(cv, it)
    b = C((0, 0), 40, 0, 340, 18, 26)[:-1]
    o.fill(b, col=o.col or "red", op=0.6)
    o.ink(C((0, 0), 40, 0, 370, 20, 26), 1.0, smooth=False, overshoot=0)
    for sg in (-1, 1):
        for k in range(3):
            o.ink([(sg * 30, 10 + k * 6), (sg * 54, 20 + k * 10), (sg * 62, 40 + k * 8)], 0.7)
        o.ink([(sg * 30, -14), (sg * 50, -36)], 0.9)
        cl = [(sg * 44, -40), (sg * 54, -58), (sg * 66, -46), (sg * 58, -40), (sg * 64, -32), (sg * 52, -30)]
        o.fill(cl, col=o.col or "red", op=0.7, smooth=False)
        o.ink(cl, closed=True, k=0.7, smooth=False)
        o.ink([(sg * 10, -24), (sg * 12, -36)], 0.6)
        o.dot((sg * 12, -38), 3)


@prim("b98_lobster")
def b98_lobster(cv, it):
    o = O(cv, it)
    for i in range(5):
        x = -10 - i * 16
        s = [(x, -12 + i), (x - 16, -10 + i), (x - 16, 10 - i), (x, 12 - i)]
        o.fill(s, col="red", op=0.6, smooth=False)
        o.ink(s, closed=True, smooth=False, k=0.6)
    o.fill([(-90, 0), (-104, -14), (-104, 14)], col="red", op=0.6, smooth=False)
    h = [(-10, -16), (30, -14), (44, 0), (30, 14), (-10, 16)]
    o.fill(h, col="red", op=0.65)
    o.ink(h, closed=True)
    for sg in (-1, 1):
        o.ink([(30, sg * 10), (56, sg * 30)], 0.8)
        cl = [(56, sg * 24), (84, sg * 30), (90, sg * 40), (60, sg * 42)]
        o.fill(cl, col="red", op=0.7)
        o.ink(cl, closed=True, k=0.7)
        o.ink([(40, sg * 4), (90, sg * 10), (110, sg * 4)], 0.4)
    o.dot((36, -6), 2.4)


@prim("b98_worm")
def b98_worm(cv, it):
    o = O(cv, it)
    pts = [(-60, 10), (-40, -6), (-20, 10), (0, -6), (20, 10), (40, -4), (56, -6)]
    o.ink(pts, 3.4, col="red")
    o.ink(pts, 0.5)
    for p in pts[1:-1]:
        o.ink([(p[0] - 3, p[1] - 5), (p[0] + 3, p[1] + 5)], 0.3)
    o.dot((54, -8), 2)


@prim("b98_spider")
def b98_spider(cv, it):
    o = O(cv, it)
    if it.get("web", True):
        for a in range(0, 360, 45):
            o.ink([(0, 0), add((0, 0), unit(a), 90)], 0.35)
        for r in (24, 44, 64, 84):
            o.ink([add((0, 0), unit(a), r) for a in range(0, 361, 45)], 0.3, smooth=False, overshoot=0)
    for sg in (-1, 1):
        for k, a in enumerate((-50, -20, 10, 40)):
            o.ink([(0, 4), add((0, 4), unit(90 - 90 * sg + sg * a), 18), add((0, 4), unit(90 - 90 * sg + sg * (a + 20)), 34)], 0.6)
    ring(o, (0, 10), 12, 0.8, fill="ink", op=0.7)
    ring(o, (0, -6), 7, 0.7, fill="ink", op=0.7)


@prim("b98_mosquito")
def b98_mosquito(cv, it):
    o = O(cv, it)
    o.ink([(-30, 4), (10, -2)], 1.6)
    ring(o, (16, -4), 7, 0.6, fill="ink", op=0.6)
    o.ink([(22, -2), (46, 10)], 0.5)
    for sg in (-1, 1):
        w = [(-6, -2), (-20, -30 if sg < 0 else -26), (6, -22 if sg < 0 else -30)]
        o.fill(w, col="sky", op=0.3)
        o.ink(w + [(-6, -2)], 0.4)
    for x in (-14, -4, 6):
        o.ink([(x, 0), (x - 10, 18), (x - 18, 30)], 0.4)


@prim("b98_tick_bug")
def b98_tick_bug(cv, it):
    o = O(cv, it)
    b = C((0, 4), 20, 0, 340, 16, 16)[:-1]
    o.fill(b, col="red", op=0.6)
    o.ink(C((0, 4), 20, 0, 370, 18, 16), 0.8, smooth=False, overshoot=0)
    ring(o, (0, -16), 6, 0.6, fill="ink", op=0.7)
    for sg in (-1, 1):
        for k in range(4):
            o.ink([(sg * 16, -4 + k * 6), (sg * 30, -10 + k * 9), (sg * 34, k * 10)], 0.4)


@prim("b98_dino")
def b98_dino(cv, it):
    """Long-necked dinosaur facing +x."""
    o = O(cv, it)
    b = [(-60, 0), (-30, -30), (20, -30), (40, -10), (40, 20), (-40, 20)]
    o.fill(b, col="sage", op=0.55)
    o.ink(b, closed=True)
    o.ink([(-60, 0), (-100, 10), (-120, 4)], 1.3)
    neck = [(26, -24), (50, -70), (60, -100), (80, -104), (82, -94), (68, -90), (56, -60), (42, -8)]
    o.fill(neck, col="sage", op=0.6)
    o.ink(neck, closed=True)
    o.dot((72, -100), 2.4)
    for x in (-40, -20, 14, 32):
        o.fill([(x - 7, 14), (x + 7, 14), (x + 7, 54), (x - 7, 54)], col="sage", op=0.5, smooth=False)
        o.ink([(x - 7, 14), (x - 7, 54), (x + 7, 54), (x + 7, 14)], 0.7, smooth=False)


@prim("b98_pigeon")
def b98_pigeon(cv, it):
    o = O(cv, it)
    b = [(-40, 6), (-20, -16), (10, -18), (26, -30), (40, -26), (46, -18), (36, -10), (30, 10), (10, 20), (-20, 18)]
    o.fill(b, col=o.col or "sky", op=0.5)
    o.ink(b, closed=True)
    o.fill([(-40, 6), (-60, 0), (-58, 14)], col=o.col or "sky", op=0.6, smooth=False)
    o.ink([(-10, -10), (14, 2), (-26, 8)], 0.6)
    o.dot((36, -24), 2.2)
    o.fill([(46, -22), (56, -20), (46, -16)], col="gold", op=0.9, smooth=False)
    o.ink([(4, 20), (2, 34)], 0.6, col="red")
    o.ink([(14, 18), (16, 34)], 0.6, col="red")


@prim("b98_hedgehog")
def b98_hedgehog(cv, it):
    o = O(cv, it)
    ring(o, (0, 0), 36, 0.9, fill="gold", op=0.5)
    for a in range(0, 360, 20):
        o.ink([add((0, 0), unit(a), 34), add((0, 0), unit(a + 8), 50)], 0.6)


@prim("b98_bear")
def b98_bear(cv, it):
    o = O(cv, it)
    b = [(-50, 10), (-44, -24), (0, -36), (34, -24), (44, 10), (30, 30), (-40, 30)]
    o.fill(b, col=o.col or "red", op=0.45)
    o.ink(b, closed=True)
    ring(o, (46, -24), 18, 0.9, fill=o.col or "red", op=0.55)
    ring(o, (40, -42), 6, 0.6)
    o.dot((52, -28), 2.4)
    o.dot((63, -20), 3)
    if it.get("sleep"):
        o.ink([(48, -28), (56, -28)], 0.5)


# ---------------------------------------------------------------- places / misc
@prim("b98_fireplace")
def b98_fireplace(cv, it):
    o = O(cv, it)
    f = [(-80, -70), (80, -70), (80, 60), (-80, 60)]
    o.fill(f, col="red", op=0.35, smooth=False)
    o.ink(f, closed=True, smooth=False)
    o.fill([(-90, -84), (90, -84), (90, -70), (-90, -70)], col="gold", op=0.7, smooth=False)
    o.ink([(-90, -84), (90, -84), (90, -70), (-90, -70)], closed=True, smooth=False, k=0.8)
    op = [(-50, 60), (-50, -20), (50, -20), (50, 60)]
    o.fill(op, col="ink", op=0.55, smooth=False)
    o.ink(op, smooth=False)
    for y in (-46, 20):
        o.ink([(-80, y), (-50, y)], 0.4)
        o.ink([(50, y), (80, y)], 0.4)
    _sub(cv, o, "fire", (0, 32), scale=0.6)


@prim("b98_motel")
def b98_motel(cv, it):
    o = O(cv, it)
    b = [(-110, -20), (110, -20), (110, 50), (-110, 50)]
    o.fill(b, col="gold", op=0.4, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.ink([(-120, -20), (0, -50), (120, -20)], 1.0, smooth=False)
    for i in range(5):
        x = -90 + i * 44
        d = [(x, 10), (x + 20, 10), (x + 20, 50), (x, 50)]
        o.fill(d, col="red" if i % 2 else "sky", op=0.5, smooth=False)
        o.ink(d, closed=True, smooth=False, k=0.6)
    o.ink([(130, 50), (130, -60)], 1.0)
    s = [(110, -100), (160, -100), (160, -60), (110, -60)]
    o.fill(s, col="red", op=0.6, smooth=False)
    o.ink(s, closed=True, smooth=False)
    _sub(cv, o, "star", (135, -80), r=10, col="gold")


@prim("b98_balcony")
def b98_balcony(cv, it):
    o = O(cv, it)
    w = [(-100, -120), (100, -120), (100, 120), (-100, 120)]
    o.fill(w, col="gold", op=0.3, smooth=False)
    o.ink([(-100, -120), (-100, 120)], 0.8)
    o.ink([(100, -120), (100, 120)], 0.8)
    d = [(-36, -90), (36, -90), (36, 20), (-36, 20)]
    o.fill(d, col="sky", op=0.35, smooth=False)
    o.ink(d, closed=True, smooth=False)
    sl = [(-70, 20), (70, 20), (70, 34), (-70, 34)]
    o.fill(sl, col="ink", op=0.3, smooth=False)
    o.ink(sl, closed=True, smooth=False)
    o.ink([(-70, -20), (70, -20)], 0.9)
    for x in range(-64, 70, 16):
        o.ink([(x, -20), (x, 20)], 0.5, overshoot=0)


@prim("b98_staircase")
def b98_staircase(cv, it):
    """Grand staircase rising to the right with a rail."""
    o = O(cv, it)
    n = it.get("n", 7)
    pts = [(-100, 80)]
    for i in range(n):
        x, y = -100 + i * 28, 80 - i * 22
        pts += [(x, y - 22), (x + 28, y - 22)]
    pts += [(-100 + n * 28, 80)]
    o.fill(pts, col="gold", op=0.45, smooth=False)
    o.ink(pts, smooth=False)
    o.ink([(-96, 30), (-100 + n * 28, 30 - n * 22)], 0.8)
    for i in range(0, n, 2):
        x, y = -90 + i * 28, 80 - i * 22 - 22
        o.ink([(x, y), (x, y - 50)], 0.4)


@prim("b98_pier")
def b98_pier(cv, it):
    o = O(cv, it)
    d = [(-120, -10), (60, -10), (60, 0), (-120, 0)]
    o.fill(d, col="gold", op=0.7, smooth=False)
    o.ink(d, closed=True, smooth=False)
    for x in (-100, -60, -20, 20, 54):
        o.ink([(x, 0), (x, 70)], 1.2)


@prim("b98_mosaic")
def b98_mosaic(cv, it):
    o = O(cv, it)
    cols = ["red", "gold", "sky", "sage", "ink"]
    for i in range(8):
        for j in range(8):
            x, y = -80 + i * 20, -80 + j * 20
            d = math.hypot(i - 3.5, j - 3.5)
            c = "red" if d < 1.6 else ("gold" if d < 3 else ("sky" if (i + j) % 2 else "sage"))
            sq = [(x + 2, y + 2), (x + 18, y + 2), (x + 18, y + 18), (x + 2, y + 18)]
            o.fill(sq, col=c, op=0.6, smooth=False)
    o.ink([(-80, -80), (80, -80), (80, 80), (-80, 80)], closed=True, smooth=False)


@prim("b98_beads")
def b98_beads(cv, it):
    """String of beads along an arc (necklace)."""
    o = O(cv, it)
    pts = C((0, -20), 60, 20, 160, 9, 50)
    o.ink(pts, 0.3)
    for i, p in enumerate(pts):
        ring(o, p, 9, 0.6, fill=["red", "gold", "sky"][i % 3], op=0.75)


@prim("b98_slab")
def b98_slab(cv, it):
    o = O(cv, it)
    top = [(-90, -10), (70, -10), (90, -26), (-70, -26)]
    fr = [(-90, -10), (70, -10), (70, 14), (-90, 14)]
    sd = [(70, -10), (90, -26), (90, -2), (70, 14)]
    o.fill(top, col=o.col or "ink", op=0.2, smooth=False)
    o.fill(fr, col=o.col or "ink", op=0.35, smooth=False)
    o.fill(sd, col=o.col or "ink", op=0.45, smooth=False)
    for p in (top, fr, sd):
        o.ink(p, closed=True, smooth=False, k=0.8)


@prim("b98_ramp")
def b98_ramp(cv, it):
    o = O(cv, it)
    r = [(-110, 40), (60, -20), (60, 40)]
    o.fill(r, col="gold", op=0.55, smooth=False)
    o.ink(r, closed=True, smooth=False)
    o.ink([(-100, 20), (60, -40)], 0.6)


@prim("b98_wheelchair")
def b98_wheelchair(cv, it):
    o = O(cv, it)
    ring(o, (0, 20), 30, 1.0)
    o.ink([(0, 20), (20, 20)], 0.5)
    o.ink([(-16, -40), (-10, 0), (30, 0), (40, 34)], 0.9, smooth=False)
    ring(o, (40, 42), 8, 0.7)
    o.ink([(-16, -40), (-24, -44)], 0.8)


@prim("b98_lottery")
def b98_lottery(cv, it):
    """Glass globe full of coloured balls on a stand, one ball out."""
    o = O(cv, it)
    o.fill(C((0, -10), 50, 0, 340, 20)[:-1], col="sky", op=0.12)
    ring(o, (0, -10), 50, 1.0)
    for i, (x, y) in enumerate(((-20, 10), (0, 18), (20, 8), (-10, -6), (14, -12), (-26, -20), (4, 30), (28, 22), (-30, 22))):
        ring(o, (x, y), 8, 0.5, fill=["red", "gold", "sky"][i % 3], op=0.8)
    o.ink([(0, 40), (0, 60)], 1.0)
    o.ink([(-30, 62), (30, 62)], 1.2)
    ring(o, (70, 40), 10, 0.6, fill="red", op=0.9)


@prim("b98_switch")
def b98_switch(cv, it):
    o = O(cv, it)
    b = [(-20, -30), (20, -30), (20, 30), (-20, 30)]
    o.fill(b, col="paper", op=0.95, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.fill([(-8, -18), (8, -18), (8, 2), (-8, 2)], col="red", op=0.7, smooth=False)
    o.ink([(-8, -18), (8, -18), (8, 2), (-8, 2)], closed=True, smooth=False, k=0.6)


@prim("b98_bacon")
def b98_bacon(cv, it):
    o = O(cv, it)
    for dy, c in ((0, "red"), (14, "gold"), (28, "red")):
        pts = [(-60, dy - 6), (-30, dy - 14), (0, dy - 4), (30, dy - 14), (60, dy - 6)]
        o.ink(pts, 2.4, col=c)
    o.ink([(-60, -10), (-30, -18), (0, -8), (30, -18), (60, -10)], 0.5)
    o.ink([(-60, 28), (-30, 20), (0, 30), (30, 20), (60, 28)], 0.5)


@prim("b98_toast")
def b98_toast(cv, it):
    o = O(cv, it)
    b = [(-30, 40), (-34, -10), (-40, -26), (-26, -42), (0, -44), (26, -42), (40, -26), (34, -10), (30, 40)]
    o.fill(b, col="gold", op=0.75)
    o.ink(b, closed=True)
    o.fill([(-22, 30), (-24, -10), (-20, -28), (0, -32), (20, -28), (24, -10), (22, 30)], col="paper", op=0.6)


@prim("b98_jar")
def b98_jar(cv, it):
    o = O(cv, it)
    b = [(-30, -30), (30, -30), (34, -20), (34, 40), (-34, 40), (-34, -20)]
    o.fill([(-34, -14), (34, -14), (34, 40), (-34, 40)], col=o.col or "red", op=0.65, smooth=False)
    o.ink(b, closed=True, smooth=False)
    lid = [(-32, -44), (32, -44), (32, -30), (-32, -30)]
    o.fill(lid, col="gold", op=0.7, smooth=False)
    o.ink(lid, closed=True, smooth=False)
    o.fill([(-20, 4), (20, 4), (20, 24), (-20, 24)], col="paper", op=0.85, smooth=False)


@prim("b98_croissant")
def b98_croissant(cv, it):
    o = O(cv, it)
    out = C((0, 20), 56, 200, 340, 14, 46)
    inn = C((0, 30), 30, 340, 200, 10, 22)
    b = out + inn
    o.fill(b, col="gold", op=0.75)
    o.ink(b, closed=True)
    for a in (230, 260, 290, 310):
        o.ink([add((0, 24), unit(a), 34), add((0, 22), unit(a + 6), 52)], 0.5)


@prim("b98_beans")
def b98_beans(cv, it):
    o = O(cv, it)
    for x, y, a in ((-20, 0, 20), (0, 10, -30), (20, -4, 60), (-8, -14, -10), (14, 14, 10)):
        p = [add((x, y), unit(a + t), 10 if t % 180 in (0,) else 7) for t in range(0, 360, 45)]
        o.fill(p, col=o.col or "gold", op=0.7)
        o.ink(p, closed=True, k=0.5)


@prim("b98_drink_glass")
def b98_drink_glass(cv, it):
    o = O(cv, it)
    lv = it.get("level", 0.6)
    g = [(-26, -40), (26, -40), (20, 40), (-20, 40)]
    y = 40 - 80 * lv
    o.fill([(-26 + (40 - y) * 0.0 + 6 * (1 - lv), y), (26 - 6 * (1 - lv), y), (20, 40), (-20, 40)], col=o.col or "gold", op=0.6, smooth=False)
    o.ink(g, closed=True, smooth=False)


@prim("b98_spice")
def b98_spice(cv, it):
    """Little heap of spice + cinnamon sticks + peppercorns."""
    o = O(cv, it)
    h = [(-60, 20), (-30, -14), (0, 20)]
    o.fill(h + [(-30, 22)], col="red", op=0.6)
    o.ink([(-60, 20), (-36, -10), (-24, -10), (0, 20)], 0.8)
    for dy in (0, 10):
        s = [(10, 4 + dy), (64, -10 + dy), (66, -2 + dy), (12, 12 + dy)]
        o.fill(s, col="gold", op=0.75, smooth=False)
        o.ink(s, closed=True, smooth=False, k=0.6)
    for p in ((20, 30), (34, 28), (48, 32), (60, 26)):
        o.dot(p, 4)


@prim("b98_tv")
def b98_tv(cv, it):
    o = O(cv, it)
    b = [(-60, -44), (60, -44), (60, 36), (-60, 36)]
    o.fill(b, col="ink", op=0.15, smooth=False)
    o.ink(b, closed=True, smooth=False)
    s = [(-50, -34), (50, -34), (50, 26), (-50, 26)]
    o.fill(s, col="sky", op=0.35, smooth=False)
    o.ink(s, closed=True, smooth=False, k=0.5)
    o.ink([(-20, 36), (-30, 50)], 0.8)
    o.ink([(20, 36), (30, 50)], 0.8)


@prim("b98_poster")
def b98_poster(cv, it):
    """Poster on a wall: big fist / megaphone icon area, no text."""
    o = O(cv, it)
    b = [(-50, -66), (50, -66), (50, 66), (-50, 66)]
    o.fill(b, col=o.col or "red", op=0.45, smooth=False)
    o.ink(b, closed=True, smooth=False)
    o.dot((-44, -60), 3)
    o.dot((44, -60), 3)


@prim("b98_bulletin")
def b98_bulletin(cv, it):
    """Notice board with pinned sheets on two legs."""
    o = O(cv, it)
    b = [(-80, -60), (80, -60), (80, 40), (-80, 40)]
    o.fill(b, col="gold", op=0.55, smooth=False)
    o.ink(b, closed=True, smooth=False)
    for x, y, a in ((-50, -30, -4), (0, -36, 3), (44, -24, -2)):
        s = [(x - 22, y - 18), (x + 22, y - 18), (x + 22, y + 34), (x - 22, y + 34)]
        o.fill(s, col="paper", op=0.95, smooth=False)
        o.ink(s, closed=True, smooth=False, k=0.5)
        for k in range(3):
            o.ink([(x - 14, y - 4 + k * 10), (x + 14 - 8 * (k == 2), y - 4 + k * 10)], 0.3)
        o.dot((x, y - 14), 3, col="red")
    o.ink([(-60, 40), (-60, 100)], 1.0)
    o.ink([(60, 40), (60, 100)], 1.0)


@prim("b98_planet_axis")
def b98_planet_axis(cv, it):
    """Globe tilted by `tilt` with a long axis line and spin arrow."""
    o = O(cv, it)
    t = it.get("tilt", 23)
    _sub(cv, o, "globe", (0, 0), scale=1.0)
    a = unit(t - 90)
    o.ink([add((0, 0), a, -80), add((0, 0), a, 80)], 0.9, col="red")
    o.ink(C((0, 0), 64, 200, 330, 12, 14), 0.6)


@prim("b98_wireless")
def b98_wireless(cv, it):
    """Wi-Fi style arcs radiating up from a router."""
    o = O(cv, it)
    b = [(-36, 20), (36, 20), (36, 40), (-36, 40)]
    o.fill(b, col="ink", op=0.3, smooth=False)
    o.ink(b, closed=True, smooth=False)
    for x in (-24, 24):
        o.ink([(x, 20), (x, -4)], 0.7)
    for r in (20, 38, 56):
        o.ink(C((0, 0), r, 220, 320, 10), 0.8, col="red")


@prim("b98_frog")
def b98_frog(cv, it):
    o = O(cv, it)
    b = [(-40, 20), (-36, -6), (-14, -20), (14, -20), (36, -6), (40, 20), (20, 28), (-20, 28)]
    o.fill(b, col=o.col or "red", op=0.7)
    o.ink(b, closed=True)
    for x in (-16, 16):
        ring(o, (x, -24), 9, 0.8, fill="paper", op=0.95)
        o.dot((x, -24), 3.5)
    o.ink(C((0, -2), 14, 30, 150, 8), 0.5)
    for sg in (-1, 1):
        o.ink([(sg * 36, 14), (sg * 56, 30), (sg * 46, 36)], 0.9)
    for p in ((-14, 8), (10, 14), (22, -2)):
        o.dot(p, 4, col="ink")


@prim("b98_cake")
def b98_cake(cv, it):
    """Slice of cake on a plate."""
    o = O(cv, it)
    o.ink(C((0, 30), 56, 0, 180, 14, 10), 0.8)
    o.ink([(-56, 30), (56, 30)], 0.8)
    side = [(-40, 20), (40, 6), (40, -20), (-40, -6)]
    o.fill(side, col="gold", op=0.6, smooth=False)
    o.fill([(-40, -6), (40, -20), (40, -26), (-40, -12)], col="red", op=0.7, smooth=False)
    top = [(-40, -6), (40, -20), (10, -40)]
    o.fill(top, col="paper", op=0.95, smooth=False)
    o.ink(side, closed=True, smooth=False)
    o.ink(top + [(-40, -6)], smooth=False)
    ring(o, (14, -36), 7, 0.6, fill="red", op=0.9)


@prim("b98_liqbottle")
def b98_liqbottle(cv, it):
    """Plain glass bottle (no label symbol)."""
    o = O(cv, it)
    b = [(-8, -54), (-8, -30), (-22, -16), (-22, 50), (22, 50), (22, -16), (8, -30), (8, -54)]
    lv = it.get("level", 0.6)
    y = 50 - 66 * lv
    o.fill([(-22, y), (22, y), (22, 50), (-22, 50)], col=o.col or "gold", op=0.6, smooth=False)
    o.fill(b, col="sky", op=0.15, smooth=False)
    o.ink(b, smooth=False)
    o.fill([(-10, -62), (10, -62), (10, -54), (-10, -54)], col="ink", op=0.6, smooth=False)
    o.ink([(-12, -4), (-12, 30)], 0.4, col="paper")


@prim("b98_pylon")
def b98_pylon(cv, it):
    """Lattice power pylon."""
    o = O(cv, it)
    o.ink([(-40, 100), (-8, -80), (0, -100), (8, -80), (40, 100)], 1.0, smooth=False)
    for y, w in ((-60, 50), (-20, 40)):
        o.ink([(-w, y), (w, y)], 1.0, smooth=False)
    for y0, y1 in ((-60, -20), (-20, 30), (30, 100)):
        x0, x1 = 8 + (y0 + 80) * 0.18, 8 + (y1 + 80) * 0.18
        o.ink([(-x0, y0), (x1, y1)], 0.5, smooth=False)
        o.ink([(x0, y0), (-x1, y1)], 0.5, smooth=False)


@prim("b98_shield")
def b98_shield(cv, it):
    """Plain round-bottomed shield with a boss (no cross)."""
    o = O(cv, it)
    b = [(-40, -50), (40, -50), (42, 0), (24, 36), (0, 54), (-24, 36), (-42, 0)]
    o.fill(b, col=o.col or "red", op=0.55)
    o.ink(b, closed=True)
    o.ink([(-30, -38), (30, -38), (32, 0), (18, 28), (0, 42), (-18, 28), (-32, 0), (-30, -38)], 0.4)
    ring(o, (0, -4), 10, 0.7, fill="gold", op=0.9)
