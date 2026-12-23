"""The Cruz sisters: Elena, the detective in the long navy coat, and Lex, the rookie with the headphones.
Usage: cruz.py <elena|lex> <output folder> [texture size]"""
import sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
import jade                                        # her base, belt, trousers and shoes; sets the woman's proportions
import build, limbs, outfit, paint, woman
from jade import torus, edge, lay, to_head
from sdf import *

WHO = sys.argv[1]; LEX = WHO == "lex"
A = lambda *c: np.array(c, float)
SKIN = A(170, 104, 68) if LEX else A(166, 102, 66)
NAVY, WINE, CREAM, COAL, BLACK, BRONZE = A(42, 45, 66), A(78, 30, 42), A(222, 206, 176), A(47, 43, 49), A(28, 25, 30), (.62, .38, .10)
VIOLET, LILAC, SUN, WHITE = A(86, 66, 126), A(188, 164, 222), A(248, 200, 62), A(238, 232, 236)
HAIR = A(42, 27, 25) if LEX else A(23, 20, 23)
HZ, HY = build.HO[2], build.HO[1]

# ---- shapes -------------------------------------------------------------------------------------------------------------
if LEX:
    outfit.TORSO = rows([(100, 18.6, -12.4, 14.6, 2.4), (106, 19.6, -12.8, 15.6, 2.4), (114, 20.4, -13.2, 16.4, 2.5), (122, 20.6, -13.4, 16.6, 2.5), (130, 20.4, -13.6, 15.8, 2.5), (138, 19.8, -13.0, 14.6, 2.4), (146, 18.6, -11.4, 13.2, 2.3), (152, 15, -9.6, 11, 2.2)])
    outfit.HEM = 8.5
    outfit.SLEEVE = rows([(-.5, 7.5), (0, 8.2), (.25, 9.2), (.6, 10.4), (1.0, 11.2), (1.4, 11.4), (1.64, 10.0), (1.76, 6.6), (1.86, 5.2), (2.05, 5.0)])
else:
    outfit.TORSO = rows([(48, 24.4, -17.6, 20.6, 2.5), (62, 23.2, -17.2, 19.2, 2.5), (80, 21.4, -16.0, 17.2, 2.5), (96, 18.8, -13.8, 14.8, 2.4), (108, 16.6, -11.8, 12.8, 2.4), (116, 16.2, -11.8, 12.4, 2.4), (126, 17.0, -13.0, 13.0, 2.5), (136, 18.2, -13.4, 13.4, 2.5), (143, 18.6, -12.6, 13.0, 2.4), (148, 17.6, -11.0, 12.0, 2.3), (152, 14.0, -9.4, 10.4, 2.2), (158, 8.4, -7.2, 8.4, 2.0)])
    outfit.SLEEVE = rows([(-.5, 7.4), (0, 7.7), (.45, 7.1), (.85, 6.7), (1.1, 6.7), (1.45, 6.5), (1.58, 6.6), (1.60, 7.2), (1.80, 7.0), (1.86, 6.3), (2.05, 5.4)])
    outfit.LEG = rows([(22, 14.4, 2.2, 7.0, 7.9), (25, 14.4, 1.9, 9.0, 10.4), (29, 14.2, 1.6, 9.5, 11.0), (36, 13.6, .9, 9.1, 10.4), (46, 12.8, .4, 8.9, 10.2), (56, 12.0, .1, 9.0, 10.5), (68, 10.9, .3, 9.4, 11.2), (80, 10.0, .7, 9.9, 12.0), (90, 9.0, .8, 9.4, 12.0), (98, 7.2, .4, 6.8, 9.4), (104, 6.2, .2, 5.8, 8.2)])
    outfit.HEM, outfit.FOLD = 24.0, .55
OPEN = lambda z: np.interp(z, [48, 70, 90, 108, 122, 140, 150, 158], [14.5, 12.4, 10.0, 8.6, 8.4, 9.0, 8.8, 8.2])


LAPEL = lambda z, o: np.minimum(np.interp(z, [114, 124, 136, 144, 150], [-.6, 2.8, 6.4, 8.0, 7.6]) - o, 146.5 - .22 * o - z)      # how far inside the turned-back edge


def coat(p):
    """Elena: long, open, belted at the back, wide lapels."""
    x, y, z = p; ax = np.abs(x); a = np.arctan2(x, -y); d = outfit.jacket_form(p); t, _, _ = outfit.arm(p); o = OPEN(z); body = ax < 24 + .1 * np.maximum(100 - z, 0)
    low = step(104, 60, z); d = d - low * .85 * (np.cos(a * 7 + .5 * np.sin(z * .05)) * .5 + .5) * (np.abs(a) > .6)                                  # the skirt falls in pleats
    lapel = LAPEL(z, ax - o) * (y < -1) - 9 * (y >= -1); d = d - .55 * step(-.1, .25, lapel)
    d = d - .40 * step(0, .3, np.minimum(2.0 - np.abs(z - 112), y - 2)) * body - .30 * step(0, .3, np.minimum(1.6 - np.abs(y - .8), np.minimum(ax - 10, 19 - ax))) * (z > 144)   # half belt, shoulder straps
    d = smax(d, (z + .52 * ax - 160.4) * .88, 3.0)
    d = smax(d, -smax(outfit.jacket_form(p, 1.3), (z + .52 * ax - 160.4) * .88 + 1.2, 3.0), .3)
    d = smax(d, -np.maximum(ax - o, y + 1), .45)
    d = smax(d, -np.maximum(np.maximum(ax - .35 - .03 * np.maximum(84 - z, 0), 6 - y), z - 86), .3)                                                     # vent at the back
    d = smax(d, -ellipsoid(p, (0, 0, 162.5), (9.8, 10.4, 10.4)), .6)
    return smax(d, np.where(body, 50 - z, -9), .15)


def coatcollar(p):
    """Turned-down collar: stands at the neck, folds over and rests on the shoulders."""
    x, y, z = p; a = np.abs(np.arctan2(x, -(y - .6))); r = np.hypot(x, (y - .6) * .97); top = 158.4 - 2.6 * step(1.5, .5, a); end = np.interp(a, [.4, .9, 1.57, 2.4, 3.14], [147.4, 150.4, 154.6, 153.2, 151.4]); far = np.interp(a, [.4, .9, 1.57, 3.14], [13.6, 13.4, 12.6, 12.8])
    def seg(r0, z0, r1, z1): t = np.clip(((r - r0) * (r1 - r0) + (z - z0) * (z1 - z0)) / ((r1 - r0) ** 2 + (z1 - z0) ** 2), 0, 1); return length(r - r0 - t * (r1 - r0), z - z0 - t * (z1 - z0))
    return smax(np.minimum(seg(8.0, top, 8.8, 147.0), seg(8.2, top, far, end)) - .55, (.56 + .035 * (156 - z).clip(-2, 9) * 0 - a) * 9, .4)


def knit(p):
    x, y, z = p; a = np.arctan2(x, -y); d = smin(outfit.section(p, woman.FIGURE, -.55), woman.bust(p, .5), 3.0)
    neck = np.maximum(length(x, (y - .9) * .92) - 5.35 + .06 * np.abs(z - 158), np.maximum(z - 160.6, 146 - z)); d = smin(d, neck, 1.6)
    d = d - .30 * np.exp(-((z - 155.4) / .5) ** 2) * (np.hypot(x, y) < 8) * -1
    return smax(d - .11 * np.cos(a * np.where(z > 149, 30, 44)), np.maximum(108 - z, z - 160.4), .4)


def boot(p):
    u, f, z = limbs.shoe_frame(p); d = limbs.shoe(p, False) - .55 * step(4.4, 3.8, z); a = np.arctan2(p[0] - 14.3, -(p[1] - 2.4))
    shaft = np.maximum(length(p[0] - 14.35, (p[1] - 2.6 + .04 * (z - 10)) * .90) - 6.1 - .035 * (z - 10), np.maximum(z - 27, 5 - z)); d = smin(d, shaft, 1.8)
    for h in (11, 13.4, 15.8, 18.2, 20.6, 23): d = np.minimum(d, smax(np.abs(d - .1) - .42, np.maximum(np.abs(z - h - 1.2 * np.abs(np.sin(a * 2.2))) - .34, np.abs(a) - .62), .1))        # lace rows
    d = d + .22 * step(.5, .2, np.abs(z - 4.8)) - .30 * step(.7, .3, np.abs(z - 26))
    return smax(d, -z, .1)


CUT = lambda p: .885 * p[2] - .465 * np.maximum(np.abs(p[0]) - 9, 0) - 113.6 + .06 * np.maximum(9 - np.abs(p[0]), 0) ** 1.5        # Lex's jacket has slid off her shoulders: above this there is none


def slipped(p):
    x, y, z = p; ax = np.abs(x); d = outfit.jacket_form(p); t, _, a = outfit.arm(p); body = (t < .5) & (ax < 21)
    d = d - .13 * step(1.80, 1.82, t) * np.cos(a * 26) - .14 * step(111.6, 111.2, z) * (ax < 24) * np.cos(np.arctan2(x, -y) * 60)
    c = CUT(p); d = smax(d, -outfit.jacket_form(p, 1.2) if False else c, .5)
    d = smax(d, -np.maximum(np.maximum(ax - 17.4 - .10 * np.maximum(118 - z, 0), y - .5), -9 + 0 * z), .5)                                      # wide open in front
    hollow = smin(outfit.section(p, outfit.TORSO, 1.3), np.maximum(outfit.arm(p)[1] - outfit.SLEEVE(t)[0] + 1.6, t - .55), 1.5); d = smax(d, -np.maximum(hollow, -c - 7 - 40 * (ax < 17)), .3)
    return smax(d, np.where(ax < 24, 107.6 - z, -9), .2)


def roll(p):
    """The hood and collar, bunched along the edge."""
    x, y, z = p; ax = np.abs(x); c = CUT(p); d = outfit.jacket_form(p); w = 3.6 - .06 * np.clip(ax - 14, 0, 9)
    tube = length((c + 2.6) * .78, d - .35) - w * .62 - .22 * np.cos(ax * .9 + y * .5)
    return smax(tube, -np.maximum(ax - 17.0, y - .2), .8)


def arms(p):
    """Her bare shoulders and upper arms."""
    ax = np.sqrt(p[0] ** 2 + .05); m = [ax, p[1], p[2]]; d = woman.figure(p)
    d = smin(d, chain(m, [(11.8, .6, 145.2, 4.4), (15.6, .8, 143.4, 4.9), (19.6, 1.1, 137.6, 4.35), (24.6, 1.4, 129.4, 3.7), (29.6, 1.8, 121.2, 3.6)], .8), 2.6)
    return d


def crop(p):
    x, y, z = p; ax = np.abs(x); d = smin(outfit.section(p, woman.FIGURE, -.5), woman.bust(p, .45), 3.2)
    d = d - .14 * step(136, 130, z) * outfit.pinch(np.arctan2(x, -y) * 3.1 + .3 * np.sin(z * .3)) - .12 * step(127.6, 127.2, z)
    arm = 11.4 - .22 * np.maximum(z - 138, 0)                                                      # tank: arm holes and straps
    return smax(d, np.maximum(np.maximum(126.0 - z, (ax - arm) * step(133, 138, z) - 6 * step(138, 133, z)), z - 146.8 - .042 * np.minimum(ax, 9) ** 2 - 2.5 * step(-2, 3, y)), .35)


# ---- hair: one big shape, and locks combed over it from the parting ------------------------------------------------------
PART = 1.4
KEYS = [(0, [(0, -7.4, 9.0), (2.6, -9.3, 10.6), (6.4, -8.8, 8.2), (9.4, -6.2, 3.2), (11.6, -2.2, -3.4), (12.6, -1.0, -11.0), (13.4, -3.6, -20.0), (12.2, -7.6, -28.0), (10.0, -8.4, -35.0)]),
        (.22, [(0, -3.4, 12.2), (3.6, -4.2, 13.6), (8.4, -3.6, 11.0), (12.0, -1.4, 5.0), (14.0, 1.4, -3.0), (14.4, 3.0, -11.0), (14.6, 1.8, -20.0), (14.2, -2.8, -28.0), (12.6, -5.6, -34.0)]),
        (.42, [(0, 1.0, 13.4), (4.0, 1.6, 14.4), (9.2, 2.6, 11.4), (12.8, 4.2, 5.0), (14.2, 6.0, -3.0), (14.0, 8.0, -12.0), (13.6, 10.2, -22.0), (13.4, 11.6, -32.0), (12.0, 12.2, -42.0)]),
        (.72, [(0, 5.4, 13.2), (3.0, 8.6, 13.0), (7.4, 11.8, 9.4), (10.0, 14.0, 3.0), (10.8, 14.8, -5.0), (10.2, 14.8, -15.0), (9.8, 15.0, -26.0), (9.8, 15.4, -37.0), (8.4, 14.6, -47.0)]),
        (1, [(0, 8.4, 12.0), (.6, 12.2, 10.4), (.7, 15.0, 5.0), (.5, 16.4, -2.0), (.4, 16.6, -11.0), (.4, 16.8, -21.0), (.4, 16.8, -32.0), (.4, 16.2, -42.0), (.4, 15.2, -50.0)])] if LEX else [
        (0, [(0, -7.4, 9.0), (2.8, -9.8, 11.0), (7.0, -9.2, 8.6), (10.4, -6.4, 3.6), (12.4, -2.8, -1.6), (12.2, -.8, -6.0), (13.0, -1.2, -10.0), (13.8, -2.6, -13.4), (12.4, -4.2, -16.4)]),
        (.22, [(0, -3.4, 12.4), (4.0, -4.6, 14.6), (9.4, -4.2, 12.2), (13.6, -2.0, 6.6), (15.6, .4, .6), (15.2, 1.8, -4.8), (15.8, 1.6, -9.4), (16.6, .4, -13.0), (15.0, -.8, -16.4)]),
        (.42, [(0, 1.0, 13.8), (4.4, 1.6, 15.2), (10.0, 2.6, 12.4), (14.2, 4.0, 6.6), (16.2, 5.6, .4), (15.8, 6.6, -5.0), (16.2, 7.0, -9.8), (16.8, 6.8, -13.6), (15.0, 6.2, -17.0)]),
        (.72, [(0, 5.4, 13.6), (3.4, 8.8, 13.8), (8.4, 12.2, 10.6), (11.6, 14.8, 5.0), (12.8, 16.2, -1.0), (12.4, 16.2, -6.4), (12.6, 16.6, -11.0), (12.8, 16.4, -14.6), (11.2, 15.0, -17.8)]),
        (1, [(0, 8.4, 12.4), (.6, 12.6, 11.2), (.7, 16.0, 6.4), (.5, 18.0, .4), (.4, 18.4, -5.2), (.4, 18.2, -10.0), (.4, 18.6, -13.6), (.4, 17.6, -16.6), (.4, 16.0, -18.6)])]
from scipy.interpolate import CubicSpline, PchipInterpolator
LOFT = PchipInterpolator([k for k, _ in KEYS], np.array([v for _, v in KEYS], float))
LOW = -46.0 if LEX else -15.5


def comb(j, side, n=30, inset=0.0, short=1.0, phase=0.0, sway=1.0):
    """One lock: the curve at j (0 the fringe, 1 the back of the head), waved more towards its end."""
    s = np.linspace(0, short, n); C = CubicSpline(np.linspace(0, 1, 9), LOFT(j))(s); D = CubicSpline(np.linspace(0, 1, 9), LOFT(min(j + .02, 1)) - LOFT(max(j - .02, 0)))(s); D /= np.linalg.norm(D, axis=1, keepdims=True) + 1e-6
    O = C - np.stack([np.zeros(n), np.full(n, 3.0) + (C[:, 1] - 3) * .3, np.minimum(C[:, 2], 3.0)], 1); O /= np.linalg.norm(O, axis=1, keepdims=True); k = step(.18, .55, s) * sway; w = s * (13.0 if LEX else 9.6) + phase + j * 4
    C = C - O * inset + D * (k * (1.9 if LEX else 2.1) * np.sin(w))[:, None] + O * (k * (1.0 if LEX else 1.35) * np.cos(w + .5))[:, None]; m = A(side, 1, 1); return C * m + A(PART * side, 0, 0) * m * (1 - step(0, .16, s))[:, None], O * m


def bulk(p):
    x, y, z = p; w = np.interp(z, *zip(*sorted((q[2], q[0]) for q in KEYS[2][1][2:]))) - 2.0; b = np.interp(z, *zip(*sorted((q[2], q[1]) for q in KEYS[4][1][2:]))) - 1.8; a = np.interp(z, [-40, -20, -8, 0, 6], [9.5, 5.0, .5, -3.0, -5.0] if LEX else [2.0, 2.0, 0, -3.4, -6.0]); r = (np.abs(x / w) ** 2.3 + np.abs((y - (a + b) / 2) / ((b - a) / 2)) ** 2.3 + 1e-9) ** (1 / 2.3)
    d = smin(np.maximum((r - 1) * np.minimum(w, (b - a) / 2), z - 7.5), ellipsoid(p, (0, 1.4, 4.0), (8.6, 10.0, 9.4)), 2.2); return smax(d, LOW - z, 2.0)


def hairline(ax):
    return np.interp(ax, [0, 1.6, 3.6, 5.4, 6.8, 7.6], [8.7, 8.5, 7.4, 5.6, 3.2, 2.4])


def mane(p):
    x, y, z = p; ax = np.abs(x); s = step(1.6, 4.0, y); k = z - (hairline(ax) * (1 - s) - 90 * s)
    d = smax(smin(bulk(p), woman.skull(p) - .5, 1.0), -k * .7, .9); neck = smin(ellipsoid(p, (0, .4, -4), (7.4, 8.6, 9.0)), capsule(p, (0, 1.0, -8), (0, .6, -24), 6.2), 2.0); return smax(d, -neck, .5)


def ribbons(L, sides=8):
    """Flattened tubes lying on the shape of the hair. uv.x: which half of the strand texture (plain or dyed)."""
    V, F, UV, base = [], [], [], 0
    for (C, N), W, dyed in L:
        T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = N - T * (N * T).sum(1, keepdims=True); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-6; B = np.cross(T, N)
        a = np.linspace(0, 2 * np.pi, sides + 1); n = len(C); V.append((C[:, None] + W[:, None, None] * (np.cos(a)[None, :, None] * B[:, None] + .50 * np.sin(a)[None, :, None] * N[:, None])).reshape(-1, 3))
        UV.append(np.stack([np.tile((a / 2 / np.pi * .96 + .02) * .5 + .5 * dyed, n), np.repeat(np.linspace(0, 1, n), sides + 1)], 1)); i, j = np.meshgrid(np.arange(n - 1), np.arange(sides), indexing="ij"); q = base + i * (sides + 1) + j
        F.append(np.stack([np.stack([q, q + 1, q + sides + 2], -1), np.stack([q, q + sides + 2, q + sides + 1], -1)]).reshape(-1, 3)); base += n * (sides + 1)
    return np.concatenate(V), np.concatenate(F), np.concatenate(UV)


def locks():
    r = np.random.default_rng(7); L = []; taper = lambda w, n=30, hold=.72: w * np.interp(np.linspace(0, 1, n), [0, .08, .30, hold, .9, 1], [.30, .80, 1.0, 1.02, .70, .05])
    for side in (1, -1):
        n = 13
        for k in range(n):                                                               # what you see first
            j = (k + .1) / (n - .6); L.append((comb(j, side, 30, 0, r.uniform(.93, 1.0), .22 * r.normal()), taper((2.15 if j < .75 else 2.35) * r.uniform(.92, 1.12)), float(LEX and k in ((1,) if side > 0 else (0,)))))
        for k in range(n - 1):                                                           # a second layer in the gaps
            j = (k + .62) / (n - .6); L.append((comb(j, side, 28, 1.25, r.uniform(.86, .97), .5 + .25 * r.normal()), taper(2.2 * r.uniform(.9, 1.1), 28), float(LEX and k == 6)))
        for k in range(5): j = r.uniform(.15, .95); L.append((comb(j, side, 24, -.55, r.uniform(.70, .92), 1.8 + r.normal(), 1.25), taper(.75, 24, .6), float(LEX and k == 0)))      # thin ones on top
    if not LEX:                                                                          # one thin strand has escaped
        t = np.linspace(0, 1, 20)[:, None]; C = (1 - t) ** 3 * A(-3.2, -9.0, 9.6) + 3 * t * (1 - t) ** 2 * A(-6.6, -10.4, 6.6) + 3 * t ** 2 * (1 - t) * A(-5.8, -7.8, 1.0) + t ** 3 * A(-7.4, -5.6, -5.0); L.append(((C, np.tile(A(-.3, -1, 0), (20, 1))), .26 * np.interp(t[:, 0], [0, .2, 1], [.6, 1, .1]), 0.0))
    return L


# ---- paint --------------------------------------------------------------------------------------------------------------
def star5(u, v, r):
    a = np.arctan2(u, v); k = np.abs(((a / (2 * np.pi / 5)) + .5) % 1 - .5) * 2 * np.pi / 5; q = np.hypot(u, v); return r * .62 - q * (np.cos(np.pi / 5 - k) * .62 + .38 * np.cos(k) * 0 + np.sin(k) * .55)


def look(name, p):
    x, y, z = p.T; ax = np.abs(x); base = name[:-1] if name in ("handL", "shoeL", "pocketL", "lacesL") else name; flat = lambda c: np.tile(np.asarray(c, float), (len(p), 1)); q = (p - build.HO) / build.HS
    if base == "head":
        h = step(.9, .2, mane(q.T)) * step(-3, 1, q[:, 2] - hairline(np.abs(q[:, 0])) + 40 * step(1.6, 4.0, q[:, 1]))
        c = woman.face_paint(q, SKIN, lip=(164, 82, 76) if LEX else (132, 66, 54), hairy=h, locks=HAIR * .8, blush=.42 if LEX else .10, freckles=60 if LEX else 0)
        return c if LEX else lay(c, step(.20, .12, np.hypot(q[:, 0] - 5.5, q[:, 2] + 2.7)) * (q[:, 1] < -4), SKIN * .3)
    if base == "figure":
        c = flat(SKIN); c = lay(c, np.exp(-((x / .45) ** 2 + ((z - 118.6) / .8) ** 2)) * (y < 0) * .75, SKIN * .5); c = lay(c, np.exp(-(x / .8) ** 2) * step(117, 121, z) * step(130, 126, z) * (y < 0) * .16, SKIN * .6); c = woman.neck_shade(c, q, SKIN)
        return lay(c, step(122.5, 125.6, z) * step(129, 126.4, z) * (ax < 14) * .35, SKIN * .5)
    if base == "hair":
        a = np.arctan2(q[:, 0], q[:, 1]); s = .5 + .5 * np.cos(a * 34 + 1.4 * np.sin(q[:, 2] * .55 + 2 * a)); c = HAIR * (.50 + .30 * s)[:, None]; return lay(c, step(-30, -48, q[:, 2]) * .8, LILAC * .6) if LEX else c
    if base == "belt": b = A(232, 224, 214) if LEX else A(52, 34, 26); return lay(lay(flat(b), edge(np.minimum(3.0 - ax, 2.3 - np.abs(z - 114.6))) * (y < -9.75), (190, 188, 196) if LEX else (214, 160, 70)), edge(np.minimum(1.9 - ax, 1.3 - np.abs(z - 114.6))) * (y < -9.75), b * .6)
    if base == "hand": return paint.hand(p) * (SKIN / paint.SKIN)
    if LEX:
        if base == "tee":
            c = flat(WHITE); c = lay(c, edge(.16 - np.abs(z - 128.0), .06), WHITE * .78); arm = 11.4 - .22 * np.maximum(z - 138, 0); c = lay(c, np.maximum(edge(ax - arm + .75) * (z > 136), edge(z - 146.0 - .042 * np.minimum(ax, 9) ** 2 - 2.5 * step(-2, 3, y)) * (z > 143)), BLACK)
            f = y < 0; s = star5(x + .3, z - 136.2, 4.3) - 9 * ~f; c = lay(c, edge(s + .75), VIOLET); return lay(c, edge(s), SUN)
        if base == "jacket":
            t, r, a = outfit.arm(p.T); c = flat(VIOLET); g = -CUT(p.T); c = lay(c, edge(np.minimum(g - 1, 8.4 - g)), SUN); c = lay(c, edge(.35 - np.abs(g - 9.0)), WHITE); c = lay(c, edge((t - 1.79) * 25), VIOLET * .74); c = lay(c, edge(111.4 - z) * (ax < 24), VIOLET * .74)
            return lay(c, .30 * outfit.noise(p.T, .10, 2.0), VIOLET * .7 * (g > 9)[:, None] + SUN * .86 * (g <= 9)[:, None])
        if base == "roll": g = -CUT(p.T); return lay(lay(flat(VIOLET * .92), edge(g - 2.7), SUN), edge(.28 - np.abs(g - 2.7)), WHITE)
        if base == "cargo": jade.STITCH = A(186, 134, 72); return jade.cargo_paint(p) * A(1.28, 1.26, 1.36)
        if base == "pocket": jade.STITCH = A(186, 134, 72); return jade.pocket_paint(p) * A(1.28, 1.26, 1.36)
        if base == "shoe":
            u, f, z_ = limbs.shoe_frame([ax, y, z]); fc = np.clip(f, 0, limbs.LEN); Z = limbs.shoe_zones(u, fc, z_); c = flat(WHITE)
            for n in ("guard", "heel", "stay"): c = lay(c, edge(Z[n]), VIOLET if n != "guard" else WHITE * .9)
            c = lay(c, edge(Z["strap"]) * (f < 14), LILAC); return lay(lay(c, edge(z_ - 9.4), WHITE * .94), edge(4.6 - z_), CREAM)
        if base == "laces": return flat(LILAC)
    if base == "tee": s = .5 + .5 * np.cos(np.arctan2(x, -y) * np.where(z > 149, 30, 44)); return WINE * (.82 + .24 * s)[:, None]
    if base == "coat":
        t, r, a = outfit.arm(p.T); sl = ((r - outfit.SLEEVE(t)[0]) < outfit.section(p.T, outfit.TORSO)) & (ax > 15) & (t > 0); front = y < -1; o = ax - OPEN(z); c = flat(NAVY); c = lay(c, .35 * outfit.noise(p.T, .09, 1.0), NAVY * .72)
        inside = outfit.section(p.T, outfit.TORSO) < -.75; c = np.where((inside & ~sl)[:, None], CREAM * .62, c)
        lap = LAPEL(z, o); c = lay(c, edge(lap) * front * ~sl, NAVY * 1.22); c = lay(c, edge(.15 - np.abs(lap - .5), .06) * front * ~sl, NAVY * 1.7); c = lay(c, edge(2.0 - o) * front * (z > 112) * ~sl, CREAM); c = lay(c, edge(.8 - o) * front * (z <= 112) * ~sl, CREAM * .8)
        for h in (106, 92, 78): c = lay(c, edge(.85 - np.hypot(ax - OPEN(h) - 3.4, z - h)) * front * ~sl, (150, 116, 70)); c = lay(c, edge(.3 - np.hypot(ax - OPEN(h) - 3.4, z - h)) * front * ~sl, BLACK)
        c = lay(c, edge(.16 - np.abs(z - 134 + .02 * x * x), .06) * (y > 3) * ~sl, NAVY * .45); c = lay(c, edge(.16 - np.abs(np.abs(z - 112) - 2.0), .06) * (y > 2) * ~sl, NAVY * .45); c = lay(c, edge(.14 - ax, .06) * (y > 4) * (z < 150), NAVY * .5)
        c = lay(c, edge(.18 - np.abs(t - 1.595) * 25) * sl, NAVY * .45); c = lay(c, edge(.7 - np.abs(t - 1.70) * 25) * sl, NAVY * .80); c = lay(c, edge(.8 - np.hypot((a - 1.2) * 7, (t - 1.70) * 25)) * sl, (150, 116, 70)); return lay(c, edge(.16 - np.abs(np.minimum(3.4 - np.abs(o - 7.4), 1.3 - np.abs(z - 98 - .4 * (o - 7.4)))), .06) * front * ~sl, NAVY * .5)
    if base == "collar": r = np.hypot(x, (y - .6) * .97); c = np.where((r < 8.05 + (158 - z) * .075)[:, None], CREAM, NAVY * 1.15); return c
    if base == "cargo": u, v, w, h = outfit.leg_coords([x, y, np.where(z > 90, 90 + (z - 90) * .526, z)]); c = flat(COAL); c = lay(c, .4 * outfit.noise(p.T, .10, 3.0), COAL * .74); c = lay(c, edge(.16 - np.abs(v - .6), .06) * (u > 0) * (z < 108), COAL * .5); c = lay(c, edge(.16 - np.abs(u + .5), .10) * (y < 0) * (z < 104) * .5, COAL * 1.25); return lay(c, edge(.15 - ax, .06) * (z > 84), COAL * .5)
    if base == "shoe": c = flat(BLACK * 1.15); c = lay(c, edge(4.7 - z), BLACK * .72); return lay(c, step(.45, .1, np.abs(z - 12)) * 0, BLACK)
    raise KeyError(name)


# ---- small parts --------------------------------------------------------------------------------------------------------
def brows(p):
    """Straighter and heavier than Jade's, rising towards the temple."""
    x, y, z = p; ax = np.abs(x); t = np.clip((ax - 1.55) / 4.9, 0, 1); mid = (2.62 if LEX else 2.12) + (1.05 if LEX else .84) * np.sin(np.minimum(t / .70, 1) * np.pi / 2) ** 1.25 - (.75 if LEX else .55) * step(.66, 1.05, t); h = (.54 if LEX else .70) * (1 - .82 * step(.55, 1.03, t)) * (.70 + .30 * step(0, .14, t)); s = woman.head(p, neck=False)
    return smax(smax(np.maximum(np.abs(z - mid) - h, np.maximum(1.5 - .22 * (z - mid) - ax, ax - 6.55)), s - .20, .08), -s - .25, .05)


def lids(u):
    a = np.abs(u); lift = .34 * u + .10 * u * a
    return (.76 if LEX else .62) * (1 - a ** 3.0) ** .8 * (1 + .12 * u) + lift, (-.84 if LEX else -.76) * (1 - a ** 2.0) ** .9 * (1 + .10 * u) + lift


def lips(ax, old=woman.lips):
    """Lex can't help smiling; Elena can."""
    t = np.clip(ax / woman.MOUTH, 0, 1); a, b, c = old(ax); up = (.52 if LEX else -.10) * t ** 2; return a + up, b + up + (.05 if LEX else 0), c + up - (0 if LEX else .10) * (1 - t)


woman.lids, woman.lips = lids, lips; woman.MOUTH = 2.45 if LEX else 2.35
if not LEX: woman.SKULL = rows([(-10.3, 1.0, -7.1, -4.6, 1.95), (-9.85, 1.95, -7.85, -3.4, 1.93), (-9.2, 2.95, -8.2, -2.2, 1.92), (-8.3, 4.2, -8.36, -.6, 1.92), (-7.5, 5.1, -8.34, 1.2, 1.92), (-6.6, 5.8, -8.28, 3.0, 1.97), (-5.2, 6.3, -8.2, 4.9, 2.07), (-3.0, 6.75, -8.0, 7.2, 2.3), (-.6, 6.95, -7.8, 8.6, 2.75), (2.6, 6.95, -7.95, 9.5, 2.65), (6, 6.8, -7.75, 9.5, 2.15), (8.5, 6.1, -6.4, 8.4, 2.05), (10.4, 4.6, -4.3, 6.7, 2.0), (11.6, 2.9, -2.0, 4.6, 2.0), (12.3, 1.2, -.2, 2.6, 2.0)])


def main(out, size):
    t0 = time.time(); sc = lambda f: (lambda p: f(to_head(p)) * build.HS); g = lambda a, b, h: np.arange(a, b + h, h, np.float32); lin = lambda c: (np.asarray(c, float) / 255) ** 2.2
    tip = limbs.W0 + limbs.L * 21; lo, hi = np.minimum(limbs.WR, tip) - 6.5, np.maximum(limbs.WR, tip) + 5.5
    P = dict(tee=(3200, crop if LEX else knit, .8, 0), cargo=(6600, jade.cargo, .8, 0), belt=(900, jade.belt, .8, 0), head=(11500, sc(woman.head), 2.1, 0), hair=(3600, sc(mane), .6, 0), handL=(2000, limbs.hand, 1.1, 1), shoeL=(2200, limbs.shoe if LEX else boot, 1.2, 1))
    B = dict(tee=(-17, 17, -16, 13, 124, 151, .28) if LEX else (-17, 17, -16, 13, 106, 163, .30), cargo=(-31, 31, -19, 20, 9, 119, .40) if LEX else (-26, 26, -16, 17, 21, 119, .36), belt=(-17, 17, -13, 13, 110, 119, .2), hair=(-17, 17, -14, 20, HZ + (LOW - 3) * build.HS, 188, .42), handL=(lo[0] - 1, hi[0], lo[1] - 3, hi[1], lo[2], hi[2], .18), shoeL=(5, 25, -25, 14, -.6, 20.5 if LEX else 29, .24))
    if LEX: P.update(jacket=(8000, slipped, .9, 0), roll=(2600, roll, .8, 0), figure=(4200, arms, .8, 0), pocketL=(700, outfit.pocket, .9, 1), lacesL=(900, limbs.laces, .7, 1)); B.update(jacket=(-54, 54, -18, 21, 92, 146, .36), roll=(-33, 33, -13, 23, 118, 148, .34), figure=(-34, 34, -13, 13, 107, 160, .36), pocketL=(12, 30, -9, 11, 60, 84, .24), lacesL=(8, 21, -14, 2, 5.5, 17, .14))
    else: P.update(coat=(10500, coat, 1.0, 0), collar=(1600, coatcollar, .8, 0)); B.update(coat=(-51, 51, -20, 24, 48, 163, .40), collar=(-15, 15, -15, 15, 144, 161, .24))
    d = {}
    def carve(k):
        if k == "head": h = .15; xs = spaced(0, 10.6, h * 1.5, (0, 6.6, h)); xs = np.r_[-xs[:0:-1], xs]; v, f = mesh(woman.head, xs, spaced(-12, 11, h * 1.7, (-11, -6.6, h)), spaced(-19, 13, h * 1.6, (-7.8, 1.6, h * .75))); return k, (woman.close_mouth(v) * build.HS + build.HO, f)
        *b, h = B[k]; return k, mesh(P[k][1], g(b[0], b[1], h), g(b[2], b[3], h), g(b[4], b[5], h))
    with ThreadPoolExecutor(3) as ex:
        for k, (v, f) in ex.map(carve, P): d[k + "_v"], d[k + "_f"] = v.astype("f4"), f; print(k, len(f), end=" ")
    print("sculpted", round(time.time() - t0, 1), "s", flush=True)
    rig = {"hair": "mane", "figure": "bare", "roll": "arms"}; old = build.weights; build.weights = lambda n, v: old(rig.get(n, n) if LEX or n != "hair" else n, v)
    def extras(add, smooth):
        L = locks(); v, f, uv = ribbons(L); v = v * build.HS + build.HO; add("hair", "hair", v, f, smooth(v, f), uv); print("locks", len(L))
        def solid(fn, b, h, n, head=False): v, f = mesh(fn, g(b[0], b[1], h), g(b[2], b[3], h), g(b[4], b[5], h)); return build.thin(v * build.HS + build.HO if head else v, f, n)
        def put(mat, name, fn, b, h, n, c, head=False): v, f = solid(fn, b, h, n, head); add(mat, name, v, f, smooth(v, f), None, c)
        put("dark", "brow", brows, (-6.9, 6.9, -10.2, -3, 1.0, 4.8), .10, 800, lin(HAIR * .8), True); put("dark", "lash", woman.lash, (-7.4, 7.4, -8.4, -3.6, -1.0, 2.6), .07, 1300, lin((14, 10, 12)), True)
        for s in (1, -1): v, f = torus(A(8.05 * s, -.6, -7.0), 2.0, .20, .85 * s, .80, 28, 6); v = v * build.HS + build.HO; add("metal", "hoop", v, f, smooth(v, f), None, BRONZE if not LEX else (.5, .5, .56))
        skin = (lambda p: np.minimum(crop(p), np.minimum(arms(p), woman.head(to_head(p)) * build.HS))) if LEX else (lambda p: np.minimum(knit(p), 99.0))
        def necklace(w, top, drop_z, r, wire, c, v=0):
            k = np.linspace(-1, 1, 25); path = np.stack([w * (k if v else np.sin(k * np.pi / 2)), -8.0 - 6 * v * (1 - np.abs(k)) + 8.6 * np.abs(k) ** 2.2, drop_z + (top - drop_z) * np.abs(k) ** (1.05 if v else 1.5)], 1)
            for _ in range(14): path = path + normals(skin, path.astype("f4"), .2) * (r * .75 - skin(list(path.T)))[:, None] * .7
            v, f = limbs.chain_links(path, r, wire); add("metal", "chain0", v, f, smooth(v, f), None, c); return path[12]
        if LEX:
            necklace(6.4, 155.0, 149.0, .42, .15, (.46, .46, .52)); e = necklace(6.6, 154.6, 145.2, .46, .16, (.46, .46, .52)); c = e + A(0, -.5, -1.9)
            sol = lambda o, r, th: (lambda p: np.maximum(-star5(p[0] - o[0], p[2] - o[2], r) * .9, np.abs(p[1] - o[1]) - th) - .12); put("dark", "tag", sol(c, 1.9, .3), (c[0] - 3, c[0] + 3, c[1] - 1, c[1] + 1, c[2] - 3, c[2] + 3), .11, 300, lin(SUN))
            band = lambda p: np.maximum(np.maximum(np.abs(length(p[0] * .96, (p[1] - .6)) - 8.9) - .55, np.abs(p[2] - 153.4 - .12 * (p[1] - 2)) - 1.0), -p[1] - 2.0) - .15; put("dark", "collar", band, (-11, 11, -4, 11, 150, 157), .22, 900, lin(LILAC))                 # headphones round her neck
            def lathe(o, n, prof, c, name="collar", m=26):
                n = n / np.linalg.norm(n); e1 = np.cross(n, A(0, 0, 1)); e1 /= np.linalg.norm(e1); e2 = np.cross(e1, n); a = np.linspace(0, 2 * np.pi, m, False); R = np.array(prof, float); k = len(R)
                v = (o + n * R[:, None, 1:] + R[:, None, :1] * (np.cos(a)[None, :, None] * e1 + np.sin(a)[None, :, None] * e2)).reshape(-1, 3); i, j = np.meshgrid(np.arange(k - 1), np.arange(m), indexing="ij"); q = lambda i, j: i * m + j % m
                f = np.concatenate([np.stack([q(i, j), q(i + 1, j), q(i + 1, j + 1)], -1).reshape(-1, 3), np.stack([q(i, j), q(i + 1, j + 1), q(i, j + 1)], -1).reshape(-1, 3)]); add("dark", name, v, f, smooth(v, f), None, c); return e1, e2, n
            def badge(o, e1, e2, n, r, th, c, name, h=.12):
                fn = lambda p: np.maximum(-star5(sum((p[i] - o[i]) * e1[i] for i in range(3)), sum((p[i] - o[i]) * e2[i] for i in range(3)), r) * .9, np.abs(sum((p[i] - o[i]) * n[i] for i in range(3))) - th) - .10
                put("dark", name, fn, (o[0] - r - .6, o[0] + r + .6, o[1] - r - .6, o[1] + r + .6, o[2] - r - .6, o[2] + r + .6), h, 380, c)
            for s in (1, -1):
                o, n = A(8.3 * s, -8.4, 149.8), A(.62 * s, -.78, .14)
                e1, e2, n = lathe(o, n, [(0, 2.35), (2.7, 2.35), (2.95, 2.2), (3.1, 1.95), (3.9, 1.85), (4.5, 1.35), (4.75, .6), (4.7, -.1), (4.4, -.35)], lin(LILAC)); lathe(o, n, [(4.35, -.3), (4.6, -.9), (4.4, -1.6), (3.7, -2.0), (2.7, -1.8), (2.3, -1.1), (0, -1.0)], lin(BLACK * 1.4)); badge(o + n * 2.4, e1, e2, n, 1.9, .22, lin(SUN), "collar")
            def clip(j, at, side, kind, c, tilt):                                                # clips in her hair, lying on its surface
                C, O = comb(j, side); i = int(at * 30); o, n = (C[i] + O[i] * 1.15) * build.HS + build.HO, O[i] + A(0, -.35, 0); n /= np.linalg.norm(n); e1 = np.cross(n, A(0, 0, 1)); e1 /= np.linalg.norm(e1); e2 = np.cross(e1, n); e1, e2 = e1 * np.cos(tilt) + e2 * np.sin(tilt), e2 * np.cos(tilt) - e1 * np.sin(tilt)
                if kind == "star": return badge(o + n * .3, e1, e2, n, 2.7, .5, c, "clip")
                a = np.linspace(0, 2 * np.pi, 28, False); ring = o + (np.cos(a) * .72 + np.sign(np.cos(a)) * 1.35 * np.minimum(1, np.abs(np.cos(a)) * 4))[:, None] * e1 + (np.sin(a) * .78)[:, None] * e2; P = np.vstack([ring, ring[:2]]); T = np.roll(ring, -1, 0) - np.roll(ring, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); b = np.linspace(0, 2 * np.pi, 7, False); B = np.cross(T, n)
                v = (ring[:, None] + .30 * np.cos(b)[None, :, None] * n + .30 * np.sin(b)[None, :, None] * B[:, None]).reshape(-1, 3); i, j = np.meshgrid(np.arange(28), np.arange(7), indexing="ij"); q = lambda i, j: (i % 28) * 7 + j % 7; f = np.concatenate([np.stack([q(i, j), q(i + 1, j), q(i + 1, j + 1)], -1).reshape(-1, 3), np.stack([q(i, j), q(i + 1, j + 1), q(i, j + 1)], -1).reshape(-1, 3)]); add("dark", "clip", v, f, smooth(v, f), None, c)
            clip(.13, .20, -1, "star", lin(SUN), .3); clip(.06, .285, -1, "bar", lin(LILAC), .45); clip(.05, .335, -1, "bar", lin(LILAC), .45); clip(.06, .285, 1, "bar", lin(LILAC), -.45); clip(.05, .335, 1, "bar", lin(LILAC), -.45)
            k = np.linspace(0, 1, 12); path = np.stack([9.5 + 3.6 * k, -11.4 - 1.2 * np.sin(k * 3), 113 - 13 * k], 1); v, f = limbs.chain_links(path, .7, .2); add("metal", "hipchain", v, f, smooth(v, f), None, (.5, .5, .56)); put("dark", "hipchain", sol(A(13.2, -12.6, 96.6), 3.3, .8), (8, 18, -15, -10, 92, 102), .16, 420, lin(SUN))
        else:
            e = necklace(6.2, 156.6, 131.5, .46, .16, (.50, .44, .32), 1); c = e + A(0, -.5, -3.6); pad = lambda p: np.maximum(length(np.maximum(np.abs(p[0] - c[0]) - 1.7, 0), np.maximum(np.abs(p[2] - c[2]) - 2.6, 0)) - 1.0, np.abs(p[1] - c[1]) - .4); put("dark", "tag", pad, (-4, 4, c[1] - 1, c[1] + 1, c[2] - 5, c[2] + 5), .15, 400, lin(BLACK))
            shield = lambda p: np.maximum(np.maximum((lambda a, r: r - 2.15 - .28 * np.cos(a * 8))(np.arctan2(p[0] - c[0], p[2] - c[2]), length((p[0] - c[0]) * 1.12, (p[2] - c[2]) * .86)), np.abs(p[1] - c[1] + .5) - .32), -9 + 0 * p[0]) - .22 * step(1.3, .9, length(p[0] - c[0], p[2] - c[2])); put("metal", "tag", shield, (-4, 4, c[1] - 1.6, c[1] + .4, c[2] - 4, c[2] + 4), .12, 500, (.72, .44, .10))
    Y, X = np.mgrid[0:256, 0:256]; a = (X % 128) / 128 * 2 * np.pi; s = .5 + .25 * np.cos(a * 4 + .8 * np.sin(Y * .06)) + .25 * np.cos(a * 9); shine = np.exp(-((np.sin(a) - .8) / .35) ** 2) * (.55 + .45 * np.sin(Y / 256 * 9.4 + .6)); c = HAIR * (.72 + .40 * s)[..., None] + (HAIR * .7 + (A(26, 16, 18) if LEX else A(14, 12, 18))) * (shine * (.5 + .5 * s))[..., None]
    if LEX: dye = np.where(X < 128, step(178, 250, Y) * .9, .95 * step(70, 135, Y))[..., None]; c = c * (1 - dye) + LILAC * (.62 + .30 * s + .25 * shine)[..., None] * dye
    Image.fromarray(np.clip(c, 0, 255).astype("u1")).save(out + WHO + "_loc.png")
    build.make(d, P, {"_body": look}, extras, out + WHO, size); print(WHO, round(time.time() - t0), "s")


if __name__ == "__main__": main(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 2048)
