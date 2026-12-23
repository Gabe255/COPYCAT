"""Building kit: collects quads by material, in metres (x east, y north, z up)."""
import numpy as np
from textures import LOT, MARKS, NORTH, SIGNS, VICE

GLOW = {"windows", "signs", "marks", "glow", "towers", "vice", "north", "lot", "reel", "leds", "rooms"}          # shine on their own, everything else is lit by the bake
HIDDEN = "col"                                          # collision only
Z = np.array([0, 0, 1.0])


def lin(c):
    return np.asarray(c, float) ** 2.2


class Kit:
    def __init__(self, seed=1):
        self.parts, self.lights, self.r = [], [], np.random.default_rng(seed)

    def add(self, mat, v, uv, f, col=(1, 1, 1)):
        v = np.asarray(v, float)
        c = np.broadcast_to(lin(col), (len(v), 3)) if np.ndim(col) == 1 else col
        self.parts.append((mat, v, np.asarray(uv, float), np.asarray(f, int), np.asarray(c, float)))

    def quad(self, mat, o, u, v, uv=None, col=(1, 1, 1), seg=1.0, tile=2.0, shift=(0, 0)):
        """Outward side is u x v. uv = (u0, v0, u1, v1) or None for world-sized tiling."""
        o, u, v = (np.asarray(a, float) for a in (o, u, v))
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        if lu < 1e-6 or lv < 1e-6: return
        nu, nv = (1, 1) if mat in GLOW or mat == HIDDEN else (max(1, int(np.ceil(l / seg))) for l in (lu, lv))
        s, t = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing="ij")
        s, t = s.ravel(), t.ravel()
        p = o + s[:, None] * u + t[:, None] * v
        if uv is None:
            hu, hv = u / lu, v / lv
            U = np.stack([p @ hu / tile + shift[0], -(p @ hv) / tile + shift[1]], 1)
        else:
            U = np.stack([uv[0] + (uv[2] - uv[0]) * s, uv[3] + (uv[1] - uv[3]) * t], 1)
        i, j = np.meshgrid(np.arange(nu), np.arange(nv), indexing="ij")
        a = (i * (nv + 1) + j).ravel(); b = a + nv + 1
        self.add(mat, p, U, np.concatenate([np.stack([a, b, b + 1], 1), np.stack([a, b + 1, a + 1], 1)]), col)

    def box(self, mat, c, s, yaw=0.0, col=(1, 1, 1), bottom=False, top=True, seg=1.0, top_mat=None, tile=2.0):
        """c = middle of the underside."""
        w, d, h = s; cs, sn = np.cos(yaw), np.sin(yaw)
        X, Y, c = np.array([cs, sn, 0]), np.array([-sn, cs, 0]), np.asarray(c, float)
        for n, a, wa, wn in ((-Y, X, w, d), (X, Y, d, w), (Y, -X, w, d), (-X, -Y, d, w)):
            self.quad(mat, c + n * wn / 2 - a * wa / 2, a * wa, Z * h, col=col, seg=seg, tile=tile)
        if top: self.quad(top_mat or mat, c + Z * h - X * w / 2 - Y * d / 2, X * w, Y * d, col=col, seg=seg, tile=tile)
        if bottom: self.quad(mat, c - X * w / 2 + Y * d / 2, X * w, -Y * d, col=col, seg=seg, tile=tile)

    def tube(self, mat, a, b, ra, rb=None, n=8, col=(1, 1, 1), cap=True, rows=1):
        a, b = np.asarray(a, float), np.asarray(b, float); rb = ra if rb is None else rb
        d = b - a; l = np.linalg.norm(d); d /= l
        x = np.cross(d, [1, 0, 0] if abs(d[0]) < .9 else [0, 1, 0]); x /= np.linalg.norm(x); y = np.cross(d, x)
        t = np.linspace(0, 2 * np.pi, n + 1)
        ring = np.cos(t)[:, None] * x + np.sin(t)[:, None] * y
        ks = np.linspace(0, 1, rows + 1)
        v = np.concatenate([a + d * l * k + ring * (ra + (rb - ra) * k) for k in ks])
        uv = np.concatenate([np.stack([t / 6.28 * max(1, round(6.28 * ra / 2)), np.full(n + 1, k * l / 2)], 1) for k in ks])
        f = []
        for r in range(rows):
            for i in range(n):
                q = r * (n + 1) + i; f += [(q, q + 1, q + n + 2), (q, q + n + 2, q + n + 1)]
        self.add(mat, v, uv, f, col)
        if cap and rb > .001:
            c = b + ring * rb
            self.add(mat, np.vstack([c, b]), np.vstack([ring[:, :2] * .5 + .5, [[.5, .5]]]), [(i, i + 1, n + 1) for i in range(n)], col)

    def line(self, mat, pts, r, n=4, col=(1, 1, 1)):
        for a, b in zip(pts[:-1], pts[1:]): self.tube(mat, a, b, r, n=n, col=col, cap=False)

    def sign(self, name, o, u, v, power=1.0, pad=0.0):
        x, y, w, h = SIGNS.get(name) or MARKS.get(name) or VICE.get(name) or NORTH.get(name) or LOT[name]; e = 3 / 2048; S = 2048 if name in SIGNS else 1024
        self.quad("signs" if name in SIGNS else "marks" if name in MARKS else "vice" if name in VICE else "north" if name in NORTH else "lot", o, u, v, (x / 2048 + e, y / S + e, (x + w) / 2048 - e, (y + h) / S - e), np.array([1, 1, 1.]) * power ** (1 / 2.2))

    def light(self, p, col, power, size=.25, down=False):
        self.lights.append((*p, *lin(col), power, size, float(down)))

    # ---- pieces of a building -------------------------------------------------
    def wall(self, mat, o, u, h, col=(1, 1, 1), holes=(), seg=1.0):
        """Wall from o along u, h tall, with (left, bottom, width, height) holes that do not overlap sideways."""
        o, u = np.asarray(o, float), np.asarray(u, float); L = np.linalg.norm(u); hu = u / L; x = 0.0
        for l, b, w, k in sorted(holes):
            self.quad(mat, o + hu * x, hu * (l - x), Z * h, col=col, seg=seg)
            self.quad(mat, o + hu * l, hu * w, Z * b, col=col, seg=seg)
            self.quad(mat, o + hu * l + Z * (b + k), hu * w, Z * (h - b - k), col=col, seg=seg)
            x = l + w
        self.quad(mat, o + hu * x, hu * (L - x), Z * h, col=col, seg=seg)

    def reveal(self, mat, o, hu, w, h, depth, col):
        n = np.cross(hu, Z); a = o - n * depth
        self.quad(mat, o, -n * depth, Z * h, col=col); self.quad(mat, a + hu * w, n * depth, Z * h, col=col)
        self.quad(mat, o, hu * w, -n * depth, col=col); self.quad(mat, a + Z * h, hu * w, n * depth, col=col)

    def window(self, o, hu, w, h, mat, col, trim, lit=.5, ac=.1):
        r, n = self.r, np.cross(hu, Z)
        self.reveal(mat, o, hu, w, h, .20, np.asarray(col) * .8)
        on = r.random() < lit; i = r.integers(0, 12) if on else r.integers(12, 16); q = .25; e = .004
        self.quad("windows", o - n * .19, hu * w, Z * h, (i % 4 * q + e, i // 4 * q + e, i % 4 * q + q - e, i // 4 * q + q - e), np.full(3, r.uniform(.75, 1.05) if on else .8))
        fr = (.16, .15, .20)
        for a, s in ((0, .07), (w - .07, .07)): self.quad("plain", o - n * .13 + hu * a, hu * s, Z * h, col=fr)
        for b, s in ((0, .08), (h * .5 - .035, .07), (h - .07, .07)): self.quad("plain", o - n * .12 + Z * b, hu * w, Z * s, col=fr)
        m = o + hu * w / 2; yaw = np.arctan2(hu[1], hu[0])
        self.box("concrete", m + n * .06 - Z * .12, (w + .30, .26, .12), yaw, trim, bottom=True)
        self.box("concrete", m + n * .03 + Z * h, (w + .26, .12, .24), yaw, trim, bottom=True)
        if r.random() < ac:
            self.box("metal", m + n * .22 + Z * .02, (.66, .52, .42), yaw, (.72, .72, .74), bottom=True)
            for k in range(4): self.quad("plain", m + n * .485 - hu * .27 + Z * (.09 + k * .08), hu * .54, Z * .035, col=(.2, .2, .24))

    def facade(self, o, hu, width, z0, floors, fh, mat, col, trim, lit=.5, ac=.12, bay=2.6):
        o, hu = np.asarray(o, float), np.asarray(hu, float); n = max(1, round(width / bay)); bw = width / n; w = min(1.25, bw * .52); h = 1.75
        for k in range(floors):
            b = o + Z * (z0 + k * fh)
            self.wall(mat, b, hu * width, fh, col, [(i * bw + (bw - w) / 2, .85, w, h) for i in range(n)])
            for i in range(n): self.window(b + hu * (i * bw + (bw - w) / 2) + Z * .85, hu, w, h, mat, col, trim, lit, ac)

    def glass(self, o, hu, width, z0, floors, fh, trim, lit=.5, bay=2.8):
        """Windows laid on a wall that is already there: a tenth of the triangles of facade()."""
        o, hu = np.asarray(o, float), np.asarray(hu, float); nn = np.cross(hu, Z); n = max(1, round(width / bay)); bw = width / n; w, h, r = min(1.3, bw * .52), 1.75, self.r; fr = (.16, .15, .20)
        for k in range(floors):
            for i in range(n):
                p = o + hu * (i * bw + (bw - w) / 2) + Z * (z0 + k * fh + .85); on = r.random() < lit; j = r.integers(0, 12) if on else r.integers(12, 16); q, e = .25, .004
                self.quad("windows", p + nn * .03, hu * w, Z * h, (j % 4 * q + e, j // 4 * q + e, j % 4 * q + q - e, j // 4 * q + q - e), np.full(3, r.uniform(.75, 1.05) if on else .8))
                self.quad("plain", p + nn * .05 + Z * (h * .5 - .035), hu * w, Z * .07, col=fr); self.quad("concrete", p + nn * .16 - hu * .12 - Z * .14, hu * (w + .24), Z * .14, col=trim, seg=3); self.quad("concrete", p + nn * .16 - hu * .12, hu * (w + .24), nn * -.16, col=trim, seg=3)
                self.quad("concrete", p + nn * .08 - hu * .12 + Z * h, hu * (w + .24), Z * .24, col=trim, seg=3)

    def cornice(self, o, hu, width, z, trim, big=True):
        o = np.asarray(o, float); n = np.cross(hu, Z); m = o + hu * width / 2; yaw = np.arctan2(hu[1], hu[0])
        for dz, h, d in ((-.75, .12, .12), (-.22, .18, .42), (-.04, .16, .58)) if big else ((-.3, .22, .2),):
            self.box("concrete", m + n * d / 2 + Z * (z + dz), (width + d * .6, d, h), yaw, trim, bottom=True)
        if big:
            k = int(width / .9)
            for i in range(k): self.box("concrete", o + hu * (i + .5) * width / k + n * .16 + Z * (z - .62), (.16, .30, .40), yaw, trim, bottom=True)

    def shop(self, o, hu, width, h, name, view, frame, awning=None, doors=1, glow=(1, .8, .5), power=170, extra=None):
        """Ground floor shopfront: pillars, stall riser, glass, door, lit sign, optional striped awning."""
        o, hu = np.asarray(o, float), np.asarray(hu, float); n = np.cross(hu, Z); yaw = np.arctan2(hu[1], hu[0]); r = self.r
        top = h - 1.15; dw = 1.25; dx = width * .5 - dw / 2 if doors else -9
        for a in (0.0, width - .5): self.box("concrete", o + hu * (a + .25) - n * .05, (.5, .5, h), yaw, np.asarray(frame) * 1.1)
        self.quad("plain", o + hu * .5 + Z * top, hu * (width - 1), Z * (h - top), col=np.asarray(frame) * .8)
        spans = [(.5, dx), (dx + dw, width - .5)] if doors else [(.5, width - .5)]
        view = dict(pizza=7, barber=6, surf=5, kicks=5, gelato=4, bodega=0, conch=7, noodle=7, diner=7, pawn=3, coffee=4, books=3, bakery=4, corner=0, tools=0, token2=2).get(name, view)      # nobody sells pizza in a library
        see, x, y, w, hh = ("lobby", 0, 0, 2048, 2048) if view == "lobby" else ("rooms", 0, view, 1, 1)
        for a, b in spans:
            self.box("wood", o + hu * (a + b) / 2 - n * .12, (b - a, .24, .55), yaw, np.asarray(frame) * 1.25)
            k = max(1, round((b - a) / 2.1)); pw = (b - a) / k
            for i in range(k):
                u0 = (a + i * pw) / 6.4 + .03 if see == "rooms" else ((a + i * pw) * .062) % .8; g = o + hu * (a + i * pw) - n * .14 + Z * .55
                self.quad(see, g, hu * pw, Z * (top - .55), (u0, y + .02, u0 + pw / 6.4, y + .98) if see == "rooms" else ((x + w * u0) / 2048, (y + 3) / 2048, (x + w * (u0 + pw * .062)) / 2048, (y + hh - 3) / 2048), np.full(3, .92))
                self.box("plain", g + n * .05, (.09, .1, top - .55), yaw, frame)
            self.box("plain", o + hu * (a + b) / 2 - n * .09 + Z * (top - .12), (b - a, .12, .12), yaw, frame, bottom=True)
            self.box("plain", o + hu * (a + b) / 2 - n * .09 + Z * (top - .8), (b - a, .07, .06), yaw, frame, bottom=True)
        if doors:
            d = o + hu * dx - n * .5
            self.quad(see, d + hu * .12 + Z * .3, hu * (dw - .24), Z * (top - .75), (dx / 6.4 + .03, y + .1, dx / 6.4 + .19, y + .92) if see == "rooms" else ((x + 200) / 2048, (y + 20) / 2048, (x + 300) / 2048, (y + hh - 20) / 2048), np.full(3, .75))
            self.quad("plain", d - n * .01, hu * dw, Z * top, col=np.asarray(frame) * 1.2)
            for a in (0, dw): self.quad("plain", o + hu * (dx + a) - n * (.5 if a == 0 else 0), n * (.5 if a == 0 else -.5), Z * top, col=np.asarray(frame))
            self.quad("sidewalk", d, hu * dw, n * -.0 + n * .5 + Z * .001, col=(.7, .7, .7))
            self.tube("metal", d + hu * (dw - .22) + n * .07 + Z * .95, d + hu * (dw - .22) + n * .07 + Z * 1.45, .02, n=6)
            self.sign("open" if extra is None else extra, o + hu * (dx + dw + .35) - n * .10 + Z * (top - .72), hu * .9, Z * .45, 1.5)
        s = min(width - 1.4, 5.6); sh = s * 192 / 1024; c = o + hu * width / 2
        self.box("plain", c + n * .10 + Z * (top + (h - top - sh) / 2 - .04), (s + .12, .2, sh + .08), yaw, np.asarray(frame) * .7, bottom=True)
        self.sign(name, c - hu * s / 2 + n * .205 + Z * (top + (h - top - sh) / 2), hu * s, Z * sh, 1.35)
        self.light(c + n * 1.1 + Z * (top - .1), glow, power, .5)
        if awning:
            k = int(width / .5); sw = (width - .3) / k
            for i in range(k):
                q = o + hu * (.15 + i * sw) + Z * (top + .02); c_ = awning[i % 2]
                self.quad("plain", q + n * 1.15 - Z * .55, hu * sw, -n * 1.15 + Z * .55, col=c_); self.quad("plain", q + hu * sw + n * 1.15 - Z * .56, -hu * sw, -n * 1.15 + Z * .55, col=np.asarray(c_) * .7)
                self.quad("plain", q + n * 1.15 - Z * .78, hu * sw, Z * .23, col=c_)

    def shutter(self, o, hu, width, h, frame, poster=None):
        o, hu = np.asarray(o, float), np.asarray(hu, float); n = np.cross(hu, Z); yaw = np.arctan2(hu[1], hu[0])
        for a in (0.0, width - .5): self.box("concrete", o + hu * (a + .25) - n * .05, (.5, .5, h), yaw, frame)
        self.quad("shutter", o + hu * .5 - n * .1, hu * (width - 1), Z * (h - 1), col=(.90, .88, .95), tile=1.0)
        self.box("plain", o + hu * width / 2 + n * .05 + Z * (h - 1), (width - 1, .4, 1), yaw, np.asarray(frame) * .7, bottom=True)
        for i, p in enumerate(poster or ()): self.sign(p, o + hu * (1.0 + i * 1.15) - n * .085 + Z * .9, hu * .8, Z * 1.2, .30)

    def roof(self, x0, y0, x1, y1, z, wall, col, mat="roof", h=.95, gap=None):
        """Roof with a parapet. gap = (y0, y1): opening on the west side."""
        self.quad(mat, (x0, y0, z), (x1 - x0, 0, 0), (0, y1 - y0, 0))
        t = .3
        runs = [((x0 + x1) / 2, y0 + t / 2, x1 - x0, t), ((x0 + x1) / 2, y1 - t / 2, x1 - x0, t), (x1 - t / 2, (y0 + y1) / 2, t, y1 - y0 - 2 * t)]
        for a, b in ([(y0 + t, y1 - t)] if gap is None else [(y0 + t, gap[0]), (gap[1], y1 - t)]): runs.append((x0 + t / 2, (a + b) / 2, t, b - a))
        for cx, cy, w, d in runs:
            self.box(wall, (cx, cy, z), (w, d, h), col=col, top=False); self.box("concrete", (cx, cy, z + h), (w + .08, d + .08, .1), col=(.75, .72, .72), bottom=True)
