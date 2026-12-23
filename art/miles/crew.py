"""Dre and Kai, from Miles's sculpt: the same face, hands, shoes and bones, each with his own clothes, hair and colours.
Usage: crew.py <dre|kai> <all.npz from Miles's sculpt> <hair.npz> <output folder>"""
import sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
import build, hair, head, limbs, outfit, paint
from sdf import *

WHO, SRC, HAIR, OUT = sys.argv[1:5]
DRE = WHO == "dre"
lay, edge, step_ = paint.lay, paint.edge, step
to_head = build.to_head
C = lambda *c: np.array(c, float)
OLIVE, ORANGE, CREAM, GREY, COAL, TEAL, WHITE, SILVER = C(82, 88, 52), C(226, 104, 24), C(236, 220, 192), C(62, 59, 66), C(33, 32, 38), C(22, 124, 116), C(232, 230, 226), C(196, 198, 206)
SKIN = C(142, 88, 58) if DRE else paint.SKIN
sc = lambda f: (lambda p: f(to_head(p)) * build.HS)
INKS = C(24, 18, 19) if DRE else C(38, 24, 20)                      # hair
build.MARKS = dict(mole=0.0, jaw=.8)

# ---- Dre: a cream tee, a mechanic's vest over it, bare arms --------------------------------------------------------------
TEE = rows([(97, 19.0, -13.4, 14.4, 2.4), (100, 19.2, -13.6, 14.6, 2.4), (105, 17.6, -12.8, 13.6, 2.4), (112, 16.8, -11.8, 12.2, 2.4), (121, 17.4, -12.0, 12.6, 2.5), (131, 17.8, -11.8, 12.4, 2.5), (140, 18.2, -11.2, 12.0, 2.4),
            (146, 17.8, -10.2, 11.0, 2.3), (150, 15.6, -9.0, 9.8, 2.2), (154, 11.2, -7.6, 8.4, 2.1), (158, 7.4, -6.4, 7.4, 2.0)])
VEST = rows([(106, 18.4, -13.6, 14.4, 2.5), (112, 18.8, -13.9, 14.6, 2.5), (121, 19.2, -13.9, 14.6, 2.5), (131, 19.4, -13.5, 14.3, 2.5), (140, 19.4, -12.7, 13.6, 2.4), (146, 18.8, -11.6, 12.5, 2.3), (150, 16.8, -10.3, 11.2, 2.2),
             (154, 12.8, -8.8, 9.8, 2.1), (158, 9.2, -7.6, 8.8, 2.0)])
ARM = rows([(-.4, 6.0), (.3, 5.6), (.7, 5.0), (.95, 4.5), (1.12, 4.7), (1.35, 4.7), (1.65, 3.8), (1.9, 3.2), (2.05, 3.1)])
CUT = rows([(-.4, 7.6), (0, 8.0), (.45, 7.7), (.8, 7.6), (1.0, 7.5)])


def tee(p):
    x, y, z = p; s = np.sign(x); ang = np.arctan2(x, -y)
    d = section_(p, TEE) - .5 * step(150, 118, z) * (pinch(ang * 1.7 + .3 * np.sin(z * .14 + s)) - .5) * (.4 + .8 * outfit.noise(p, .14, 2.0))
    t, r, a = outfit.arm(p); sl = r - CUT(t)[0] - .6 * step(.2, .6, t) * (pinch(t * 3.1 + .4 * np.sin(a + s)) - .5)
    d = smin(d, sl, 3.0); d = smax(d, (z + .55 * np.abs(x) - 157.0) * .88, 3.0); t_end = (t - .80) * 25
    d = np.where(np.abs(x) > 17, smax(d, t_end, .5), d)
    d = smax(d, -ellipsoid(p, (0, -1.6, 161.0), (7.2, 9.4, 9.6)), .5); low = 97.6 + .5 * np.sin(ang * 2 + 1)
    return smax(d, np.where(np.abs(x) < 24, low - z, -9), .3)


pinch, section_ = outfit.pinch, outfit.section


def arms(p):
    t, r, a = outfit.arm(p); d = r - ARM(t)[0] - .25 * np.exp(-((t - .5) / .25) ** 2) * np.cos(a)
    return smax(smax(d, (t - 2.03) * 25, .3), (.35 - t) * 25, .3)


OPENS = lambda z: np.interp(z, [104, 112, 140, 150, 160], [6.4, 6.0, 4.8, 5.0, 6.4])
POCKETS = ((10.6, 137.2, 4.1, 3.9), (11.6, 119.2, 5.3, 5.6))          # across, up, half sizes


def vest(p):
    x, y, z = p; ax = np.abs(x); ang = np.arctan2(x, -y)
    out = section_(p, VEST) - .35 * (pinch(ang * 2.1 + .3 * np.sin(z * .2)) - .5) * step(135, 115, z)
    for cx, cz, w, h in POCKETS:                                     # bellows pockets with a flap
        u, v = ax - cx, z - cz; e = np.maximum(np.abs(u) - w, np.abs(v) - h); f = np.maximum(np.abs(u) - w - .4, np.abs(v - h + 1.2) - 1.5)
        out = out - 1.0 * step(.35, -.35, e) * (y < 0) - .55 * step(.2, -.2, f) * (y < 0)
    out = out - .25 * step(108.6, 108.0, z)
    d = smax(out, -(out + 1.3), .3)
    d = smax(d, -np.maximum(ax - OPENS(z), y + 1), .4)
    t, r, a = outfit.arm(p); d = smax(d, -np.maximum(np.maximum(r - 8.6, 14.8 - ax), -9), .5) if False else smax(d, -(np.hypot((y - .8) / 1.0, (z - 141.0) / 1.32) - 8.8 + 99 * (ax < 15.2)), .5)
    d = smax(d, -ellipsoid(p, (0, -1.0, 162.5), (8.2, 9.6, 10.0)), .5)
    ring = np.hypot(x / 9.6, (y - .2) / 9.4); band = np.abs((ring - 1) * 9.5 - .10 * (z - 152)) - .75        # the collar stands up and folds over
    col = smax(smax(band, np.abs(z - 154.4 + .32 * (y < 0) * -y * .6) - 3.0, .5), -np.maximum(ax - 5.4, y + 1), .4)
    return smax(smin(d, col, .8), np.where(ax < 24, 107.2 - z, -9), .3)


def goggles(p, lens=False):
    """Pushed up into the locs, head space."""
    x, y, z = p; ax = np.abs(x); c, s = np.cos(.42), np.sin(.42); Y, Z = y + 9.6, z - 9.3; v, n = Z * c + Y * s, Y * c - Z * s; n = n + .045 * ax * ax - .5; e = np.hypot(np.maximum(np.abs(ax - 4.2 + .1 * v) - 1.9, 0), np.maximum(np.abs(v) - .9, 0)) - 1.75
    if lens: return np.maximum(e + .5, np.abs(n + .55) - .22)
    cup = smax(np.maximum(e, np.abs(n) - 1.0), -(e + .62), .15); bridge = np.maximum(np.maximum(ax - 1.2, np.abs(v) - .5), np.abs(n) - .5)
    return np.minimum(cup, bridge)


def strap_band(p):
    x, y, z = p; zt = z - 6.9 - .24 * (-y); d = np.abs((np.sqrt((x / 9.6) ** 2 + ((y - .8) / 11.2) ** 2 + 1e-6) - 1) * 10.1) - .35
    return np.maximum(np.maximum(d, np.abs(zt) - 1.0), -7.6 - y)


# ---- Kai: a soft beanie over the locs -----------------------------------------------------------------------------------
def beanie(p):
    x, y, z = p; zt = z - .20 * y; a = np.arctan2(x, y); d = ellipsoid(p, (0, 3.6, 8.6), (10.3, 12.2, 9.6)) - .10 * np.cos(a * 38) * step(14.5, 10, z) - .5 * (pinch(z * .22 + .3 * np.sin(a * 2)) - .5) * step(-3, 5, y)
    roll = np.maximum(np.abs((np.sqrt((x / 9.3) ** 2 + ((y - 1.0) / 11.0) ** 2 + 1e-6) - 1) * 9.4 - .05) - .62, np.abs(zt - 6.9) - 2.1) - .10 * np.cos(a * 38)
    return smin(smax(d, 5.5 - zt, .3), roll, .4)


# ---- colours --------------------------------------------------------------------------------------------------------------
def look(name, p):
    x, y, z = p.T; ax = np.abs(x); base = name[:-1] if name in ("handL", "shoeL", "pocketL", "lacesL") else name; flat = lambda c: np.tile(np.asarray(c, float), (len(p), 1)); q = (p - build.HO) / build.HS
    if base in ("head", "arms"):
        c = build.colour("head", p) / paint.SKIN * SKIN if base == "head" else flat(SKIN)
        if base == "arms": t = outfit.arm(p.T)[0]; return lay(lay(c, edge((t - 1.86) * 25), COAL), edge(.35 - np.abs(t - 1.875) * 25), ORANGE * .8)
        c = lay(c, step(.30, .12, hair.cap(q.T)), INKS * .9)
        if DRE:                                                       # a small goatee under the lip
            r = q[:, 2] + head.shorten(q[:, 2]) * .30; g = np.exp(-((np.abs(q[:, 0]) / 1.5) ** 2 + ((r + 10.0) / .9) ** 2)) * (q[:, 1] < -4); return lay(c, g * .8, C(34, 22, 20))
        b = np.minimum(1.35 - np.abs((q[:, 0] + 4.7) * .96 + (q[:, 2] + 2.5) * .28), .62 - np.abs((q[:, 2] + 2.5) * .96 - (q[:, 0] + 4.7) * .28)) - 9 * (q[:, 1] > -3)   # the plaster on his cheek
        return lay(lay(c, edge(b, .08), C(224, 178, 132)), edge(np.minimum(b, .42 - np.abs(q[:, 0] + 4.7)), .08), C(200, 146, 104))
    if base == "hand":
        c = paint.hand(p) * (SKIN / paint.SKIN)
        if DRE: w = [ax, y, z]; l = limbs.hand_frame(w)[0]; c = lay(c, edge(9.6 - l), COAL); c = lay(c, edge(.35 - np.abs(l - 9.2)), ORANGE * .8); c = lay(c, edge(.5 - np.abs(l - 1.5)), GREY * 1.4)
        return c
    if base == "shoe":
        v = p.copy(); v[:, 0] = ax; u, f, zz = limbs.shoe_frame(v.T); fc = np.clip(f, 0, limbs.LEN); Z = limbs.shoe_zones(u, fc, zz); k = np.abs(u - limbs.OUT(fc)[1]) / limbs.OUT(fc)[0]
        a, b, m = (ORANGE, C(74, 74, 64), CREAM) if DRE else (TEAL, COAL, WHITE)
        c = flat(m); c = lay(c, edge(Z["guard"]), a); c = lay(c, edge(Z["heel"]), a); c = lay(c, edge(Z["stay"]), b); c = lay(c, edge(zz - 12.6 + .2 * (f - 6)) * (f < 13.8), b); c = lay(c, edge(Z["strap"]) * (f < 14), a)
        c = lay(c, edge(paint.star(f - 13.6, zz - 8.4, 3.0)) * (k > .7) * (zz > 4.5), a if DRE else b); c = lay(c, edge(4.6 - zz), m); return lay(c, edge(1.0 - zz), a)
    if base == "laces": return flat(C(120, 112, 100) if DRE else WHITE)
    if base in ("jeans", "pocket"):
        c0 = GREY if DRE else COAL * 1.05; c = flat(c0); c = lay(c, .45 * outfit.noise(p.T, .11, 3.0), c0 * 1.35); g = lambda d, w=.14: edge(w - np.abs(d), .06); st = c0 * .55
        if base == "pocket": e = np.maximum(np.abs(y - 1.0) - 6.6, np.maximum(63.3 - z, z - 81.4)); c = lay(lay(c, g(e), st), g(z - 77.8), st); return lay(c, edge(.6 - np.hypot(y - 1.0, z - 79.3)), ORANGE if DRE else SILVER)
        u, w_, _, _ = outfit.leg_coords(p.T); c = lay(c, g(w_ - .6) * (u > 0), st); c = lay(c, g(x) * (z > 84), st); return lay(c, edge(19.5 - z), c0 * .7)
    if base == "jacket":
        if DRE: c = flat(CREAM); t = outfit.arm(p.T)[0]; c = lay(c, edge(.12 - np.abs((t - .74) * 25), .06) * (ax > 18), CREAM * .8); return lay(c, edge(.12 - np.abs(z - 99.2), .06), CREAM * .8)
        t, r, a = outfit.arm(p.T); sl = ((r - outfit.SLEEVE(t)[0]) < outfit.section(p.T, outfit.TORSO)) & (ax > 16); c = flat(COAL); o = ax - outfit.opening(z); front = (y < 0) & (ax < 13)
        c = lay(c, edge(1.0 - o) * front, TEAL * .9); c = lay(c, edge(.30 - np.abs(o - .55)) * front * (np.cos(z * 9) > -.2), SILVER); c = lay(c, edge(.16 - np.abs(z - 132.5), .06) * ~sl, COAL * .6)
        c = lay(c, edge(paint.star(x - 11.0, z - 139.5, 3.0)) * (y < 0) * ~sl, WHITE); c = lay(c, edge(paint.star(x, z - 134, 6.0)) * (y > 4) * ~sl, COAL * 1.9); c = lay(c, edge((t - 1.80) * 25) * sl, COAL * .7)
        return lay(c, edge(109.4 - z) * (ax < 22) * ~sl, COAL * .7)
    if base == "tee": c = flat(TEAL * .85); return lay(c, edge(.30 - np.abs(ax - 3.0 - .02 * (z - 140))) * (z > 128) * (z < 152), WHITE)
    if base == "hem": return flat(TEAL * .95) * (.97 + .03 * np.cos(z * 14))[:, None]
    if base == "hood": return flat(TEAL) * (.97 + .03 * np.cos(z * 14))[:, None]
    if base == "hat": s = paint.star(q[:, 0] - 3.2, q[:, 2] - .20 * q[:, 1] - 7.3, 2.2); a = np.arctan2(q[:, 0], q[:, 1]); c = flat(COAL * .85) * (.92 + .10 * np.cos(a * 38))[:, None]; return lay(c, edge(s) * (q[:, 1] < -3), WHITE)
    # the vest
    c = flat(OLIVE); front = y < 0; c = lay(c, .35 * outfit.noise(p.T, .15, 4.0), OLIVE * .8); st = lambda d: edge(.14 - np.abs(d), .06); o = ax - OPENS(z)
    c = lay(c, edge(1.1 - o) * front * (ax < 13) * (z < 152), GREY); c = lay(c, edge(.28 - np.abs(o - .7)) * front * (ax < 13) * (np.cos(z * 9) > -.2) * (z < 152), SILVER * .9)
    for cx, cz, w, h in POCKETS:
        u, v = ax - cx, z - cz; e = np.maximum(np.abs(u) - w, np.abs(v) - h); c = lay(c, st(e + .5) * front, OLIVE * .6); c = lay(c, st(v - h + 2.4) * front * (np.abs(u) < w), OLIVE * .5); c = lay(c, edge(.55 - np.hypot(u, v - h + 1.5)) * front, C(150, 146, 130))
    c = lay(c, edge(np.minimum(2.5 - np.abs(ax - 10.4), .95 - np.abs(z - 143.6))) * front, ORANGE); c = lay(c, edge(np.minimum(1.9 - np.abs(ax - 10.4), .25 - np.abs(z - 143.6))) * front, CREAM)          # his tags
    c = lay(c, st(z - 139.0 - .02 * x * x) * ~front, OLIVE * .6); c = lay(c, edge(108.4 - z), OLIVE * .7); return lay(c, edge(np.minimum(z - 151.8, 10.9 - np.hypot(x, y))), GREY * .85)


def locs():
    """Dre's are shorter and stick out more; Kai's come out from under the hat."""
    from scipy.interpolate import CubicSpline
    O, W, r = [], [], np.random.default_rng(5)
    if DRE:
        h = np.load(HAIR); clear = lambda q: np.minimum(goggles(q), goggles(q, True) - .6)
        for p, w in zip(h["P"], h["R"]):
            s = CubicSpline(np.linspace(0, 1, len(p)), p); t = np.linspace(0, .70, 40); hit = np.nonzero(clear(s(t).T) < w * .8)[0]; end = t[hit[0]] if len(hit) else .70          # nothing grows through the goggles
            if end > .22: O.append(s(np.linspace(0, end, 9))); W.append(w * 1.06)
        return np.array(O, "f4"), np.array(W, "f4")
    for ring, n in ((0, 25), (1, 21)):                                  # two rows hanging from under the brim
        for a in (np.arange(n) + .5 * ring + r.uniform(-.2, .2, n)) / n * 2 * np.pi:
            f = abs((a + np.pi) % (2 * np.pi) - np.pi) / np.pi; o = np.array([np.sin(a), -np.cos(a), 0]); long = np.interp(f, [0, .10, .20, .30, .45, 1], [2.6, 4.4, 7.6, 11.0, 12.0, 9.6]) * r.uniform(.72, 1.14) + ring * .7
            root = np.array([0, 1.0, 0]) + o * [8.5 + .6 * ring, 10.1 + .6 * ring, 0]; root[2] = 4.9 + .20 * root[1]; side = np.array([np.cos(a), np.sin(a), 0]) * (r.uniform(-.16, .16) + (.62 * np.sign(np.sin(a)) if f < .20 else 0)); d, q = np.array([0, 0, -1.0]) + o * (.34 + .42 * ring * r.uniform(.3, 1.2)) + side, [root + [0, 0, .8]]
            for k in range(8): d = d / np.linalg.norm(d); q.append(q[-1] + d * long / 8); d = d - o * .03 * (k < 5) + o * .05 * (k > 5) + [0, 0, -.05]
            O.append(q); W.append(r.uniform(.72, .92))
    Q = np.array(O, "f4").reshape(-1, 3)
    for _ in range(12): Q += normals(head.head, Q, .08) * np.clip(.75 - head.head(list(Q.T)), 0, .5)[:, None]                    # they rest on his face, not in it
    return Q.reshape(len(O), 9, 3), np.array(W, "f4")


def ribbon(path, wide, thick=.18):
    """A flat strap along a path, facing away from the body."""
    from scipy.interpolate import CubicSpline
    s = CubicSpline(np.linspace(0, 1, len(path)), np.asarray(path, float)); t = np.linspace(0, 1, 40); c, d = s(t), s(t, 1); d /= np.linalg.norm(d, axis=1, keepdims=True); out = c * [1, 1, 0]; out /= np.linalg.norm(out, axis=1, keepdims=True); w = np.cross(d, out); w /= np.linalg.norm(w, axis=1, keepdims=True); n = np.cross(w, d)
    v = np.concatenate([c + w * a * wide + n * b * thick for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); k, f = len(t), []
    for i in range(k - 1):
        for j in range(4): a, b = j * k + i, ((j + 1) % 4) * k + i; f += [(a, b, b + 1), (a, b + 1, a + 1)]
    return v, np.array(f)


def main():
    t0 = time.time(); src = np.load(SRC); d = {}
    P = dict(head=build.PARTS["head"], jeans=build.PARTS["jeans"], handL=build.PARTS["handL"], shoeL=build.PARTS["shoeL"], lacesL=build.PARTS["lacesL"], pocketL=(700, outfit.pocket, .9, 1))
    if DRE: new = dict(jacket=(5200, tee, .9, 0), vest=(8000, vest, 1.1, 0), arms=(2600, arms, .8, 0)); B = dict(jacket=(-40, 40, -16, 17, 95, 162, .42), vest=(-24, 24, -19, 19, 104, 162, .32), arms=(-46, 46, -8, 9, 92, 142, .4))
    else: P.update({k: build.PARTS[k] for k in ("jacket", "tee", "hem", "hood")}); new = dict(hat=(3000, sc(beanie), 1.2, 0)); B = dict(hat=(-13, 13, -14, 18, 168, 191, .22))
    for k in P: a = "pocket" if k == "pocketL" else k; d[k + "_v"], d[k + "_f"] = src[a + "_v"], src[a + "_f"]
    grid = lambda b, h: (np.arange(b[i], b[i + 1] + h, h, np.float32) for i in (0, 2, 4))
    with ThreadPoolExecutor(3) as ex:
        for k, (v, f) in ex.map(lambda k: (k, mesh(new[k][1], *grid(B[k], B[k][-1]))), new): d[k + "_v"], d[k + "_f"] = v.astype("f4"), f; print(k, len(f), end=" ")
    P.update(new); print("sculpted", round(time.time() - t0, 1), "s")
    def extras(add, smooth):
        L, R = locs(); v, f, uv, _, _ = hair.tubes(L, R, 8, 11); v = v * build.HS + build.HO; add("hair", "hair", v, f, smooth(v, f), uv * [1, 3 if not DRE else 2.2]); print("locs", len(L))
        for k, n, c in (("cap", 900, INKS * .8), ("lash", 700, (16, 11, 13))): v, f = build.thin(src[k + "_v"], src[k + "_f"], n); add("dark", k, v, f, smooth(v, f), None, (np.array(c) / 255) ** 2.2)
        for k in ("hoopL", "hoopR", "chain0" if not DRE else "chain1"): v, f = build.thin(src[k + "_v"], src[k + "_f"], 2400 if "chain" in k else 260); add("metal", k, v, f, smooth(v, f), None, (.42, .42, .48))
        solid = lambda fn, b, h, n: build.thin(*(lambda v, f: (v * build.HS + build.HO, f))(*mesh(fn, *grid(b, h))), n)
        v, f = solid(lambda p: head.brow(p) + .11, (-6.9, 6.9, -10.5, -3, .9, 4.4), .12, 500); add("dark", "brow", v, f, smooth(v, f), None, (INKS / 255) ** 1.6)
        if DRE:
            v, f = solid(goggles, (-9, 9, -15, -2, 4, 15), .13, 2600); add("dark", "goggles", v, f, smooth(v, f), None, (.030, .026, .030))
            v, f = solid(lambda p: goggles(p, True), (-9, 9, -15, -2, 4, 15), .13, 700); add("metal", "lens", v, f, smooth(v, f), None, (.05, .10, .26))
            v, f = solid(strap_band, (-11, 11, -12, 13, 3, 16), .2, 900); add("dark", "band", v, f, smooth(v, f), None, ORANGE / 255)
            for path in ([(9.0, -13.6, 101.5), (11.6, -14.6, 92), (15.6, -13.2, 83.5), (19.6, -8.0, 82), (21.2, -1.0, 89), (20.0, 2.0, 100)], [(8.0, -13.9, 101.5), (8.6, -14.9, 92), (8.8, -14.9, 82), (8.7, -14.6, 73)], [(-9.0, -13.6, 101.5), (-12.6, -14.4, 89), (-17.2, -11.6, 82), (-20.8, -4.0, 87), (-20.0, 2.0, 100)]):
                v, f = ribbon(path, .75); add("dark", "strap", v, f, smooth(v, f), None, ORANGE / 255)
        else:                                                         # a silver star on the chain
            star = lambda p: np.maximum(-paint.star(p[0], p[2] - 131.0, 2.1) * .5, np.abs(p[1] + 13.3) - .28); v, f = mesh(star, *grid((-2.4, 2.4, -13.9, -12.7, 128.4, 133.6), .07)); v, f = build.thin(v, f, 400); add("metal", "tag", v, f, smooth(v, f), None, (.55, .55, .60))
    build.make(d, P, {"_body": look}, extras, OUT + WHO, 1536)
    tone = INKS / C(27, 21, 24); t = np.asarray(Image.open(OUT + "../miles/miles_loc.png").convert("RGB"), float) * tone; Image.fromarray(np.clip(t, 0, 255).astype("u1")).save(OUT + WHO + "_loc.png"); print(WHO, round(time.time() - t0), "s")


main()
