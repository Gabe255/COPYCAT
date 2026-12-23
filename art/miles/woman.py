"""Woman's base: head and figure, measured from Jade's sheet. Same spaces and skeleton as Miles, own shapes. Head space: cm, eyes at z = 0, faces -Y."""
import numpy as np
from sdf import *
from head import arc, ear
import outfit, paint

EYE, EYE_W, MOUTH, GAP = np.array([3.92, -4.78, 0.0]), 2.02, 2.25, .07
BALL, EYE_R = np.array([2.10, -3.55, 0.0]), 4.0        # a big shallow ball turned to follow the face, so both corners of the eye sit in the skin
SKULL = rows([  # z, half width, front y, back y, roundness; widths below the eyes are measured off Jade's sheet: heart shaped
    (-10.3, .9, -7.1, -4.6, 1.95), (-9.85, 1.85, -7.8, -3.4, 1.92), (-9.2, 2.8, -8.15, -2.2, 1.9), (-8.3, 4.05, -8.32, -.6, 1.9), (-7.5, 5.0, -8.32, 1.2, 1.9), (-6.6, 5.7, -8.28, 3.0, 1.95), (-5.2, 6.2, -8.2, 4.9, 2.05), (-3.0, 6.65, -8.0, 7.2, 2.3),
    (-.6, 6.95, -7.8, 8.6, 2.75), (2.6, 6.95, -7.95, 9.5, 2.65), (6, 6.8, -7.75, 9.5, 2.15), (8.5, 6.1, -6.4, 8.4, 2.05), (10.4, 4.6, -4.3, 6.7, 2.0), (11.6, 2.9, -2.0, 4.6, 2.0), (12.3, 1.2, -.2, 2.6, 2.0)])


def skull(p):
    x, y, z = p; w, a, b, n = SKULL(z); c, d = (a + b) / 2, (b - a) / 2
    r = (np.abs(x / w) ** n + np.abs((y - c) / d) ** n + 1e-9) ** (1 / n)
    return smax((r - 1) * np.minimum(w, d) * .93, np.maximum(z - 12.0, -10.25 - z), 1.6)


def lids(u):
    """Almond eye, outer corner lifted."""
    a = np.abs(u); lift = .30 * u + .10 * u * a
    return .60 * (1 - a ** 2.9) ** .8 * (1 + .16 * u) + lift, -.72 * (1 - a ** 2.0) ** .9 * (1 + .10 * u) + lift


def lips(ax):
    t = np.clip(ax / MOUTH, 0, 1)
    return -4.60 + .16 * np.exp(-((ax - .58) / .36) ** 2) - .10 * np.exp(-(ax / .26) ** 2) - 1.02 * t ** 1.7, -5.66 - .07 * np.exp(-(ax / .5) ** 2) - .06 * t ** 2, -7.12 + 1.38 * t ** 2.3


def head(p, neck=True):
    x, y, z = p; ax = np.sqrt(x * x + .01); m = [ax, y, z]; clay = lambda c, r, h: gauss(m, c, r) * h
    d = skull(p)
    d = d - clay((4.9, -6.2, -3.0), (2.2, 2.2, 1.9), .42) - clay((0, -7.9, -8.75), (1.4, 1.5, .9), .30) - clay((0, -7.9, -5.8), (2.4, 1.7, 1.6), .34) - clay((3.4, -7.8, 2.7), (2.8, 1.8, 1.1), .20)
    d = d + clay((0, -8.6, -7.72), (1.8, 1.3, .4), .18)
    # small lifted nose
    d = smin(d, smin(smin(chain(m, [(0, -7.35, .9, .40), (0, -7.62, -.9, .52), (0, -8.50, -2.35, .70)], .8), ellipsoid(m, (0, -9.15, -2.92), (.88, .84, .70)), .7), ellipsoid(m, (.88, -8.4, -3.08), (.52, .76, .48)), .62), .9)
    d = smax(d, -ellipsoid(m, (.52, -8.72, -3.62), (.28, .42, .18)), .12)
    # full lips
    zu, zm, zl = lips(ax); on = step(-4.6, -5.6, y) * step(MOUTH, MOUTH - .45, ax); full = np.clip(1 - (ax / MOUTH) ** 2, 0, 1) ** .55
    su, sl = np.clip((z - zm) / (zu - zm + 1e-3), 0, 1.6), np.clip((zm - z) / (zm - zl + 1e-3), 0, 1.6); hump = lambda q, k: step(1.12, .78, q) * (.25 + .75 * np.sin(np.pi * np.clip(q, 0, 1) ** k))
    d = d - on * full * (.50 * hump(su, .75) * (z >= zm) + .66 * hump(sl, .72) * (z < zm)) + gauss(m, (MOUTH + .05, -7.4, -5.74), (.45, 1.0, .45)) * .14
    d = smax(d, -np.maximum(np.abs(z - zm) - GAP, np.maximum(ax - MOUTH + .12, np.maximum(y + 5.6, -y - 9.6))), .08)
    # eyes
    ex, ey, ez = ax - EYE[0], y - EYE[1], z - EYE[2]; r = length(ax - BALL[0], y - BALL[1], z - BALL[2]); u = ex / EYE_W; hu, hl = lids(np.clip(u, -1, 1))
    d = smin(d, np.maximum(np.abs(r - (EYE_R + .14)) - .12, np.maximum(ey + .1, np.abs(ex) - EYE_W - .15)), .45)
    d = d + .11 * np.exp(-((ez - hu - .52) / .13) ** 2) * step(1.05, .75, np.abs(u)) * step(1.2, .5, np.abs(r - EYE_R - .3)) * (ey < 0)
    d = smax(d, -np.maximum(np.maximum(np.maximum(ez - hu, hl - ez), np.maximum(np.abs(ex) - EYE_W, np.where(ey < 0, -9, 9))), r - EYE_R - 1.2), .07)
    d = np.maximum(d, -np.maximum(r - (EYE_R + .02), np.maximum(np.abs(ex) - EYE_W - .06, np.abs(ez) - 1.3)))      # the socket stays behind the opening, so nothing shows at the temple
    d = smin(d, ear([ax - .75, y - .1, z + .9]), .5)
    if neck:
        d = smin(d, chain(p, [(0, 2.6, -5.0, 3.6), (0, 2.6, -12, 3.65), (0, 2.7, -19, 4.5)], .5), .9)
        d = np.maximum(d, -18.5 - z)
    return d


def close_mouth(v):
    v = v.copy(); ax, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2]; k = z - lips(ax)[1]
    v[:, 2] = z - np.sign(k) * (GAP - .01) * np.exp(-np.maximum(np.abs(k) - GAP, 0) / .4) * step(MOUTH + .1, MOUTH - .3, ax) * (y < -5.4)
    return v


def brow(p):
    """Thin arched brow: full near the nose, peak past the pupil, drawn out to a point."""
    x, y, z = p; ax = np.abs(x); t = np.clip((ax - 1.65) / 4.85, 0, 1)
    mid = 2.42 + 1.38 * np.sin(np.minimum(t / .66, 1) * np.pi / 2) ** 1.3 - .80 * step(.62, 1.05, t); h = .50 * (1 - .10 * t) * (1 - .84 * step(.50, 1.02, t)) * (.62 + .38 * step(.0, .16, t))
    s = head(p, neck=False)
    return smax(smax(np.maximum(np.abs(z - mid) - h, np.maximum(1.65 - .3 * (z - mid) - ax, ax - 6.5)), s - .17, .08), -s - .25, .05)


def lash(p):
    """Heavy upper lash line that thickens and flicks out at the corner."""
    ax = np.abs(p[0]); ex, ey, ez = ax - EYE[0], p[1] - EYE[1], p[2] - EYE[2]; u = ex / EYE_W; hu, _ = lids(np.clip(u, -1, 1)); hu = hu + np.maximum(u - 1, 0) * 1.5 + .10
    w = .17 + .20 * step(-.8, .8, u) - .31 * step(1.0, 1.24, u)
    return smax(np.maximum(np.abs(ez - hu - .06) - w, np.maximum(np.abs(u - .12) - 1.12, ey - 1.0)), np.abs(head(p, neck=False) - .02) - .14, .05)


FIGURE = rows([(108, 13.6, -8.8, 10.4, 2.2), (113, 12.7, -8.3, 9.4, 2.2), (118, 11.7, -7.9, 8.6, 2.2), (123, 11.4, -8.0, 8.3, 2.2), (129, 12.2, -8.7, 8.8, 2.25), (136, 13.2, -9.3, 9.6, 2.3), (142, 13.9, -9.0, 9.7, 2.3), (147, 13.2, -7.7, 9.0, 2.2), (150.5, 10.4, -6.2, 8.0, 2.1), (154, 5.6, -3.6, 6.6, 2.0), (159, 3.3, -1.4, 5.2, 2.0)])


def figure(p):
    x, y, z = p; ax = np.abs(x)
    d = outfit.section(p, FIGURE) + gauss([ax, y, z], (0, -8.4, 121), (1.0, 1.6, 7)) * .22 - gauss([ax, y, z], (4.6, -7.4, 149.2 - .10 * ax), (3.6, 1.8, .7)) * .35      # line down the middle, collarbones
    return smax(d, 109 - z, .3)


def bust(p, over=0.0):
    return ellipsoid([np.sqrt(p[0] ** 2 + 5.0), p[1], p[2]], (5.5, -6.9, 137.2), (5.7 + over, 5.3 + over, 5.9 + over))


def face_paint(q, skin, lip=(134, 58, 48), hairy=None, locks=(30, 22, 24), blush=.30, freckles=46):
    """Drawn-on shading, make-up and freckles, for points in head space."""
    skin = np.asarray(skin, float); c = np.tile(skin, (len(q), 1)); ax, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; f = y < -4.6; lay = paint.lay; dim = skin * (.62, .54, .52); ink = (30, 18, 20)
    c = lay(c, np.exp(-(((ax - 5.0) / 1.9) ** 2 + ((z + 2.9) / 1.3) ** 2)) * f * blush, skin * (1.10, .80, .74))                                                              # blush
    zu, zm, zl = lips(ax); on = step(MOUTH + .05, MOUTH - .25, ax) * f; m = step(zu + .07, zu - .07, z) * step(zl - .07, zl + .07, z) * on; lip = np.asarray(lip, float)
    c = lay(c, m, lip); c = lay(c, m * (z > zm), lip * .80); c = lay(c, m * np.exp(-(((ax - .0) / 1.0) ** 2 + ((z + 6.35) / .28) ** 2)) * .35, np.minimum(lip * 1.35 + 12, 255)); c = lay(c, np.exp(-((z - zm) / .085) ** 2) * on * .9, (58, 22, 24))
    c = lay(c, np.exp(-((ax / 1.7) ** 4 + ((z + 7.45) / .32) ** 2)) * f * .42, dim); c = lay(c, np.exp(-((ax / 1.35) ** 4 + ((z + 3.72) / .22) ** 2)) * f * .42, dim); c = lay(c, np.exp(-(((ax - .54) / .27) ** 2 + ((z + 3.60) / .13) ** 2)) * f * .85, (70, 32, 26))   # under lip, under nose, nostrils
    u = (ax - EYE[0]) / EYE_W; hu, hl = lids(np.clip(u, -1, 1)); e = z - EYE[2]; wide = step(1.35, .95, np.abs(u - .1))
    c = lay(c, step(1.5, .1, e - hu) * step(-.3, .0, e - hu) * wide * f * .50, skin * (.66, .50, .50)); c = lay(c, np.exp(-((e - hu - .62) / .075) ** 2) * step(1.1, .85, np.abs(u)) * f * .7, skin * (.45, .34, .34))                                  # shadow and fold
    tip = np.clip((u - .82) / .62, 0, 1); wing = lids(np.array([1.0]))[0][0] + (u - 1) * 1.55; c = lay(c, step(.05, -.05, np.abs(e - wing - .05) - .36 * (1 - tip) ** .8) * (u > .8) * (u < 1.44) * f, ink)                                          # wing of the liner
    c = lay(c, np.exp(-((e - hl + .05) / .09) ** 2) * step(-.5, .6, u) * step(1.1, .95, u) * f * .85, ink); c = lay(c, np.exp(-((e - hl + .30) / .22) ** 2) * step(1.0, .7, np.abs(u)) * f * .18, dim)
    r = np.random.default_rng(5)
    for _ in range(freckles): fx, fz, fr = r.normal(0, 3.0), r.normal(-2.1, .75), r.uniform(.055, .10); c = lay(c, step(fr, fr * .4, np.hypot(q[:, 0] - fx, z - fz)) * f * .38, skin * (.62, .50, .46))
    if hairy is not None: c = lay(c, hairy, locks)
    return neck_shade(c, q, skin)


def neck_shade(c, q, skin):
    """Shadow the chin throws on the neck; shared by head and figure so no seam shows."""
    ax, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
    return paint.lay(c, step(.05, .7, skull(list(q.T))) * step(-8.0, -9.0, z) * step(-14.6, -13.0, z - .09 * ax * ax) * step(5, 1, y) * .85, np.asarray(skin, float) * (.52, .44, .42))
