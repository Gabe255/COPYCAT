"""Miles's head. Origin between the eyes' height and the middle of the skull; cm; faces -Y."""
import numpy as np
from sdf import *

def shorten(z):
    """How far below the mouth, eased in: used to give him a short, strong lower face."""
    return -.5 * np.log1p(np.exp(-np.clip((z + 6.9) / .5, -60, 60)))


EYE = np.array([3.25, -5.85, 0.0])   # eyeball centre (mirrored in x)
EYE_R = 1.9
LOFT = rows([  # z, half width, front y, back y, roundness
    (-12.7, 1.4, -6.6, -2.5, 2.0),
    (-12.0, 2.75, -7.85, -1.4, 2.2),
    (-10.8, 3.85, -8.4, 0.0, 2.35),
    (-9.3, 4.75, -8.4, 1.5, 2.4),
    (-7.6, 5.65, -8.3, 3.0, 2.4),
    (-5.6, 6.35, -8.3, 5.0, 2.35),
    (-3.0, 6.85, -8.2, 7.2, 2.3),
    (0.0, 7.05, -8.15, 8.9, 2.3),
    (3.0, 7.1, -8.35, 9.5, 2.25),
    (6.0, 6.95, -7.85, 9.4, 2.15),
    (8.5, 6.1, -6.3, 8.3, 2.05),
    (10.4, 4.6, -4.2, 6.6, 2.0),
    (11.6, 2.9, -2.0, 4.6, 2.0),
    (12.3, 1.2, -.2, 2.6, 2.0)])


def loft(p):
    x, y, z = p
    w, a, b, n = LOFT(z)
    c, d = (a + b) / 2, (b - a) / 2
    r = (np.abs(x / w) ** n + np.abs((y - c) / d) ** n + 1e-9) ** (1 / n)
    side = (r - 1) * np.minimum(w, d) * .93
    return smax(side, np.maximum(z - 12.0, -12.35 - z), 1.6)


def arc(p, pts, n=20):
    """Smooth tube through a few control points."""
    t = np.linspace(0, 1, len(pts))
    f = PchipInterpolator(t, np.asarray(pts, float))
    return chain(p, [tuple(r) for r in f(np.linspace(0, 1, n))])


def ear(p):
    """Ear on the +x side: a tilted cup with a rolled rim."""
    # local frame: u back, v up, n outwards
    c = np.array([6.85, 1.7, -1.5])
    back, tilt = np.radians(27), np.radians(12)
    n = np.array([np.cos(back), -np.sin(back), 0.0])
    u = np.array([np.sin(back), np.cos(back), 0.0])
    v = np.array([0, 0, 1.0])
    u, v = u * np.cos(tilt) - v * np.sin(tilt), v * np.cos(tilt) + u * np.sin(tilt)
    q = [p[i] - c[i] for i in range(3)]
    l = [sum(q[i] * a[i] for i in range(3)) for a in (u, v, n)]
    cup = ellipsoid(l, (.2, .2, .05), (1.55, 2.6, .8))
    cup = smax(cup, -ellipsoid(l, (-.05, -.15, 1.3), (.95, 1.6, 1.15)), .35)
    t = np.linspace(0, 1, 34)
    ang = np.radians(205 - 285 * t)
    pts = np.stack([.25 + 1.45 * np.cos(ang), .45 + 2.35 * np.sin(ang), .25 + .7 * np.sin(np.pi * np.minimum(t * 1.25, 1) ** .7) ** .8, .30 + .12 * np.sin(np.pi * t)], 1)
    rim = chain(l, [tuple(r) for r in pts])
    fold = arc(l, [(.05, 1.75, .45, .18), (.7, 1.05, .66, .27), (.8, 0, .68, .27), (.3, -1.05, .5, .22)])
    lobe = ellipsoid(l, (.05, -2.2, .3), (.85, .95, .45))
    tragus = ellipsoid(l, (-1.0, -.5, .45), (.4, .6, .4))
    d = smin(cup, rim, .4)
    d = smin(d, fold, .35)
    d = smin(d, lobe, .6)
    return smin(d, tragus, .35)


EYE_W = 1.95


def eyelid_heights(u, up=.80, lo=.60):
    """Almond opening: upper and lower lid height at u (-1 inner corner, 1 outer corner)."""
    hu = up * (1 - np.abs(u) ** 2.6) ** .75 * (1 + .16 * u) + .22 * u - .02
    hl = -lo * (1 - np.abs(u) ** 2.2) ** .9 * (1 + .22 * u) + .22 * u - .02
    return hu, hl


def head(p, neck=True):
    x, y, z = p
    ax = np.sqrt(x * x + .01)   # mirrored, soft on the middle line
    m = [ax, y, z]
    real = m
    low = shorten(z)
    z = z + low * .30           # short, strong lower face
    m = [ax * (1 - low * .012), y, z]
    d = loft([x * (1 - low * .012), y, z])
    clay = lambda c, r, h: gauss(m, c, r) * h
    d = d - clay((5.5, -5.4, -1.9), (2.0, 2.4, 1.5), .40)       # cheekbone
    d = d + clay((5.0, -6.6, -5.8), (1.7, 2.4, 2.1), .30)       # hollow under it
    d = d - clay((3.0, -8.2, 2.0), (2.7, 1.8, 1.1), .30)        # brow bone
    d = d + clay((0, -8.6, 1.5), (1.0, 1.4, 1.1), .10)
    d = d + clay((1.5, -8.2, .1), (.8, 1.5, 1.2), .40)          # inner eye corner
    d = d + clay((3.3, -8.2, .1), (2.2, 1.8, 1.3), .34)         # eye socket
    d = d - clay((3.4, -7.6, -2.6), (1.9, 1.4, 1.3), .10)       # soft cheek under the eye
    d = d - clay((5.35, .2, -7.8), (1.5, 2.6, 1.6), .42)        # jaw corner
    d = d - clay((1.6, -8.2, -11.1), (1.2, 1.5, 1.0), .42)     # square chin
    d = d + clay((0, -8.9, -8.6), (2.2, 1.5, .6), .26)          # under the lower lip
    d = d - clay((0, -8.3, -6.2), (2.9, 1.8, 1.8), .50)         # muzzle
    # nose
    bridge = chain(m, [(0, -7.7, 1.9, .62), (0, -8.35, .3, .56), (0, -9.05, -1.3, .66), (0, -9.6, -2.3, .88)], .8)
    tip = ellipsoid(m, (0, -9.62, -2.72), (1.22, 1.15, .92))
    ball = ellipsoid(m, (.5, -9.8, -2.74), (.78, .82, .76))
    wing = ellipsoid(m, (1.52, -8.6, -3.05), (.84, 1.15, .74))
    base = ellipsoid(m, (0, -8.8, -3.3), (1.55, 1.2, .5))
    nose = smin(smin(smin(bridge, tip, .9), ball, .6), base, .5)
    nose = smin(nose, wing, .6)
    d = smin(d, nose, .9)
    d = smax(d, -ellipsoid(m, (.8, -8.98, -3.82), (.5, .78, .42)), .25)    # nostril
    d = d + clay((0, -9.0, -4.7), (.3, .9, .6), .14)             # philtrum
    # lips: a full bulge between drawn borders, with a crisp edge to the skin
    zu, zm, zl = lip_curves(ax)
    on = step(-4.6, -5.6, y) * step(MOUTH, MOUTH - .5, ax)
    full = np.clip(1 - (ax / MOUTH) ** 2, 0, 1) ** .55
    su, sl = np.clip((z - zm) / (zu - zm + 1e-3), 0, 1.6), np.clip((zm - z) / (zm - zl + 1e-3), 0, 1.6)
    hump = lambda q, peak: step(1.10, .82, q) * (.30 + .70 * np.sin(np.pi * np.clip(q, 0, 1) ** peak))
    d = d - on * full * (.62 * hump(su, .75) * (z >= zm) + .84 * hump(sl, .62) * (z < zm))
    d = d - on * .16 * np.exp(-((ax) / .5) ** 2) * np.exp(-((z - zm - .25) / .28) ** 2)      # middle of the upper lip
    d = d + gauss(m, (MOUTH, -7.4, -6.42), (.55, 1.0, .5)) * .12                               # tucked corners
    slit = np.maximum(np.abs(z - zm) - GAP, np.maximum(ax - MOUTH + .12, y + 5.4))
    bag = ellipsoid(m, (0, -6.1, -6.3), (2.6, 2.1, 1.2))
    d = smax(d, -np.minimum(slit, bag), .09)
    # eyelids wrap the eyeball, then the almond opening is cut
    ex, ey, ez = ax - EYE[0], y - EYE[1], z - EYE[2]
    r = length(ex, ey, ez)
    u = ex / EYE_W
    hu, hl = eyelid_heights(np.clip(u, -1, 1))
    lid = np.maximum(np.abs(r - (EYE_R + .15)) - .13, ey + .1)
    d = smin(d, lid, .5)
    front = np.where(ey < 0, -9, 9)
    d = d + .13 * np.exp(-((ez - hu - .46) / .13) ** 2) * step(1.05, .75, np.abs(u)) * step(1.2, .5, np.abs(r - EYE_R - .3)) * (ey < 0)
    opening = np.maximum(np.maximum(ez - hu, hl - ez), np.maximum(np.abs(ex) - EYE_W, front))
    d = smax(d, -np.maximum(opening, r - 3.4), .07)
    d = np.maximum(d, -(r - (EYE_R + .02)))
    d = smin(d, ear(m), .4)
    if neck:
        n = chain(real, [(0, 2.0, -5.5, 4.9), (0, 2.3, -12, 4.75), (0, 3.2, -19, 5.4)], .5)
        cord = capsule(real, (4.7, 1.8, -7), (1.3, -1.9, -18.0), .6, .8)
        n = smin(n, cord, 1.5)
        n = n - gauss(real, (0, -2.9, -14.0), (.9, 1.4, 1.2)) * .3
        d = smin(d, n, .7)
        d = np.maximum(d, -18.5 - real[2])
    return d


MOUTH, GAP = 2.85, .085     # half width of the mouth; the cut between the lips, closed again by close_mouth()


def lip_curves(ax):
    """Upper border, line between the lips, lower border (before the lower face is shortened)."""
    t = np.clip(ax / MOUTH, 0, 1)
    zu = -5.28 + .20 * np.exp(-((ax - .62) / .42) ** 2) - .16 * np.exp(-(ax / .3) ** 2) - 1.05 * t ** 1.9
    zm = -6.22 - .10 * np.exp(-(ax / .55) ** 2) + .07 * np.exp(-((ax - 1.25) / .6) ** 2) - .17 * t ** 3
    zl = -7.72 + 1.24 * t ** 2.4
    return zu, zm, zl


def lip_mask(v):
    """0..1 lip colour and whether it is the upper lip, for points in head space."""
    ax, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2]
    low = shorten(z); z = z + low * .30
    zu, zm, zl = lip_curves(ax)
    m = step(zu + .06, zu - .10, z) * step(zl - .10, zl + .08, z) * step(MOUTH, MOUTH - .3, ax) * (y < -5.4)
    return m, z > zm


def close_mouth(v):
    """Bring the two sides of the cut together; the split stays, so the mouth can still open."""
    v = v.copy()
    ax, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2]
    zz = z + shorten(z) * .30
    _, zm, _ = lip_curves(ax)
    k = zz - zm
    pull = (GAP - .012) * np.exp(-np.maximum(np.abs(k) - GAP, 0) / .45) * step(MOUTH + .1, MOUTH - .35, ax) * (y < -5.2)
    v[:, 2] = z - np.sign(k) * pull
    return v


def lash(p):
    """Dark upper lash line with a small wing at the outer corner."""
    ax = np.abs(p[0])
    ex, ey, ez = ax - EYE[0], p[1] - EYE[1], p[2] - EYE[2]
    r = length(ex, ey, ez)
    u = ex / EYE_W
    hu, _ = eyelid_heights(np.clip(u, -1, 1))
    hu = hu + np.maximum(u - 1, 0) * 1.1
    w = .05 + .11 * step(-1.0, .5, u) * (1 - .95 * step(.95, 1.2, u))
    e = np.maximum(np.abs(ez - hu - .03) - w, np.maximum(np.abs(u - .1) - 1.08, ey))
    return smax(e, np.abs(r - (EYE_R + .27)) - .11, .06)


def brow(p):
    """Thick block brows, a little higher at the outer third."""
    x, y, z = p
    ax = np.abs(x)
    t = np.clip((ax - 1.15) / (5.75 - 1.15), 0, 1)
    mid = 1.92 + .52 * np.sin(np.minimum(t / .7, 1) * np.pi / 2) - .62 * step(.6, 1, t)
    h = .74 - .08 * t - .42 * step(.62, 1, t)
    e = np.maximum(np.abs(z - mid) - h, np.maximum(1.12 + .2 * (z - mid) - ax, ax - 5.8))
    s = head(p, neck=False)
    return smax(smax(e, s - .20, .16), -s - .25, .05)


if __name__ == "__main__":
    import sys, time
    t = time.time()
    h = float(sys.argv[2]) if len(sys.argv) > 2 else .16
    xs = spaced(0, 10.5, h * 1.5, (0, 5.4, h)); xs = np.r_[-xs[:0:-1], xs]
    ys = spaced(-12, 11, h * 1.7, (-11, -7.0, h)); zs = spaced(-19, 13, h * 1.6, (-7.8, 1.2, h * .7))
    v, f = mesh(head, xs, ys, zs)
    v = close_mouth(v)
    lm, isup = lip_mask(v)
    col = np.array([150, 88, 58.]) * (1 - lm[:, None]) + np.where(isup[:, None], [112, 62, 45.], [142, 82, 60.]) * lm[:, None]
    bv, bf = mesh(brow, spaced(-6.3, 6.3, h), spaced(-10.5, -3, h), spaced(.6, 3.8, h * .7))
    lv, lf = mesh(lash, spaced(-6, 6, h * .5), spaced(-8.4, -5, h * .5), spaced(-.9, 1.6, h * .4))
    out = dict(center=np.array([0, 0, -2.0]), extent=31.0, head_v=v, head_f=f, head_c=col, brow_v=bv, brow_f=bf, brow_c=np.array([28, 20, 22.]), lash_v=lv, lash_f=lf, lash_c=np.array([16, 11, 13.]))
    import trimesh
    s = trimesh.creation.icosphere(4, EYE_R)
    for n, sx in (("eyeL", 1), ("eyeR", -1)):
        ev = np.asarray(s.vertices) + EYE * [sx, 1, 1]
        dirv = np.asarray(s.vertices) / EYE_R
        look = np.array([-.0 * sx, -1, .02]); look /= np.linalg.norm(look)
        ang = np.degrees(np.arccos(np.clip(dirv @ look, -1, 1)))
        c = np.full((len(ev), 3), 238.); c[ang < 27] = (74, 44, 30); c[ang < 13] = (12, 9, 10)
        out[n + "_v"], out[n + "_f"], out[n + "_c"] = ev, np.asarray(s.faces), c
    np.savez(sys.argv[1], **out)
    print(len(v), len(f), round(time.time() - t, 1), "s")
