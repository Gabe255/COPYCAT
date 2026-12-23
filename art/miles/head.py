"""Miles's head. Origin between the eyes' height and the middle of the skull; cm; faces -Y."""
import numpy as np
from sdf import *

def shorten(z):
    """How far below the mouth, eased in: used to give him a short, strong lower face."""
    return -.5 * np.log1p(np.exp(-np.clip((z + 6.9) / .5, -60, 60)))


EYE = np.array([3.95, -4.78, -.05])   # eyeball centre (mirrored in x)
EYE_R = 2.6
LOFT = rows([  # z, half width, front y, back y, roundness: a wide square jaw under strong cheekbones
    (-12.7, 1.9, -7.1, -2.5, 2.3),
    (-12.0, 3.1, -8.4, -1.2, 2.5),
    (-10.8, 4.5, -8.8, 0.4, 2.5),
    (-9.3, 5.6, -8.65, 2.2, 2.45),
    (-7.6, 6.35, -8.45, 4.0, 2.45),
    (-5.6, 6.8, -8.4, 5.8, 2.45),
    (-3.0, 7.2, -8.35, 7.6, 2.5),
    (0.0, 7.3, -8.3, 8.9, 2.6),
    (3.0, 7.3, -8.4, 9.5, 2.45),
    (6.0, 7.0, -7.85, 9.4, 2.15),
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


EYE_W = 2.1


def eyelid_heights(u, up=.40, lo=.64):
    """Narrow, half-lidded: heavy flat upper lid, almost level."""
    hu = up * (1 - np.abs(u) ** 3.4) ** .8 * (1 + .10 * u) + .25 * u
    hl = -lo * (1 - np.abs(u) ** 2.0) ** .85 * (1 + .25 * u) + .25 * u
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
    # stylised: big flat planes, no sockets, bags or folds
    d = d - clay((5.7, -5.6, -1.7), (1.7, 2.2, 1.3), .30)       # cheekbone corner
    d = d - clay((3.0, -8.1, 1.9), (3.0, 1.8, .9), .46)         # brow shelf
    d = d + clay((3.4, -8.0, .5), (2.4, 1.8, 1.0), .16)
    d = d - clay((1.9, -8.4, -11.2), (1.5, 1.6, 1.0), .42)       # chin
    d = d - clay((0, -8.3, -6.2), (2.4, 1.6, 1.6), .28)         # mouth sits on a soft mound
    d = d + clay((0, -8.9, -8.6), (2.4, 1.4, .6), .22)          # hollow under the lower lip
    # small wedge nose, wide at the bottom
    bridge = chain(m, [(0, -7.6, 1.2, .40), (0, -8.15, -.6, .52), (0, -9.05, -2.0, .84)], .8)
    tip = ellipsoid(m, (0, -9.35, -2.7), (1.22, 1.05, .98))
    wing = ellipsoid(m, (1.42, -8.5, -2.95), (.80, 1.0, .74))
    d = smin(d, smin(smin(bridge, tip, .6), wing, .45), .55)
    d = smax(d, -ellipsoid(m, (.82, -8.85, -3.62), (.46, .60, .32)), .14)
    # lips: a full bulge between drawn borders, with a crisp edge to the skin
    zu, zm, zl = lip_curves(ax)
    on = step(-4.6, -5.6, y) * step(MOUTH, MOUTH - .5, ax)
    full = np.clip(1 - (ax / MOUTH) ** 2, 0, 1) ** .55
    su, sl = np.clip((z - zm) / (zu - zm + 1e-3), 0, 1.6), np.clip((zm - z) / (zm - zl + 1e-3), 0, 1.6)
    hump = lambda q, peak: step(1.10, .82, q) * (.30 + .70 * np.sin(np.pi * np.clip(q, 0, 1) ** peak))
    d = d - on * full * (.46 * hump(su, .8) * (z >= zm) + .60 * hump(sl, .7) * (z < zm))
    d = d + gauss(m, (MOUTH, -7.6, -7.0), (.5, 1.0, .5)) * .16                               # tucked corners
    slit = np.maximum(np.abs(z - zm) - GAP, np.maximum(ax - MOUTH + .12, y + 5.4))
    bag = ellipsoid(m, (0, -6.1, -6.4), (3.1, 2.1, 1.2))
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
        n = chain(real, [(0, 1.9, -5.5, 5.3), (0, 2.1, -12, 5.3), (0, 2.8, -19, 6.2)], .5) - gauss(real, (0, -3.3, -14.6), (1.0, 1.4, 1.2)) * .7      # with an adam's apple
        d = smin(d, n, .7)
        d = np.maximum(d, -18.5 - real[2])
    return d


MOUTH, GAP = 3.15, .085     # half width of the mouth; the cut between the lips, closed again by close_mouth()


def lip_curves(ax):
    """Upper border, line between the lips, lower border (before the lower face is shortened)."""
    t = np.clip(ax / MOUTH, 0, 1)
    zu = -5.05 + .07 * np.exp(-((ax - .7) / .45) ** 2) - .08 * np.exp(-(ax / .35) ** 2) - 1.82 * t ** 1.6
    zm = -6.25 - .62 * t ** 2
    zl = -7.50 + .63 * t ** 2.4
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
    """Dark edge of the upper lid; no lash wing."""
    ax = np.abs(p[0])
    ex, ey, ez = ax - EYE[0], p[1] - EYE[1], p[2] - EYE[2]
    r = length(ex, ey, ez)
    u = ex / EYE_W
    hu, _ = eyelid_heights(np.clip(u, -1, 1))
    hu = hu + np.maximum(u - 1, 0) * .5 + .08
    w = .11 + .05 * step(-1.0, .5, u) - .12 * step(.92, 1.14, u)
    e = np.maximum(np.abs(ez - hu - .03) - w, np.maximum(np.abs(u - .05) - 1.08, ey))
    return smax(e, np.abs(r - (EYE_R + .27)) - .11, .06)


def brow(p):
    """Thick block brows, a little higher at the outer third."""
    x, y, z = p
    ax = np.abs(x)
    t = np.clip((ax - 1.2) / (6.7 - 1.2), 0, 1)
    mid = 2.42 + .34 * np.sin(np.minimum(t / .8, 1) * np.pi / 2) - .30 * step(.75, 1, t)
    h = .69 - .05 * t - .30 * step(.72, 1, t)
    e = np.maximum(np.abs(z - mid) - h, np.maximum(1.15 - .15 * (z - mid) - ax, ax - 6.7))
    s = head(p, neck=False)
    return smax(smax(e, s - .24, .10), -s - .25, .05)


if __name__ == "__main__":
    import sys, time
    t = time.time()
    h = float(sys.argv[2]) if len(sys.argv) > 2 else .16
    xs = spaced(0, 10.5, h * 1.5, (0, 5.4, h)); xs = np.r_[-xs[:0:-1], xs]
    ys = spaced(-12, 11, h * 1.7, (-11, -7.0, h)); zs = spaced(-19, 13, h * 1.6, (-7.8, 1.2, h * .7))
    v, f = mesh(head, xs, ys, zs)
    v = close_mouth(v)
    lm, isup = lip_mask(v)
    col = np.array([156, 91, 58.]) * (1 - lm[:, None]) + np.where(isup[:, None], [104, 55, 42.], [146, 82, 60.]) * lm[:, None]
    bv, bf = mesh(brow, spaced(-6.9, 6.9, h), spaced(-10.5, -3, h), spaced(.9, 4.4, h * .7))
    lv, lf = mesh(lash, spaced(-7, 7, h * .5), spaced(-8.4, -4, h * .5), spaced(-1.2, 1.9, h * .4))
    out = dict(center=np.array([0, 0, -2.0]), extent=31.0, head_v=v, head_f=f, head_c=col, brow_v=bv, brow_f=bf, brow_c=np.array([28, 20, 22.]), lash_v=lv, lash_f=lf, lash_c=np.array([16, 11, 13.]))
    import trimesh
    s = trimesh.creation.icosphere(6, EYE_R)
    for n, sx in (("eyeL", 1), ("eyeR", -1)):
        ev = np.asarray(s.vertices) + EYE * [sx, 1, 1]
        dirv = np.asarray(s.vertices) / EYE_R
        look = np.array([-.0 * sx, -1, .02]); look /= np.linalg.norm(look)
        ang = np.degrees(np.arccos(np.clip(dirv @ look, -1, 1)))
        c = np.full((len(ev), 3), 240.); c[ang < 27] = (44, 24, 18); c[ang < 24] = (104, 58, 34); c[ang < 12] = (14, 10, 11)
        c[dirv[:, 2] * EYE_R > .30] *= .72                                             # shadow of the lid
        hi = np.array([-.17, -1, .10]); hi /= np.linalg.norm(hi); c[dirv @ hi > np.cos(np.radians(4.5))] = 255
        out[n + "_v"], out[n + "_f"], out[n + "_c"] = ev, np.asarray(s.faces), c
    np.savez(sys.argv[1], **out)
    print(len(v), len(f), round(time.time() - t, 1), "s")
