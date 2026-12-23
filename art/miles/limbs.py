"""Hands, star sneakers and jewellery, world space (cm). Built on his left side (+x) and mirrored."""
import numpy as np
from sdf import *
from outfit import EL, WR

HEAD_SCALE, HEAD_AT = 1.07, np.array([0, -1.8, 170.0])   # head space to world

L = (WR - EL) / np.linalg.norm(WR - EL)            # along the hand
T = np.array([0, -1.0, 0]); T -= L * (T @ L); T /= np.linalg.norm(T)   # thumb side, forwards
N = np.cross(T, L); N *= np.sign(N[2])             # back of the hand
W0 = WR + L * 2.0
HS = 1.14                                          # hands a little big, like the sheet


def hand_frame(p):
    q = [p[i] - W0[i] for i in range(3)]
    return [sum(q[i] * a[i] for i in range(3)) / HS for a in (L, T, N)]


def bend(base, spread, lens, curls):
    """Joint positions of a finger that curls towards the palm."""
    pts, a, q = [np.array(base, float)], 0.0, np.array(base, float)
    for l, c in zip(lens, curls):
        a += np.radians(c)
        q = q + l * np.array([np.cos(a), spread, -np.sin(a)])
        pts.append(q)
    return pts


FINGERS = {
    "Index": (bend((8.7, 2.95, .1), .09, (3.7, 2.7, 1.9), (10, 16, 12)), (.98, .92, .86, .74)),
    "Middle": (bend((9.1, 1.0, .25), .02, (4.1, 3.0, 2.0), (12, 18, 13)), (1.0, .94, .88, .76)),
    "Ring": (bend((8.8, -.95, .15), -.05, (3.8, 2.8, 1.9), (15, 21, 14)), (.96, .90, .84, .73)),
    "Little": (bend((8.0, -2.75, -.1), -.13, (3.0, 2.2, 1.6), (18, 23, 15)), (.86, .80, .74, .66)),
    "Thumb": ([np.array(v) for v in ((1.9, 2.3, -.7), (4.6, 4.5, -1.5), (7.2, 5.9, -2.1), (9.4, 6.6, -2.4))], (1.45, 1.22, 1.06, .86)),
}


def hand(p):
    q = hand_frame(p)
    l, t, n = q
    palm = box(q, (5.0, .1, 0), (4.1, 3.75 - 0 * l, 1.35), 1.25)
    palm = palm + .22 * np.clip(3.0 - l, 0, 3)                       # narrows into the wrist
    palm = palm - gauss(q, (3.4, 2.4, -1.1), (2.2, 1.5, 1.2)) * .75  # thumb pad
    palm = palm - gauss(q, (4.2, -2.5, -1.0), (2.8, 1.2, 1.1)) * .45
    palm = palm + gauss(q, (6.0, 0, -1.7), (2.2, 1.8, .9)) * .35
    wrist = capsule([l, t * .82, n], (-7, 0, 0), (1.6, 0, 0), 2.25, 2.2)
    d = smin(palm, wrist, 1.4)
    fingers = None
    for name, (pts, r) in FINGERS.items():
        f = chain(q, [tuple(a) + (b,) for a, b in zip(pts, r)], .12)
        for k in (1, 2):                                               # knuckles and creases
            f = f - gauss(q, pts[k] + [0, 0, r[k] * .75], (.55, .6, .45)) * .10
            f = f + gauss(q, pts[k] - [0, 0, r[k] * .95], (.20, .9, .30)) * .14
        end, prev = pts[-1], pts[-2]
        a = (end - prev) / np.linalg.norm(end - prev)
        up = np.array([0, 0, 1.0]) if name != "Thumb" else np.array([-.25, .35, .9])
        up = up - a * (up @ a); up /= np.linalg.norm(up)
        c = end - a * .28 + up * r[-1] * .93
        s = np.cross(a, up)
        e = [sum((q[i] - c[i]) * v[i] for i in range(3)) for v in (a, s, up)]
        nail = box(e, (0, 0, 0), (.72, .56 * r[-1] / .74, .13), .12)
        f = smax(f, -(box(e, (0, 0, .1), (.80, .62 * r[-1] / .74, .16), .12)), .06)
        f = np.minimum(f, nail + .02)
        d = smin(d, f, .55 if name != "Thumb" else .9) if fingers is None else smin(d, f, .55 if name != "Thumb" else .9)
        fingers = f
    for k, x in enumerate(("Index", "Middle", "Ring", "Little")):
        c = FINGERS[x][0][0]
        d = d - gauss(q, c + [-.2, 0, 1.05], (.8, .75, .6)) * .24
        d = d + gauss(q, c + [-3.0, 0, 1.3], (2.6, .22, .4)) * .0
    return smax(d, -6.5 - l, .1)


def nail_mask(p):
    q = hand_frame(p)
    m = np.zeros_like(q[0])
    for name, (pts, r) in FINGERS.items():
        end, prev = pts[-1], pts[-2]
        a = (end - prev) / np.linalg.norm(end - prev)
        up = np.array([0, 0, 1.0]) if name != "Thumb" else np.array([-.25, .35, .9])
        up = up - a * (up @ a); up /= np.linalg.norm(up)
        c = end - a * .28 + up * r[-1] * .93
        s = np.cross(a, up)
        e = [sum((q[i] - c[i]) * v[i] for i in range(3)) for v in (a, s, up)]
        m = np.maximum(m, box(e, (0, 0, 0), (.70, .54 * r[-1] / .74, .3), .15) < 0)
    return m


# ---- sneaker: local axes u across (+ outside), f forward from the heel, z up
FOOT = np.array([14.4, 11.2, 0.0])
TOE_OUT = np.radians(7)
LEN = 31.5


def shoe_frame(p):
    x, y = p[0] - FOOT[0], p[1] - FOOT[1]
    c, s = np.cos(TOE_OUT), np.sin(TOE_OUT)
    return x * c + y * s, -(y * c - x * s), p[2]


OUT = rows([(0, 2.4, 0), (1.2, 3.9, 0), (4, 4.8, 0), (9, 5.0, .05), (14, 4.9, .1), (20, 5.7, .05), (24.5, 5.8, -.15), (28, 4.9, -.45), (30.4, 3.2, -.7), (31.5, 1.7, -.8)])
TOP = rows([(0, 14.0), (2, 15.5), (6, 15.8), (11, 15.5), (14, 13.6), (17.5, 10.6), (21, 8.6), (25, 7.7), (28, 6.9), (31.5, 5.0)])


def outline(u, f):
    w, c = OUT(f)
    side = np.abs(u - c) - w
    return np.maximum(side, np.maximum(-f, f - LEN))


def shoe_zones(u, f, z):
    """Named panels (positive inside), shared by the relief and the paint."""
    w, c = OUT(f)
    k = np.abs(u - c) / w
    guard = 7.9 - z + 2.1 * step(24, 30, f) - 9 * step(20.5, 18.2, f)                      # wrap round the toe
    guard = np.minimum(guard, (f - 19.0 - 1.7 * np.clip(7.5 - z, 0, 4)) * .6)
    heel = 6.6 + .22 * np.maximum(z - 5, 0) ** 1.15 - f                                          # heel counter with a fin
    heel = np.maximum(heel, np.minimum(1.5 - np.abs(z - 7.2 - .16 * (f - 6)), 12.4 - f) * .8)
    stay = np.minimum(k - .40 - .02 * (f - 12), .5) * 6
    stay = np.minimum(stay, np.minimum(f - 10.6, 20.0 - f + .35 * (z - 8)))
    stay = np.minimum(stay, z - (9.1 - .16 * (f - 14)))
    strap = 1.45 - np.abs(z - 13.9 + .22 * (f - 6))
    collar = z - 15.6
    return dict(guard=guard, heel=heel, stay=stay, strap=strap, collar=collar)


def shoe(p, relief=True):
    u, f, z = shoe_frame(p)
    fc = np.clip(f, 0, LEN)
    w, c = OUT(fc)
    top = TOP(fc)[0]
    # sole: rounded slab with toe spring, a groove and tread
    spring = 1.25 * step(23, 31.5, f) ** 1.4 + .35 * step(2, 0, f)
    flat = length(np.maximum(np.abs(u - c) - w + 1.6, 0), np.maximum(np.maximum(2.0 - f, f - LEN + 2.6), 0)) - 1.9
    zz = z - spring
    sole = smax(flat, np.maximum(-zz, zz - 4.3 - .5 * step(9, 2, f)), .9)
    if relief:
        sole = sole + .16 * np.exp(-((zz - 3.05) / .13) ** 2) + .13 * np.exp(-((zz - 1.0) / .12) ** 2)
        sole = sole + .12 * step(1.0, .8, zz) * (np.cos(f * 4.2) > .55)
        sole = sole + .10 * step(12, 10, f) * step(3.0, 2.7, zz) * step(1.1, 1.3, zz) * (np.cos(f * 5.5) > .2)
    # upper: rounded vault along the foot plus the ankle shaft
    h = top - 2.5
    W = w * .93
    q = (np.abs((u - c * (1 - (z - 4) / 30)) / W) ** 2.5 + np.abs(np.maximum(z - 2.5, 0) / h) ** 2.5 + 1e-9) ** (1 / 2.5)
    vault = (q - 1) * np.minimum(W, h)
    vault = length(np.maximum(vault + 1.2, 0), np.maximum(np.maximum(1.9 - f, f - LEN + 2.4), 0)) - 1.2 + np.minimum(np.maximum(vault + 1.2, np.maximum(1.9 - f, f - LEN + 2.4)), 0)
    shaft = np.sqrt((u / 4.7) ** 2 + ((f - 8.0) / 6.7) ** 2 + 1e-9)
    shaft = smax((shaft - 1) * 4.9, np.maximum(z - 19.2, 6 - z), 1.2)
    up = smin(vault, shaft, 1.8)
    tongue = box([u, f - 14.0 - (15.0 - z) * .62, z], (0, 0, 14.2), (3.0, .75, 5.2), .7)
    up = smin(up, tongue, .5)
    if relief:
        a = shoe_zones(u, fc, z)
        for k, amt in (("guard", .24), ("heel", .24), ("stay", .22), ("strap", .30), ("collar", .0)):
            up = up - amt * step(-.10, .10, a[k])
            up = up + .07 * np.exp(-((a[k] - .42) / .09) ** 2) * (amt > 0)    # stitch line
        up = up - .35 * np.exp(-((z - 17.2) / 1.0) ** 2)                       # padded collar
        up = up + .09 * (np.exp(-(u / 3.0) ** 2 - (((f - 25) % 1.5 - .75) / .22) ** 2) * step(8.0, 8.3, z) * step(22.5, 23, f) * step(28.5, 28, f))  # toe vents
    return np.minimum(up, sole)


def lace_height(fk):
    """Top of the shoe on its middle line, so the laces lie on the tongue."""
    zs = np.linspace(20, 5, 400, dtype=np.float32)
    c, s = np.cos(TOE_OUT), np.sin(TOE_OUT)
    p = [FOOT[0] + fk * s + zs * 0, FOOT[1] - fk * c + zs * 0, zs]
    return float(zs[np.argmax(shoe(p, False) < 0)])


def laces(p):
    u, f, z = shoe_frame(p)
    d = np.full_like(u, 9.0)
    for k in range(6):
        fk = 13.4 + k * 1.42
        zk = lace_height(fk)
        for s in (-1, 1):
            a = (-2.75 * s, fk - .35 * s, zk - .75); b = (0, fk, zk + .42 - k * .02); c = (2.75 * s, fk + .35 * s, zk - .75)
            d = np.minimum(d, chain([u, f, z], [a + (.27,), (-1.5 * s, fk - .2 * s, zk + .22, .29), b + (.29,), (1.5 * s, fk + .2 * s, zk + .22, .29), c + (.27,)]))
    for s in (-1, 1):                                                     # bow
        d = np.minimum(d, chain([u, f, z], [(0, 13.0, 14.9, .30), (1.7 * s, 13.2, 15.5, .28), (2.9 * s, 14.0, 14.8, .28), (2.3 * s, 14.6, 13.9, .28), (.2 * s, 13.9, 14.6, .28)]))
        d = np.minimum(d, chain([u, f, z], [(0, 13.4, 14.7, .28), (1.3 * s, 15.2, 13.7, .26), (2.0 * s, 16.4, 12.4, .26)]))
    return d


def chain_links(pts, r=.5, wire=.17, n=None):
    """Curb chain: alternating tilted oval links along a closed or open path. Returns v, f."""
    from scipy.interpolate import CubicSpline
    pts = np.asarray(pts, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    c = CubicSpline(s, pts)
    n = n or int(s[-1] / (r * 1.45))
    V, F = [], []
    a, b = np.linspace(0, 2 * np.pi, 11)[:-1], np.linspace(0, 2 * np.pi, 6)[:-1]
    for i in range(n):
        t = s[-1] * (i + .5) / n
        o, d = c(t), c(t, 1); d /= np.linalg.norm(d)
        out = np.array([o[0], o[1] * 1.0, 0]); out -= d * (out @ d); out /= np.linalg.norm(out)
        w = np.cross(d, out)
        ang = .75 if i % 2 else -.75
        w, out = w * np.cos(ang) + out * np.sin(ang), out * np.cos(ang) - w * np.sin(ang)
        ring = o + r * (1.15 * np.cos(a)[:, None] * d + .78 * np.sin(a)[:, None] * w)
        rad = np.cos(a)[:, None] * d + np.sin(a)[:, None] * w
        base = len(V) * 50
        V.append((ring[:, None] + wire * (np.cos(b)[None, :, None] * rad[:, None] + np.sin(b)[None, :, None] * out)).reshape(-1, 3))
        for j in range(10):
            for k in range(5):
                q = [j * 5 + k, ((j + 1) % 10) * 5 + k, ((j + 1) % 10) * 5 + (k + 1) % 5, j * 5 + (k + 1) % 5]
                F += [(base + q[0], base + q[1], base + q[2]), (base + q[0], base + q[2], base + q[3])]
    return np.concatenate(V), np.array(F)


if __name__ == "__main__":
    import sys, paint
    from concurrent.futures import ThreadPoolExecutor
    h = float(sys.argv[2]) if len(sys.argv) > 2 else .25
    tip = W0 + L * 21
    lo, hi = np.minimum(WR, tip) - 6.5, np.maximum(WR, tip) + 5.5
    B = dict(hand=(hand, lo[0] - 1, hi[0], lo[1] - 3, hi[1], lo[2], hi[2], .72), shoe=(shoe, 5, 25, -24, 14, -.6, 20.5, 1), laces=(laces, 8, 21, -14, 2, 5.5, 17, .5))
    C = dict(hand=(156, 91, 58), shoe=(78, 38, 108), laces=(238, 230, 214))
    out = {}
    def go(k):
        f, *b, m = B[k]
        return k, mesh(f, *(np.arange(b[i], b[i + 1] + h * m, h * m, np.float32) for i in (0, 2, 4)))
    with ThreadPoolExecutor(3) as ex:
        for k, (v, f) in ex.map(go, B):
            print(k, len(f))
            for n, sx in (("L", 1), ("R", -1)):
                out[k + n + "_v"], out[k + n + "_f"], out[k + n + "_c"] = v * [sx, 1, 1], f[:, ::sx], (paint.PAINT[k](v) if k in paint.PAINT else np.array(C[k], float))
    silver = np.array([196, 198, 206.])
    for i, (w, drop, r) in enumerate(((7.4, 134.5, .62), (6.6, 141.5, .46))):     # two chains lying on the tee
        k = np.linspace(-1, 1, 21)
        path = np.stack([w * np.sin(k * np.pi / 2) * (.25 + .75 * np.abs(k)) ** .5, -12.6 + 8.0 * np.abs(k) ** 3.0, drop + (157 - drop) * np.abs(k) ** 1.35], 1)
        out[f"chain{i}_v"], out[f"chain{i}_f"] = chain_links(path, r, r * .34)
        out[f"chain{i}_c"] = silver
    tag = lambda p: smax(box(p, (0, -12.9, 131.2), (1.15, .34, 2.1), .22), -box(p, (0, -13.3, 131.2), (.75, .16, 1.65), .08), .08)
    out["tag_v"], out["tag_f"] = mesh(tag, spaced(-1.6, 1.6, .08), spaced(-13.6, -12.2, .08), spaced(128.6, 133.8, .08)); out["tag_c"] = silver
    for n, sx in (("L", 1), ("R", -1)):                                              # hoops, placed on the lobes in head space
        c = np.array([7.35, .95, -4.95]) * HEAD_SCALE + HEAD_AT
        v, f = chain_links([c - [0, 0, .5], c + [0, 0, .5]], 1.05, .2, 1)
        out[f"hoop{n}_v"], out[f"hoop{n}_f"], out[f"hoop{n}_c"] = v * [sx, 1, 1], f[:, ::sx], silver
    np.savez(sys.argv[1], center=np.array([0, 0, 88.]), extent=185., **out)
