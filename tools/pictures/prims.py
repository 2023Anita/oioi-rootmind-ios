"""Primitive library: reusable hand-drawn pieces composed by scene specs.

Every primitive is `fn(cv, it)` where `it` is the spec dict of that item.
Coordinates are on the 600x600 authoring canvas, y grows downward, angles in
degrees (0 = pointing right, 90 = pointing down).
See SPEC.md for every primitive's parameters.
"""
from __future__ import annotations

import math

import numpy as np

from ink import arc_pts, catmull, dot, fill_ink, lerp, resample, rot

REG = {}


def prim(name):
    def deco(fn):
        REG[name] = fn
        return fn
    return deco


def P(v):
    return (float(v[0]), float(v[1]))


def tf(pts, at=(0, 0), s=1.0, ang=0.0, flip=False):
    """Transform local points: optional horizontal flip, scale, rotate, translate."""
    out = []
    for x, y in pts:
        if flip:
            x = -x
        x, y = rot((x * s, y * s), ang)
        out.append((x + at[0], y + at[1]))
    return out


def unit(a):
    a = math.radians(a)
    return (math.cos(a), math.sin(a))


def add(p, q, k=1.0):
    return (p[0] + q[0] * k, p[1] + q[1] * k)


def W(it, default):
    return it.get("w", default) * it.get("scale", it.get("s", 1)) ** 0.5


# ======================================================================= basics
@prim("line")
def line(cv, it):
    cv.stroke([P(q) for q in it["pts"]], w=it.get("w", 4.5), col=it.get("col", "ink"),
              smooth=it.get("smooth", True), wobble=it.get("wobble", 1.0))


@prim("dashes")
def dashes(cv, it):
    pts = [P(q) for q in it["pts"]]
    cv.dashes(pts, dash=it.get("dash", 9), gap=it.get("gap", 8), w=it.get("w", 3.0), col=it.get("col", "ink"))
    if it.get("head"):
        sm = catmull(pts, 12) if len(pts) > 2 else pts
        a, b = sm[max(0, len(sm) - 4) if len(sm) > 2 else 0], sm[-1]
        arrowhead(cv, b, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), it["head"], it.get("w", 3.0) * 1.2,
                  it.get("head_col", it.get("col", "ink")))


@prim("wash")
def wash(cv, it):
    cv.wash([P(q) for q in it["pts"]], col=it.get("col", "gold"), opacity=it.get("opacity", 0.5))


def arrowhead(cv, tip, ang, size=16, w=4.0, col="ink", spread=28):
    for sgn in (-1, 1):
        a = ang + 180 + sgn * spread
        end = add(tip, unit(a), size)
        mid = lerp(tip, end, 0.5)
        mid = add(mid, unit(a + 90 * sgn), size * 0.05)
        cv.stroke([end, mid, tip], w=w, col=col, overshoot=1.0, taper=(0.4, 0.7))


@prim("arrow")
def arrow(cv, it):
    """Line arrow along a smooth path; head at the last point."""
    pts = [P(q) for q in it["pts"]]
    w = it.get("w", 4.5)
    col = it.get("col", "red")
    cv.stroke(pts, w=w, col=col, overshoot=0.5)
    sm = catmull(pts, 12) if len(pts) > 2 else pts
    a, b = sm[-4] if len(sm) > 4 else sm[0], sm[-1]
    ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    arrowhead(cv, b, ang, it.get("head", 18), w, col)


@prim("bold_arrow")
def bold_arrow(cv, it):
    """Ribbon arrow (outlined band + wash) along a path, e.g. a U-turn."""
    pts = [P(q) for q in it["pts"]]
    half = it.get("width", 26) / 2
    head = it.get("head", 30)
    col = it.get("col", "red")
    p = resample(catmull(pts, 16), 2.0)
    # stop the band short of the tip so the head fits
    seg = np.hypot(*np.diff(p, axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)])
    cut = np.searchsorted(s, s[-1] - head * 0.9)
    body = p[:cut]
    d = np.gradient(body, axis=0)
    d /= np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-9
    nor = np.stack([-d[:, 1], d[:, 0]], 1)
    L = body + nor * half
    R = body - nor * half
    tip = tuple(p[-1])
    base = body[-1]
    hn = nor[-1]
    hl = tuple(base + hn * half * 2.0)
    hr = tuple(base - hn * half * 2.0)
    outline = [tuple(q) for q in L[::6]] + [tuple(L[-1]), hl, tip, hr, tuple(R[-1])] + [tuple(q) for q in R[::-6]]
    cv.wash(outline, col=col, opacity=it.get("opacity", 0.55), smooth=False, jitter=1.2)
    w = it.get("w", 4.2)
    ink = it.get("ink", "ink")
    cv.stroke([tuple(q) for q in L[::5]] + [tuple(L[-1])], w=w, col=ink)
    cv.stroke([tuple(q) for q in R[::5]] + [tuple(R[-1])], w=w, col=ink)
    cv.stroke([tuple(L[-1]), hl, tip], w=w, col=ink, smooth=False, overshoot=2)
    cv.stroke([tip, hr, tuple(R[-1])], w=w, col=ink, smooth=False, overshoot=2)
    cv.stroke([tuple(L[0]), tuple(R[0])], w=w * 0.9, col=ink, overshoot=1.5)


@prim("motion")
def motion(cv, it):
    """Speed lines trailing behind `at`, pointing away along `ang`."""
    at, ang = P(it["at"]), it.get("ang", 180)
    n, length, gap = it.get("n", 3), it.get("len", 40), it.get("gap", 13)
    col = it.get("col", "ink")
    for i in range(n):
        off = (i - (n - 1) / 2) * gap
        st = add(add(at, unit(ang + 90), off), unit(ang), abs(off) * 0.25 + cv.rng.uniform(0, 6))
        ln = length * (1 - abs(off) / (gap * n) * 0.8) * cv.rng.uniform(0.8, 1.1)
        cv.stroke([st, add(st, unit(ang), ln)], w=it.get("w", 3.4), col=col, taper=(0.9, 0.15), overshoot=0)


@prim("effort")
def effort(cv, it):
    """Small radiating strain/emphasis ticks around a point."""
    at = P(it["at"])
    r = it.get("r", 30)
    for a in it.get("angles", [-60, -30, 0]):
        a0 = add(at, unit(a), r)
        cv.stroke([a0, add(a0, unit(a), it.get("len", 12))], w=it.get("w", 3.0), col=it.get("col", "ink"), overshoot=0, taper=(0.8, 0.3))


@prim("ground")
def ground(cv, it):
    y = it["y"]
    x0, x1 = it.get("x", [60, 540])
    shadow = it.get("shadows", [])
    for sx, sw in shadow:
        cv.wash(arc_pts((sx, y + 3), sw, 0, 350, 20, ry=6)[:-1], col="ink", opacity=0.13, jitter=0.8)
    # broken, slightly varied ground line
    xs = np.linspace(x0, x1, it.get("pieces", 3) + 1)
    for a, b in zip(xs[:-1], xs[1:]):
        g = cv.rng.uniform(4, 12)
        cv.stroke([(a + g, y + cv.rng.uniform(-1.5, 1.5)), ((a + b) / 2, y + cv.rng.uniform(-1.5, 1.5)), (b - g, y)],
                  w=it.get("w", 3.4), col="ink", taper=(0.5, 0.2), overshoot=0)


# ======================================================================= person
def ik(root, target, a, b, bend):
    dx, dy = target[0] - root[0], target[1] - root[1]
    d = math.hypot(dx, dy)
    d = max(abs(a - b) + 1, min(d, a + b - 0.5))
    base = math.atan2(dy, dx)
    cA = (a * a + d * d - b * b) / (2 * a * d)
    A = math.acos(max(-1, min(1, cA)))
    ang = base + bend * A
    joint = (root[0] + a * math.cos(ang), root[1] + a * math.sin(ang))
    end = (root[0] + d * math.cos(base), root[1] + d * math.sin(base))
    return joint, end


def limb(cv, root, joint, end, w):
    pts = [root, lerp(root, joint, 0.82), lerp(joint, lerp(root, end, 0.5), 0.08), lerp(joint, end, 0.18), end]
    cv.stroke(pts, w=w, taper=(0.6, 0.45), overshoot=1.0, wobble=0.8)


def head_circle(cv, c, r, w, wash=None):
    a0 = cv.rng.uniform(-120, -60)
    pts = []
    for i in range(41):
        t = i / 40
        a = a0 + 372 * t
        rr = r * (0.985 + 0.05 * t)
        pts.append((c[0] + rr * math.cos(math.radians(a)), c[1] + rr * 0.98 * math.sin(math.radians(a))))
    if wash:
        cv.wash(arc_pts(c, r * 0.96, 0, 340, 18)[:-1], col=wash, opacity=0.35, jitter=1.0)
    cv.stroke(pts, w=w, smooth=False, overshoot=0, taper=(0.5, 0.25), wobble=0.6)


@prim("person")
def person(cv, it):
    """Stick person with an expressive, IK-driven pose.

    hip [x,y]; lean deg (+ = top leans right); curve (spine bow, units);
    face right|left|front|back; look deg (head tilt); scale;
    hands {l:[x,y], r:[x,y]}  feet {l:[x,y], r:[x,y]}  (absolute targets);
    bend {l_arm, r_arm, l_leg, r_leg} = +1/-1 joint direction;
    mood: calm|strain|happy (tiny face detail); scarf: colour name or false.
    """
    s = it.get("scale", 1.0)
    hip = P(it["hip"])
    lean = it.get("lean", 0)
    face = it.get("face", "right")
    fdir = -1 if face == "left" else 1
    w = it.get("w", 5.6) * s ** 0.5
    torso, head_r = 92 * s, 22 * s
    ua, fa, th, sh = 46 * s, 44 * s, 58 * s, 56 * s
    up = unit(lean - 90)
    neck = add(hip, up, torso)
    shoulder = add(neck, up, -12 * s)
    head_c = add(neck, unit(lean - 90 + it.get("look", 0)), head_r + 7 * s)
    hands = it.get("hands", {})
    feet = it.get("feet", {})
    bend = {"l_arm": -fdir, "r_arm": -fdir, "l_leg": fdir, "r_leg": fdir}
    bend.update(it.get("bend", {}))
    anchors = {}
    # legs (back leg first, thinner)
    for i, side in enumerate(("l", "r")):
        default = add(hip, (fdir * (-16 if side == "l" else 16), th + sh - 2))
        tgt = P(feet[side]) if side in feet else default
        knee, ankle = ik(hip, tgt, th, sh, -bend[side + "_leg"])
        anchors[f"foot_{side}"] = ankle
        limb(cv, hip, knee, ankle, w * (0.92 if i == 0 else 1))
        toe = add(ankle, (fdir * 13 * s, -1.5 * s))
        cv.stroke([add(ankle, (-fdir * 2 * s, 0)), toe], w=w * 0.95, overshoot=0.5, taper=(0.7, 0.5))
    # torso with a slight bow
    mid = lerp(hip, neck, 0.5)
    mid = add(mid, unit(lean), it.get("curve", 4) * s * fdir)
    cv.stroke([hip, mid, neck], w=w * 1.08, taper=(0.55, 0.6), overshoot=1.5)
    # arms
    for i, side in enumerate(("l", "r")):
        default = add(shoulder, (fdir * (-10 if side == "l" else 12), ua + fa - 6))
        tgt = P(hands[side]) if side in hands else default
        elbow, wrist = ik(shoulder, tgt, ua, fa, bend[side + "_arm"])
        limb(cv, shoulder, elbow, wrist, w * (0.9 if i == 0 else 1))
        anchors[f"hand_{side}"] = wrist
    # scarf
    if it.get("scarf"):
        sc = it["scarf"]
        a = add(neck, unit(lean + 180), 7 * s)
        b = add(neck, unit(lean), 7 * s)
        tail = add(add(neck, unit(lean + 180 * (fdir > 0)), 26 * s), unit(lean + 90), 14 * s)
        cv.stroke([a, add(lerp(a, b, 0.5), unit(lean + 90), 3 * s), b], w=w * 1.4, col=sc, overshoot=0)
        cv.stroke([lerp(a, b, 0.5 if fdir < 0 else 0.3), tail], w=w * 1.1, col=sc, taper=(0.8, 0.3))
    # dress (skirt) drawn over the hip
    if it.get("dress"):
        waist = add(hip, up, 26 * s)
        hl, hr_ = add(hip, (-30 * s, 46 * s)), add(hip, (30 * s, 46 * s))
        cv.wash([add(waist, (-8 * s, 0)), add(waist, (8 * s, 0)), hr_, hl], col=it["dress"], opacity=0.5, smooth=False, jitter=0.8)
        cv.stroke([add(waist, (-7 * s, 0)), hl, hr_, add(waist, (7 * s, 0))], w=w * 0.8, smooth=False, overshoot=1)
    # hair behind the head
    hair = it.get("hair")
    if hair == "long":
        for k in (-1, 0, 1):
            st = add(head_c, (-fdir * head_r * (0.55 + 0.15 * k), -head_r * 0.6))
            cv.stroke([st, add(st, (-fdir * head_r * 0.55, head_r * 0.9)), add(st, (-fdir * head_r * 0.5, head_r * 1.9))], w=w * 0.55, taper=(0.5, 0.2), overshoot=0)
    elif hair == "bun":
        bc = add(head_c, (-fdir * head_r * 0.85, -head_r * 0.75)) if face != "front" else add(head_c, (0, -head_r * 1.15))
        cv.wash(arc_pts(bc, head_r * 0.42, 0, 340, 12)[:-1], col="ink", opacity=0.45, jitter=0.6)
        cv.stroke(arc_pts(bc, head_r * 0.42, 0, 370, 16), w=w * 0.6, overshoot=0)
    # head
    head_circle(cv, head_c, head_r, w * 0.95, it.get("head_wash"))
    if it.get("beard"):
        cv.wash(arc_pts(add(head_c, (fdir * head_r * 0.15, head_r * 0.1)), head_r * 0.92, 20, 160, 10), col="ink", opacity=0.35, jitter=0.6)
    if it.get("hat"):
        hb = add(head_c, (0, -head_r * 0.7))
        cv.wash([add(hb, (-head_r * 0.85, 0)), add(hb, (-head_r * 0.6, -head_r * 0.75)), add(hb, (head_r * 0.6, -head_r * 0.75)), add(hb, (head_r * 0.85, 0))], col=it["hat"], opacity=0.6, smooth=False)
        cv.stroke([add(hb, (-head_r * 1.2, 0)), add(hb, (head_r * 1.2, 0))], w=w * 0.8, overshoot=1)
        cv.stroke([add(hb, (-head_r * 0.85, 0)), add(hb, (-head_r * 0.6, -head_r * 0.75)), add(hb, (head_r * 0.6, -head_r * 0.75)), add(hb, (head_r * 0.85, 0))], w=w * 0.8, smooth=False, overshoot=0)
    mood = it.get("mood", "calm")
    if face in ("left", "right"):
        e = add(head_c, (fdir * head_r * 0.42, -head_r * 0.12))
        if mood == "sleep":
            cv.stroke(arc_pts(e, 4 * s, 10, 170, 6), w=2.3 * s, overshoot=0)
        else:
            dot(cv, e, 2.6 * s)
        mo = add(head_c, (fdir * head_r * 0.5, head_r * 0.42))
        if mood == "strain":
            cv.stroke([add(e, (-fdir * 6 * s, -7 * s)), add(e, (fdir * 3 * s, -5 * s))], w=2.4 * s, overshoot=0)
            cv.stroke([add(head_c, (fdir * head_r * 0.3, head_r * 0.45)), add(head_c, (fdir * head_r * 0.7, head_r * 0.42))], w=2.4 * s, overshoot=0)
        elif mood == "happy":
            cv.stroke(arc_pts(add(head_c, (fdir * head_r * 0.45, head_r * 0.28)), head_r * 0.28, 20, 120, 6), w=2.3 * s, overshoot=0)
        elif mood == "think":
            cv.stroke([add(head_c, (fdir * head_r * 0.35, head_r * 0.46)), add(head_c, (fdir * head_r * 0.68, head_r * 0.42))], w=2.2 * s, overshoot=0)
        elif mood == "sad":
            cv.stroke(arc_pts(add(mo, (0, head_r * 0.22)), head_r * 0.24, 200, 330, 6), w=2.2 * s, overshoot=0)
            cv.wash([add(e, (0, 6 * s)), add(e, (-3 * s, 13 * s)), add(e, (0, 16 * s)), add(e, (3 * s, 13 * s))], col="sky", opacity=0.8, jitter=0.3, offset=(0, 0))
        elif mood == "angry":
            cv.stroke([add(e, (-fdir * 7 * s, -9 * s)), add(e, (fdir * 4 * s, -4 * s))], w=2.6 * s, overshoot=0)
            cv.stroke([add(mo, (-fdir * 5 * s, 0)), add(mo, (fdir * 5 * s, 1 * s))], w=2.4 * s, overshoot=0)
        elif mood in ("shout", "surprise"):
            rr = head_r * (0.2 if mood == "shout" else 0.12)
            cv.wash(arc_pts(add(mo, (fdir * 2 * s, 0)), rr, 0, 340, 10)[:-1], col="red", opacity=0.75, jitter=0.3, offset=(0, 0))
            cv.stroke(arc_pts(add(mo, (fdir * 2 * s, 0)), rr, 0, 370, 12), w=2.0 * s, overshoot=0)
    elif face == "front":
        for dx in (-0.36, 0.36):
            ec = add(head_c, (dx * head_r, -0.1 * head_r))
            if mood == "sleep":
                cv.stroke(arc_pts(ec, 3.6 * s, 10, 170, 6), w=2.2 * s, overshoot=0)
            else:
                dot(cv, ec, 2.5 * s)
        if mood == "happy":
            cv.stroke(arc_pts(add(head_c, (0, head_r * 0.2)), head_r * 0.32, 30, 150, 6), w=2.3 * s, overshoot=0)
        elif mood == "sad":
            cv.stroke(arc_pts(add(head_c, (0, head_r * 0.62)), head_r * 0.26, 210, 330, 6), w=2.2 * s, overshoot=0)
            for dx in (-0.36, 0.36):
                ec = add(head_c, (dx * head_r, 0.12 * head_r))
                cv.wash([ec, add(ec, (-3 * s, 7 * s)), add(ec, (0, 10 * s)), add(ec, (3 * s, 7 * s))], col="sky", opacity=0.8, jitter=0.3, offset=(0, 0))
        elif mood in ("shout", "surprise"):
            rr = head_r * (0.22 if mood == "shout" else 0.13)
            mc = add(head_c, (0, head_r * 0.42))
            cv.wash(arc_pts(mc, rr, 0, 340, 10)[:-1], col="red", opacity=0.75, jitter=0.3, offset=(0, 0))
            cv.stroke(arc_pts(mc, rr, 0, 370, 12), w=2.0 * s, overshoot=0)
        elif mood == "angry":
            for sg in (-1, 1):
                cv.stroke([add(head_c, (sg * head_r * 0.6, -head_r * 0.42)), add(head_c, (sg * head_r * 0.15, -head_r * 0.25))], w=2.4 * s, overshoot=0)
            cv.stroke([add(head_c, (-head_r * 0.25, head_r * 0.45)), add(head_c, (head_r * 0.25, head_r * 0.45))], w=2.3 * s, overshoot=0)
        elif mood in ("think", "calm"):
            pass
    anchors.update(head=head_c, neck=neck, shoulder=shoulder, hip=hip)
    name = it.get("name", "p")
    for k, v in anchors.items():
        cv.anchors[f"{name}.{k}"] = v


# ======================================================================= body parts
@prim("eye")
def eye(cv, it):
    """Big almond eye. at, size (half-width), look [dx,dy] -1..1, lashes, iris colour; closed: true."""
    c = P(it["at"])
    r = it.get("size", 70)
    ang = it.get("ang", 0)
    h = r * 0.52
    if it.get("closed"):
        w = it.get("w", 5.2)
        cv.stroke(tf([(-r, 0), (-r * 0.5, h * 0.55), (0, h * 0.7), (r * 0.5, h * 0.52), (r, 0)], c, 1, ang), w=w * 1.1, taper=(0.4, 0.5))
        for t in (0.2, 0.4, 0.6, 0.8):
            x = -r + 2 * r * t
            b = tf([(x, h * (0.7 - 2.2 * (t - 0.5) ** 2) * 0.95)], c, 1, ang)[0]
            cv.stroke([b, add(b, unit(ang + 90 + (t - 0.5) * 60), r * 0.18)], w=w * 0.5, taper=(0.9, 0.2), overshoot=0)
        return
    look = it.get("look", [0.25, 0])
    w = it.get("w", 5.2)
    up = tf([(-r, 0), (-r * 0.5, -h * 0.95), (0, -h * 1.12), (r * 0.5, -h * 0.9), (r * 1.02, 0.02 * r)], c, 1, ang)
    lo = tf([(-r * 0.98, 0.03 * r), (-r * 0.45, h * 0.78), (0, h * 0.92), (r * 0.5, h * 0.72), (r, 0)], c, 1, ang)
    ic = add(c, (look[0] * r * 0.32, look[1] * h * 0.3))
    ir = h * 0.78
    cv.wash(arc_pts(ic, ir, 0, 340, 18)[:-1], col=it.get("iris", "gold"), opacity=0.75, jitter=1.0)
    # iris ring, clipped visually by lids: draw only the arc parts inside the eye
    cv.stroke(arc_pts(ic, ir, 210, 515, 30), w=w * 0.62, overshoot=0, wobble=0.5)
    dot(cv, ic, ir * 0.42)
    # highlight: paper-coloured dab on the pupil
    fill_ink(cv, arc_pts(add(ic, (-ir * 0.18, -ir * 0.2)), ir * 0.13, 0, 330, 8)[:-1], col="paper")
    # lids over the iris: paint paper outside the almond to hide iris overflow
    cv.stroke(up, w=w * 1.15, taper=(0.4, 0.5), overshoot=4)
    cv.stroke(lo, w=w * 0.8, taper=(0.3, 0.5), overshoot=2)
    # crease and lashes
    cv.stroke(tf([(-r * 0.62, -h * 1.15), (0, -h * 1.5), (r * 0.6, -h * 1.12)], c, 1, ang), w=w * 0.4, taper=(0.15, 0.15), ghost=False)
    for i, t in enumerate(it.get("lashes", [0.25, 0.45, 0.65, 0.82])):
        x = -r + 2 * r * t
        base = tf([(x, -h * (1.12 - 2.4 * (t - 0.5) ** 2) * 0.98)], c, 1, ang)[0]
        a = ang - 90 + (t - 0.5) * 70
        cv.stroke([base, add(base, unit(a), r * 0.2)], w=w * 0.55, taper=(0.9, 0.2), overshoot=0)


@prim("sight")
def sight(cv, it):
    """Gaze: a soft cone of washed light from `from` towards `to` + dashed edges."""
    a, b = P(it["from"]), P(it["to"])
    spread = it.get("spread", 60)
    ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    l = add(b, unit(ang - 90), spread / 2)
    r = add(b, unit(ang + 90), spread / 2)
    a1 = add(a, unit(ang - 90), it.get("start", 6))
    a2 = add(a, unit(ang + 90), it.get("start", 6))
    cv.wash([a1, l, r, a2], col=it.get("col", "gold"), opacity=it.get("opacity", 0.32), smooth=False, jitter=1.5)
    if it.get("edges", True):
        cv.dashes([a1, l], w=2.8, col=it.get("edge_col", "ink"))
        cv.dashes([a2, r], w=2.8, col=it.get("edge_col", "ink"))
    for k in it.get("rays", []):
        p = lerp(l, r, k)
        cv.dashes([lerp(a, p, 0.08), lerp(a, p, 0.95)], w=2.6, col=it.get("ray_col", "red"))


_HAND_FINGERS = [  # (base x, base y, angle, length, width) in local units, palm centre at 0,0, fingers up
    (-23, -40, -99, 58, 17),
    (-5, -45, -91, 66, 17),
    (13, -43, -83, 61, 16),
    (29, -36, -73, 46, 14),
]


@prim("hand")
def hand(cv, it):
    """Open hand, palm towards viewer, fingers up in local frame.

    at (palm centre), scale, ang (rotation; 0 = fingers up), flip (left hand),
    spread (extra finger fan, degrees), curl 0..1 (fingers shorten), sleeve.
    """
    at, s, ang, flip = P(it["at"]), it.get("scale", 1.0), it.get("ang", 0), it.get("flip", False)
    spread = it.get("spread", 0)
    curl = it.get("curl", 0)
    w = it.get("w", 4.4) * s ** 0.4
    T = lambda pts: tf(pts, at, s, ang, flip)
    palm = [(-31, 62), (-37, 10), (-34, -36), (-26, -44), (36, -40), (40, -20), (37, 30), (30, 62)]
    thumb_w = [(-37, 8), (-50, -6), (-62, -24), (-60, -34), (-50, -32), (-36, -18)]
    fingers_w = []
    for i, (bx, by, a, ln, fw) in enumerate(_HAND_FINGERS):
        a = a + (i - 1.5) * spread
        ln = ln * (1 - 0.45 * curl)
        d, nrm = unit(a), unit(a + 90)
        tipc = add((bx, by), d, ln - fw / 2)
        fingers_w.append(T([add((bx, by), nrm, -fw / 2)] + [add(tipc, unit(a - 90 + k * 45), fw / 2) for k in range(5)] + [add((bx, by), nrm, fw / 2)]))
    cv.wash(T(palm), col=it.get("skin", "gold"), opacity=0.26, jitter=0.8, extra=[T(thumb_w)] + fingers_w, offset=(1.5, 1.0))
    # palm sides
    cv.stroke(T([(-30, 64), (-33, 30), (-37, 8)]), w=w, overshoot=1)
    cv.stroke(T([(39, -28), (40, 10), (36, 40), (30, 66)]), w=w, overshoot=1)
    # thumb
    tb = [(-37, 8), (-50, -6), (-62, -24), (-60, -34), (-50, -32), (-40, -20), (-31, -15)]
    cv.stroke(T(tb), w=w, overshoot=0.5)
    # fingers
    for i, (bx, by, a, ln, fw) in enumerate(_HAND_FINGERS):
        a = a + (i - 1.5) * spread
        ln = ln * (1 - 0.45 * curl)
        d = unit(a)
        nrm = unit(a + 90)
        bl = add((bx, by), nrm, -fw / 2)
        br = add((bx, by), nrm, fw / 2)
        tipc = add((bx, by), d, ln - fw / 2)
        arc = [add(tipc, unit(a - 90 + k * 30), fw / 2) for k in range(7)]
        pts = [bl, add(bl, d, (ln - fw / 2) * 0.55)] + arc + [add(br, d, (ln - fw / 2) * 0.55), br]
        if i == 0:
            pts = [(-31, -15)] + pts
        cv.stroke(T(pts), w=w * (0.95 if i else 1), overshoot=0.5, wobble=0.6)
        # knuckle crease
        k = add((bx, by), d, ln * 0.45)
        cv.stroke(T([add(k, nrm, -fw * 0.18), add(k, nrm, fw * 0.22)]), w=w * 0.45, overshoot=0, taper=(0.4, 0.4))
    # palm line
    cv.stroke(T([(-30, -6), (-6, 4), (22, -2)]), w=w * 0.45, taper=(0.2, 0.2))
    if it.get("sleeve", True):
        cv.stroke(T([(-44, 66), (-4, 72), (44, 64)]), w=w * 1.05)
        cv.stroke(T([(-48, 66), (-52, 112)]), w=w)
        cv.stroke(T([(48, 64), (52, 110)]), w=w)
        cv.wash(T([(-46, 68), (46, 66), (50, 108), (-50, 110)]), col=it.get("sleeve_col", "red"), opacity=0.42, smooth=False)


@prim("profile_head")
def profile_head(cv, it):
    """Large head in profile (facing right) with optional open mouth."""
    at, s = P(it["at"]), it.get("scale", 1.0)
    flip = it.get("flip", False)
    w = it.get("w", 5.4)
    T = lambda pts: tf(pts, at, s, it.get("ang", 0), flip)
    back = [(28, 128), (24, 102), (-8, 92), (-48, 74), (-74, 34), (-82, -14), (-66, -62), (-30, -92), (14, -98), (50, -80), (70, -50)]
    front = [(70, -50), (75, -24), (76, -4), (90, 14), (92, 20), (78, 25)]
    upper_lip = [(78, 25), (83, 33), (80, 38)]
    mouth_in = [(80, 38), (68, 44), (82, 52)]   # open mouth notch
    chin = [(82, 52), (82, 62), (72, 78), (54, 88), (44, 96), (44, 128)]
    cv.wash(T([(-74, 34), (-82, -14), (-66, -62), (-30, -92), (14, -98), (50, -80), (74, -30), (90, 16), (80, 36), (80, 60), (60, 86), (20, 92), (-40, 76)]),
            col=it.get("skin", "gold"), opacity=0.2, jitter=1.2)
    cv.stroke(T(back), w=w, overshoot=2)
    cv.stroke(T(front + upper_lip), w=w, overshoot=1)
    cv.stroke(T(mouth_in), w=w * 0.9, smooth=False, overshoot=0.5)
    cv.wash(T([(80, 38), (70, 44), (82, 51), (84, 44)]), col="red", opacity=0.8, smooth=False, jitter=0.5, offset=(0, 0))
    cv.stroke(T(chin), w=w, overshoot=2)
    # eye, brow, ear
    e = T([(46, -26)])[0]
    cv.stroke(T([(36, -30), (46, -33), (55, -28)]), w=w * 0.6, overshoot=0)
    dot(cv, e, 3.4 * s)
    cv.stroke(T([(30, -46), (46, -50), (60, -44)]), w=w * 0.7, taper=(0.3, 0.3))
    cv.stroke(T([(-22, -8), (-34, -18), (-40, 2), (-32, 16), (-22, 10)]), w=w * 0.7, overshoot=0)
    hair = [(-80, -10), (-72, -58), (-34, -92), (16, -98), (52, -78), (66, -56), (40, -66), (12, -62), (-20, -66), (-44, -44), (-60, -12)]
    cv.wash(T(hair), col="ink", opacity=0.26, jitter=1.0)
    for k in range(5):
        a = T([(-62 + k * 22, -52 - k * 6), (-40 + k * 24, -78 - k * 3), (-10 + k * 22, -90 + k * 4)])
        cv.stroke(a, w=w * 0.35, taper=(0.3, 0.1), overshoot=0, ghost=False)


@prim("mouth")
def mouth(cv, it):
    """Front view open mouth (talking). at, size."""
    c, r = P(it["at"]), it.get("size", 50)
    w = it.get("w", 4.8)
    up = [(-r, 0), (-r * 0.5, -r * 0.42), (-r * 0.1, -r * 0.3), (0, -r * 0.36), (r * 0.1, -r * 0.3), (r * 0.5, -r * 0.42), (r, 0)]
    lo = [(-r, 0), (-r * 0.5, r * 0.6), (0, r * 0.72), (r * 0.5, r * 0.6), (r, 0)]
    cv.wash(tf(up[:-1] + lo[::-1][:-1], c), col="red", opacity=0.6, jitter=1)
    cv.stroke(tf(up, c), w=w)
    cv.stroke(tf(lo, c), w=w)
    cv.stroke(tf([(-r * 0.7, r * 0.12), (0, r * 0.2), (r * 0.7, r * 0.12)], c), w=w * 0.6)


@prim("sound")
def sound(cv, it):
    """Concentric sound/speech arcs from a source point."""
    c = P(it["at"])
    ang = it.get("ang", 0)
    span = it.get("span", 70)
    for i in range(it.get("n", 3)):
        r = it.get("r0", 24) + i * it.get("step", 22)
        cv.stroke(arc_pts(c, r, ang - span / 2, ang + span / 2, 14), w=it.get("w", 4.2) * (1 - i * 0.1),
                  col=it.get("col", "red"), taper=(0.35, 0.3), overshoot=1)


@prim("bubble")
def bubble(cv, it):
    """Speech (tail) or thought (trailing dots) bubble. No text, optional dots/icon inside."""
    c = P(it["at"])
    rx, ry = it.get("rx", 70), it.get("ry", 48)
    kind = it.get("kind", "speech")
    w = it.get("w", 4.0)
    tail = P(it.get("tail", (c[0] - rx, c[1] + ry * 1.4)))
    if kind == "thought":
        n = it.get("lobes", 9)
        pts = []
        for i in range(n):
            a0 = 360 * i / n
            a1 = 360 * (i + 1) / n
            mid = (a0 + a1) / 2
            bump = arc_pts((c[0] + rx * 0.86 * math.cos(math.radians(mid)), c[1] + ry * 0.86 * math.sin(math.radians(mid))),
                           min(rx, ry) * 0.36, mid - 80, mid + 80, 8)
            pts += bump
        if it.get("fill"):
            cv.wash(pts, col=it["fill"], opacity=0.22, smooth=False, jitter=0.8)
        cv.stroke(pts + [pts[0], pts[1]], w=w, smooth=False, overshoot=0, wobble=0.6)
        d = (tail[0] - c[0], tail[1] - c[1])
        for k, rr in ((0.62, 9), (0.86, 5.5)):
            q = (c[0] + d[0] * k, c[1] + d[1] * k)
            cv.stroke(arc_pts(q, rr, 0, 375, 14), w=w * 0.8, smooth=False, overshoot=0)
    else:
        a_tail = math.degrees(math.atan2(tail[1] - c[1], tail[0] - c[0]))
        pts = arc_pts(c, rx, a_tail + 12, a_tail + 348, 40, ry=ry)
        if it.get("fill"):
            cv.wash(pts + [tail], col=it["fill"], opacity=0.22, smooth=False, jitter=0.8)
        cv.stroke([tail] + pts + [tail], w=w, smooth=False, overshoot=1.5, wobble=0.6)
    for k, q in enumerate(it.get("dots", [])):
        dot(cv, P(q), it.get("dot_r", 5), col=it.get("dot_col", "ink"))


# ======================================================================= things
@prim("ball")
def ball(cv, it):
    c, r = P(it["at"]), it.get("r", 22)
    cv.wash(arc_pts(c, r, 0, 340, 18)[:-1], col=it.get("col", "red"), opacity=it.get("opacity", 0.75), jitter=1)
    cv.stroke([(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))) for a in np.linspace(-100, 272, 36)],
              w=it.get("w", 4.4), smooth=False, overshoot=0)
    cv.stroke(arc_pts(add(c, (-r * 1.25, r * 0.15)), r * 1.25, -38, 36, 10), w=it.get("w", 4.4) * 0.55, overshoot=0)


@prim("stone")
def stone(cv, it):
    """Irregular heavy rock: lumpy outline, flatter base, facet lines and pits."""
    c, r = P(it["at"]), it.get("r", 40)
    rng = cv.rng
    prof = [(0, 1.0), (32, 0.88), (70, 0.80), (110, 0.82), (150, 0.92), (185, 1.04), (215, 0.95),
            (245, 1.02), (282, 0.93), (320, 1.06)]
    pts = []
    for a, k in prof:
        k *= rng.uniform(0.95, 1.05)
        y = math.sin(math.radians(a))
        pts.append((c[0] + r * k * 1.2 * math.cos(math.radians(a)), c[1] + r * k * (0.62 if y > 0 else 0.95) * y))
    cv.wash(pts, col=it.get("col", "ink"), opacity=it.get("opacity", 0.36), jitter=1.2)
    cv.stroke(pts + [pts[0], pts[1]], w=it.get("w", 5.2), overshoot=0)
    cv.stroke([add(c, (-r * 0.75, -r * 0.05)), add(c, (-r * 0.25, -r * 0.45)), add(c, (r * 0.2, -r * 0.55))], w=2.8, taper=(0.3, 0.2), ghost=False)
    cv.stroke([add(c, (-r * 0.25, -r * 0.45)), add(c, (r * 0.05, r * 0.05)), add(c, (r * 0.6, r * 0.12))], w=2.4, taper=(0.3, 0.2), ghost=False)
    cv.wash([add(c, (r * 0.05, r * 0.05)), add(c, (r * 0.6, r * 0.12)), add(c, (r * 1.05, -r * 0.2)), add(c, (r * 0.2, -r * 0.55))], col="ink", opacity=0.18, smooth=False, offset=(0, 0))
    for _ in range(5):
        dot(cv, add(c, (rng.uniform(-r * 0.8, r * 0.2), rng.uniform(0.05 * r, r * 0.4))), 1.7)


@prim("box")
def box(cv, it):
    """Oblique cube / box. at = front-face top-left, size [w,h], depth, dang (depth angle).

    faces: {front: colour|null, top:..., side:...} ; tape: true draws a parcel tape stripe;
    hatch: [face, ...] adds light hatching (shade).
    """
    x, y = P(it["at"])
    bw, bh = it.get("size", [100, 100])
    dep = it.get("depth", 40)
    da = it.get("dang", -35)
    dv = unit(da)
    w = it.get("w", 4.6)
    A, B, C, D = (x, y), (x + bw, y), (x + bw, y + bh), (x, y + bh)
    A2, B2, C2 = add(A, dv, dep), add(B, dv, dep), add(C, dv, dep)
    faces = it.get("faces", {"front": "gold"})
    ops = it.get("opacity", {})
    fpts = {"front": [A, B, C, D], "top": [A, A2, B2, B], "side": [B, B2, C2, C]}
    for f, col in faces.items():
        if col:
            cv.wash(fpts[f], col=col, opacity=ops.get(f, 0.55 if f == "front" else 0.3), smooth=False, jitter=1.2)
    for f in it.get("hatch", []):
        q = fpts[f]
        for t in np.linspace(0.15, 0.85, 5):
            cv.stroke([lerp(q[0], q[1], t), lerp(q[3], q[2], t)], w=2.0, overshoot=0, taper=(0.4, 0.4), wobble=0.6)
    E = [(A, B), (B, C), (C, D), (D, A), (A, A2), (A2, B2), (B2, B), (B2, C2), (C2, C)]
    for p, q in E:
        cv.stroke([p, q], w=w, smooth=False, overshoot=3.0, wobble=0.8)
    if it.get("tape"):
        m1, m2 = lerp(A, B, 0.5), lerp(D, C, 0.5)
        cv.wash([add(m1, (-8, 0)), add(m1, (8, 0)), add(m2, (8, 0)), add(m2, (-8, 0))], col="red", opacity=0.55, smooth=False)
        t1 = lerp(A2, B2, 0.5)
        cv.wash([add(m1, (-8, 0)), add(t1, (-8, 0)), add(t1, (8, 0)), add(m1, (8, 0))], col="red", opacity=0.4, smooth=False)


@prim("blocks")
def blocks(cv, it):
    """Stack of bricks/blocks. cells: list of [col,row] on a grid at `at` (bottom-left), size [w,h]."""
    x0, y0 = P(it["at"])
    bw, bh = it.get("size", [70, 50])
    cols = it.get("cols", ["gold", None, "red"])
    for i, (cx, ry) in enumerate(it["cells"]):
        x = x0 + cx * bw
        y = y0 - (ry + 1) * bh
        box(cv, {"at": [x, y], "size": [bw - 4, bh - 4], "depth": it.get("depth", 16), "dang": -38,
                 "faces": {"front": cols[i % len(cols)], "top": None, "side": None}, "w": it.get("w", 4.2)})


@prim("rope")
def rope(cv, it):
    """Twisted rope along a path (taut or sagging)."""
    pts = [P(q) for q in it["pts"]]
    w = it.get("w", 4.0)
    p = resample(catmull(pts, 14), 1.0)
    d = np.gradient(p, axis=0)
    d /= np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-9
    nor = np.stack([-d[:, 1], d[:, 0]], 1)
    half = it.get("thick", 7) / 2
    L = p + nor * half
    R = p - nor * half
    cv.wash([tuple(q) for q in L[::8]] + [tuple(q) for q in R[::-8]], col=it.get("col", "gold"), opacity=0.5, smooth=False, jitter=0.6, offset=(0, 0))
    cv.stroke([tuple(q) for q in L[::6]] + [tuple(L[-1])], w=w * 0.7, overshoot=0, wobble=0.5)
    cv.stroke([tuple(q) for q in R[::6]] + [tuple(R[-1])], w=w * 0.7, overshoot=0, wobble=0.5)
    step = it.get("twist", 9)
    for i in range(4, len(p) - 4, step):
        a = p[i] + nor[i] * half - d[i] * 3
        b = p[i] - nor[i] * half + d[i] * 3
        cv.stroke([tuple(a), tuple(b)], w=w * 0.45, overshoot=0, taper=(0.5, 0.5), wobble=0.2)


@prim("cart")
def cart(cv, it):
    """Heavy crate on a sledge/wheels being dragged."""
    x, y = P(it["at"])
    bw, bh = it.get("size", [110, 80])
    box(cv, {"at": [x, y], "size": [bw, bh], "depth": 28, "faces": {"front": it.get("col", "gold"), "top": None, "side": None},
             "hatch": ["side"], "w": 4.6})
    for wx in (x + bw * 0.22, x + bw * 0.8):
        c = (wx, y + bh + 12)
        cv.wash(arc_pts(c, 13, 0, 340, 14)[:-1], col="ink", opacity=0.2)
        cv.stroke([(c[0] + 13 * math.cos(math.radians(a)), c[1] + 13 * math.sin(math.radians(a))) for a in np.linspace(0, 372, 30)], w=4.2, smooth=False, overshoot=0)
        dot(cv, c, 3)


@prim("paper_plane")
def paper_plane(cv, it):
    at, s, ang = P(it["at"]), it.get("scale", 1.0), it.get("ang", 0)
    T = lambda pts: tf(pts, at, s, ang)
    w = it.get("w", 4.2)
    nose, tl, tb, fold, keel = (62, 0), (-52, -30), (-44, 22), (-30, 2), (-36, 12)
    cv.wash(T([nose, tl, fold]), col=it.get("col", "gold"), opacity=0.7, smooth=False, jitter=0.8)
    cv.wash(T([nose, fold, tb]), col="ink", opacity=0.12, smooth=False, jitter=0.8)
    cv.stroke(T([nose, tl, fold, nose]), w=w, smooth=False, overshoot=2)
    cv.stroke(T([fold, tb, nose]), w=w, smooth=False, overshoot=2)
    cv.stroke(T([fold, keel, (40, 4)]), w=w * 0.6, smooth=False, overshoot=0)


@prim("star")
def star(cv, it):
    c, r = P(it["at"]), it.get("r", 26)
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = -90 + 36 * i + it.get("ang", 0)
        pts.append(add(c, unit(a), rr))
    cv.wash(pts, col=it.get("col", "gold"), opacity=0.8, smooth=False, jitter=0.8)
    cv.stroke(pts + [pts[0], pts[1]], w=it.get("w", 4.0), smooth=False, overshoot=0, wobble=0.6)
    if it.get("sparkle", True):
        for a in (-150, -30, 60):
            q = add(c, unit(a), r * 1.35)
            cv.stroke([q, add(q, unit(a), r * 0.35)], w=3, overshoot=0, taper=(0.8, 0.3))


@prim("heart")
def heart(cv, it):
    c, r = P(it["at"]), it.get("r", 30)
    pts = [(0, 0.95), (-0.55, 0.35), (-0.95, -0.15), (-0.8, -0.65), (-0.38, -0.78), (0, -0.4), (0.38, -0.78), (0.8, -0.65), (0.95, -0.15), (0.55, 0.35), (0, 0.95)]
    pts = tf(pts, c, r)
    cv.wash(pts[:-1], col=it.get("col", "red"), opacity=0.7, jitter=1)
    cv.stroke(pts[:6], w=it.get("w", 4.4), overshoot=1)
    cv.stroke(pts[5:], w=it.get("w", 4.4), overshoot=2)


@prim("scale")
def balance(cv, it):
    """Balance scale. at = pivot top, tilt deg (+ = right pan lower), arm half-length,
    left/right: objects placed in the pans ({type: stone|ball|box|heart|star, ...} with
    positions given relative to the pan centre)."""
    px, py = P(it["at"])
    arm = it.get("arm", 130)
    tilt = it.get("tilt", 8)
    h = it.get("height", 230)
    w = it.get("w", 5)
    # base & post
    cv.stroke([(px - 60, py + h), (px - 30, py + h - 14), (px + 30, py + h - 14), (px + 60, py + h)], w=w, smooth=False, overshoot=2)
    cv.stroke([(px - 66, py + h + 2), (px + 66, py + h + 2)], w=w * 1.1, overshoot=3)
    cv.stroke([(px, py + h - 14), (px, py)], w=w * 1.1)
    cv.wash([(px - 60, py + h), (px - 30, py + h - 14), (px + 30, py + h - 14), (px + 60, py + h)], col="gold", opacity=0.45, smooth=False)
    # beam
    L = add((px, py), unit(180 + tilt), arm)
    R = add((px, py), unit(tilt), arm)
    cv.stroke([L, (px, py), R], w=w * 1.15, overshoot=3)
    cv.stroke(arc_pts((px, py - 4), 9, 180, 360, 10), w=w * 0.8, overshoot=0)
    dot(cv, (px, py), 4.5)
    # pointer
    tip = add((px, py), unit(-90 + tilt), 42)
    cv.stroke([(px, py), tip], w=w * 0.7, col="red", overshoot=0)
    pans = {}
    for name, hook in (("left", L), ("right", R)):
        drop = it.get("drop", 92)
        pc = (hook[0], hook[1] + drop)
        pw = it.get("pan", 52)
        cv.stroke([hook, (pc[0] - pw, pc[1])], w=w * 0.5, overshoot=0, wobble=0.4)
        cv.stroke([hook, (pc[0] + pw, pc[1])], w=w * 0.5, overshoot=0, wobble=0.4)
        pan = arc_pts(pc, pw, 0, 180, 16, ry=pw * 0.32)
        cv.wash(pan, col="gold", opacity=0.5, smooth=False)
        pans[name] = pc
        obj = it.get(name)
        if obj:
            o = dict(obj)
            off = o.pop("off", [0, -20])
            o["at"] = [pc[0] + off[0], pc[1] + off[1]]
            REG[o["type"]](cv, o)
        cv.stroke([(pc[0] + pw + 3, pc[1])] + arc_pts(pc, pw, 0, 180, 16, ry=pw * 0.32)[1:-1] + [(pc[0] - pw - 3, pc[1])], w=w, overshoot=0.5)
        cv.stroke([(pc[0] - pw - 5, pc[1]), (pc[0] + pw + 5, pc[1])], w=w * 0.9, overshoot=1)
    cv.scale_pans = pans


@prim("door")
def door(cv, it):
    x, y = P(it["at"])
    dw, dh = it.get("size", [110, 190])
    open_ = it.get("open", 0.5)
    w = it.get("w", 4.6)
    cv.wash([(x, y), (x + dw, y), (x + dw, y + dh), (x, y + dh)], col="gold", opacity=0.45, smooth=False)
    cv.stroke([(x, y + dh), (x, y), (x + dw, y), (x + dw, y + dh)], w=w * 1.1, smooth=False, overshoot=3)
    # door leaf swung open on the left hinge (perspective trapezoid)
    ex = x + dw * (1 - open_ * 0.7)
    leaf = [(x, y), (ex, y + dh * 0.06 * open_), (ex, y + dh * (1 - 0.04 * open_)), (x, y + dh)]
    cv.wash(leaf, col=it.get("col", "red"), opacity=0.5, smooth=False)
    cv.stroke(leaf + [leaf[0]], w=w, smooth=False, overshoot=1.5)
    dot(cv, (ex - 12, y + dh * 0.52), 4)


@prim("house")
def house(cv, it):
    x, y = P(it["at"])
    s = it.get("scale", 1.0)
    T = lambda pts: tf(pts, (x, y), s)
    w = it.get("w", 4.6)
    cv.wash(T([(-60, -70), (0, -120), (60, -70)]), col="red", opacity=0.55, smooth=False)
    cv.wash(T([(-50, -70), (50, -70), (50, 0), (-50, 0)]), col="gold", opacity=0.35, smooth=False)
    cv.stroke(T([(-70, -62), (0, -122), (70, -62)]), w=w, smooth=False, overshoot=3)
    cv.stroke(T([(-50, -72), (-50, 0), (50, 0), (50, -72)]), w=w, smooth=False, overshoot=2)
    cv.stroke(T([(-14, 0), (-14, -40), (14, -40), (14, 0)]), w=w * 0.85, smooth=False, overshoot=1)
    cv.stroke(T([(24, -55), (40, -55), (40, -40), (24, -40), (24, -55)]), w=w * 0.7, smooth=False, overshoot=0)


@prim("book")
def book(cv, it):
    x, y = P(it["at"])
    s = it.get("scale", 1.0)
    T = lambda pts: tf(pts, (x, y), s, it.get("ang", 0))
    w = it.get("w", 4.4)
    lp = [(0, 0), (-30, -12), (-80, -8), (-84, 50), (-32, 46), (0, 58)]
    rp = [(0, 0), (30, -12), (80, -8), (84, 50), (32, 46), (0, 58)]
    cv.wash(T([(-88, 54), (0, 64), (88, 54), (88, 62), (0, 72), (-88, 62)]), col="red", opacity=0.55, smooth=False)
    cv.stroke(T(lp), w=w)
    cv.stroke(T(rp), w=w)
    cv.stroke(T([(0, 0), (0, 58)]), w=w * 0.8)
    for k in range(3):
        cv.stroke(T([(-70, 6 + k * 12), (-14, 10 + k * 12)]), w=2.0, overshoot=0, col="ink", taper=(0.3, 0.3))
        cv.stroke(T([(14, 10 + k * 12), (70, 6 + k * 12)]), w=2.0, overshoot=0, col="ink", taper=(0.3, 0.3))


@prim("water")
def water(cv, it):
    x0, x1 = it.get("x", [80, 520])
    y = it["y"]
    for k in range(it.get("rows", 3)):
        yy = y + k * it.get("gap", 18)
        pts = [(xx, yy + 5 * math.sin((xx + k * 23) / 18)) for xx in np.linspace(x0 + k * 20, x1 - k * 14, 26)]
        cv.stroke(pts, w=it.get("w", 3.6) * (1 - 0.12 * k), col=it.get("col", "ink"), overshoot=0)
    cv.wash([(x0, y - 6), (x1, y - 6), (x1 - 30, y + it.get("rows", 3) * it.get("gap", 18)), (x0 + 30, y + it.get("rows", 3) * it.get("gap", 18))], col="ink", opacity=0.12)


@prim("path")
def path(cv, it):
    """Road receding to a vanishing point. near [xl, xr, y], far [x, y]."""
    xl, xr, y = it.get("near", [160, 440, 560])
    fx, fy = it.get("far", [300, 240])
    cv.wash([(xl, y), (fx - 6, fy), (fx + 6, fy), (xr, y)], col="gold", opacity=0.35, smooth=False)
    cv.stroke([(xl, y), lerp((xl, y), (fx - 6, fy), 0.5), (fx - 6, fy)], w=4.4)
    cv.stroke([(xr, y), lerp((xr, y), (fx + 6, fy), 0.5), (fx + 6, fy)], w=4.4)
    if it.get("center", True):
        cv.dashes([((xl + xr) / 2, y - 8), (fx, fy + 10)], w=3.4, col="red")


@prim("cone")
def cone(cv, it):
    sight(cv, it)


import prims_obj  # noqa: E402,F401  (registers the object library)
