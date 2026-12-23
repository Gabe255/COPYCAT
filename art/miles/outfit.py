"""Miles's base outfit in world space (cm, soles on z = 0, faces -Y, arms 27 degrees out from the body)."""
import numpy as np
from sdf import *

SH, EL, WR = np.array([16.4, 1.0, 143.6]), np.array([29.6, 1.8, 121.2]), np.array([39.6, -1.4, 98.0])
HIP, KNEE, ANK = np.array([9.5, .5, 95.0]), np.array([12.2, -.6, 51.0]), np.array([14.2, 1.8, 10.5])


def pinch(t):
    """Cloth wave: soft rounded ridges, tight valleys. Period 1, range 0..1."""
    return np.abs(np.sin(np.pi * t)) ** .7


def noise(p, k, seed=0):
    """Smooth 0..1 variation that breaks folds up so no two look alike."""
    x, y, z = (q * k for q in p)
    n = np.sin(x * 1.3 + 1.7 * np.sin(y * .9 + seed) + seed * 2.1) + np.sin(y * 1.1 + 1.5 * np.sin(z * .8 + seed * 1.3)) + np.sin(z * 1.2 + 1.6 * np.sin(x * .7 - seed) + seed)
    return step(-1.5, 1.5, n)


def arm(p):
    """Position along the arm (0 shoulder, 1 elbow, 2 wrist), distance from its axis and angle around it."""
    q = [np.abs(p[0]), p[1], p[2]]
    best = None
    for i, (a, b) in enumerate(((SH, EL), (EL, WR))):
        ab = b - a
        t = sum((q[k] - a[k]) * ab[k] for k in range(3)) / (ab @ ab)
        tc = np.clip(t, -9 if i == 0 else 0, 1 if i == 0 else 9)
        c = [q[k] - a[k] - ab[k] * tc for k in range(3)]
        r = length(*c)
        up = c[0] * .89 + c[2] * .45
        if best is None:
            best = [tc, r, up, c[1]]
        else:
            m = r < best[1]
            best = [np.where(m, i + tc, best[0]), np.minimum(r, best[1]), np.where(m, up, best[2]), np.where(m, c[1], best[3])]
    return best[0], best[1], np.arctan2(best[3], best[2])   # angle: 0 top, + back, - front


TORSO = rows([  # z, half width, front y, back y, roundness
    (104, 15.6, -11.0, 11.4, 2.5), (108.5, 15.9, -11.2, 11.8, 2.5), (110.5, 17.4, -12.6, 13.2, 2.5), (114, 18.9, -13.6, 14.4, 2.5), (121, 19.2, -13.6, 14.5, 2.5),
    (131, 19.4, -13.3, 14.2, 2.5), (140, 19.6, -12.6, 13.6, 2.4), (146, 19.2, -11.4, 12.4, 2.3), (150, 16.8, -10.0, 11.0, 2.2), (154, 12.4, -8.4, 9.4, 2.1), (158, 7.6, -6.8, 7.8, 2.0)])


def section(p, table, inset=0.0):
    x, y, z = p
    w, a, b, n = table(z)
    w, c, d = w - inset, (a + b) / 2, (b - a) / 2 - inset
    r = (np.abs(x / w) ** n + np.abs((y - c) / d) ** n + 1e-9) ** (1 / n)
    return (r - 1) * np.minimum(w, d)


SLEEVE = rows([(-.5, 8.2), (0, 8.7), (.45, 9.1), (.85, 9.0), (1.1, 9.0), (1.45, 9.7), (1.66, 9.2), (1.78, 6.3), (1.86, 4.9), (2.05, 4.7)])


def opening(z):
    """Half width of the open front."""
    return np.interp(z, [104, 112, 140, 152, 160], [5.6, 5.4, 4.6, 4.4, 5.0])


def jacket_form(p, inset=0.0):
    x, y, z = p
    s = np.sign(x)
    body = section(p, TORSO, inset)
    ang = np.arctan2(x, -y)
    # drape: soft verticals above the hem, a few diagonals under the arms
    hem = step(130, 112, z) * step(108.5, 111, z)
    body = body - hem * .75 * (pinch(ang * 2.9 + .35 * np.sin(z * .16 + s) + .2) - .6)
    diag = step(16, 8, np.abs(z - 128)) * step(.5, 1.2, np.abs(ang)) * step(2.9, 2.2, np.abs(ang))
    body = body - diag * .8 * noise(p, .13, 3.0) * (pinch((z - np.abs(x) * .75) * .115 + .2 * np.sin(y * .25 + s)) - .6)
    t, r, a = arm(p)
    rad = SLEEVE(t)[0] - inset
    # sleeve folds: tight at the elbow and piled above the cuff
    e = np.exp(-((t - 1.0) / .22) ** 2) * (.45 + .55 * step(-.2, .9, np.cos(a - np.pi)))
    c = step(1.25, 1.55, t) * step(1.76, 1.62, t)
    m = step(.15, .5, t) * step(.95, .6, t)
    var = noise(p, .16, 1.0)
    f = e * 1.5 * (pinch(t * 3.9 + .55 * np.sin(a + s * .8) + .1 * s) - .6) * (.35 + .9 * var)
    f = f + c * 1.7 * (pinch(t * 4.3 + .50 * np.sin(a * 1 + 1.1 * s) + .20 * np.sin(2 * a)) - .55) * (.35 + .9 * noise(p, .14, 2.0))
    f = f + m * .7 * var * (pinch(t * 2.6 + .42 * np.sin(a - .8) + .3 * s) - .6)
    sl = (r - rad) - f * (inset == 0)
    sl = np.maximum(sl, (t - 2.04) * 24)
    d = smin(body, sl, 4.2)
    pit = gauss([np.abs(x), y, z], (19.5, 1.0, 131), (3.5, 9, 6))
    return d + pit * .8


def jacket(p):
    x, y, z = p
    outer = jacket_form(p)
    ax = np.abs(x)
    o = opening(z)
    # raised front edge (zip tape) and rib hem / cuffs
    t, r, a = arm(p)
    edge = np.exp(-((ax - o - 1.0) / .8) ** 2) * (y < 0) * step(20, 14, ax)
    outer = outer - .28 * edge
    rib = step(109.6, 109.0, z) * (ax < 24)
    outer = outer - .16 * rib * np.cos(np.arctan2(x, -y) * 62)
    cuff = step(1.845, 1.86, t)
    outer = outer - .13 * cuff * np.cos(a * 26)
    inner = jacket_form(p, 1.5)
    d = smax(outer, -inner, .35)
    gap = np.maximum(ax - o, y + 1)
    d = smax(d, -gap, .5)
    neck = ellipsoid(p, (0, 0, 162), (13.0, 11.0, 10.5))
    d = smax(d, -neck, .6)
    return smax(d, np.where(ax < 24, 105.2 - z, -9), .1)


def tee(p):
    x, y, z = p
    d = section(p, TORSO, 2.3) - .3 * step(150, 120, z) * (pinch(x * .09 + .25 * np.sin(z * .1)) - .5)
    neck = ellipsoid(p, (0, -2.0, 160.5), (7.6, 10.0, 10.0))
    d = smax(d, -neck, .5)
    return smax(d, np.maximum(107 - z, z - 158), .3)


HEMR = rows([(98, 17.6, -12.4, 13.4, 2.4), (101, 17.6, -12.5, 13.6, 2.4), (104, 17.2, -12.4, 13.3, 2.4), (109, 16.2, -11.6, 12.3, 2.4)])


def hoodie_hem(p):
    x, y, z = p
    ang = np.arctan2(x, -y)
    d = section(p, HEMR) - .45 * (pinch(ang * 1.7 + .3 * np.sin(z * .4)) - .5)
    low = 101.8 + .35 * np.sin(ang * 2 + 1.0) - 1.0 * step(2, 13, y)
    d = smax(np.abs(d + .5) - .75, np.maximum(low - z, z - 108), .4)
    return d


def hood(p):
    x, y, z = p
    ax = np.sqrt(x * x + .3)
    m = [ax, y, z]
    from scipy.interpolate import PchipInterpolator
    pts = np.array([(.4, -12.6, 145.2, .9), (3.0, -12.6, 148.6, 1.9), (7.6, -10.2, 153.6, 3.7), (11.8, -3.6, 157.0, 5.5), (12.2, 4, 159.2, 6.1), (8.4, 10, 160.4, 6.4), (0, 13, 160.8, 6.5)])
    s = np.linspace(0, 1, len(pts)); f = PchipInterpolator(s, pts)
    roll = chain(m, [tuple(r) for r in f(np.linspace(0, 1, 70))])
    bag = ellipsoid(m, (0, 11.5, 154), (12.6, 6.6, 9.0))
    bag = smin(bag, ellipsoid(m, (0, 13.0, 147.5), (7.6, 4.6, 6.2)), 4)
    d = smin(roll, bag, 3.0)
    d = smin(d, capsule(m, (10.8, -2.5, 153.5), (10.6, 7.5, 154), 3.6, 4.4), 3)
    # folds: long arcs that follow the roll round to the back
    d = d + .55 * np.exp(-((z - 157.4 - .34 * y - .02 * ax ** 2) / .75) ** 2) * step(-11, -6, y)
    d = d + .5 * np.exp(-((z - 151.5 - .16 * y + .055 * ax ** 2 * (y > 0)) / .8) ** 2) * step(2, 9, y)
    d = d + .35 * np.exp(-(x / .35) ** 2) * step(6, 12, y) * step(159, 154, z)           # centre seam
    hole = chain(m, [(0, -14.5, 152.6, 2.6), (0, -7.0, 156.5, 6.2), (0, .0, 158.0, 7.7), (0, .8, 170, 10.0)], 2)
    return smax(d, -hole, 1.2)


FOLD, HEM = 1.0, 16.0       # how deep the cloth stacks over the shoes, and where it ends
LEG = rows([  # z, centre x, centre y, half width, half depth
    (15.5, 14.3, 2.0, 6.7, 7.8), (18.5, 14.3, 1.9, 7.4, 8.6), (22, 14.3, 1.2, 10.4, 11.4), (28, 14.3, .6, 12.5, 13.1), (36, 13.8, .4, 12.2, 12.9), (46, 12.8, .2, 10.9, 12.0),
    (56, 11.9, .1, 10.0, 11.4), (68, 10.8, .3, 9.8, 11.6), (80, 10.0, .7, 10.4, 12.4), (90, 8.9, .8, 9.9, 12.6), (98, 8.2, .6, 9.3, 12.2), (104, 7.8, .4, 8.8, 11.6)])


def leg_coords(p):
    ax = np.abs(p[0])
    cx, cy, w, h = LEG(p[2])
    return ax - cx, p[1] - cy, w, h


def jeans(p):
    x, y, z = p
    s = np.sign(x)
    u, v, w, h = leg_coords(p)
    r = (np.abs(u / w) ** 2.25 + np.abs(v / h) ** 2.25 + 1e-9) ** (1 / 2.25)
    d = (r - 1) * np.minimum(w, h)
    a = np.arctan2(u, -v)                     # 0 front, + outside
    wob = .30 * np.sin(a + s * .9) + .14 * np.sin(2 * a - s * .5)
    # stacks over the shoe, broken folds at the knee, pull lines from the crotch
    stack = step(40, 27, z) * step(HEM + 1.5, HEM + 5.5, z)
    knee = np.exp(-((z - 60) / 9) ** 2) * (.4 + .6 * step(-.3, .8, -np.cos(a)))
    v1, v2 = noise(p, .13, 4.0), noise(p, .10, 5.0)
    d = d - 2.0 * FOLD * stack * (pinch(z * .074 + 1.25 * wob + .12 * s) - .55) * (.3 + .9 * v1)
    d = d - .4 * stack * (1 - v1) * (pinch(z * .19 + .5 * np.sin(a * 1.5 + s) + .3) - .55)
    d = d - .8 * knee * v2 * (pinch(z * .085 + 1.9 * wob + .2) - .55)
    d = d - .8 * v2 * step(60, 72, z) * step(94, 82, z) * (pinch((z - 1.2 * np.abs(u + w)) * .075 + .1 * s) - .55) * step(1.2, -.4, u / w)
    # waist block joins the legs
    ax = np.abs(x)
    d = smin(d, smax(section(p, HIPS), 77.5 - z, 3.0), 2.0)
    # side seam and fly
    d = d + .16 * np.exp(-((v - .6) / .32) ** 2) * (u > 0) * step(100, 97, z)
    d = d + .16 * np.exp(-(x / .3) ** 2) * step(86, 90, z)
    d = d - .16 * step(2.9, 2.6, x) * step(-.3, 0, x) * step(88, 90, z) * (y < 0)
    d = smax(d, z - 104.2, .4)
    return smax(d, HEM - z, .7)


HIPS = rows([(74, 9.0, -6.0, 6.5, 2.2), (80, 15.5, -10.5, 11.6, 2.4), (86, 18.2, -11.8, 13.2, 2.4), (92, 18.2, -11.9, 13.4, 2.4), (98, 17.2, -11.6, 12.8, 2.4), (105, 16.0, -11.0, 12.0, 2.4)])


def pocket(p):
    """Cargo pocket on his left thigh: a bellows box with a flap."""
    x, y, z = p
    base = jeans(p)
    def patch(z0, z1, y0, y1, off, k):
        e = np.maximum(np.maximum(z0 - z, z - z1), np.maximum(y0 - y, y - y1))
        return smax(smax(e, base - off, k), -(base + .6), .1)
    body = patch(62.5, 80.5, -6.3, 8.3, 1.45, .8)
    body = body - .25 * np.exp(-((y - 1.0) / .5) ** 2) * 0 + .3 * np.exp(-((y - 1.0) / .35) ** 2) * (z < 77)
    flap = patch(77.2, 82.2, -7.0, 9.0, 2.15, .6)
    d = np.minimum(body, flap)
    return np.where(x > 0, d, np.maximum(d, 5))


if __name__ == "__main__":
    import sys, paint
    from concurrent.futures import ThreadPoolExecutor
    h = float(sys.argv[2]) if len(sys.argv) > 2 else .6
    C = dict(jacket=(78, 38, 108), tee=(22, 20, 25), hem=(232, 216, 186), hood=(236, 222, 194), jeans=(66, 80, 102), pocket=(66, 80, 102))
    B = dict(jacket=(jacket, -51, 51, -18, 19, 93, 161), tee=(tee, -20, 20, -14, 15, 103, 160), hem=(hoodie_hem, -19, 19, -15, 16, 97, 109.5),
             hood=(hood, -19, 19, -17, 21, 139, 169), jeans=(jeans, -30, 30, -18, 19, 14.5, 105.5), pocket=(pocket, 12, 27, -9, 11, 60, 84))
    out = dict(center=np.array([0, 0, 88.]), extent=185.)
    def go(k):
        f, *b = B[k]; g = h * (.6 if k in ("hood", "pocket") else 1)
        return k, mesh(f, *(np.arange(b[i], b[i + 1] + g, g, np.float32) for i in (0, 2, 4)))
    with ThreadPoolExecutor(3) as ex:
        for k, (v, f) in ex.map(go, B):
            out[k + "_v"], out[k + "_f"], out[k + "_c"] = v, f, paint.PAINT[k](v) if k in paint.PAINT else np.array(C[k], float)
            print(k, len(f))
    np.savez(sys.argv[1], **out)
