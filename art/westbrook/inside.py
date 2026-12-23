"""Rooms you can walk into: blender -b -P inside.py -- out_folder number [samples]. 0 corner shop, 1 jeweller, 2 flat.
Writes <name>.glb (the room and everything in it that moves), <name>_light.png, <name>_env.png and <name>.json (what is solid, lamps, places)."""
import sys, os, math, json, random, struct
import numpy as np
import bpy, mathutils

A = sys.argv[sys.argv.index("--") + 1:]; OUT, WHICH, SAMPLES = A[0], int(A[1]), int((A + [128])[2]) if len(A) > 2 else 128
HERE = os.path.dirname(os.path.abspath(__file__)); R = random.Random(4); SIZE = 1024
BRIGHT = [(.85, .28, .22), (.95, .72, .25), (.25, .55, .45), (.30, .42, .70), (.92, .88, .78), (.70, .35, .50), (.45, .62, .30), (.95, .55, .30)]
solids, marks, lamps, NODE, ROOM = [], {}, [], [None, (0, 0, 0)], [99., 99., 99.]              # ROOM: how wide, deep and high it is
geo = {}                                                    # kind -> where it turns, and lists of corners, normals, light-map places, triangles, paint
charts = []                                                 # flat sides of big things: each gets its own piece of the light map


class part:
    """Whatever is made in here belongs to a piece that can move by itself, about this point."""
    def __init__(self, name, at=(0, 0, 0)): self.me = [name, at]
    def __enter__(self): self.was = NODE[:]; NODE[:] = self.me
    def __exit__(self, *_): NODE[:] = self.was


def add(v, n, f, c, rough=.6, emit=0., metal=0., clear=0., uv=None):
    kind = NODE[0] or ("glass" if clear else "glow" if emit else "big" if uv is not None else "small")
    g = geo.setdefault(kind, dict(at=NODE[1], v=[], n=[], uv=[], f=[], c=[], count=0)); k = len(v)
    paint = np.r_[np.power(np.asarray(c, float), 2.2), emit, float(np.clip((.55 - rough) / .55 * (1.6 if metal else 1.), 0, 1)), clear]
    g["v"].append(v); g["n"].append(n); g["uv"].append(np.full((k, 3), -1.) if uv is None or kind != "big" else uv); g["f"].append(np.asarray(f) + g["count"]); g["c"].append(np.tile(paint, (k, 1))); g["count"] += k


def spin(v, n, at, turn=0., tilt=(0, 0, 0)):
    m = np.array(mathutils.Euler((tilt[0], tilt[1], tilt[2] + turn)).to_matrix()); return v @ m.T + np.asarray(at, float), n @ m.T


FACES = [(2, 1, 0, 1), (2, -1, 1, 0), (0, 1, 1, 2), (0, -1, 2, 1), (1, 1, 2, 0), (1, -1, 0, 2)]      # axis it faces, which way, and the two along it


def box(x, y, z, a, b, h, c, bevel=.012, turn=0., tilt=(0, 0, 0), **k):
    """Corners cut off by the bevel, and shaded as if they were round."""
    s = np.array([a, b, h]) / 2; e = min(bevel, a / 3, b / 3, h / 3); V, N, U, F = [], [], [], []; big = max(a, b, h) > .75 and not k.get("emit") and not k.get("clear") and NODE[0] is None
    ids = {}
    for i, (ax, d, u, w) in enumerate(FACES):
        chart = -1; mid = [x, y, z + h / 2]; mid[ax] += d * s[ax]; lost = turn == 0 and (abs(mid[0]) > ROOM[0] / 2 - .001 and ax == 0 and d * mid[0] > 0 or ax == 1 and (mid[1] < -.02 and d < 0 or mid[1] > ROOM[1] - .001 and d > 0) or ax == 2 and (mid[2] < .001 and d < 0 or mid[2] > ROOM[2] - .001 and d > 0))
        if big and not lost: charts.append((2 * s[u], 2 * s[w])); chart = len(charts) - 1
        for j, (p, q) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            o = np.zeros(3); o[ax] = d * s[ax]; o[u] = p * (s[u] - e); o[w] = q * (s[w] - e); m = np.zeros(3); m[ax] = d; key = [0, 0, 0]; key[ax] = d; key[u] = p; key[w] = q; ids[ax, tuple(key)] = len(V); V.append(o); N.append(m); U.append((chart, (p * (s[u] - e) + s[u]), (q * (s[w] - e) + s[w])))
        q = i * 4; F += [] if lost else [(q, q + 1, q + 2), (q, q + 2, q + 3)]
    if e > .0005:
        for ax in range(3):                                 # the twelve edges, then the eight corners
            u, w = (ax + 1) % 3, (ax + 2) % 3
            for p in (-1, 1):
                for q in (-1, 1):
                    lo, hi = [0, 0, 0], [0, 0, 0]; lo[u] = hi[u] = p; lo[w] = hi[w] = q; lo[ax], hi[ax] = -1, 1; lo, hi = tuple(lo), tuple(hi); t = [ids[u, lo], ids[u, hi], ids[w, hi], ids[w, lo]]; t = t if p * q > 0 else t[::-1]
                    t = t[::-1]; F += [(t[0], t[1], t[2]), (t[0], t[2], t[3])]
        for p in (-1, 1):
            for q in (-1, 1):
                for r in (-1, 1): t = [ids[i, (p, q, r)] for i in range(3)]; F.append(t if p * q * r > 0 else t[::-1])
    v, n = spin(np.array(V), np.array(N), (x, y, z + h / 2), turn, tilt); add(v, n, F, c, uv=np.array(U, float) if big else None, **k)


def lathe(prof, n, c, at, tilt=(0, 0, 0), sq=1., **k):
    """Profile (radius, height) spun round; a repeated point makes a hard edge."""
    prof = np.array(prof, float); a = np.arange(n + 1) * math.tau / n; ca, sa = np.cos(a), np.sin(a); V, N, F = [], [], []; m = 0
    for i in range(len(prof) - 1):
        (r0, h0), (r1, h1) = prof[i], prof[i + 1]
        if abs(r0 - r1) + abs(h0 - h1) < 1e-6: continue
        t = np.array([h1 - h0, r0 - r1]); t /= np.linalg.norm(t) + 1e-9
        for (r, h), nn in (((r0, h0), norm_at(prof, i, t, 0)), ((r1, h1), norm_at(prof, i, t, 1))): V.append(np.c_[r * ca, r * sa, np.full(n + 1, h)]); N.append(np.c_[nn[0] * ca, nn[0] * sa, np.full(n + 1, nn[1])])
        for j in range(n):
            q = m + j; w = q + n + 1
            if r0 > 1e-6: F.append((q, q + 1, w + 1 if r1 > 1e-6 else w))
            if r1 > 1e-6: F.append((q, w + 1, w))
        m += 2 * (n + 1)
    v, nn = spin(np.concatenate(V) * [1, 1, sq], np.concatenate(N), at, 0, tilt); add(v, nn, F, c, **k)


def norm_at(prof, i, t, end):
    """Round where the profile bends gently, sharp where it does not."""
    j = i - 1 if end == 0 else i + 1
    if 0 <= j < len(prof) - 1:
        d = prof[j + 1] - prof[j]; o = np.array([d[1], -d[0]]); o /= np.linalg.norm(o) + 1e-9
        if o @ t > .6: q = o + t; return q / np.linalg.norm(q)
    return t


def cyl(x, y, z, r, h, c, r2=None, tilt=(0, 0, 0), n=20, **k): r2 = r if r2 is None else r2; e = min(.012, r * .2, h * .2); lathe([(0, -h / 2), (r - e, -h / 2), (r, -h / 2 + e), (r2, h / 2 - e), (max(r2 - e, 0), h / 2), (0, h / 2)] if min(r, r2) > .03 else [(0, -h / 2), (r, -h / 2), (r2, h / 2), (0, h / 2)], n, c, (x, y, z + h / 2), tilt, **k)
def ball(x, y, z, r, c, sq=1., n=14, **k): lathe([(r * math.sin(i * math.pi / 8), -r * math.cos(i * math.pi / 8)) for i in range(9)], n, c, (x, y, z), sq=sq, **k)
def ring(x, y, z, r, q, c, tilt=(0, 0, 0), n=26, **k): lathe([(r + q * math.cos(i * math.tau / 8), q * math.sin(i * math.tau / 8)) for i in range(9)], n, c, (x, y, z), tilt, **k)
def wall(x, y, z, a, b, h, c, bevel=0., **k): solids.append([x, y, z + h / 2, a, b, h]); box(x, y, z, a, b, h, c, bevel, **k)
def hard(x, y, z, a, b, h): solids.append([x, y, z + h / 2, a, b, h])


def light(x, y, z, col, power, size=.5, to_people=1.):
    l = bpy.data.lights.new("l", "AREA"); l.color = col; l.energy = power; l.size = size; o = bpy.data.objects.new("l", l); o.location = (x, y, z); bpy.context.scene.collection.objects.link(o); lamps.append([x, y, z, *col, power * 5 * to_people])


def words(line, x, y, z, high, c, turn=0., font="Bungee", emit=0., deep=.012, flat=False):
    q = bpy.data.curves.new("w", "FONT"); q.body = line; q.size = high; q.extrude = deep; q.align_x = "CENTER"; q.align_y = "CENTER"; q.resolution_u = 3; q.font = bpy.data.fonts.load(HERE + "/fonts/" + [p for p in os.listdir(HERE + "/fonts") if p.startswith(font)][0], check_existing=True)
    o = bpy.data.objects.new("w", q); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o); me.calc_loop_triangles(); v = np.array([me.vertices[i].co for t in me.loop_triangles for i in t.vertices]); n = np.array([t.normal for t in me.loop_triangles for _ in range(3)]); bpy.data.objects.remove(o)
    v, n = spin(v, n, (x, y, z), 0, (0 if flat else math.pi / 2, 0, turn)); add(v, n, np.arange(len(v)).reshape(-1, 3), c, emit=emit)


def tiles(x0, x1, y0, y1, step, a, b, rough=.2, gap=.006):
    """A floor: every tile its own colour, one piece of light map under all of them."""
    nx, ny = round((x1 - x0) / step), round((y1 - y0) / step); w, d = (x1 - x0) / nx, (y1 - y0) / ny; charts.append((x1 - x0, y1 - y0)); k = len(charts) - 1
    for i in range(-1, nx * ny):
        if i < 0: p, q, c, z, r = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]), None, tuple(v * .6 for v in a), -.003, .5
        else: X, Y = x0 + (i % nx) * w, y0 + (i // nx) * d; p = np.array([[X + gap, Y + gap], [X + w - gap, Y + gap], [X + w - gap, Y + d - gap], [X + gap, Y + d - gap]]); c = a if (i % nx + i // nx) % 2 else b; z, r = 0, rough
        add(np.c_[p, np.full(4, z)], np.tile([0., 0, 1], (4, 1)), [(0, 1, 2), (0, 2, 3)], c, r, uv=np.c_[np.full(4, k), p - [x0, y0]])


def planks(x0, x1, y0, y1, c, wide=.16, rough=.25):
    """Boards running away from the door."""
    charts.append((x1 - x0, y1 - y0)); k = len(charts) - 1; n = round((x1 - x0) / wide); w = (x1 - x0) / n
    for i in range(n):
        y = y0 - R.random() * 1.4
        while y < y1:
            L = R.uniform(1.0, 1.9); a, b = max(y, y0), min(y + L, y1); y += L
            if b - a < .01: continue
            p = np.array([[x0 + i * w + .002, a + .002], [x0 + (i + 1) * w - .002, a + .002], [x0 + (i + 1) * w - .002, b - .002], [x0 + i * w + .002, b - .002]]); add(np.c_[p, np.zeros(4)], np.tile([0., 0, 1], (4, 1)), [(0, 1, 2), (0, 2, 3)], tuple(v * R.uniform(.86, 1.08) for v in c), rough, uv=np.c_[np.full(4, k), p - [x0, y0]])
    p = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]); add(np.c_[p, np.full(4, -.003)], np.tile([0., 0, 1], (4, 1)), [(0, 1, 2), (0, 2, 3)], tuple(v * .4 for v in c), .6, uv=np.c_[np.full(4, k), p - [x0, y0]])


def pack(x, y, z, w, d, h, c, c2):
    box(x, y, z, w, d, h, c, .006); box(x, y, z + h * R.uniform(.35, .55), w + .004, d + .004, h * .22, c2, 0)


def row(x0, x1, y, z, side, along="x"):
    """One shelf of things, the same thing a few times over, the way shops do it."""
    x = x0
    while x < x1 - .08:
        kind = R.choice(["pack", "pack", "can", "bottle", "bag", "jar"]); c, c2 = R.sample(BRIGHT, 2); w = dict(pack=R.uniform(.12, .20), can=.085, bottle=.09, bag=.19, jar=.11)[kind]; h = dict(pack=R.uniform(.18, .27), can=.13, bottle=.26, bag=.24, jar=.14)[kind]
        for _ in range(R.randint(2, 4)):
            if x + w > x1: break
            X, Y = (x + w / 2, y) if along == "x" else (y, x + w / 2)
            if R.random() > .06:
                if kind == "pack": pack(X, Y, z, *((w * .93, .15) if along == "x" else (.15, w * .93)), h, c, c2)
                elif kind == "can": [cyl(X, Y, z + k * h, w * .46, h * .96, c, n=14, rough=.25) for k in range(2)]; cyl(X, Y, z + .04, w * .47, .05, c2, n=14)
                elif kind == "bottle": cyl(X, Y, z, w * .42, h * .66, c, n=14, rough=.12); cyl(X, Y, z + h * .66, w * .42, h * .2, c, w * .15, n=14, rough=.12); cyl(X, Y, z + h * .86, w * .17, h * .14, c2, n=10); cyl(X, Y, z + h * .2, w * .43, h * .25, c2, n=14)
                elif kind == "jar": cyl(X, Y, z, w * .45, h * .8, c, n=14, rough=.1); cyl(X, Y, z + h * .8, w * .42, h * .2, c2, n=14)
                else: t = (-.12 * side, 0, 0) if along == "x" else (0, -.12 * side, 0); box(X, Y, z, *((w * .9, .07) if along == "x" else (.07, w * .9)), h, c, .03, tilt=t); box(X, Y, z + h * .3, *((w * .5, .09) if along == "x" else (.09, w * .5)), h * .35, c2, .02, tilt=t)
            x += w + .012
        x += .03


def gondola(x, y0, y1, c):
    """A shop shelf with two sides, running away from you."""
    L = y1 - y0; m = (y0 + y1) / 2; hard(x, m, 0, .84, L, 1.55); box(x, m, 0, .84, L, .14, c, .01); box(x, m, .1, .05, L, 1.45, tuple(v * .8 for v in c), 0)
    for z in (.16, .60, 1.04):
        for s in (-1, 1): box(x + s * .22, m, z - .02, .38, L, .03, (.90, .90, .88), .004); box(x + s * .415, m, z - .025, .012, L, .055, (.95, .78, .25), 0); row(y0 + .06, y1 - .06, x + s * .27, z + .01, s, "y")
    for y in (y0, y1): box(x, y, .1, .84, .04, 1.45, c, .01)
    box(x, m, 1.52, .5, L, .03, c, .008)


def lamp_panel(x, y, h, a=1.2, b=.6, col=(.92, .96, 1), power=55): box(x, y, h - .03, a, b, .035, (1, 1, 1), 0, emit=3.2); box(x, y, h - .02, a + .08, b + .08, .02, (.75, .77, .8), 0); light(x, y, h - .10, col, power, max(a, b))


def doorway(x, y, wide, high, c, along="x"):
    for s in (-1, 1): box(*((x + s * (wide / 2 + .05), y) if along == "x" else (x, y + s * (wide / 2 + .05))), 0, *((.1, .22) if along == "x" else (.22, .1)), high, c, .01)
    box(x, y, high, *((wide + .2, .22) if along == "x" else (.22, wide + .2)), .1, c, .01)


def door(x, y, wide, high, c, along="x", glass=False, sign=None):
    """Shut, and only the game opens it."""
    a, b = (wide, .06) if along == "x" else (.06, wide); hard(x, y, 0, a, b, high)
    if glass:
        for s in (-1, 1): box(*((x + s * (wide / 2 - .05), y) if along == "x" else (x, y + s * (wide / 2 - .05))), 0, *((.1, .06) if along == "x" else (.06, .1)), high, c, .008)
        box(x, y, 0, a, b, .22, c, .008); box(x, y, high - .1, a, b, .1, c, .008); box(x, y, .2, *((wide - .1, .02) if along == "x" else (.02, wide - .1)), high - .3, (.34, .30, .58), 0, emit=.55, rough=.05)
    else: box(x, y, 0, a, b, high, c, .008); [box(x, y, z, *((wide * .72, .075) if along == "x" else (.075, wide * .72)), high * .36, tuple(v * .82 for v in c), .012) for z in (high * .09, high * .54)]
    k = (x + wide * .38, y) if along == "x" else (x, y + wide * .38); ball(*k, 1.0, .05, (.85, .72, .38), metal=.6, rough=.2)
    if sign: words(sign, x + (0 if along == "x" else .10), y - (.10 if along == "x" else 0), high + .28, .20, (.35, 1, .55), 0 if along == "x" else math.pi / 2, "Bungee", 2.2)


def poster(x, y, z, a, h, c, c2, line, turn=0.):
    dx, dy = math.sin(turn), -math.cos(turn); box(x, y, z, a, .02, h, c, 0, turn); words(line, x + dx * .015, y + dy * .015, z + h * .5, min(h * .30, a * 1.5 / max(len(l) for l in line.split("\n"))), c2, turn, deep=.004)


def safe(x, y, z, a, b, h, c, node="safe_door"):
    """Opens towards -y. Behind the door: money."""
    hard(x, y, z, a, b, h); t = .07
    box(x, y + b / 2 - t / 2, z, a, t, h, c, .01); [box(x + s * (a / 2 - t / 2), y, z, t, b, h, c, .01) for s in (-1, 1)]; [box(x, y, z + k, a, b, t, c, .01) for k in (0, h - t)]; box(x, y + .03, z + h * .5, a - .1, b - .1, .025, (.55, .57, .6))
    for i in range(7): X = x - a * .28 + (i % 4) * a * .19; [box(X + R.uniform(-.008, .008), y - .02, z + (t if i < 4 else h * .5 + .025) + k * .032, a * .15, .11, .028, (.42, .68, .42), .004) for k in range(R.randint(2, 6))]
    box(x + a * .2, y - .02, z + h * .5 + .03, a * .22, .1, .05, (.95, .76, .28), .006, metal=.5, rough=.25)
    with part(node, (x - a / 2, y - b / 2, z)):
        f = y - b / 2 - .035; box(x, f, z, a, .07, h, tuple(v * 1.15 for v in c), .015); ring(x + a * .12, f - .05, z + h * .55, h * .13, .018, (.80, .78, .72), (math.pi / 2, 0, 0), metal=.6, rough=.2); cyl(x + a * .12, f - .06, z + h * .55 - .025, h * .085, .05, (.16, .16, .2), tilt=(math.pi / 2, 0, 0))
        [box(x + a * .12 + math.sin(k * math.tau / 10) * h * .105, f - .055, z + h * .55 + math.cos(k * math.tau / 10) * h * .105 - .008, .008, .02, .016, (1, .95, .8), 0, emit=.8) for k in range(10)]; box(x - a * .28, f - .06, z + h * .46, .035, .05, h * .2, (.80, .78, .72), .01, metal=.6, rough=.2)


# ------------------------------------------------------------------ the three rooms: the street door is at y = 0, the room goes on to y = deep

def corner():
    W, D, H = ROOM[:] = 9.4, 8.6, 3.1; x0, x1 = -W / 2, W / 2; c1, c2, dado = (.96, .86, .62), (.55, .25, .20), (.22, .50, .44)
    tiles(x0, x1, 0, D, .62, (.88, .85, .76), (.68, .78, .72), .16)
    box(0, D / 2, H, W + .4, D + .4, .1, (.86, .87, .88), 0); [box(x0 + i * W / 8, D / 2, H - .012, .03, D, .02, (.70, .72, .75), 0) for i in range(1, 8)]; [box(0, i * D / 7, H - .012, W, .03, .02, (.70, .72, .75), 0) for i in range(1, 7)]
    wall(0, D + .1, 0, W + .4, .2, H, c1); wall(x1 + .1, D / 2, 0, .2, D, H, c1); wall(x0 - .1, D / 2, 0, .2, D, H, c1)
    [box(*q, dado, 0) for q in ((0, D - .02, 0, W, .05, 1.0), (x1 - .02, D / 2, 0, .05, D, 1.0), (x0 + .02, D / 2, 0, .05, D, 1.0))]; [box(*q, (.97, .92, .80), .008) for q in ((0, D - .03, 1.0, W, .07, .07), (x1 - .03, D / 2, 1.0, .07, D, .07), (x0 + .03, D / 2, 1.0, .07, D, .07))]
    # the front: a window on the street and the door
    dx = 2.9; wall(0, -.1, 0, W + .4, .2, .75, c2); wall(0, -.1, 2.55, W + .4, .2, H - 2.55, c2); hard((x0 + dx - .6) / 2, -.1, .7, dx - .6 - x0, .2, 1.9); hard((x1 + dx + .6) / 2, -.1, .7, x1 - dx - .6, .2, 1.9)
    box((x0 + dx - .6) / 2, -.16, .75, dx - .6 - x0, .03, 1.8, (.30, .24, .52), 0, emit=.55, rough=.05); [ball(R.uniform(x0 + .3, dx - .9), -.145, R.uniform(1.0, 2.3), R.uniform(.05, .13), R.choice([(1, .7, .4), (1, .45, .6), (.5, .8, 1), (.8, .6, 1)]), .2, emit=1.0) for _ in range(20)]
    [box(x0 + (dx - .6 - x0) * i / 4, -.10, .75, .07, .16, 1.8, (.92, .90, .84), .006) for i in range(5)]; box((x1 + dx + .6) / 2, -.1, .75, x1 - dx - .6, .2, 1.8, c2, 0); doorway(dx, -.05, 1.1, 2.5, (.92, .90, .84)); door(dx, -.1, 1.1, 2.3, (.80, .25, .22), glass=True); box(dx, .9, .002, 1.3, .8, .012, (.18, .17, .2), .004)
    words("OPEN", -.2, -.06, 2.2, .34, (1, .30, .42), math.pi, "Bungee", 5); light(-.2, .35, 2.2, (1, .30, .45), 7, .5)
    poster(1.4, -.02, 1.2, .55, .75, (.95, .80, .30), (.75, .15, .15), "2\nFOR 1", math.pi); poster(-3.2, -.02, 1.1, .6, .8, (.30, .62, .60), (1, 1, .95), "ICE\nCOLD", math.pi)
    # the counter, and whoever stands behind it
    hard(-2.75, 2.35, 0, .74, 3.3, 1.04); box(-2.75, 2.35, 0, .66, 3.2, .98, c2, .02); [box(-2.40, .95 + i * .47, .10, .03, .40, .78, (.66, .32, .25), .012) for i in range(7)]; box(-2.75, 2.35, .98, .82, 3.36, .06, (.95, .92, .84), .015, rough=.12); wall(-3.95, .72, 0, 1.6, .1, 1.04, c2, bevel=.01); box(-3.95, .72, 1.02, 1.6, .2, .05, (.95, .92, .84), .01)
    box(-2.78, 1.75, 1.04, .44, .50, .13, (.88, .86, .80), .02); box(-2.70, 1.75, 1.17, .30, .46, .14, (.88, .86, .80), .03); box(-2.62, 1.75, 1.30, .05, .38, .24, (.20, .22, .27), .012); box(-2.655, 1.75, 1.32, .02, .32, .18, (.35, .95, .80), 0, emit=1.6); [box(-2.86 - (i // 5) * .05, 1.58 + (i % 5) * .055, 1.17, .035, .04, .02, (.95, .95, .92) if i % 5 else (.9, .35, .3), .004) for i in range(15)]
    with part("till", (-2.85, 1.75, 1.05)):
        box(-2.99, 1.75, 1.05, .36, .44, .02, (.35, .36, .4), 0); box(-3.18, 1.75, 1.045, .03, .46, .10, (.80, .78, .72), .008)
        [box(-3.0, 1.60 + i * .10, 1.07, .26, .085, .035, [(.42, .68, .42), (.48, .72, .46), (.95, .76, .28), (.42, .66, .50)][i], .004) for i in range(4)]
    for i in range(3): box(-2.55, 2.55 + i * .30, 1.04, .22, .27, .16 + .05 * i, BRIGHT[i], .01); [box(-2.55 + R.uniform(-.05, .05), 2.46 + i * .30 + k * .06, 1.19 + .05 * i, .16, .04, .07, BRIGHT[(i * 3 + k) % 8], .008) for k in range(4)]
    cyl(-2.62, 1.15, 1.04, .09, .20, (.80, .90, .95), n=18, rough=.05); box(-2.55, 1.15, 1.09, .06, .12, .08, (.95, .45, .5), .004)
    for z in (1.25, 1.62, 1.99, 2.36): box(x0 + .16, 2.45, z - .03, .30, 3.0, .03, (.45, .28, .18), .004); row(1.02, 3.9, x0 + .16, z, 1, "y")
    box(x0 + .16, .97, 1.1, .32, .05, 1.75, (.45, .28, .18), .006); box(x0 + .16, 3.95, 1.1, .32, .05, 1.75, (.45, .28, .18), .006); words("LUCKY CAT CORNER", x0 + .10, 2.45, 2.80, .30, (1, .82, .35), math.pi / 2, "Bungee", 1.8)
    # shelves down the middle, fridges along the back, bits along the right
    gondola(-.55, 2.5, 5.3, (.30, .55, .52)); gondola(1.75, 2.5, 5.3, (.85, .42, .30))
    n = 5; fx = -.95; fw = 1.08; hard(fx + n * fw / 2, D - .40, 0, n * fw, .8, 2.3); box(fx + n * fw / 2, D - .36, 0, n * fw + .06, .72, .26, (.24, .27, .32), .01); box(fx + n * fw / 2, D - .36, 2.02, n * fw + .06, .72, .30, (.24, .27, .32), .01); words("COLD   DRINKS", fx + n * fw / 2, D - .74, 2.17, .24, (.55, .95, 1), 0, "Bungee", 2.6)
    for i in range(n):
        x = fx + (i + .5) * fw; box(x, D - .08, .26, fw - .04, .02, 1.76, (.70, .90, 1), 0, emit=.9); [box(x + s * fw / 2, D - .36, .26, .05, .70, 1.76, (.24, .27, .32), .005) for s in (-1, 1)]
        for z in (.30, .72, 1.14, 1.56):
            box(x, D - .34, z - .02, fw - .08, .44, .015, (.85, .88, .9), 0); c = R.sample(BRIGHT, 3)
            for k in range(9): q = x - fw * .42 + k * .114; h = R.choice([.24, .26, .30]); cyl(q, D - .50, z, .042, h * .68, c[k // 3], n=12, rough=.1); cyl(q, D - .50, z + h * .68, .042, h * .2, c[k // 3], .016, n=12); cyl(q, D - .50, z + h * .18, .0435, h * .24, (.97, .95, .9), n=12)
        box(x, D - .725, .28, fw - .06, .02, 1.72, (.80, .95, 1), 0, clear=.88, rough=.03); [box(x + s * (fw / 2 - .05), D - .73, .28, .05, .05, 1.72, (.16, .18, .22), .006) for s in (-1, 1)]; box(x + fw * .36, D - .775, .9, .025, .03, .5, (.85, .86, .88), .006, metal=.6)
    light(fx + n * fw / 2, D - 1.0, 1.4, (.55, .88, 1), 34, 1.6)
    for z in (.35, .80, 1.25, 1.70): box(x1 - .17, 5.4, z - .03, .32, 3.4, .03, (.90, .90, .88), .004); row(3.8, 7.0, x1 - .16, z, -1, "y")
    hard(x1 - .17, 5.4, 0, .36, 3.4, 2.1); [box(x1 - .17, y, 0, .34, .04, 2.05, (.85, .42, .30), .006) for y in (3.7, 7.1)]
    hard(x1 - .38, 2.3, 0, .76, 1.7, .95); box(x1 - .38, 2.3, 0, .74, 1.7, .90, (.93, .94, .96), .04, rough=.2); box(x1 - .38, 2.3, .90, .72, 1.66, .05, (.55, .85, 1), .01, emit=.5, rough=.05); poster(x1 - .765, 2.3, .2, 1.3, .5, (.95, .55, .62), (1, 1, .95), "FROZEN", -math.pi / 2)
    [ball(x1 - .55 + (i % 3) * .17, 1.7 + (i // 3) * .24, .93, .07, BRIGHT[i % 8], .5) for i in range(15)]
    for i in range(9): box(1.05 + (i % 3) * .30, .30 + (i // 9), .0 + (i // 3) * .24, .28, .30, .23, [(.85, .35, .25), (.28, .45, .65), (.92, .75, .35)][(i + i // 3) % 3], .01)
    hard(1.35, .30, 0, .92, .34, .74); [ball(-.6 + (i % 6) * .16, .38 + (i // 6) * .15, .52 + .05 * (i // 18), .075, [(.95, .50, .18), (.60, .78, .25), (.88, .24, .2)][(i // 6) % 3], rough=.3) for i in range(24)]; hard(-.2, .5, 0, 1.2, .7, .5); box(-.2, .55, 0, 1.15, .66, .48, (.60, .42, .27), .015)
    cyl(3.9, .55, 0, .17, .42, (.95, .78, .2), .20, n=20); cyl(3.85, .55, .1, .018, 1.35, (.75, .55, .35), tilt=(.12, .05, 0))
    # the back room
    y0 = 5.75; xr = -1.35; wall((x0 - 2.75) / 2 - .02, y0, 0, -2.75 - x0, .12, H, c1); wall((xr - 1.75) / 2, y0, 0, xr + 1.75, .12, H, c1); wall(-2.25, y0, 2.3, 1.0, .12, H - 2.3, c1); wall(xr, (y0 + D) / 2, 0, .12, D - y0 + .12, H, c1); doorway(-2.25, y0, .96, 2.25, (.92, .90, .84)); words("STAFF ONLY", -2.25, y0 - .13, 2.50, .17, (.80, .15, .15), 0)
    safe(-3.98, D - .36, 0, .80, .62, .98, (.30, .36, .42)); cyl(-3.98, D - .36, .98, .10, .16, (.75, .45, .30), .13, n=18); [ball(-3.98 + R.uniform(-.1, .1), D - .36 + R.uniform(-.1, .1), 1.22 + R.uniform(0, .14), .09, (.30, .58, .32), .7) for _ in range(9)]
    hard(-2.35, D - .36, 0, 1.3, .7, .78); box(-2.35, D - .36, .72, 1.3, .68, .05, (.55, .36, .23), .01); [box(-2.35 + s * .6, D - .36, 0, .06, .62, .72, (.45, .28, .18), .006) for s in (-1, 1)]
    for i, c in enumerate([(.45, .85, .95), (.50, .90, .75)]): box(-2.62 + i * .55, D - .22, .84, .50, .06, .36, (.14, .15, .18), .015); box(-2.62 + i * .55, D - .258, .87, .45, .01, .30, c, 0, emit=.75); [box(-2.72 + i * .55 + k * .2, D - .266, .90 + .04 * k, .12, .004, .10, tuple(v * .5 for v in c), 0, emit=.5) for k in range(2)]; box(-2.62 + i * .55, D - .22, .76, .12, .14, .09, (.14, .15, .18), .01)
    cyl(-2.35, 7.42, 0, .22, .04, (.2, .2, .23)); cyl(-2.35, 7.42, .04, .03, .42, (.6, .6, .65), metal=.6); box(-2.35, 7.42, .44, .44, .44, .08, (.75, .28, .25), .03); box(-2.35, 7.20, .56, .42, .07, .5, (.75, .28, .25), .03)
    [box(-1.72, 6.25 + (i % 2) * .5, (i // 2) * .4, .5, .46, .38, [(.72, .55, .36), (.66, .48, .30), (.76, .60, .42)][i % 3], .01) for i in range(5)]; hard(-1.72, 6.5, 0, .55, 1.0, 1.15); poster(-3.3, D - .02, 1.55, .5, .65, (.97, .95, .90), (.75, .2, .2), "DEC\n24")
    door(x0 + .02, 6.55, .95, 2.15, (.38, .46, .42), "y", sign="EXIT")
    # light
    [lamp_panel(x, y, H, 1.25, .62, (.94, .97, 1), 48) for x, y in ((.6, 1.6), (.6, 4.0), (.6, 6.3), (3.3, 1.7), (3.3, 4.6))]
    [(cyl(-2.75, y, 2.38, .20, .17, (.80, .25, .22), .06), cyl(-2.75, y, 2.55, .008, .55, (.2, .2, .2)), ball(-2.75, y, 2.38, .07, (1, .85, .6), emit=5), light(-2.75, y, 2.28, (1, .74, .42), 26, .25)) for y in (1.4, 3.2)]
    ball(-2.9, 7.0, H - .07, .16, (1, .92, .75), .4, emit=2.5); light(-2.9, 7.0, H - .25, (1, .80, .55), 24, .4)
    marks.update(deep=D, wide=W, door=[dx, .75], clerk=[-3.55, 1.75], till=[-2.85, 1.75, 1.05], ask=[-2.05, 1.75], back=[x0 + .75, 6.55], safe=[-3.98, D - .95], boss=[-2.95, 7.25], office=[x0, y0, xr - x0, D - y0], behind=[x0, .7, 1.95, y0 - .7], browse=[[.6, 3.2], [2.9, 4.4], [.6, 6.9], [-1.5, 4.6], [3.2, 7.0], [2.9, 1.7]])


ROOMS = [("corner", corner)]


# ------------------------------------------------------------------ light, colour and writing it all down

def pack_charts():
    """Every big flat side gets its own place on the light map, all at the same sharpness."""
    size = np.array(charts, float); order = np.argsort(-size.min(1)); lo, hi = 5., 400.
    for _ in range(18):
        d = (lo + hi) / 2; at = np.zeros((len(size), 3)); x = y = tall = 2; ok = True
        for i in order:
            w, h = size[i] * d; t = h > w; w, h = (h, w) if t else (w, h); w, h = math.ceil(w) + 5, math.ceil(h) + 5
            if x + w > SIZE - 12: x, y, tall = 2, y + tall, 0
            if y + h > SIZE - 12 or w > SIZE - 16: ok = False; break
            at[i] = x + 2, y + 2, t; x += w; tall = max(tall, h)
        lo, hi = (d, hi) if ok else (lo, d)
        if ok: best = at, d
    print("CHARTS", len(size), "px per metre", round(best[1], 1), flush=True); return best


def main():
    sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; R.seed(WHICH * 11 + 5); name, make = ROOMS[WHICH]; make()
    sc.render.engine = "CYCLES"; cy = sc.cycles; cy.samples = SAMPLES; cy.use_adaptive_sampling = False; cy.use_denoising = False; cy.max_bounces = 5; cy.diffuse_bounces = 4; cy.sample_clamp_indirect = 3.; cy.caustics_reflective = cy.caustics_refractive = False; sc.render.threads_mode = "FIXED"; sc.render.threads = 4
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 0
    at, dens = pack_charts(); im = bpy.data.images.new("lm", SIZE, SIZE, float_buffer=True); objs = {}

    def paint(glow):
        m = bpy.data.materials.new("glow" if glow else "matte"); m.use_nodes = True; t = m.node_tree; p = t.nodes["Principled BSDF"]; q = t.nodes.new("ShaderNodeAttribute"); q.attribute_name = "tint"; p.inputs["Roughness"].default_value = .8; p.inputs["Specular IOR Level"].default_value = .2
        if glow: q2 = t.nodes.new("ShaderNodeAttribute"); q2.attribute_name = "emit"; t.links.new(q.outputs["Color"], p.inputs["Emission Color"]); t.links.new(q2.outputs["Fac"], p.inputs["Emission Strength"])
        t.links.new(q.outputs["Color"], p.inputs["Base Color"]); n = t.nodes.new("ShaderNodeTexImage"); n.image = im; t.nodes.active = n; return m
    matte, shine = paint(False), paint(True)
    for kind, g in geo.items():
        for k in ("v", "n", "uv", "f", "c"): g[k] = np.concatenate(g[k])
        u = g["uv"]; big = u[:, 0] >= 0; g["uv"] = np.full((len(u), 2), 1 - 5. / SIZE)
        if big.any(): i = u[big, 0].astype(int); q = u[big, 1:] * dens; q = np.where(at[i, 2:3] > 0, q[:, ::-1], q) + at[i, :2] + .5; g["uv"][big] = q / SIZE
        if kind == "glass": continue
        me = bpy.data.meshes.new(kind); f = g["f"]; me.vertices.add(len(g["v"])); me.vertices.foreach_set("co", g["v"].astype("f4").ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel().astype("i4")); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, "i4")); me.polygons.foreach_set("loop_total", np.full(len(f), 3, "i4")); me.materials.append(matte); me.materials.append(shine)
        me.polygons.foreach_set("material_index", (g["c"][f[:, 0], 3] > 0).astype("i4")); me.uv_layers.new(name="lm").data.foreach_set("uv", g["uv"][f.ravel()].astype("f4").ravel())
        me.color_attributes.new("tint", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[g["c"][:, :3], np.ones(len(g["v"]))].astype("f4").ravel()); me.attributes.new("emit", "FLOAT", "POINT").data.foreach_set("value", g["c"][:, 3].astype("f4"))
        me.update(); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); me.use_auto_smooth = True; me.normals_split_custom_set(g["n"][f.ravel()].astype("f4")); o = bpy.data.objects.new(kind, me); sc.collection.objects.link(o); objs[kind] = o

    def bake(o, to):
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; sc.render.bake.margin = 4; bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, target=to)
    bake(objs["big"], "IMAGE_TEXTURES"); px = np.empty(SIZE * SIZE * 4, "f4"); im.pixels.foreach_get(px); px = px.reshape(SIZE, SIZE, 4)[:, :, :3]; got = px.max(2) > 0
    for _ in range(3):                                                       # take the grain out: each spot looks to its neighbours, unless they are really different
        ws = np.zeros((SIZE, SIZE)); s = np.zeros_like(px); ref = px.mean(2)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1): q = np.roll(px, (dy, dx), (0, 1)); e = np.exp(-((q.mean(2) - ref) / (.06 + .22 * ref)) ** 2) * got * np.roll(got, (dy, dx), (0, 1)); ws += e; s += q * e[..., None]
        px = np.where(ws[..., None] > 0, s / np.maximum(ws, 1e-6)[..., None], px)
    print("LIGHTMAP", np.percentile(px[got], [5, 50, 95]).round(2), flush=True); px[-10:, -10:] = 4.
    q = bpy.data.images.new("o", SIZE, SIZE); q.colorspace_settings.name = "Non-Color"; q.pixels.foreach_set(np.dstack([np.sqrt(np.clip(px / 4., 0, 1)), np.ones((SIZE, SIZE))]).astype("f4").ravel()); q.filepath_raw = f"{OUT}/{name}_light.png"; q.file_format = "PNG"; q.save()
    # what the room looks like from its middle, for whatever is shiny
    cd = bpy.data.cameras.new("c"); cd.type = "PANO"; cd.panorama_type = "EQUIRECTANGULAR"; c = bpy.data.objects.new("c", cd); sc.collection.objects.link(c); c.location = (marks.get("middle", [0])[0], marks["deep"] * .45, 1.6); c.rotation_euler = (math.pi / 2, 0, 0); sc.camera = c; sc.render.resolution_x, sc.render.resolution_y = 512, 256; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = "Standard"; cy.samples = 48; sc.render.filepath = f"{OUT}/{name}_env.png"; bpy.ops.render.render(write_still=True); cy.samples = SAMPLES
    blob, views, acc, meshes, nodes, tris = b"", [], [], [], [], 0

    def put(a, kind, target, comp, **k):
        nonlocal blob
        b = a.tobytes(); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), target=target)); blob += b + b"\0" * (-len(b) % 4); acc.append(dict(bufferView=len(views) - 1, componentType=comp, count=len(a), type=kind, **k)); return len(acc) - 1
    for kind, g in geo.items():
        v, n, c, f = g["v"], g["n"], g["c"], g["f"]; L = np.ones((len(v), 3))
        if kind not in ("big", "glow", "glass"):
            o = objs[kind]; a = o.data.color_attributes.new("light", "FLOAT_COLOR", "CORNER"); o.data.color_attributes.active_color = a; o.data.color_attributes.render_color_index = o.data.color_attributes.find("light"); bake(o, "VERTEX_COLORS"); a = o.data.color_attributes["light"]; q = np.empty(f.size * 4, "f4"); a.data.foreach_get("color", q); q = q.reshape(-1, 4)[:, :3]; m = np.maximum(np.bincount(f.ravel(), minlength=len(v)), 1); L = np.stack([np.bincount(f.ravel(), q[:, i], len(v)) for i in range(3)], 1) / m[:, None]
            kk = np.c_[np.round(v * 300), np.round(n * 3)].astype("i8"); _, inv = np.unique(kk, axis=0, return_inverse=True); inv = inv.ravel(); m = np.bincount(inv); L = np.stack([np.bincount(inv, L[:, i]) / m for i in range(3)], 1)[inv]
        col = np.where(c[:, 3:4] > 0, c[:, :3] * c[:, 3:4], c[:, :3] * L); rgba = np.c_[np.sqrt(np.clip(col / 6., 0, 1)), 1 - c[:, 4]]; prims = []; clear = c[f[:, 0], 5] > 0
        for s, mask in enumerate((~clear, clear)):
            if not mask.any(): continue
            un, idx = np.unique(f[mask], return_inverse=True); q = (v[un] - np.array(g["at"]))[:, [0, 2, 1]] * [1, 1, -1]; m = n[un][:, [0, 2, 1]] * [1, 1, -1]; q = q.astype("f4"); tris += mask.sum(); t = g["uv"][un].copy(); t[:, 1] = 1 - t[:, 1]
            prims.append(dict(material=s, indices=put(idx.ravel().astype("u4"), "SCALAR", 34963, 5125), attributes=dict(POSITION=put(q, "VEC3", 34962, 5126, min=q.min(0).tolist(), max=q.max(0).tolist()), NORMAL=put(m.astype("f4"), "VEC3", 34962, 5126), TEXCOORD_0=put(t.astype("f4"), "VEC2", 34962, 5126), COLOR_0=put((rgba[un].clip(0, 1) * 65535).round().astype("u2"), "VEC4", 34962, 5123, normalized=True))))
        x, y, z = g["at"]; meshes.append(dict(name=kind, primitives=prims)); nodes.append(dict(name=kind, mesh=len(meshes) - 1, translation=[x, z, -y]))
    js = json.dumps(dict(asset=dict(version="2.0"), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=[dict(name=n) for n in ("solid", "glass")], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])).encode(); js += b" " * (-len(js) % 4)
    with open(f"{OUT}/{name}.glb", "wb") as h: h.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)
    r = lambda v: [round(float(q), 3) for q in v]
    json.dump(dict(solid=[r((x, z, -y, a, h, b)) for x, y, z, a, b, h in solids], lamps=[r((x, z, -y, *c)) for x, y, z, *c in lamps], marks=marks), open(f"{OUT}/{name}.json", "w"))
    print("INSIDE", name, "tris", tris, "nodes", [n["name"] for n in nodes], "MB", round(len(blob) / 1e6, 1), flush=True)


main()
