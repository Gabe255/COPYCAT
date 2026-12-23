"""Everything that is not nailed down: cars, the big wheel, the train, the Midnight Cat. Sculpted like the characters, one mesh per thing.
Vertex colour is the paint; alpha 0 marks bodywork the game may repaint. Cars point along +x, wheels are separate. Usage: motors.py <output folder>"""
import sys
from concurrent.futures import ThreadPoolExecutor
import fast_simplification, numpy as np, trimesh
from scipy.interpolate import PchipInterpolator
from skimage.measure import marching_cubes
from sdf import *

DARK, GLASS, CHROME, RUBBER, WHITE = (22, 21, 28), (30, 40, 58), (196, 200, 214), (26, 25, 30), (236, 234, 230)
curve = lambda pts: PchipInterpolator(*np.array(pts, float).T, extrapolate=True)
cyl_y = lambda p, x, z, r, y0, y1: np.maximum(length(p[0] - x, p[2] - z) - r, np.maximum(y0 - p[1], p[1] - y1))
rbox = lambda p, c, h, r: box(p, c, h, r)


def car(top, under, half, roofline, cab_half, wheels, arch=39., tuck=7., r=9.):
    """top/under: body height along x; half: half width along x; roofline: cabin height along x; cab_half: cabin half width by height."""
    T, U, H, R, C = map(curve, (top, under, half, roofline, cab_half)); x0, x1 = top[0][0], top[-1][0]
    def shell(p):
        x, y, z = p; ay = np.abs(y); t, u = T(x), U(x); mid = u + (t - u) * .62; w = H(x) - tuck * step(mid, t, z) ** 1.5 - 3.5 * step(mid, u, z)
        return smax(smax(ay - w, z - t, r), smax(u - z, np.maximum(x0 - x, x - x1), r), r) * .8
    a, b, low = roofline[0][0], roofline[-1][0], min(roofline[0][1], roofline[-1][1]) - 10; ca, cb = cab_half[0][0], cab_half[-1][0]
    def cabin(p, grow=0.):
        x, y, z = p; roof = R(np.clip(x, a, b)) - 1.2 * (np.maximum(a - x, 0) + np.maximum(x - b, 0)); return np.maximum(smax(np.abs(y) - C(np.clip(z, ca, cb)) - grow, z - roof - grow, 7.) * .75, low - z)
    def body(p):
        f = shell(p)
        for w in wheels: f = smax(f, -(length(p[0] - w, p[2] - 34) - arch), 1.6)
        return f
    return shell, cabin, body


def windows(p, side, front, back, pillars, sill, head):
    """Openings: side glass between two slanted lines, windscreen and rear glass as cuts along x."""
    x, y, z = p; s = np.maximum(np.maximum(sill - z, z - head), np.maximum(side[0](z) - x, x - side[1](z)))
    for q in pillars: s = np.maximum(s, 3.2 - np.abs(x - q))
    inner = lambda lo: np.maximum(np.abs(y) - lo, np.maximum(sill - z, z - head))
    return np.minimum(s, np.minimum(np.maximum(inner(front[1]), front[0](z) - x), np.maximum(inner(back[1]), x - back[0](z))))


line = lambda a, b: (lambda z: a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]))
SEDAN = dict(top=[(-214, 74), (-208, 86), (-150, 95), (-60, 96), (60, 95), (110, 91), (190, 80), (213, 66)], under=[(-214, 44), (-200, 28), (0, 24), (200, 26), (213, 40)],
             half=[(-214, 76), (-190, 87), (-80, 91), (60, 91), (170, 86), (200, 78), (213, 66)], roofline=[(-172, 84), (-150, 96), (-104, 131), (-60, 140), (-10, 141), (24, 135), (88, 96), (104, 82)], cab_half=[(80, 82), (96, 78), (141, 58)], wheels=(-128, 134))
SPORTS = dict(top=[(-206, 78), (-200, 88), (-150, 92), (-70, 84), (40, 80), (100, 80), (170, 70), (214, 52)], under=[(-206, 46), (-190, 26), (0, 18), (196, 18), (214, 34)],
              half=[(-206, 82), (-150, 95), (-60, 90), (60, 90), (140, 92), (196, 80), (214, 60)], roofline=[(-186, 78), (-150, 90), (-80, 112), (-30, 118), (4, 115), (86, 78), (100, 68)], cab_half=[(70, 80), (84, 74), (118, 52)], wheels=(-126, 132))
VAN = dict(top=[(-226, 96), (-220, 104), (0, 106), (100, 104), (150, 100), (196, 88), (216, 70)], under=[(-226, 36), (-216, 28), (0, 26), (204, 28), (216, 42)],
           half=[(-226, 88), (-210, 94), (0, 95), (150, 93), (200, 86), (216, 74)], roofline=[(-228, 100), (-224, 176), (-210, 190), (40, 192), (76, 184), (142, 104), (156, 90)], cab_half=[(90, 92), (110, 90), (176, 80), (192, 72)], wheels=(-138, 140))


def make(kind):
    K = dict(sedan=SEDAN, sports=SPORTS, van=VAN, police=SEDAN, taxi=SEDAN)[kind]; shell, cabin, body = car(**{k: v for k, v in K.items()}); wheels = K["wheels"]; sp, vn = kind == "sports", kind == "van"
    if vn: cut = lambda p: windows(p, (line((20, 100), (16, 180)), line((128, 108), (74, 178))), (line((131, 108), (76, 180)), 80), (line((-226, 100), (-222, 180)), 70), (), 108, 172)
    elif sp: cut = lambda p: windows(p, (line((-140, 88), (-76, 110)), line((72, 84), (10, 111))), (line((60, 82), (-2, 113)), 62), (line((-126, 90), (-66, 112)), 50), (-52,), 86, 109)
    else: cut = lambda p: windows(p, (line((-140, 98), (-100, 132)), line((74, 98), (22, 132))), (line((68, 98), (14, 134)), 66), (line((-136, 98), (-92, 134)), 60), (-36,), 99, 131)
    zt = 108 if vn else 84 if sp else 97
    paint = lambda p: np.minimum(smax(body(p), -smax(cabin(p, -3.), zt - 2 - p[2], 2.), 2.) if False else body(p), np.maximum(cabin(p, 1.4), -np.minimum(cut(p), np.maximum(cabin(p, -3.5), zt - 8 - p[2]) * 1.)))
    glass = lambda p: np.maximum(cabin(p, -.6), 80 - p[2] if sp else 90 - p[2])
    nose, tail = K["top"][-1][0], K["top"][0][0]; hz = 58 if sp else 74 if vn else 64; bz = 72 if sp else 84 if vn else 70; hw = 52 if sp else 62 if vn else 58
    skin = lambda p, g=.8: shell(p) - g
    lamp = lambda p: np.maximum(skin(p), np.maximum(rbox([p[0], np.abs(p[1]), p[2]], (nose - 12 - 6 * vn, hw, hz), (16 + 6 * vn, 17 if not sp else 20, 6.5 if not sp else 4), 3), nose - 22 - 16 * vn - p[0]))
    rear = lambda p: np.maximum(skin(p), np.maximum(rbox([p[0], np.abs(p[1]), p[2]], (tail + 8, 60 if not vn else 78, bz), (14, 19 if not vn else 7, 5.5 if not vn else 16), 3), p[0] - tail - 16))
    grille = lambda p: np.maximum(skin(p, .6), rbox(p, (nose - 8, 0, hz - (4 if not vn else 8)), (14, 30 if not vn else 40, 5.5 if not vn else 8), 3))
    def trim(p):
        q = [p[0], np.abs(p[1]), p[2]]; f = np.minimum(rbox(p, (nose - 6, 0, 41 if not sp else 30), (11, 74 if not sp else 66, 7.5 if not sp else 5), 5), rbox(p, (tail + 7, 0, 46), (11, 80, 8), 5))
        for a, b in ((wheels[0] + 42, wheels[1] - 42),): f = np.minimum(f, rbox(q, ((a + b) / 2, 86 if not vn else 90, 29 if not sp else 24), ((b - a) / 2, 5, 4), 3))
        for w in wheels: f = np.minimum(f, np.maximum(np.maximum(shell(p) + 5, length(p[0] - w, p[2] - 34) - 40), -(length(p[0] - w, p[2] - 34) - 37.)))
        if sp: f = np.minimum(f, np.minimum(rbox(p, (-188, 0, 110), (14, 84, 2.2), 2), rbox(q, (-186, 58, 98), (6, 2.4, 13), 2)))
        return f
    mirror = lambda p: rbox([p[0], np.abs(p[1]), p[2]], ((62 if not vn else 108) - (6 if sp else 0), (97 if not vn else 104) - (4 if sp else 0), (100 if not vn else 122) - (14 if sp else 0)), (6, 9, 6 if not vn else 10), 4)
    handle = lambda p: np.maximum(rbox([p[0], np.abs(p[1]), p[2]], (-26 if not vn else 24, 88 if not vn else 94, 84 if not vn else 96), (7, 6, 1.8), 1.2), -100 - p[0]) if not sp else rbox([p[0], np.abs(p[1]), p[2]], (-44, 88, 74), (7, 6, 1.6), 1.2)
    plate = lambda p: np.minimum(rbox(p, (nose + (4 if not sp else 3), 0, 41 if not sp else 30), (3, 17, 5), 1), rbox(p, (tail - 3, 0, 47), (3, 17, 5), 1))
    b = (nose + 14, 108, 12, 204 if vn else 156)
    def coat(v):
        c = np.tile(np.array([255, 255, 255, 0.]), (len(v), 1))
        if kind == "police": c[:] = (28, 29, 40, 255); c[v[:, 2] > 124] = (238, 238, 240, 255)
        if kind == "taxi": c[:] = (250, 186, 40, 255)
        return c
    P = [(paint, coat, b, 2.2, 5200 if not kind == "taxi" else 7000), (glass, GLASS, b, 3.2, 700), (lamp, (255, 244, 214, 130), b, 1.6, 420), (rear, (255, 40, 46, 130), b, 1.6, 420), (grille, DARK, b, 1.8, 200), (trim, DARK, b, 2.0, 1000), (mirror, coat, b, 1.6, 240), (handle, CHROME, b, 1.1, 120), (plate, (232, 220, 160), b, 1.2, 90)]
    if kind == "police":
        P += [(lambda p: rbox(p, (-22, 0, 146), (11, 52, 3), 2), DARK, b, 1.6, 120), (lambda p: rbox(p, (-22, 27, 153), (9, 23, 5.5), 4), (255, 40, 60, 160), b, 1.6, 200), (lambda p: rbox(p, (-22, -27, 153), (9, 23, 5.5), 4), (60, 110, 255, 170), b, 1.6, 200),
              (lambda p: np.minimum(rbox([p[0], np.abs(p[1]), p[2]], (nose + 7, 26, 54), (3, 3, 18), 2), rbox(p, (nose + 7, 0, 66), (3, 40, 2.6), 2)), DARK, b, 1.6, 260)]
    if kind == "taxi": P += [(lambda p: rbox(p, (-22, 0, 152), (9, 25, 8), 4), (255, 226, 150, 120), b, 1.6, 200)]
    return P


def cat():
    """The Midnight Cat: a gold cat with emerald eyes and the good manners to sit still."""
    b = (13, 17, -1, 48); q = lambda p: [np.abs(p[0]), p[1], p[2]]
    f = lambda p: smin(smin(smin(ellipsoid(p, (0, 3, 11), (8.6, 9.8, 11.5)), ellipsoid(p, (0, 0, 21), (6.2, 6.4, 10)), 5), ellipsoid(p, (0, -2.2, 34.5), (6.4, 6.2, 5.8)), 2.2),
                       smin(smin(capsule(q(p), (3.4, -5.6, 1.6), (3.0, -4.4, 20), 2.0, 2.4), ellipsoid(q(p), (3.5, -8, 1.5), (2.3, 3.4, 1.7)), 1), capsule(q(p), (3.6, -1.6, 38), (4.7, -1.2, 44), 2.5, .4), 1.2), 1.6)
    tail = lambda p: chain(p, [(4, 11, 2, 1.7), (9, 9, 2, 1.7), (11, 2, 2, 1.6), (9, -5, 1.9, 1.5), (5.5, -8.6, 1.9, 1.4)], 1.0)
    return [(lambda p: smin(f(p), tail(p), 1.0), (246, 188, 74), b, .55, 2600), (lambda p: ellipsoid(q(p), (2.7, -7.4, 35.2), (1.35, 1.1, 1.0)), (20, 200, 110, 150), b, .3, 160), (lambda p: np.maximum(np.abs(length(p[0], p[1] + 1.4) - 5.5) - .7, np.abs(p[2] - 28.4) - .9), (150, 40, 70), b, .4, 240)]


def mask(mood):
    """One of the nine on Cross's wall: 0 has nothing to say, 1 laughs, 2 weeps gold. Faces -y."""
    q = lambda p: [np.abs(p[0]), p[1], p[2]]; b = (17, 19, -24, 23)
    egg = lambda p, g=0.: ellipsoid([p[0] / (1 - .20 * step(2., -20., p[2])), p[1], p[2]], (0, 0, 0), (15.2 + g, 13.5 + g, 20.6 + g))
    brow = [[(1.6, -13.2, 6.4), (5.6, -12.6, 7.6), (10.4, -9.6, 6.4)], [(1.8, -13.0, 8.0), (5.8, -11.0, 10.0), (10.6, -7.6, 8.4)], [(1.6, -12.8, 9.4), (5.8, -12.4, 7.8), (10.4, -9.6, 4.6)]][mood]
    eye = [[(3.6, -13, 2.6), (8.6, -13, 3.2)], [(3.2, -13, 2.4), (5.9, -13, 4.6), (8.7, -13, 2.6)], [(3.4, -13, 3.6), (6.2, -13, 2.8), (8.8, -13, 1.0)]][mood]
    lips = [[(0, -13, -10.4), (3.4, -13, -10.0)], [(0, -13, -11.8), (3.8, -13, -10.4), (6.8, -13, -7.2)], [(0, -13, -9.4), (3.4, -13, -10.2), (5.8, -13, -12.6)]][mood]; gape = (1.0, 1.9, 1.5)[mood]
    deep = lambda p, pts, r0, r1: chain([p[0], np.full_like(p[1], -13.), p[2]], [(*c, r0 + (r1 - r0) * i / (len(pts) - 1)) for i, c in enumerate(pts)], .8)
    nose = lambda p: smin(capsule(p, (0, -12.4, 6), (0, -15.2, -3.4), 1.3, 1.9), ellipsoid(q(p), (1.7, -13.6, -3.8), (1.5, 1.5, 1.2)), 1.2)
    face = lambda p: smin(smin(egg(p), nose(p), 2.6), smin(chain(q(p), [(*c, .8) for c in brow], .8), ellipsoid(q(p), (7.4, -9.8, -3.6), (3.6, 3.0, 3.0)), 1.6), 2.2)
    lipped = lambda p: smin(face(p), np.maximum(deep(q(p), lips, gape + 1.2, .9), np.abs(egg(p)) - 1.0), 1.0)
    holes = lambda p: np.minimum(deep(q(p), eye, 1.25, .75), deep(q(p), lips, gape, .4))
    out = [(lambda p: np.maximum(smax(lipped(p), -holes(p), .5), p[1] + 1.), WHITE, b, .5, 3000), (lambda p: np.maximum(egg(p, -2.2), p[1] + 1.), (12, 10, 16), b, .9, 400)]
    if mood == 2: out.append((lambda p: np.maximum(deep(p, [(6.2, -13, 1.0), (6.5, -13, -5.4), (6.3, -13, -7.4)], .5, 1.25), np.maximum(np.abs(egg(p, .3)) - .9, p[1] + 1.)), GOLD, b, .45, 400))
    if mood == 0: out.append((lambda p: np.maximum(deep(p, [(0, -13, 19), (0, -13, 10.5), (0, -13, 9.5)], .5, 1.0), np.maximum(np.abs(egg(p, .3)) - .8, p[1] + 1.)), GOLD, b, .45, 400))
    if mood == 1: out.append((lambda p: np.maximum(length(q(p)[0] - 9.4, p[2] + 4.6) - 1.7, np.maximum(np.abs(egg(p, .9)) - 1.4, p[1] + 1.)), GOLD, b, .45, 400))
    return out


def spoke(vertices):
    """Taper towards the lip and sweep the face out from the recessed hub."""
    tip = vertices[:, 0] > 0
    vertices[:, 2] *= np.where(tip, .58, .92)
    vertices[:, 1] += np.where(tip, .014, -.009)
    vertices[:, 2] += np.where(tip, .020, 0)


def simple(kind):
    """Big things made of straight pieces, for the wheel and the train: boxes and tubes, no sculpting."""
    V, F, C, N = [], [], [], []; n = [0]
    def add(m, c): V.append(np.asarray(m.vertices)[m.faces].reshape(-1, 3)); N.append(np.repeat(np.asarray(m.face_normals), 3, 0)); k = len(m.faces) * 3; F.append(np.arange(k).reshape(-1, 3) + n[0]); C.append(np.tile(np.array((*c, 255)[:4], float), (k, 1))); n[0] += k
    def tube(a, b, r, c, s=8):
        a, b = np.array(a, float), np.array(b, float); add(trimesh.creation.cylinder(r, segment=[a, b], sections=s), c)
    def bx(c, s, col): add(trimesh.creation.box(s, trimesh.transformations.translation_matrix(c)), col)
    def turned(prof, c, seg=26):                                 # a profile (radius, y) spun about y, smooth
        P = np.array(prof, float); a = np.linspace(0, 2 * np.pi, seg + 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
        v = np.stack([np.outer(np.cos(a), P[:, 0]), np.tile(P[:, 1], (seg + 1, 1)), np.outer(np.sin(a), P[:, 0])], -1); nn = np.stack([np.outer(np.cos(a), T[:, 1]), np.tile(-T[:, 0], (seg + 1, 1)), np.outer(np.sin(a), T[:, 1])], -1); k = len(P)
        f = np.array([q for i in range(seg) for j in range(k - 1) for q in ((i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1), (i * k + j, (i + 1) * k + j + 1, i * k + j + 1))]); f = f[:, ::-1].reshape(-1); V.append(v.reshape(-1, 3)[f]); N.append(nn.reshape(-1, 3)[f]); F.append(np.arange(len(f)).reshape(-1, 3) + n[0]); C.append(np.tile(np.array((*c, 255)[:4], float), (len(f), 1))); n[0] += len(f)
    if kind == "tyre":                                           # face towards +y
        turned([(.10, -.11), (.30, -.115), (.335, -.10), (.35, -.075), (.35, .075), (.335, .10), (.30, .115), (.255, .11), (.25, .10)], RUBBER)
        turned([(.256, .108), (.246, .112), (.236, .095), (.228, .02), (.0, .02)], (52, 56, 73))
        C[-1][V[-1][:, 1] > .10, :3] = (224, 226, 239)
        turned([(.0, .10), (.045, .098), (.055, .085), (.06, .02)], CHROME, 14)
        for i in range(5):
            a = i * 2 * np.pi / 5
            for w in (-.20, .20):
                m = trimesh.creation.box((.205, .028, .034))
                spoke(m.vertices)
                m.apply_translation((.14, .078, 0))
                m.apply_transform(trimesh.transformations.rotation_matrix(a + w, (0, 1, 0)))
                add(m, CHROME)
    if kind == "wheel_ring":                                     # turns about y
        R = 12.6
        for y in (-1.1, 1.1):
            for rr, c in ((R, (150, 60, 110)), (R * .86, (110, 50, 100))): P = [(np.cos(a) * rr, y, np.sin(a) * rr) for a in np.linspace(0, 2 * np.pi, 41)]; [tube(P[i], P[i + 1], .10, c, 6) for i in range(40)]
            for i in range(20): a = i * np.pi / 10; tube((0, y * .6, 0), (np.cos(a) * R, y, np.sin(a) * R), .05, (170, 90, 140), 5)
            for i in range(80): a = i * np.pi / 40; bx((np.cos(a) * R, y * 1.12, np.sin(a) * R), (.2, .1, .2), [(255, 210, 120, 110), (90, 250, 230, 120), (255, 90, 170, 120)][i % 3])
        for i in range(20): a = i * np.pi / 10; tube((np.cos(a) * R, -1.1, np.sin(a) * R), (np.cos(a) * R, 1.1, np.sin(a) * R), .07, (150, 60, 110), 6)
        tube((0, -2.4, 0), (0, 2.4, 0), .5, (90, 50, 90), 14)
    if kind == "wheel_cabin":                                    # hangs from its top
        c = (255, 255, 255, 0)
        bx((0, 0, -2.2), (1.7, 1.8, .16), c); bx((0, 0, -.35), (1.9, 2.0, .14), c); bx((0, 0, -1.85), (1.7, 1.8, .7), c)
        for x in (-.8, .8): [bx((x, y, -1.1), (.08, .08, 1.5), (240, 236, 230)) for y in (-.85, .85)]
        bx((0, 0, -.45), (.5, .5, .06), (255, 214, 140, 120)); tube((0, 0, 0), (0, 0, -.35), .08, DARK)
    if kind == "train":                                          # one carriage, along x
        s, d = (186, 192, 206), (40, 42, 58)
        bx((0, 0, 2.0), (15, 2.7, 2.6), s); bx((0, 0, 3.4), (14.7, 2.3, .3), s); bx((0, 0, .55), (14.6, 2.5, .4), d); bx((0, 0, 1.25), (15.04, 2.76, .32), (112, 70, 190))
        for y in (-1.37, 1.37):
            for i in range(8): bx((-6.3 + i * 1.8, y, 2.4), (1.2, .06, .95), (255, 222, 160, 90)) if i not in (2, 5) else [bx((-6.3 + i * 1.8 + q, y, 1.95), (.6, .06, 2.0), d) for q in (-.33, .33)]
        for x in (-7.53, 7.53): bx((x, 0, 2.5), (.06, 1.6, 1.0), (255, 222, 160, 90)); bx((x, 0, 1.0), (.06, 2.0, .3), (255, 70, 70, 110))
        for x in (-5, 5): [bx((x + q, y, .25), (.8, .2, .5), (24, 24, 30)) for q in (-.9, .9) for y in (-.8, .8)]
    if kind == "cash": [bx((x, y, .03 + z * .055), (.15, .066, .05), (120, 176, 110)) for x in (-.08, .08) for y in (-.04, .04) for z in range(3)]; bx((0, 0, .1), (.05, .16, .16), (240, 226, 180))
    if kind == "plane":                                          # a little seaplane-yellow thing that tows words about; nose to +x
        w, g = (255, 255, 255), (60, 64, 80); turned([(.0, -3.4), (.16, -3.3), (.34, -2.0), (.62, -.2), (.72, 1.0), (.66, 1.9), (.44, 2.35), (.0, 2.5)], w, 18)
        V[-1] = V[-1][:, [1, 0, 2]] * [1, -1, 1]; N[-1] = N[-1][:, [1, 0, 2]] * [1, -1, 1]          # lay it on its side
        bx((.7, 0, .78), (1.5, 9.4, .10), w); bx((-3.0, 0, .12), (.8, 3.0, .07), w); bx((-3.05, 0, .62), (.8, .07, 1.2), w); bx((-.05, 0, .52), (1.3, .96, .46), (150, 200, 220)); bx((.7, 0, .84), (.16, 9.5, .02), (250, 210, 90))
        tube((2.45, 0, 0), (2.7, 0, 0), .12, g); bx((2.62, 0, 0), (.04, .13, 2.1), g); bx((2.62, 0, 0), (.04, 2.1, .13), g)
        for y in (-.8, .8): tube((.8, y * .5, -.5), (.8, y, -1.05), .05, g); tube((.8, y - .06, -1.1), (.8, y + .06, -1.1), .24, RUBBER, 12)
        for y in (-4.72, 4.72): bx((.7, y, .78), (.3, .12, .12), (255, 90, 90, 110))
    if kind == "boat":                                           # nose to +x, waterline at 0
        w, d = (255, 255, 255), (150, 104, 66); m = trimesh.Trimesh([(-3.2, -1.1, .75), (-3.2, 1.1, .75), (1.0, 1.15, .85), (3.6, 0, 1.1), (1.0, -1.15, .85), (-3.2, -.8, -.3), (-3.2, .8, -.3), (1.2, .7, -.3), (2.8, 0, -.1), (1.2, -.7, -.3)],
            [(0, 2, 1), (0, 4, 2), (4, 3, 2), (5, 6, 7), (5, 7, 9), (9, 7, 8), (0, 1, 6), (0, 6, 5), (1, 2, 7), (1, 7, 6), (2, 3, 8), (2, 8, 7), (3, 4, 9), (3, 9, 8), (4, 0, 5), (4, 5, 9)], process=False); m.fix_normals(); add(m, w)
        bx((-1.6, 0, .82), (2.6, 1.8, .06), d); bx((.5, 0, 1.12), (.12, 1.7, .55), (150, 200, 220)); bx((.2, 0, .98), (.5, 1.8, .3), w); bx((-1.0, 0, 1.0), (.6, 1.7, .36), (232, 210, 190)); bx((-2.4, 0, 1.0), (.6, 1.7, .36), (232, 210, 190)); bx((-3.35, 0, .55), (.4, .5, .9), (40, 42, 54))
        tube((-2.9, 0, .8), (-2.9, 0, 2.0), .03, (200, 204, 214)); bx((-2.9, 0, 2.04), (.12, .12, .12), (255, 240, 200, 90)); bx((3.0, .25, 1.06), (.1, .1, .1), (90, 255, 140, 90)); bx((3.0, -.25, 1.06), (.1, .1, .1), (255, 80, 80, 90))
    if kind == "chopper":                                        # nose to +x, origin in the cabin; the rotor is its own piece
        w, g, d = (255, 255, 255), (60, 64, 80), (30, 32, 44); sky = (120, 170, 200)
        def lying(prof, c, up=1.0, seg=26): turned(prof, c, seg); V[-1] = V[-1][:, [1, 0, 2]] * [1, -1, up]; q = N[-1][:, [1, 0, 2]] * [1, -1, 1 / up]; N[-1] = q / np.linalg.norm(q, axis=1)[:, None]
        lying([(.0, -2.3), (.30, -2.2), (.62, -1.7), (.88, -.9), (1.0, .0), (.98, .8), (.84, 1.6), (.58, 2.2), (.28, 2.55), (.0, 2.66)], w, 1.05)
        lying([(.0, .55), (.6, .58), (.93, .85), (.87, 1.62), (.61, 2.24), (.30, 2.6), (.0, 2.72)], sky, 1.05); V[-1][:, 2] += .10                     # the bubble he looks out of
        for y in (-.34, .34): tube((2.42, y * .8, .60), (.75, y * 1.5, 1.04), .035, d, 6)
        lying([(.0, -7.0), (.13, -6.9), (.19, -5.0), (.34, -2.6), (.5, -1.4), (.0, -1.3)], w); V[-1][:, 2] += .42                                      # tail
        lying([(.0, -2.0), (.32, -1.7), (.42, -.6), (.36, .5), (.0, .8)], g, .8); V[-1][:, 2] += 1.16; tube((-.2, 0, 1.2), (-.2, 0, 1.92), .09, d, 10)     # engine, mast
        bx((-6.7, 0, .98), (.62, .07, 1.5), w); bx((-6.6, 0, .10), (.4, .06, .8), w); bx((-5.6, 0, .46), (.46, 2.2, .06), w); bx((-6.7, 0, 1.76), (.16, .1, .1), (255, 70, 70, 110))
        tube((-6.75, .12, .5), (-6.75, .22, .5), .62, (90, 94, 110), 20); tube((-6.75, .11, .5), (-6.75, .235, .5), .5, d, 20)
        for y in (-1.02, 1.02):
            tube((-1.5, y, -1.52), (1.7, y, -1.52), .055, d, 8); tube((1.7, y, -1.52), (2.05, y, -1.34), .055, d, 8)
            for x in (-.8, .9): tube((x, y * .6, -.85), (x, y, -1.52), .045, d, 6)
            bx((-.35, y * .985, .18), (1.1, .05, .8), sky); bx((-.35, y * .995, -.42), (1.7, .05, .26), (40, 70, 190))
        bx((1.5, 0, -1.02), (.34, .34, .22), d); tube((1.6, 0, -1.08), (1.78, 0, -1.26), .17, (255, 250, 230, 190), 14)                                  # the light
    if kind == "rotor":                                          # turns about its own middle
        for a in (0, np.pi / 2): bx((0, 0, .02 if a else 0), (.24, 9.6, .035) if a else (9.6, .24, .035), (34, 36, 48))
        for x, y in ((4.6, 0), (-4.6, 0), (0, 4.6), (0, -4.6)): bx((x, y, .012), (.3, .26, .045) if x else (.26, .3, .045), (240, 190, 60))
        tube((0, 0, -.12), (0, 0, .16), .17, (60, 64, 80), 12)
    if kind == "crate": bx((0, 0, .2), (.7, .45, .4), (70, 74, 60)); bx((0, 0, .42), (.74, .48, .06), (96, 100, 78)); bx((0, -.24, .24), (.5, .02, .16), (240, 190, 60))
    return np.concatenate(V), np.concatenate(F), np.concatenate(N), np.concatenate(C)


def carve(piece, others):
    fn, col, (w, d, z0, z1), h, target = piece; ax = [np.arange(-w, w + h, h, "f4"), np.arange(-d, d + h, h, "f4"), np.arange(z0, z1 + h, h, "f4")]
    f = np.concatenate([np.asarray(fn(np.meshgrid(ax[0][i:i + 32], ax[1], ax[2], indexing="ij")), "f4") for i in range(0, len(ax[0]), 32)]); v, t, _, _ = marching_cubes(f, 0.); v = np.stack([np.interp(v[:, i], np.arange(len(ax[i])), ax[i]) for i in range(3)], 1)
    for agg in (3, 5, 8):
        if len(t) > target * 1.15: v, t = fast_simplification.simplify(v.astype("f4"), t.astype("i4"), target_count=target, agg=agg)
    n = normals(fn, v.astype("f4"), h * .35)
    if (np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]) * n[t].sum(1)).sum() < 0: t = t[:, ::-1]
    c = np.asarray(col(v) if callable(col) else np.tile(np.array((*col, 255)[:4], float), (len(v), 1)), float)
    shade = np.mean([np.clip(np.min([g([v[:, i] + n[:, i] * r for i in range(3)]) for g in others], 0) / r, 0, 1) for r in (h * 3, h * 7)], 0); lit = (c[:, 3] > 60) & (c[:, 3] < 200)
    c[~lit, :3] *= (.5 + .5 * shade[~lit])[:, None]; return v / 100, t, n, c


THINGS = {**{k: (lambda k=k: make(k)) for k in ("sedan", "sports", "van", "police", "taxi")}, "cat": cat, **{f"mask{i}": (lambda i=i: mask(i)) for i in range(3)}}
GOLD = (240, 184, 84)


def main(out):
    s = trimesh.Scene(); only = sys.argv[2:] or [*THINGS, "tyre", "wheel_ring", "wheel_cabin", "train", "cash", "crate", "plane", "boat", "chopper", "rotor"]
    def one(k):
        if k not in THINGS: return k, simple(k)
        P = THINGS[k](); done = [carve(q, [g[0] for g in P]) for q in P]; base = np.cumsum([0] + [len(d[0]) for d in done])
        return k, (np.vstack([d[0] for d in done]), np.vstack([d[1] + b for d, b in zip(done, base)]), np.vstack([d[2] for d in done]), np.vstack([d[3] for d in done]))
    with ThreadPoolExecutor(3) as ex:
        for k, (v, f, n, c) in ex.map(one, only):
            g = lambda a: np.asarray(a, float)[:, [0, 2, 1]] * [1, 1, -1]; m = trimesh.Trimesh(g(v), f, vertex_normals=g(n), process=False); m.visual.vertex_colors = np.clip(c, 0, 255).astype("u1")
            s.add_geometry(m, node_name=k, geom_name=k); print(k, len(f), end="  ", flush=True)
    open(out + "motors.glb", "wb").write(trimesh.exchange.gltf.export_glb(s, include_normals=True)); print()


main(sys.argv[1])
