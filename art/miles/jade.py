"""Jade, the driver: racing jacket, crop top, high-waisted cargos, curls. Usage: jade.py <output folder> [texture size]"""
import sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import build, hair, head, limbs, outfit, paint, woman
from sdf import *

RED, CREAM, BLACK, STITCH, SKIN = (np.array(c, float) for c in ((158, 22, 28), (228, 208, 174), (32, 28, 33), (176, 172, 176), (156, 89, 53)))
GOLD, SILVER = (.66, .40, .09), (.42, .42, .48)
to_head, lay, edge = build.to_head, paint.lay, paint.edge
build.IRIS = .82; outfit.FOLD, outfit.HEM = 1.25, 11.5
head.EYE, head.EYE_R, head.EYE_W, head.BALL = woman.EYE, woman.EYE_R, woman.EYE_W, woman.BALL                       # where build.py puts the eyeballs
outfit.TORSO = rows([(100, 16.6, -11.4, 12.4, 2.4), (106, 17.2, -11.8, 13.0, 2.5), (114, 17.8, -12.6, 13.4, 2.5), (124, 18.0, -13.6, 13.6, 2.5), (134, 18.2, -13.9, 13.6, 2.5), (141, 18.3, -12.8, 13.0, 2.4), (146, 18.0, -11.0, 12.0, 2.3), (150, 15.8, -9.6, 10.8, 2.2), (154, 11.6, -8.0, 9.2, 2.1), (158, 7.6, -6.6, 7.8, 2.0)])
outfit.SLEEVE = rows([(-.5, 7.8), (0, 8.3), (.45, 8.8), (.85, 9.0), (1.1, 9.2), (1.45, 9.9), (1.68, 9.0), (1.79, 6.0), (1.86, 4.7), (2.05, 4.5)])
outfit.LEG = rows([(11, 14.4, 1.4, 7.8, 9.6), (14.5, 14.4, 1.2, 9.2, 11.0), (19, 15.0, 1.0, 11.6, 13.4), (26, 15.4, .6, 12.9, 14.8), (32, 15.2, .5, 12.8, 14.6), (38, 14.6, .4, 12.3, 13.8), (48, 12.9, .2, 11.6, 12.8), (58, 12.0, .1, 10.8, 12.2), (68, 11.1, .3, 10.5, 12.2), (80, 10.0, .7, 10.4, 12.5), (90, 9.0, .8, 9.6, 12.2), (98, 7.2, .4, 6.8, 9.4), (104, 6.2, .2, 5.8, 8.2)])
outfit.HIPS = rows([(74, 9.0, -6.0, 6.5, 2.2), (80, 15.6, -10.5, 12.2, 2.4), (86, 17.8, -11.5, 13.9, 2.4), (92, 18.0, -11.4, 14.0, 2.3), (97, 16.2, -10.4, 12.4, 2.3), (101, 13.8, -9.3, 10.6, 2.3), (105, 13.0, -9.0, 9.9, 2.3)])
OPEN = lambda z: np.interp(z, [104, 116, 130, 142, 150, 156], [12.6, 12.2, 11.2, 9.6, 8.0, 7.6])
low = lambda y: 106.5 + 7.5 * step(5, -9, y)                          # hem: longer at the back


def coat(p):
    x, y, z = p; ax = np.abs(x); d = outfit.jacket_form(p); t, _, a = outfit.arm(p); o = OPEN(z); h = low(y)
    d = d - .30 * np.exp(-((ax - o - .9) / .8) ** 2) * (y < 0) * step(20, 15, ax) - .13 * step(1.845, 1.86, t) * np.cos(a * 26) - .14 * step(h + 3.8, h + 3.4, z) * (ax < 24) * np.cos(np.arctan2(x, -y) * 62)
    d = smax(d, (z + .52 * ax - 159.4) * .88, 3.0)
    d = smax(d, -smax(outfit.jacket_form(p, 1.5), (z + .52 * ax - 159.4) * .88 + 1.3, 3.0), .35)
    d = smax(d, -np.maximum(ax - o, y + 1), .5)
    d = smax(d, -ellipsoid(p, (0, 0, 161.5), (9.6, 10.0, 10.0)), .6)
    return smax(d, np.where(ax < 24, h - z, -9), .1)


def collar(p):
    x, y, z = p; a = np.abs(np.arctan2(x, -(y - .8))); r = np.sqrt((x / 9.0) ** 2 + ((y - .8) / 9.0) ** 2 + 1e-6); d = np.abs((r - 1) * 9.0 - (z - 151) * .10) - .75 - .08 * np.cos(a * 60)
    return smax(smax(d, np.maximum(147.2 - z, z - 156.2 + 2.2 * step(1.9, .8, a)), .7), (.78 + .03 * (156 - z) - a) * 8, .8)


def crop(p):
    x, y, z = p; d = smin(outfit.section(p, woman.FIGURE, -.5), woman.bust(p, .45), 3.2)
    d = d - .16 * step(136, 130, z) * outfit.pinch(np.arctan2(x, -y) * 3.1 + .3 * np.sin(z * .3)) - .12 * step(130.6, 130.2, z)
    return smax(d, np.maximum(128.4 - z, z - 145.2 - .034 * x * x - 2.5 * step(-2, 3, y)), .35)


def cargo(p):
    x, y, z = p; return outfit.jeans([x, y, np.where(z > 90, 90 + (z - 90) * .526, z)])


def belt(p):
    x, y, z = p; d = np.maximum(outfit.section(p, rows([(110, 14.0, -9.8, 10.8, 2.3), (118, 13.1, -9.4, 10.2, 2.3)])), np.abs(z - 114.6) - 1.9)
    return np.minimum(d, smax(box(p, (0, -9.8, 114.6), (3.0, .55, 2.3), .3), -box(p, (0, -10.4, 114.6), (2.0, .45, 1.35), .1), .1))


# ---- hair ---------------------------------------------------------------------------------------------------------------
def puff(p):
    """The volume the curls sit on: full at the sides and back, tucked behind the ears."""
    x, y, z = p; ax = np.sqrt(x * x + .05)
    d = smin(smin(woman.skull(p) - 1.2, ellipsoid(p, (0, 2.2, 4.8), (9.6, 10.2, 8.8)), 1.5), smin(ellipsoid([ax, y, z], (7.6, 6.4, -2.8), (7.0, 7.2, 9.6)), ellipsoid(p, (0, 10.0, -1.0), (12.2, 10.4, 11.8)), 2.5), 2.5)
    s = step(2.2, 4.4, y); k = z - (np.interp(ax, [0, 1.5, 3.5, 5.5, 6.8, 7.8], [8.3, 7.7, 6.7, 5.2, 3.2, 2.4]) * (1 - s) - 30 * s)
    return smax(d, -k * .7, .9)


def ringlets(seed=4):
    r = np.random.default_rng(seed); n = 900; i = np.arange(n) + .5; ph, th = np.arccos(1 - 2 * i / n), np.pi * (1 + 5 ** .5) * i; o = np.array([0, 3.2, .5])
    d = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1); a, b = np.full(n, 1.0), np.full(n, 22.0)
    for _ in range(30): t = (a + b) / 2; out = puff(list((o + d * t[:, None]).T)) > 0; a, b = np.where(out, a, t), np.where(out, t, b)
    root = o + d * t[:, None]; root = root[((root[:, 1] > 3.6) | (root[:, 2] > 6.0)) & (root[:, 2] > -8.5)]; keep = []
    for k in r.permutation(len(root)):
        if all(np.linalg.norm(root[k] - root[j]) > 3.05 for j in keep): keep.append(k)
    start = [(root[k], puff, .30, r.uniform(7.5, 10.5) if root[k][1] > 1.5 else np.clip((root[k][2] - 4.5) * .8, 2.6, 5), None, 1.0) for k in keep]     # short over the forehead
    cap, wall = lambda p: np.minimum(woman.skull(p), puff(p)), lambda p: 3.5 - np.asarray(p[1])
    for sx in (1, -1):                                                          # fringe scallops, the loose curl before each ear, the curtain behind it
        for x, y, z, l, side, size in ((.7, -6.5, 9.4, 2.6, 1.5, .62), (2.0, -6.4, 8.7, 2.7, 1.3, .66), (3.3, -6.0, 8.0, 2.8, 1.1, .68), (4.6, -5.2, 7.5, 2.7, .9, .68), (5.7, -4.0, 7.2, 2.7, .6, .66), (6.6, -2.4, 7.0, 3.2, .3, .7), (8.2, -.6, 7.0, 4.0, .2, .8), (9.2, 1.4, 7.4, 5.0, .2, .95), (9.0, 2.0, 4.6, 4.2, .3, .9)): start.append((np.array([x * sx, y, z]), cap, .50, l, np.array([side * sx, .10, -1.0]), size))
        start.append((np.array([6.5 * sx, -1.6, 5.4]), woman.skull, .62, 8.8, np.array([-.02 * sx, .10, -1.0]), .52))
        for x, z, l in ((5.4, -6.2, 5.0), (7.0, -4.5, 6.0), (8.6, -5.6, 5.5), (8.9, -.2, 6.0), (10.4, 1.8, 6.5), (10.3, -4.0, 6.5), (12.0, .5, 6.5), (11.9, -4.8, 6.0), (13.2, -1.2, 6.5)): start.append((np.array([x * sx, 2.8, z]), wall, .45, l, np.array([.06 * sx, 0, -1.0]), 1.0))
    P, R = [], []; N = 20
    for c, field, off, L, way, size in start:
        c = c.copy(); path = []; steps = 9; g = lambda q: normals(field, q[None].astype(np.float32), .15)[0]
        for _ in range(4): c = c - g(c) * (float(field([np.array([v]) for v in c])[0]) - off)                          # start on the surface
        for k in range(steps):
            nrm = g(c); c = c - nrm * (float(field([np.array([v]) for v in c])[0]) - off); path.append((c.copy(), nrm)); want = way if way is not None else np.array([c[0] * .05, (c[1] - 3) * .06, -1.0 + .06 * max(c[2] - 6, 0)]) + np.array([c[0], c[1] - 1, 0]) * .16 * step(5, 11, c[2]) + np.array([.25 * np.sign(c[0] + 1e-3), .9, 0]) * step(9, 13, c[2])
            v = want - nrm * (want @ nrm); c = c + v / (np.linalg.norm(v) + 1e-6) * L / (steps - 1)
        C, G = np.array([q[0] for q in path]), np.array([q[1] for q in path]); s, t = np.linspace(0, 1, steps), np.linspace(0, 1, N); C = np.stack([np.interp(t, s, C[:, j]) for j in range(3)], 1); G = np.stack([np.interp(t, s, G[:, j]) for j in range(3)], 1)
        for _ in range(5): C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
        T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); G /= np.linalg.norm(G, axis=1, keepdims=True); B = np.cross(T, G); f = r.uniform(0, 6.28) + r.choice([-1, 1]) * t * L / 4.4 * 2 * np.pi; w = size * np.interp(t, [0, .3, .8, 1], [.3, .95, 1.1, .7])
        P.append(C + (np.cos(f) * w)[:, None] * G * .8 + (np.sin(f) * w)[:, None] * B); R.append(size * r.uniform(1.0, 1.28))
    return np.array(P, np.float32), np.array(R, np.float32)


# ---- paint --------------------------------------------------------------------------------------------------------------
def stamp(text, font, size, w, h):
    im = Image.new("L", (w, h)); ImageDraw.Draw(im).text((w / 2, h / 2), text, fill=255, font=ImageFont.truetype("../westbrook/fonts/" + font, size), anchor="mm"); return np.asarray(im, float) / 255


N72, NAME = stamp("72", "Bungee-Regular.ttf", 150, 260, 170), stamp("Racing", "Pacifico-Regular.ttf", 214, 700, 330)
pick = lambda im, u, v: np.where((np.abs(u) < 1) & (np.abs(v) < 1), im[((.5 - v / 2) * im.shape[0]).astype(int).clip(0, im.shape[0] - 1), ((u / 2 + .5) * im.shape[1]).astype(int).clip(0, im.shape[1] - 1)], 0)
rbox = lambda u, v, a, b, r: r - np.hypot(np.maximum(np.abs(u) - a + r, 0), np.maximum(np.abs(v) - b + r, 0)) - np.minimum(np.maximum(np.abs(u) - a + r, np.abs(v) - b + r), 0) * 1.0


def patch(c, u, v, a, b, on):
    """Cream number plate with a black edge."""
    q = rbox(u, v, a, b, .9) * 1.0 - 99 * ~on; c = lay(c, edge(q + .35), BLACK); c = lay(c, edge(q), CREAM); return lay(c, pick(N72, u / (a * .92), v / (b * .92)) * on, BLACK)


def coat_paint(p):
    x, y, z = p.T; ax = np.abs(x); t, r, a = outfit.arm(p.T); sl = ((r - outfit.SLEEVE(t)[0]) < outfit.section(p.T, outfit.TORSO)) & (ax > 14.5); front, h = y < 0, low(y); body = np.tile(RED, (len(p), 1))
    band = np.minimum(z - 121.5, 137.5 - z) - 99 * front; body = lay(body, edge(band), BLACK); body = lay(body, edge(np.minimum(z - 137.5, 139.4 - z) - 99 * front), CREAM); u, v = -(x / 13.5), (z - 129.6) / 6.4; body = lay(body, pick(NAME, u / 1.12, v / 1.12) * (y > 2), CREAM)
    body = lay(body, edge(1.5 - np.abs(y - .6)) * (z > 144), CREAM); body = lay(body, edge(.45 - np.abs(np.abs(y - .6) - 1.9)) * (z > 144), BLACK)                     # stripe along the shoulder
    body = patch(body, np.sign(x) * (ax - 14.6) * 1.0, z - 139.6, 2.7, 2.2, front & (z > 135)); q = np.minimum(2.6 - np.abs(ax - 14.6), 1.6 - np.abs(z - 133.6)) - 99 * ~front; body = lay(body, edge(q), CREAM); body = lay(body, edge(q - .3) * ((np.floor((ax - 14.6) / .85) + np.floor((z - 133.6) / .85)) % 2 == 0), BLACK)
    o = ax - OPEN(z); body = lay(body, edge(1.7 - o) * front * (ax < 17), BLACK); body = lay(body, edge(.22 - np.abs(o - 1.0), .08) * front * (ax < 17), STITCH); body = lay(body, edge(h + 3.6 - z), RED * .72)
    s = np.tile(RED, (len(p), 1)); s = lay(s, edge(np.minimum(t - .10, .30 - t) * 26), BLACK); s = lay(s, edge(np.minimum(t - .30, .345 - t) * 26), CREAM); s = lay(s, edge(2.35 - np.abs(y - .6)) * (t < .10), BLACK); s = lay(s, edge(1.5 - np.abs(y - .6)) * (t < .10), CREAM)
    k = step(.80, 1.12, t); swoop = (1.25 * k + 1.7 * step(1.1, 1.7, t)) - np.abs(a + .9 - .5 * k) * 1.0; q = np.minimum(swoop * 8.6, (t - .78) * 26 - 3.0 * np.abs(a + .9)); s = lay(s, edge(q + 1.0 + 2.0 * step(-.9, .3, a)), BLACK); s = lay(s, edge(q), CREAM)                     # cream sweep over the forearm
    s = patch(s, (a + .25) * 8.8 * np.sign(x), (.58 - t) * 26, 3.3, 2.7, t < .8); s = lay(s, edge((t - 1.80) * 26), RED * .72)
    return np.where(sl[:, None], s, body)


def cargo_paint(p):
    x, y, z = p.T; ax = np.abs(x); u, v, w, h = outfit.leg_coords([x, y, np.where(z > 90, 90 + (z - 90) * .526, z)]); c = np.tile(BLACK * 1.12, (len(p), 1)); c = lay(c, .5 * outfit.noise(p.T, .11, 3.0) * step(100, 60, z), BLACK * 1.55)
    line = lambda d, w=.14: edge(w - np.abs(d), .06)
    c = lay(c, line(v - .6) * (u > 0) * (z < 108), STITCH); c = lay(c, line(np.hypot(ax - 16.8, (z - 113.5) * .62) - 9.4) * (y < -2) * (z > 94), STITCH); c = lay(c, line(np.hypot(ax - 16.8, (z - 113.5) * .62) - 9.4) * (y > 4) * (z > 94), STITCH)
    c = lay(c, line(x) * (y < 0) * (z > 84), STITCH * .8); c = lay(c, line(x) * (y > 0) * (z > 84), STITCH * .8); return lay(c, line(z - 111.6) * (z > 105), STITCH * .7)


def pocket_paint(p):
    x, y, z = p.T; c = np.tile(BLACK * 1.2, (len(p), 1)); e = np.maximum(np.abs(y - 1.0) - 6.6, np.maximum(63.3 - z, z - 81.4)); g = lambda d: edge(.15 - np.abs(d), .06)
    return lay(lay(lay(c, g(e), STITCH), g(z - 77.8), STITCH), edge(.55 - np.hypot(y - 1.0, z - 79.3)), STITCH)


def shoe_paint(p):
    q = p.copy(); q[:, 0] = np.abs(q[:, 0]); u, f, z = limbs.shoe_frame(q.T); fc = np.clip(f, 0, limbs.LEN); Z = limbs.shoe_zones(u, fc, z); c = np.tile(CREAM, (len(p), 1)); k = np.abs(u - limbs.OUT(fc)[1]) / limbs.OUT(fc)[0]
    for n in ("guard", "heel", "stay"): c = lay(c, edge(Z[n]), RED)
    c = lay(c, edge(z - 12.6 + .2 * (f - 6)) * (f < 13.8), RED); c = lay(c, edge(Z["strap"]) * (f < 14), BLACK); c = lay(c, edge(paint.star(f - 13.6, z - 8.4, 3.0)) * (k > .7) * (z > 4.5), BLACK); c = lay(c, edge(4.6 - z), CREAM * 1.04); return lay(c, edge(1.0 - z), RED * .9)


def look(name, p):
    x, y, z = p.T; base = name[:-1] if name in ("handL", "shoeL", "pocketL", "lacesL") else name; flat = lambda c: np.tile(np.asarray(c, float), (len(p), 1)); q = (p - build.HO) / build.HS
    if base == "head": return woman.face_paint(q, SKIN, hairy=step(1.7, .9, puff(q.T)) * step(-1.5, .5, q[:, 2] - np.interp(np.abs(q[:, 0]), [0, 3.5, 5.5, 6.8, 7.8], [7.8, 6.2, 4.9, 2.9, 1.8]) + 30 * step(2.4, 4.4, y)))
    if base == "figure": c = flat(SKIN); c = lay(c, np.exp(-((x / .45) ** 2 + ((z - 118.6) / .8) ** 2)) * (y < 0) * .75, SKIN * .5); c = lay(c, np.exp(-(x / .8) ** 2) * step(117, 121, z) * step(130, 127, z) * (y < 0) * .16, SKIN * .6); c = woman.neck_shade(c, q, SKIN); return lay(c, step(125.5, 128.4, z) * step(131, 128.6, z) * .35, SKIN * .5)
    if base == "tee": return lay(flat(CREAM * 1.05), edge(.12 - np.abs(z - 130.2), .06), CREAM * .75)
    if base == "hair": a = np.arctan2(q[:, 0], q[:, 1] - 3); s = .5 + .5 * np.cos(q[:, 2] * 2.1 + 2.2 * np.sin(a * 11 + .7 * q[:, 2])); return np.array([30, 20, 22.]) * (.45 + .75 * s * step(1.0, 6.0, y))[:, None]
    if base == "belt": return lay(flat(BLACK * .8), edge(np.minimum(3.0 - np.abs(x), 2.3 - np.abs(z - 114.6))) * (y < -9.75), (190, 188, 196))
    return dict(jacket=coat_paint, collar=lambda p: flat(BLACK), cargo=cargo_paint, pocket=pocket_paint, shoe=shoe_paint, laces=lambda p: flat(CREAM * 1.04), hand=lambda p: paint.hand(p) * (SKIN / paint.SKIN))[base](p)


def torus(c, r, w, yaw, squash=1.0, n=40, m=8):
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, n, False), np.linspace(0, 2 * np.pi, m, False), indexing="ij"); e = np.array([np.cos(yaw), np.sin(yaw), 0]); up = np.array([0, 0, 1.0]); o = np.cross(e, up); k = np.cos(a)[..., None] * e * squash + np.sin(a)[..., None] * up
    v = c + k * r + w * (np.cos(b)[..., None] * k + np.sin(b)[..., None] * o); i, j = np.meshgrid(np.arange(n), np.arange(m), indexing="ij"); q = lambda i, j: (i % n) * m + j % m
    return v.reshape(-1, 3), np.concatenate([np.stack([q(i, j), q(i + 1, j), q(i + 1, j + 1)], -1).reshape(-1, 3), np.stack([q(i, j), q(i + 1, j + 1), q(i, j + 1)], -1).reshape(-1, 3)])


def shades(p, lens=False):
    """Sunglasses pushed up into the hair, head space."""
    x, y, z = p; ax = np.abs(x); c, s = np.cos(.42), np.sin(.42); Y, Z = y + 7.6, z - 12.0; v, n = Z * c + Y * s, Y * c - Z * s; n = n - .032 * ax * ax + .3; k = ax - 4.05; e = np.hypot(np.maximum(np.abs(k + .10 * v) - 2.35, 0), np.maximum(np.abs(v + .12 * k) - 1.35, 0)) - 1.0
    if lens: return np.maximum(e + .2, np.abs(n) - .10)
    return np.minimum(np.minimum(smax(np.maximum(e, np.abs(n) - .26), -(e + .36), .08), np.maximum(np.maximum(ax - 1.0, np.abs(v - .7) - .28), np.abs(n) - .22)), capsule([ax, y, z], (7.1, -5.8, 12.8), (9.6, 3.0, 5.0), .24))


def main(out, size):
    t0 = time.time(); sc = lambda f: (lambda p: f(to_head(p)) * build.HS)
    P = dict(jacket=(8500, coat, 1.0, 0), collar=(1200, collar, .8, 0), figure=(1800, woman.figure, .8, 0), tee=(2400, crop, .8, 0), cargo=(7200, cargo, .8, 0), belt=(900, belt, .8, 0), pocketL=(700, outfit.pocket, .9, 1), head=(11500, sc(woman.head), 2.1, 0), hair=(2600, sc(puff), .6, 0), handL=(2000, limbs.hand, 1.1, 1), shoeL=(2000, limbs.shoe, 1.3, 1), lacesL=(900, limbs.laces, .7, 1))
    tip = limbs.W0 + limbs.L * 21; lo, hi = np.minimum(limbs.WR, tip) - 6.5, np.maximum(limbs.WR, tip) + 5.5; g = lambda a, b, h: np.arange(a, b + h, h, np.float32); H = lambda lo, hi: (lo * build.HS + 0, hi * build.HS)
    B = dict(jacket=(-51, 51, -18, 19, 93, 161, .34), collar=(-13, 13, -12, 13, 145, 159, .22), figure=(-16, 16, -13, 13, 107, 160, .36), tee=(-17, 17, -16, 13, 126, 150, .28), cargo=(-31, 31, -19, 20, 14.5, 119, .40), belt=(-17, 17, -13, 13, 110, 119, .2), pocketL=(12, 30, -9, 11, 60, 84, .24), hair=(-16, 16, -12, 21, 153, 189, .4), handL=(lo[0] - 1, hi[0], lo[1] - 3, hi[1], lo[2], hi[2], .18), shoeL=(5, 25, -24, 14, -.6, 20.5, .24), lacesL=(8, 21, -14, 2, 5.5, 17, .14))
    d = {}
    def carve(k):
        if k == "head":                                                          # fine around the features only
            h = .15; xs = spaced(0, 10.6, h * 1.5, (0, 6.6, h)); xs = np.r_[-xs[:0:-1], xs]; v, f = mesh(woman.head, xs, spaced(-12, 11, h * 1.7, (-11, -6.6, h)), spaced(-19, 13, h * 1.6, (-7.8, 1.6, h * .75))); return k, (woman.close_mouth(v) * build.HS + build.HO, f)
        *b, h = B[k]; return k, mesh(P[k][1], g(b[0], b[1], h), g(b[2], b[3], h), g(b[4], b[5], h))
    with ThreadPoolExecutor(3) as ex:
        for k, (v, f) in ex.map(carve, P): d[k + "_v"], d[k + "_f"] = v.astype("f4"), f
    print("sculpted", round(time.time() - t0, 1), "s")
    def extras(add, smooth):
        C, R = ringlets(); v, f, uv, _, _ = hair.tubes(C, R, 6, 21, ((0, .2, .55, .8, .93, 1.0), (.55, 1.0, .95, .72, .42, .05))); v = v * build.HS + build.HO; add("hair", "hair", v, f, smooth(v, f), uv * [1, 1.6]); print("curls", len(C))
        solid = lambda fn, b, h, n: build.thin(*(lambda v, f: (v * build.HS + build.HO, f))(*mesh(fn, g(b[0], b[1], h), g(b[2], b[3], h), g(b[4], b[5], h))), n)
        for k, fn, b, h, n, c in (("brow", woman.brow, (-6.6, 6.6, -10.2, -3, 1.9, 4.6), .10, 700, (28, 20, 22)), ("lash", woman.lash, (-7.4, 7.4, -8.4, -3.6, -1.0, 2.6), .07, 1300, (14, 10, 12)), ("shades", shades, (-10.5, 10.5, -9.8, 4, 4, 16), .11, 2200, (120, 108, 112))): v, f = solid(fn, b, h, n); add("dark", k, v, f, smooth(v, f), None, (np.array(c) / 255) ** 2.2)
        v, f = solid(lambda p: shades(p, True), (-8, 8, -9.8, -2, 8.5, 15.8), .10, 600); add("dark", "lens", v, f, smooth(v, f), None, (.010, .014, .045))
        for s in (1, -1): v, f = torus(np.array([7.95 * s, -.7, -7.5]), 2.2, .17, .85 * s, .92, 28, 6); v = v * build.HS + build.HO; add("metal", "hoop", v, f, smooth(v, f), None, GOLD)
        k = np.linspace(-1, 1, 23); path = np.stack([6.2 * np.sin(k * np.pi / 2), -7.4 + 8.4 * np.abs(k) ** 2.2, 149.4 + 5.2 * np.abs(k) ** 1.7], 1); skin = lambda p: np.minimum(woman.figure(p), woman.head(to_head(p)) * build.HS)
        for _ in range(12): path = path + normals(skin, path.astype('f4'), .2) * (.34 - skin(list(path.T)))[:, None] * .7           # lies on her skin
        v, f = limbs.chain_links(path, .46, .18); dz = path[11, 2] - 1.55; ys = np.linspace(-14, -4, 201, dtype='f4'); drop = np.array([0, ys[np.argmax(skin([ys * 0, ys, ys * 0 + dz - .6]) < 0)] - .16, dz]); add("metal", "chain0", v, f, smooth(v, f), None, GOLD)
        hrt = lambda p: np.maximum((np.sqrt(((np.abs(p[0]) - .42) / .62) ** 2 + ((p[2] - drop[2] + .15 - .60 * np.abs(p[0])) / .75) ** 2 + 1e-6) - 1) * .6, np.abs(p[1] - drop[1]) - .22); v, f = mesh(hrt, g(-1.5, 1.5, .08), g(drop[1] - .5, drop[1] + .5, .08), g(drop[2] - 1.7, drop[2] + 1.6, .08)); v, f = build.thin(v, f, 260); add("metal", "tag", v, f, smooth(v, f), None, GOLD)
        for s in (1, -1): k = np.linspace(0, 1, 15); path = np.stack([s * (6.2 + 12.2 * k ** 1.25), -11.0 - 2.6 * np.sin(k * np.pi) ** .8 + 6.0 * k ** 2, 113 - 19 * k - 7.0 * np.sin(k * np.pi) ** 1.2], 1); v, f = limbs.chain_links(path, .68, .20); add("metal", "hipchain", v, f, smooth(v, f), None, SILVER)
    Y, X = np.mgrid[0:256, 0:128]; a = X / 128 * 2 * np.pi; s = .5 + .25 * np.cos(a * 5 + .9 * np.sin(Y * .09)) + .25 * np.cos(a * 13); shine = np.exp(-((np.cos(a + .6) - .75) / .35) ** 2) * (.6 + .4 * np.sin(Y / 256 * 12.6)); c = np.array([21, 14, 16.]) * (.85 + .25 * s)[..., None] + np.array([40, 24, 20.]) * (shine * (.5 + .5 * s))[..., None]
    Image.fromarray(np.clip(c, 0, 255).astype("u1")).save(out + "jade_loc.png")
    build.make(d, P, {"_body": look}, extras, out + "jade", size); print("jade", round(time.time() - t0), "s")


if __name__ == "__main__": main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2048)
