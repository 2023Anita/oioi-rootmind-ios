"""Hand-drawn ink + watercolour engine for RootMind 画面记忆 pictures.

Everything is drawn by code (no AI image generation). A picture is authored on a
600x600 "unit" canvas, rendered at 4x (2400 px) with cairo, then downsampled.

Look:
  * ink strokes: catmull-rom smoothed paths, low-frequency wobble, pen-pressure
    width (taper in / taper out + slow pressure noise), round ends, slight
    overshoot past the authored end points;
  * washes: flat watercolour fills with a jittered edge, a small offset from the
    ink line (mis-registration), soft bleed, darker pooled edge and granulation;
  * warm paper with low-frequency mottling and a fine grain.
"""
from __future__ import annotations

import math
import random

import cairocffi as cairo  # pip install cairocffi (needs system libcairo)
import numpy as np
from PIL import Image, ImageFilter

# ---------------------------------------------------------------- palette
INK = (30, 46, 82)
RED = (232, 90, 60)
GOLD = (214, 170, 70)
PAPER = (250, 245, 235)
SAGE = (118, 150, 104)   # muted leaf green (plants only, used sparingly)
SKY = (112, 150, 192)    # muted water blue (water/sky only, used sparingly)
COLORS = {"ink": INK, "red": RED, "vermilion": RED, "gold": GOLD, "paper": PAPER, "sage": SAGE, "sky": SKY}

UNIT = 600          # authoring canvas
SS = 4              # supersampling factor
PX = UNIT * SS      # render size


def color(c):
    if isinstance(c, str):
        return COLORS[c]
    return tuple(c)


# ---------------------------------------------------------------- geometry helpers
def catmull(pts, samples=10, closed=False):
    """Catmull-Rom spline through pts (list of (x, y))."""
    pts = [tuple(map(float, p)) for p in pts]
    if len(pts) < 3:
        return pts
    if closed:
        P = [pts[-1]] + pts + pts[:2]
        n = len(pts)
    else:
        P = [pts[0]] + pts + [pts[-1]]
        n = len(pts) - 1
    out = []
    for i in range(n):
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        for k in range(samples):
            t = k / samples
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(P[n + 1] if not closed else pts[0])
    return out


def resample(pts, step=1.2):
    pts = np.asarray(pts, float)
    if len(pts) < 2:
        return pts
    seg = np.hypot(*np.diff(pts, axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)])
    total = s[-1]
    if total < 1e-6:
        return pts[:1]
    n = max(2, int(total / step) + 1)
    t = np.linspace(0, total, n)
    x = np.interp(t, s, pts[:, 0])
    y = np.interp(t, s, pts[:, 1])
    return np.stack([x, y], 1)


def normals(p):
    d = np.gradient(p, axis=0)
    L = np.hypot(d[:, 0], d[:, 1]) + 1e-9
    return np.stack([-d[:, 1] / L, d[:, 0] / L], 1), d / L[:, None]


def smooth_noise(rng, n_samples, length, waves=((90, 1.0), (37, 0.45), (13, 0.15))):
    """1-D band-limited noise along an arc of `length` units, ~unit amplitude."""
    s = np.linspace(0, length, n_samples)
    out = np.zeros(n_samples)
    for wl, amp in waves:
        ph = rng.uniform(0, 2 * math.pi)
        wl2 = wl * rng.uniform(0.75, 1.3)
        out += amp * np.sin(2 * math.pi * s / wl2 + ph)
    return out / sum(a for _, a in waves)


def rot(p, ang, c=(0, 0)):
    a = math.radians(ang)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a))


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def arc_pts(c, r, a0, a1, n=48, ry=None):
    ry = r if ry is None else ry
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             c[1] + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, seed=1):
        self.rng = random.Random(seed)
        self.nrng = np.random.default_rng(seed)
        self.washes = []         # (mask ndarray float32, colour, opacity)
        self.ink = cairo.ImageSurface(cairo.FORMAT_ARGB32, PX, PX)
        self.ctx = cairo.Context(self.ink)
        self.ctx.scale(SS, SS)
        self.ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        self.ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        self.anchors = {}        # named points published by primitives, e.g. "p.hand_r"


    # -------------------------------------------------------------- ink
    def stroke(self, pts, w=5.0, col="ink", smooth=True, wobble=1.0, taper=(0.45, 0.3),
               overshoot=2.5, pressure=0.22, alpha=1.0, closed=False, ghost=True):
        """Draw one pen stroke through the authored points.

        w        base nib width in units (600-canvas)
        wobble   hand tremor amplitude in units
        taper    (start, end) width fraction where the pen lands / lifts
        overshoot units the line runs past its first/last authored point
        """
        rng = self.rng
        P = catmull(pts, 12, closed) if (smooth and len(pts) > 2) else [tuple(map(float, q)) for q in pts]
        p = resample(P, 0.9)
        if len(p) < 2:
            return
        # overshoot: extend along end tangents (not for closed loops)
        if overshoot and not closed:
            for end in (0, -1):
                q = p[end]
                r = p[1] if end == 0 else p[-2]
                d = q - r
                L = math.hypot(*d) or 1
                ext = d / L * overshoot * rng.uniform(0.4, 1.2)
                extra = np.array([q + ext * k / 4 for k in range(1, 5)])
                p = np.vstack([extra[::-1], p]) if end == 0 else np.vstack([p, extra])
        n = len(p)
        length = float(np.sum(np.hypot(*np.diff(p, axis=0).T)))
        nor, _ = normals(p)
        wob = smooth_noise(rng, n, length) * wobble
        wob += np.array([rng.uniform(-0.12, 0.12) for _ in range(n)]) * wobble
        p = p + nor * wob[:, None]
        # width profile: pressure noise + taper in/out
        s = np.linspace(0, 1, n)
        ramp_in = min(0.25, 14 / max(length, 1))
        ramp_out = min(0.3, 18 / max(length, 1))
        tin = taper[0] + (1 - taper[0]) * np.clip(s / ramp_in, 0, 1) ** 0.7
        tout = taper[1] + (1 - taper[1]) * np.clip((1 - s) / ramp_out, 0, 1) ** 0.8
        press = 1 + pressure * smooth_noise(rng, n, length, ((60, 1.0), (19, 0.4)))
        width = w * tin * tout * press
        c = self.ctx
        r, g, b = [v / 255 for v in color(col)]
        # faint pencil under-drawing a hair off the final line (long strokes only)
        if ghost and length > 70 and rng.random() < 0.55:
            off = nor * (smooth_noise(rng, n, length, ((140, 1.0),)) * 2.2 + rng.uniform(-1.5, 1.5))[:, None]
            gp = p + off
            c.set_source_rgba(r, g, b, 0.17)
            c.set_line_width(max(0.8, w * 0.22))
            c.move_to(*gp[0])
            for q in gp[1:]:
                c.line_to(*q)
            c.stroke()
        c.set_source_rgba(r, g, b, alpha)
        # Build an outline polygon (left side forward, right side back) so the
        # stroke is a single filled shape with round ends.
        nor2, tan2 = normals(p)
        left = p + nor2 * (width[:, None] / 2)
        right = p - nor2 * (width[:, None] / 2)
        c.new_path()
        c.move_to(*left[0])
        for q in left[1:]:
            c.line_to(*q)
        a_end = math.atan2(nor2[-1][1], nor2[-1][0])
        c.arc_negative(p[-1][0], p[-1][1], width[-1] / 2, a_end, a_end - math.pi)
        for q in right[::-1][1:]:
            c.line_to(*q)
        a_st = math.atan2(-nor2[0][1], -nor2[0][0])
        c.arc_negative(p[0][0], p[0][1], width[0] / 2, a_st, a_st - math.pi)
        c.close_path()
        c.fill()

    def dashes(self, pts, dash=9, gap=8, w=3.2, col="ink", **kw):
        """Hand-drawn dashed line along a smoothed path."""
        P = resample(catmull(pts, 12) if len(pts) > 2 else pts, 1.0)
        i = 0
        n = len(P)
        while i < n - 2:
            d = dash * self.rng.uniform(0.8, 1.2)
            j = min(n - 1, i + int(d))
            if j - i >= 2:
                self.stroke([tuple(q) for q in P[i:j + 1:max(1, (j - i) // 3)]] + [tuple(P[j])], w=w, col=col,
                            smooth=False, wobble=0.35, overshoot=0, taper=(0.6, 0.5), **kw)
            i = j + int(gap * self.rng.uniform(0.8, 1.2))

    # -------------------------------------------------------------- wash
    def wash(self, pts, col="gold", opacity=0.55, offset=None, jitter=2.0, closed=True, smooth=True,
             edge=0.55, bleed=1.6, extra=()):
        """Watercolour flat fill of the polygon through pts.

        offset   (dx, dy) units mis-registration from the ink; random if None
        jitter   edge irregularity in units
        edge     strength of the darker pooled edge
        """
        rng = self.rng
        P = catmull(pts, 10, closed=True) if (smooth and len(pts) > 2) else [tuple(q) for q in pts]
        P = resample(P + [P[0]], 1.5)
        n = len(P)
        L = float(np.sum(np.hypot(*np.diff(P, axis=0).T)))
        nor, _ = normals(P)
        J = smooth_noise(rng, n, L, ((70, 1.0), (23, 0.6), (8, 0.3))) * jitter
        P = P + nor * J[:, None]
        if offset is None:
            offset = (rng.uniform(-2.5, 2.5), rng.uniform(-1.0, 2.5))
        P = P + np.array(offset)
        polys = [P] + [np.asarray(resample(catmull(q, 10, closed=True) + [q[0]], 1.5)) + np.array(offset) for q in extra]
        # mask at half resolution for speed
        H = PX // 2
        surf = cairo.ImageSurface(cairo.FORMAT_A8, H, H)
        c = cairo.Context(surf)
        c.scale(H / UNIT, H / UNIT)
        for poly in polys:
            c.move_to(*poly[0])
            for q in poly[1:]:
                c.line_to(*q)
            c.close_path()
        c.set_fill_rule(cairo.FILL_RULE_WINDING)
        c.set_source_rgba(0, 0, 0, 1)
        c.fill()
        buf = np.frombuffer(surf.get_data(), np.uint8).reshape(H, surf.get_stride())[:, :H]
        m = Image.fromarray(buf.copy())
        self.washes.append((m, color(col), opacity, edge, bleed))

    def wash_circle(self, c, r, **kw):
        self.wash(arc_pts(c, r, 0, 350, 24)[:-1], **kw)

    # -------------------------------------------------------------- compose
    def render(self, size=600):
        rng = self.nrng
        base = paper(PX // 2, rng)                    # float HxWx3 0..255 at half res
        H = PX // 2
        gran = lowfreq(H, rng, cells=60) * 0.5 + lowfreq(H, rng, cells=220) * 0.5
        for m, col, op, edge, bleed in self.washes:
            a = np.asarray(m.filter(ImageFilter.GaussianBlur(bleed * H / UNIT)), np.float32) / 255
            inner = np.asarray(m.filter(ImageFilter.GaussianBlur(7 * H / UNIT)), np.float32) / 255
            rim = np.clip(a - inner, 0, 1)            # pooled pigment along the edge
            alpha = op * (0.82 * a + edge * 1.6 * rim) * (0.86 + 0.28 * gran)
            alpha = np.clip(alpha, 0, 1)[..., None]
            tint = np.array(col, np.float32)
            base = base * (1 - alpha) + base * (tint / 255) * alpha   # multiply blend
        base_img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).resize((PX, PX), Image.BILINEAR)
        base = np.asarray(base_img, np.float32)
        # ink layer (premultiplied BGRA from cairo)
        buf = np.frombuffer(self.ink.get_data(), np.uint8).reshape(PX, self.ink.get_stride() // 4, 4)[:, :PX]
        a = buf[..., 3:4].astype(np.float32) / 255
        rgb = buf[..., [2, 1, 0]].astype(np.float32)
        # dry ink: a touch of transparency modulated by paper tooth
        tooth = np.asarray(Image.fromarray((lowfreq(PX // 4, rng, cells=500) * 255).astype(np.uint8)).resize((PX, PX), Image.BILINEAR), np.float32)[..., None] / 255
        k = 0.88 + 0.12 * tooth
        out = base * (1 - a * k) + rgb * k
        img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
        img = img.resize((size, size), Image.LANCZOS)
        # fine grain at final resolution (kept tiny so webp stays small)
        g = self.nrng.normal(0, 1.2, (size, size, 1))
        arr = np.asarray(img, np.float32) + g
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def lowfreq(n, rng, cells=40):
    small = rng.random((cells, cells)).astype(np.float32)
    im = Image.fromarray((small * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC)
    return np.asarray(im, np.float32) / 255


def paper(n, rng):
    base = np.ones((n, n, 3), np.float32) * np.array(PAPER, np.float32)
    mottle = (lowfreq(n, rng, 6) - 0.5) * 5 + (lowfreq(n, rng, 24) - 0.5) * 3
    warm = np.array([1.0, 0.85, 0.55], np.float32)
    return base + mottle[..., None] * warm


def fill_ink(cv, pts, col="ink", alpha=1.0, smooth=True):
    """Solid ink fill (pupils, dots) through a wobbly closed outline."""
    P = catmull(pts, 8, closed=True) if smooth and len(pts) > 2 else pts
    c = cv.ctx
    r, g, b = [v / 255 for v in color(col)]
    c.set_source_rgba(r, g, b, alpha)
    c.new_path()
    c.move_to(*P[0])
    for q in P[1:]:
        c.line_to(*q)
    c.close_path()
    c.fill()


def dot(cv, c, r, col="ink"):
    pts = [(c[0] + r * (1 + cv.rng.uniform(-0.08, 0.08)) * math.cos(a), c[1] + r * (1 + cv.rng.uniform(-0.08, 0.08)) * math.sin(a))
           for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
    fill_ink(cv, pts, col)
