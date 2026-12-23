"""Rooms you can walk into: blender -b -P inside.py -- out_folder number [samples]. 0 corner shop, 1 jeweller, 2 flat, 3 where the brothers grew up, 4 a back yard, sixteen years ago, 5 the arcade, 6 the laundromat, 7 the bank.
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

    def own(t, *likes):                                       # a bevel borrows its light from the one side it leans on, or it would be smeared all over the map
        if not big: return t
        like = next((q for q in likes if U[t[q[0]]][0] >= 0), likes[0])
        n0 = len(V); V.extend(V[i] for i in t); N.extend(N[i] for i in t); U.extend(U[t[i]] for i in like); return list(range(n0, n0 + len(t)))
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
                    lo, hi = [0, 0, 0], [0, 0, 0]; lo[u] = hi[u] = p; lo[w] = hi[w] = q; lo[ax], hi[ax] = -1, 1; lo, hi = tuple(lo), tuple(hi); t = own([ids[u, lo], ids[u, hi], ids[w, hi], ids[w, lo]], (0, 1, 1, 0), (3, 2, 2, 3)); t = t if p * q > 0 else t[::-1]
                    t = t[::-1]; F += [(t[0], t[1], t[2]), (t[0], t[2], t[3])]
        for p in (-1, 1):
            for q in (-1, 1):
                for r in (-1, 1): t = own([ids[i, (p, q, r)] for i in range(3)], (0, 0, 0), (1, 1, 1), (2, 2, 2)); F.append(t if p * q * r > 0 else t[::-1])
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
    l = bpy.data.lights.new("l", "AREA"); l.color = col; l.energy = power; l.size = size; o = bpy.data.objects.new("l", l); o.location = (x, y, z); bpy.context.scene.collection.objects.link(o); lamps.append([x, y, z, *col, power * to_people])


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
    box(x0 + .16, .97, 1.1, .32, .05, 1.75, (.45, .28, .18), .006); box(x0 + .16, 3.95, 1.1, .32, .05, 1.75, (.45, .28, .18), .006); words("OPEN LATE", x0 + .10, 2.45, 2.80, .30, (1, .82, .35), math.pi / 2, "Bungee", 1.8)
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
    take("Scratch Tickets", 60, .7, -.55, 2.62, 1.56, tickets); take("Neon Earbuds", 45, .5, 1.75, 5.18, 1.56, lambda x, y, z: (box(x, y, z, .16, .10, .14, (.95, .35, .60), .015), ball(x - .035, y - .06, z + .08, .022, (1, 1, 1)), ball(x + .035, y - .06, z + .08, .022, (1, 1, 1))))
    take("Good Sunglasses", 55, .5, 4.05, 2.80, .95, lambda x, y, z: (cyl(x, y, z, .05, .03, (.2, .2, .24)), cyl(x, y, z + .03, .008, .22, (.8, .8, .8), metal=.6), box(x - .05, y - .02, z + .22, .085, .02, .06, (.08, .07, .1), .012, rough=.05), box(x + .05, y - .02, z + .22, .085, .02, .06, (.08, .07, .1), .012, rough=.05)))
    take("Little Gold Cat", 120, 1.0, -2.62, 3.62, 1.04, lambda x, y, z: (ball(x, y, z + .10, .10, (.98, .78, .28), 1, metal=.8, rough=.18), ball(x, y, z + .24, .075, (.98, .78, .28), metal=.8, rough=.18), [cyl(x, y + q * .045, z + .29, .026, .06, (.98, .78, .28), .002, n=8, metal=.8) for q in (-1, 1)], ring(x, y, z + .17, .062, .010, (.85, .15, .18)), cyl(x + .05, y + .09, z + .12, .02, .16, (.98, .78, .28), metal=.8, rough=.18)))
    marks.update(deep=D, wide=W, door=[dx, .75], clerk=[-3.55, 1.75], till=[-2.85, 1.75, 1.05], ask=[-2.05, 1.75], back=[x0 + .75, 6.55], safe=[-3.98, D - .95], boss=[-2.95, 7.25], office=[x0, y0, xr - x0, D - y0], behind=[x0, .7, 1.95, y0 - .7], browse=[[.6, 3.2], [2.9, 4.4], [.6, 6.9], [-1.5, 4.6], [3.2, 7.0], [2.9, 1.7]])


GOLD, STEEL = (.98, .76, .28), (.72, .74, .78)


def take(name, worth, secs, x, y, z, make):
    """Something he can put in the bag: its own piece, so that it can go."""
    n = len(marks.setdefault("take", [])); marks["take"].append([name, worth, secs, x, y, z])
    with part(f"take{n}", (x, y, z)): make(x, y, z)


def tickets(x, y, z): box(x, y, z, .20, .16, .05, (.95, .85, .3), .01); [box(x + R.uniform(-.02, .02), y, z + .05 + i * .012, .16, .13, .01, BRIGHT[i], 0, .1 * i) for i in range(4)]


def gem(x, y, z, r, c): lathe([(0, -r), (r * .95, -.05 * r), (r * .95, .05 * r), (r * .6, .5 * r), (0, .5 * r)], 8, c, (x, y, z + r), rough=.02)


def necklace(x, y, z, c, big=1.):
    """On a velvet neck, the way shops show them."""
    k = big; lathe([(0, 0), (.085 * k, 0), (.085 * k, .015 * k), (.05 * k, .04 * k), (.10 * k, .16 * k), (.085 * k, .22 * k), (.035 * k, .26 * k), (.032 * k, .34 * k), (0, .345 * k)], 18, (.13, .10, .19), (x, y, z), sq=1, rough=.9)
    ring(x, y - .012 * k, z + .215 * k, .078 * k, .006 * k, GOLD, (-.42, 0, 0), metal=.9, rough=.12); [gem(x + math.sin(a) * .088 * k, y - .03 * k - math.cos(a) * .06 * k, z + (.155 + .03 * abs(math.sin(a))) * k, (.014 if a else .022) * k, c) for a in (-.7, -.35, 0, .35, .7)]


def rings(x, y, z, c):
    box(x, y, z, .30, .20, .03, (.88, .86, .82), .01)
    for i in range(8): X, Y = x - .105 + (i % 4) * .07, y - .045 + (i // 4) * .09; ring(X, Y, z + .045, .018, .004, GOLD if i % 3 else STEEL, (math.pi / 2, 0, 0), n=14, metal=.9, rough=.12); gem(X, Y, z + .058, .012, c if i % 2 else (.9, .96, 1))


def watches(x, y, z, c):
    for i in range(3): X = x - .11 + i * .11; cyl(X, y, z, .035, .05, (.88, .86, .82), n=16, tilt=(math.pi / 2 - .5, 0, 0)); ring(X, y - .01, z + .05, .034, .010, c if i % 2 else (.2, .16, .2), (0, math.pi / 2, 0), n=16); cyl(X, y - .035, z + .055, .026, .012, GOLD, tilt=(math.pi / 2 - .5, 0, 0), n=16, metal=.9, rough=.12); cyl(X, y - .042, z + .059, .021, .004, (.95, .95, .92), tilt=(math.pi / 2 - .5, 0, 0), n=16)


def case(x, y, a, b, wood, what, along="x"):
    """A glass counter with one tray in it worth having. The glass is a piece of its own, because it breaks."""
    n = len(marks.setdefault("glass", [])); hard(x, y, 0, a, b, 1.08); box(x, y, .08, a, b, .56, wood, .02); box(x, y, 0, a - .1, b - .1, .1, (.08, .07, .09), 0); box(x, y, .64, a + .03, b + .03, .035, GOLD, .008, metal=.8, rough=.2)
    m = max(1, round(max(a, b) / .62)); [box(*((x + (i + .5 - m / 2) * a / m, y - s * (b / 2 + .004)) if along == "x" else (x + s * (a / 2 + .004), y + (i + .5 - m / 2) * b / m)), .15, *((a / m - .1, .02) if along == "x" else (.02, b / m - .1)), .42, tuple(v * 1.35 for v in wood), .008) for i in range(m) for s in (-1, 1)]
    box(x, y, .675, a - .05, b - .05, .02, (.20, .13, .30), 0); [box(x + p * (a / 2 - .012), y + q * (b / 2 - .012), .675, .02, .02, .39, GOLD, .003, metal=.8, rough=.2) for p in (-1, 1) for q in (-1, 1)]
    [box(x, y + q * (b / 2 - .012), 1.055, a, .02, .02, GOLD, .003, metal=.8, rough=.2) for q in (-1, 1)]; [box(x + p * (a / 2 - .012), y, 1.055, .02, b, .02, GOLD, .003, metal=.8, rough=.2) for p in (-1, 1)]
    box(*((x, y - b / 2 + .04) if along == "x" else (x + a / 2 - .04, y)), 1.03, *((a - .06, .02) if along == "x" else (.02, b - .06)), .012, (1, .93, .8), 0, emit=3.); light(x, y, 1.02, (1, .90, .72), 5.5, min(a, b) * .8, .3)
    L = max(a, b); k = (lambda q: (x + q, y)) if along == "x" else (lambda q: (x, y + q))
    necklace(*k(-L * .33), .695, R.choice([(.3, .85, .6), (.35, .55, 1), (1, .35, .45)]), .85); watches(*k(L * .32), .70, BRIGHT[n % 8])
    with part(f"glass{n}", (x, y, 1.0)):
        for q in (-1, 1): box(x, y + q * (b / 2 - .006), .68, a - .03, .006, .38, (.75, .95, .95), 0, clear=.9, rough=.02); box(x + q * (a / 2 - .006), y, .68, .006, b - .03, .38, (.75, .95, .95), 0, clear=.9, rough=.02)
        box(x, y, 1.06, a - .03, b - .03, .008, (.75, .95, .95), 0, clear=.9, rough=.02)
    marks["glass"].append([x, y, 1.08]); take(*what[:3], *k(0), .70, what[3])


def bars(x, y, z): [box(x + (i % 3 - 1) * .15 + (i // 3 % 2) * .03, y, z + (i // 3) * .065, .13, .26, .06, GOLD, .014, metal=.95, rough=.16) for i in range(8)]
def cash(x, y, z): [box(x + (i % 3 - 1) * .17, y + R.uniform(-.01, .01), z + (i // 3) * .035, .155, .10, .032, (.42, .68, .42), .004) for i in range(12)]; [box(x + (i - 1) * .17, y, z + .14, .04, .104, .003, (.95, .92, .8), 0) for i in range(3)]


def gems():
    W, D, H = ROOM[:] = 10.4, 10.4, 3.5; x0, x1 = -W / 2, W / 2; c1, wood, trim = (.11, .33, .36), (.24, .13, .11), GOLD; y0 = 7.7; B = dict(metal=.8, rough=.2)
    tiles(x0, x1, 0, D, .86, (.90, .86, .78), (.20, .20, .26), .06, .003); box(0, 3.9, .004, 2.2, 5.6, .012, (.42, .10, .17), .004); [box(s * 1.04, 3.9, .008, .06, 5.5, .012, GOLD, 0) for s in (-1, 1)]
    box(0, D / 2, H, W + .4, D + .4, .1, (.88, .84, .76), 0); [box(0, y, H - .14, W, .22, .14, wood, .02) for y in (1.9, 3.9, 5.9)]
    wall(0, D + .1, 0, W + .4, .2, H, c1); wall(x1 + .1, D / 2, 0, .2, D, H, c1); wall(x0 - .1, D / 2, 0, .2, D, H, c1)
    [(box(s * (W / 2 - .02), D / 2, 0, .05, D, .95, wood, 0), box(s * (W / 2 - .03), D / 2, .95, .07, D, .05, GOLD, .006, **B), box(s * (W / 2 - .03), D / 2, H - .12, .08, D, .12, GOLD, .01, **B)) for s in (-1, 1)]
    # the front
    wall(0, -.1, 0, W + .4, .2, .6, wood); wall(0, -.1, 2.7, W + .4, .2, H - 2.7, c1)
    for s in (-1, 1):
        m = s * (W / 2 + .65) / 2; w = W / 2 - .65; hard(m, -.1, .55, w, .2, 2.2); box(m, -.16, .6, w, .03, 2.1, (.28, .22, .50), 0, emit=.5, rough=.05); [ball(m + R.uniform(-w / 2, w / 2) * .9, -.145, R.uniform(.9, 2.4), R.uniform(.05, .13), R.choice([(1, .7, .4), (1, .45, .6), (.5, .8, 1)]), .2, emit=.9) for _ in range(12)]
        [box(m + (i / 3 - .5) * w, -.1, .6, .06, .14, 2.1, GOLD, .006, **B) for i in range(4)]; box(m, .25, 0, w - .2, .5, .6, wood, .02); hard(m, .25, 0, w - .2, .5, .6); [necklace(m + q * w * .28, .25, .6, BRIGHT[(q + 1) * 2 + (s > 0)], 1.25) for q in (-1, 0, 1)]
    doorway(0, -.05, 1.2, 2.5, GOLD); door(0, -.1, 1.2, 2.4, wood, glass=True)
    # cases down both sides, a pedestal in the middle, the counter at the back
    set_ = [("Emerald Rings", 420, 1.6, lambda x, y, z: rings(x, y, z, (.2, .8, .5))), ("Ruby Collar", 560, 1.8, lambda x, y, z: necklace(x, y, z, (.95, .12, .2), 1.0)), ("Captain's Watches", 480, 1.6, lambda x, y, z: watches(x, y, z, (.2, .35, .6))), ("Sapphire Rings", 440, 1.6, lambda x, y, z: rings(x, y, z, (.2, .4, 1)))]
    [case(x, y, .72, 2.0, wood, w, "y") for (x, y), w in zip([(-3.5, 2.5), (-3.5, 5.0), (3.5, 2.5), (3.5, 5.0)], set_)]
    for s in (-1, 1):
        for y in (2.5, 5.0):
            box(s * (W / 2 - .05), y, 1.25, .10, 1.7, 1.25, GOLD, .01, **B); box(s * (W / 2 - .10), y, 1.31, .02, 1.58, 1.13, (.95, .85, .68), 0, emit=.55); [box(s * (W / 2 - .20), y, z, .24, 1.6, .02, (.75, .95, .95), 0, clear=.8, rough=.03) for z in (1.38, 1.86)]; [necklace(s * (W / 2 - .20), y + q * .5, z + .02, BRIGHT[int(abs(q * 2 + z * 9 + s)) % 8], .95) for q in (-1, 0, 1) for z in (1.38, 1.86)]
    cyl(0, 4.3, 0, .52, .10, (.12, .10, .14), n=32); hard(0, 4.3, 0, .8, .8, 1.35); cyl(0, 4.3, .10, .34, .78, wood, .30, n=32); cyl(0, 4.3, .88, .40, .05, GOLD, n=32, **B); cyl(0, 4.3, .93, .15, .10, (.20, .13, .30), .11, n=24); [box(math.sin(k * math.tau / 8) * .36, 4.3 + math.cos(k * math.tau / 8) * .36, .93, .015, .015, .62, GOLD, .003, **B) for k in range(8)]
    ring(0, 4.3, 1.55, .36, .012, GOLD, n=32, **B); marks.setdefault("glass", [])
    n = len(marks["glass"]); marks["glass"].append([0, 4.3, 1.55])
    with part(f"glass{n}", (0, 4.3, 1.2)): lathe([(.355, .93), (.355, 1.54), (0, 1.56)], 32, (.75, .95, .95), (0, 4.3, 0), clear=.9, rough=.02)
    take("The Encore", 1800, 2.6, 0, 4.3, 1.03, lambda x, y, z: (gem(x, y, z, .125, (.62, .30, 1)), [cyl(x + math.sin(k * math.tau / 5) * .07, y + math.cos(k * math.tau / 5) * .07, z + .03, .008, .10, GOLD, n=8, **B) for k in range(5)])); light(0, 4.3, H - .5, (1, .92, .85), 70, .3); cyl(0, 4.3, H - .34, .07, .22, (.1, .1, .12)); cyl(0, 4.3, H - .345, .055, .02, (1, .95, .85), emit=4.)
    hard(0, 6.35, 0, 4.4, .7, 1.04); box(0, 6.35, 0, 4.3, .62, .98, wood, .02); [box(-1.8 + i * .6, 6.03, .12, .48, .03, .74, tuple(v * 1.4 for v in wood), .012) for i in range(7)]; box(0, 6.35, .98, 4.5, .78, .06, (.88, .86, .82), .015, rough=.06); box(0, 5.965, .94, 4.5, .02, .05, GOLD, .004, **B)
    box(1.4, 6.4, 1.04, .40, .30, .05, (.16, .15, .2), .01); box(1.4, 6.5, 1.09, .40, .04, .28, (.16, .15, .2), .01, tilt=(-.2, 0, 0)); box(1.4, 6.53, 1.12, .34, .01, .2, (.5, .85, 1), 0, emit=.9); cyl(-1.5, 6.35, 1.04, .09, .02, GOLD, n=20, **B); ball(-1.5, 6.35, 1.10, .05, GOLD, **B); cyl(-.5, 6.35, 1.04, .07, .18, (.35, .60, .65), .10, n=18); [ball(-.5 + R.uniform(-.1, .1), 6.35 + R.uniform(-.1, .1), 1.32 + R.uniform(0, .12), .055, R.choice([(.95, .92, .9), (.95, .6, .7)])) for _ in range(12)]
    # behind: the office on the left, the vault on the right
    wall(0, y0, 2.35, W, .14, H - 2.35, c1); [wall((a + b) / 2, y0, 0, b - a, .14, 2.35, c1) for a, b in ((x0, -3.75), (-2.75, 1.5), (3.1, x1))]; wall(-.6, (y0 + D) / 2, 0, .14, D - y0 + .1, H, c1); doorway(-3.25, y0, 1.0, 2.3, wood); words("PRIVATE", -3.25, y0 - .13, 2.55, .15, GOLD, 0, "Bebas", .4); poster(-.65, y0 - .08, 1.25, 1.7, 1.0, (.55, .20, .30), GOLD, "FINE  THINGS\nSINCE  1931")
    [box(2.3 + s * .86, y0, 0, .16, .42, 2.3, (.42, .45, .50), .02, metal=.6, rough=.25) for s in (-1, 1)]; box(2.3, y0, 2.2, 1.88, .42, .18, (.42, .45, .50), .02, metal=.6, rough=.25); hard(2.3, y0, 0, 1.6, .2, 2.3)
    with part("safe_door", (1.5, y0 - .06, 0)):
        box(2.3, y0 - .06, 0, 1.58, .18, 2.2, (.55, .58, .64), .03, metal=.7, rough=.22); cyl(2.3, y0 - .19, 1.15, .62, .10, (.62, .65, .70), n=40, tilt=(math.pi / 2, 0, 0), metal=.7, rough=.18); ring(2.3, y0 - .25, 1.15, .27, .025, GOLD, (math.pi / 2, 0, 0), **B); [cyl(2.3 + math.cos(a) * .13, y0 - .25, 1.15 + math.sin(a) * .13, .016, .28, GOLD, tilt=(0, math.pi / 2 - a, 0), **B) for a in (0, math.tau / 6, math.tau / 3)]
        [cyl(2.3 + math.sin(k * math.tau / 12) * .52, y0 - .245, 1.15 + math.cos(k * math.tau / 12) * .52, .035, .04, STEEL, n=14, tilt=(math.pi / 2, 0, 0), metal=.8, rough=.15) for k in range(12)]; box(3.0, y0 - .18, 1.0, .06, .06, .34, GOLD, .015, **B)
    for z in (.45, .95, 1.45): box(2.3, D - .28, z, 4.6, .45, .04, STEEL, .006, metal=.6, rough=.3); [box(2.3 + s * 2.28, D - .28, 0, .05, .45, 1.9, STEEL, .006, metal=.6, rough=.3) for s in (-1, 1)]
    hard(2.3, D - .28, 0, 4.6, .45, 1.9); [box(.4 + i * .42, D - .28, z + .04, .34, .34, .22, [(.30, .34, .42), (.42, .20, .26), (.22, .38, .40)][(i + int(z * 7)) % 3], .015) for i in range(10) for z in (.45, 1.45) if R.random() > .25]
    take("Gold Bars", 900, 1.8, 1.3, D - .34, .99, bars); take("Banded Cash", 640, 1.4, 3.2, D - .34, .99, cash); take("Unlisted Stones", 760, 1.4, 2.25, D - .34, .99, lambda x, y, z: (box(x, y, z, .34, .26, .04, (.16, .12, .22), .01), [gem(x - .11 + (i % 4) * .073, y - .07 + (i // 4) * .07, z + .04, .025, BRIGHT[i % 8]) for i in range(12)]))
    hard(-3.9, D - .55, 0, 1.6, .75, .78); box(-3.9, D - .55, .72, 1.6, .75, .06, wood, .015); [box(-3.9 + s * .7, D - .55, 0, .1, .65, .72, wood, .01) for s in (-1, 1)]; [box(-4.3 + i * .55, D - .35, .84, .50, .05, .34, (.14, .15, .18), .012) for i in range(3)]; [box(-4.3 + i * .55, D - .382, .87, .45, .01, .28, c, 0, emit=.8) for i, c in enumerate([(.45, .85, .95), (.50, .90, .75), (.62, .62, 1)])]
    box(-3.9, D - 1.25, .42, .5, .5, .1, (.38, .10, .16), .04); box(-3.9, D - 1.47, .5, .5, .08, .62, (.38, .10, .16), .04); cyl(-3.9, D - 1.25, 0, .24, .42, (.15, .14, .17), .04, n=16)
    box(x1 - .02, 8.1, 0, .02, .01, .01, wood, 0); door(x0 + .02, 8.45, .95, 2.15, (.30, .36, .34), "y", sign="EXIT")
    # light: a chandelier, picture lamps, the office
    cz = H - .85; [ring(0, 2.9 * 0 + 1.9, cz + i * .16, .55 - i * .17, .018, GOLD, n=36, **B) for i in range(2)]; cyl(0, 1.9, cz, .012, .8, GOLD, **B); [ball(math.sin(k * math.tau / 10) * .55, 1.9 + math.cos(k * math.tau / 10) * .55, cz + .06, .035, (1, .86, .62), emit=5.) for k in range(10)]; [gem(math.sin(k * math.tau / 20) * .55, 1.9 + math.cos(k * math.tau / 20) * .55, cz - .09, .025, (.9, .95, 1)) for k in range(20)]; light(0, 1.9, cz - .15, (1, .82, .58), 105, .9)
    [(cyl(x, y, H - .05, .09, .06, (.15, .14, .17)), cyl(x, y, H - .055, .07, .01, (1, .9, .75), emit=4.), light(x, y, H - .12, (1, .86, .66), 42, .2)) for x in (-3.4, 3.4) for y in (2.5, 5.0)]; light(0, 6.6, H - .15, (1, .84, .62), 48, .8); ball(-3.2, 9.0, H - .1, .14, (1, .92, .75), emit=2.5); light(-3.2, 9.0, H - .28, (1, .82, .60), 36, .4); box(2.3, 9.1, H - .04, 1.4, .3, .035, (.9, .96, 1), 0, emit=3.); light(2.3, 9.1, H - .1, (.80, .92, 1), 46, .9)
    marks.update(deep=D, wide=W, door=[0, .75], clerk=[.4, 7.1], ask=[.4, 5.6], back=[x0 + .75, 8.45], safe=[2.3, y0 - .75], boss=[-3.6, 8.7], guard=[1.6, 1.2], office=[x0, y0, 4.6, D - y0], vault=[-.6, y0, 5.8, D - y0], behind=[-2.2, 6.7, 4.4, .95], browse=[[-2.4, 2.4], [2.4, 4.8], [-2.4, 5.2], [2.4, 2.2]])


def plant(x, y, z, s=1., pot=(.80, .48, .32)):
    cyl(x, y, z, .13 * s, .24 * s, pot, .17 * s, n=20)
    for i in range(16): a, r = i * 2.4, (.06 + .012 * i) * s; ball(x + math.sin(a) * r, y + math.cos(a) * r, z + (.34 + .035 * (i % 9)) * s, .085 * s, (.20 + R.random() * .12, .48 + R.random() * .14, .26), .45, n=8, rough=.6)


def seat(x, y, a, b, c, back=1):
    """A sofa facing -y (back=1) or +y."""
    hard(x, y, 0, a, b, .7); box(x, y, .08, a, b, .30, c, .06); box(x, y + back * (b / 2 - .11), .30, a, .22, .50, c, .08); [box(x + s * (a / 2 - .10), y, .20, .20, b, .38, c, .07) for s in (-1, 1)]; n = max(1, round((a - .4) / .7)); w = (a - .4) / n; [box(x - (a - .4) / 2 + (i + .5) * w, y - back * .06, .37, w - .02, b - .30, .13, tuple(v * 1.12 for v in c), .045) for i in range(n)]


def flat():
    W, D, H = ROOM[:] = 9.6, 8.8, 2.75; x0, x1 = -W / 2, W / 2; c1, c2, c3, wood = (.62, .50, .66), (.34, .46, .58), (.74, .66, .50), (.46, .27, .17); skirt = (.90, .86, .80)
    planks(x0, x1, 0, D, (.58, .36, .22), .15, .22); box(0, D / 2, H, W + .4, D + .4, .1, (.80, .78, .80), 0)
    wall(0, -.1, 0, W + .4, .2, H, c1); wall(x0 - .1, D / 2, 0, .2, D, H, c1); wall(x1 + .1, D / 2, 0, .2, D, H, c3); wall(0, D + .1, 0, W + .4, .2, H, c2)
    wall(-3.55, 5.1, 0, 2.5, .12, H, c1); wall(-.65, 5.1, 0, 1.3, .12, H, c1); wall(-1.8, 5.1, 2.1, 1.0, .12, H - 2.1, c1); doorway(-1.8, 5.1, .92, 2.08, skirt); wall(0, 6.95, 0, .12, 3.7, H, c2)
    [box(*q, .11, skirt, .006) for q in ((0, .02, 0, W, .03), (x0 + .02, D / 2, 0, .03, D), (x1 - .02, D / 2, 0, .03, D), (0, D - .02, 0, W, .03))]
    door(2.9, 0, .95, 2.1, (.30, .42, .46)); doorway(2.9, 0, .95, 2.1, skirt); box(2.9, .75, .002, .9, .55, .014, (.60, .32, .26), .004); words("HOME", 2.9, .75, .02, .17, (.95, .88, .75), math.pi, "Bungee", flat=True, deep=.002); [box(3.9 + i * .16, .05, 1.55, .03, .06, .05, GOLD, .008, metal=.8) for i in range(4)]; box(3.92, .12, .85, .32, .14, .72, (.42, .20, .32), .06); box(4.25, .12, .95, .26, .12, .62, (.25, .35, .45), .06); [box(3.8 + i * .22, .18, 0, .10, .26, .09, BRIGHT[i], .03) for i in range(4)]
    # the living room: a window on the night, a sofa, the television left on
    for x, y, a, side in ((x0 - .02, 2.6, 1.9, "y"), (2.5, D + .02, 1.5, "x"), (x0 - .02, 7.1, 1.2, "y")):
        s = 1 if side == "y" else -1; F = (lambda q, d, z, w, t, h, c, **k: box(x + d, y + q, z, t, w, h, c, .006, **k)) if side == "y" else (lambda q, d, z, w, t, h, c, **k: box(x + q, y - d, z, w, t, h, c, .006, **k))
        F(0, 0, .85, a, .03, 1.35, (.16, .18, .44), emit=.65); [F(R.uniform(-a / 2, a / 2) * .85, .02, .85 + R.uniform(.05, .8), R.choice([.05, .08]), .012, .07, R.choice([(1, .8, .45), (1, .55, .6), (.6, .85, 1)]), emit=1.2) for _ in range(22)]; [F(q * a / 2, .04, .80, .07, .08, 1.45, skirt) for q in (-1, 0, 1)]; [F(0, .04, z, a + .1, .08, .06, skirt) for z in (.80, 1.5, 2.2)]
        [[F(q * (a / 2 + .04 + i * .07), .10 + .025 * (i % 2), .15 if side == "y" else .78, .08, .04, 2.2 if side == "y" else 1.55, (.62, .26, .30)) for i in range(4)] for q in (-1, 1)]; light(*((x + .25, y) if side == "y" else (x, y - .25)), 1.6, (.42, .52, 1), 30, 1.1); bpy.data.objects[-1].rotation_euler = (0, -math.pi / 2, 0) if side == "y" else (-math.pi / 2, 0, 0)
    box(-2.2, 2.55, .003, 3.0, 2.2, .015, (.72, .55, .32), .006); box(-2.2, 2.55, .008, 2.7, 1.9, .014, (.30, .22, .40), 0); [box(-2.2, 2.55 + q * .6, .012, 2.7, .10, .014, (.86, .50, .30), 0) for q in (-1, 0, 1)]
    seat(-2.2, 1.0, 2.3, .95, (.28, .42, .50), -1); [box(-2.95 + i * 1.5, .92, .52, .42, .16, .38, c, .07, tilt=(.35, 0, .1)) for i, c in enumerate([(.92, .62, .28), (.80, .34, .40)])]
    hard(-2.2, 2.6, 0, 1.2, .6, .42); box(-2.2, 2.6, .36, 1.2, .6, .05, wood, .015); [box(-2.2 + a * .5, 2.6 + b * .22, 0, .06, .06, .36, wood, .008) for a in (-1, 1) for b in (-1, 1)]; cyl(-1.8, 2.45, .41, .04, .10, (.95, .92, .85), n=16); [box(-2.55, 2.72, .41 + i * .022, .24, .17, .02, BRIGHT[i], .003, .2 * i) for i in range(3)]
    hard(-2.2, 4.75, 0, 2.2, .45, .5); box(-2.2, 4.75, 0, 2.2, .42, .48, wood, .015); [box(-2.75 + i * 1.1, 4.53, .06, 1.02, .02, .36, tuple(v * 1.25 for v in wood), .008) for i in range(2)]; box(-2.2, 4.80, .48, .4, .2, .03, (.1, .1, .12), .01); box(-2.2, 4.84, .56, 1.45, .06, .84, (.09, .09, .11), .015); box(-2.2, 4.805, .60, 1.37, .01, .76, (.38, .58, 1), 0, emit=1.5); box(-2.35, 4.80, .72, .5, .008, .42, (.95, .75, .55), 0, emit=1.2); light(-2.2, 4.6, 1.0, (.45, .62, 1), 34, 1.1); bpy.data.objects[-1].rotation_euler = (-math.pi / 2, 0, 0)
    cyl(-4.2, .55, 0, .16, .03, (.2, .18, .2)); cyl(-4.2, .55, .03, .014, 1.45, GOLD, metal=.8, rough=.2); cyl(-4.2, .55, 1.40, .24, .28, (1, .74, .42), .15, n=28, emit=1.7); light(-4.2, .55, 1.35, (1, .66, .34), 40, .25)
    hard(.55, .32, 0, 1.3, .42, 1.95); [box(.55, .32, z, 1.3, .36, .035, wood, .006) for z in (.05, .5, .95, 1.4, 1.9)]; [box(.55 + s * .65, .32, 0, .04, .36, 1.94, wood, .006) for s in (-1, 1)]
    for z in (.085, .535, 1.435):
        x = -.02
        while x < 1.05: w = R.uniform(.03, .06); h = R.uniform(.22, .33); box(x + w / 2, .30, z, w, .22, h, tuple(v * R.uniform(.55, 1) for v in R.choice(BRIGHT)), .004); x += w + .004 + (.16 if R.random() < .06 else 0)
    plant(-4.25, 4.35, 0, 1.6); poster(-2.2, .02, 1.55, 1.1, .75, (.95, .72, .35), (.45, .15, .30), "STAY\nWEIRD", math.pi); poster(x1 - .02, 3.4, 1.2, .8, 1.05, (.22, .35, .50), (.98, .80, .55), "MIDNIGHT\nRADIO", -math.pi / 2)
    # the kitchen
    hard(x1 - .33, 6.7, 0, .64, 4.1, .92); box(x1 - .33, 6.7, .08, .60, 4.1, .80, (.86, .82, .74), .012); box(x1 - .33, 6.7, .88, .66, 4.14, .045, (.30, .28, .32), .01, rough=.1); [box(x1 - .645, 4.95 + i * .585, .13, .02, .54, .70, (.92, .88, .80), .012) for i in range(7)]; [box(x1 - .665, 5.15 + i * .585, .70, .02, .12, .015, GOLD, .003, metal=.8) for i in range(7)]; box(x1 - .19, 6.6, 1.55, .36, 3.2, .68, (.86, .82, .74), .012); [box(x1 - .375, 5.28 + i * .53, 1.58, .02, .49, .62, (.92, .88, .80), .012) for i in range(6)]
    box(x1 - .30, 6.6, 1.53, .1, 2.8, .015, (1, .85, .6), 0, emit=2.2); light(x1 - .34, 6.6, 1.50, (1, .80, .52), 22, 1.2); box(x1 - .33, 7.5, .925, .44, .5, .012, (.10, .10, .12), .004, rough=.05); [ring(x1 - .33 + a * .11, 7.5 + b * .12, .94, .07, .006, (.35, .33, .35)) for a in (-1, 1) for b in (-1, 1)]; cyl(x1 - .28, 6.2, .925, .11, .13, (.90, .32, .28), n=22, rough=.15); [cyl(x1 - .22, 5.5 + i * .13, .925, .045, .14 + .03 * i, BRIGHT[i + 2], n=14, rough=.2) for i in range(3)]
    hard(.45, 8.35, 0, .72, .72, 1.85); box(.45, 8.38, 0, .72, .66, 1.85, (.42, .72, .68), .04, rough=.12); box(.45, 8.045, 1.22, .70, .02, .012, (.2, .3, .3), 0); [box(.73, 8.02, z, .025, .04, .32, STEEL, .008, metal=.7) for z in (.85, 1.32)]; [box(.30 + (i % 3) * .11, 8.04, 1.35 + (i // 3) * .15, .07, .008, .09, BRIGHT[i], 0, tilt=(0, .15 * (i % 2), 0)) for i in range(5)]
    hard(2.3, 6.4, 0, 1.1, 1.1, .76); cyl(2.3, 6.4, .72, .55, .04, wood, n=36); cyl(2.3, 6.4, 0, .28, .04, wood, n=24); cyl(2.3, 6.4, .04, .05, .68, wood); [(cyl(2.3 + math.sin(a) * .85, 6.4 + math.cos(a) * .85, .42, .20, .05, c, n=22), [cyl(2.3 + math.sin(a) * .85 + p * .12, 6.4 + math.cos(a) * .85 + q * .12, 0, .014, .42, (.3, .25, .25), n=8) for p in (-1, 1) for q in (-1, 1)], hard(2.3 + math.sin(a) * .85, 6.4 + math.cos(a) * .85, 0, .34, .34, .45)) for a, c in ((.6, (.92, .62, .28)), (3.6, (.80, .34, .40)))]; cyl(2.3, 6.4, .76, .15, .06, (.35, .60, .65), .20, n=24); [ball(2.3 + math.sin(i * 2.1) * .08, 6.4 + math.cos(i * 2.1) * .08, .86, .055, [(.95, .5, .18), (.88, .24, .2), (.6, .78, .25)][i % 3]) for i in range(5)]
    cyl(2.3, 6.4, H - .75, .20, .18, (.92, .62, .28), .07, n=28); cyl(2.3, 6.4, H - .58, .008, .58, (.15, .14, .16), n=8)
    # the bedroom
    hard(-3.3, 7.65, 0, 1.75, 2.15, .5); box(-3.3, 7.65, .10, 1.7, 2.1, .22, wood, .02); box(-3.3, D - .06, 0, 1.8, .10, 1.15, wood, .03); box(-3.3, 7.6, .30, 1.62, 2.0, .20, (.92, .90, .88), .06); [box(-3.72 + i * .84, 8.38, .47, .70, .42, .15, (.96, .94, .92), .07) for i in range(2)]; box(-3.3, 7.05, .36, 1.74, 1.25, .17, (.42, .30, .62), .06); [box(-3.3, 6.62 + i * .3, .525, 1.74, .10, .012, (.92, .62, .28), .003) for i in range(4)]
    hard(-2.05, 8.45, 0, .5, .45, .55); box(-2.05, 8.45, 0, .5, .45, .53, wood, .015); box(-2.05, 8.215, .28, .42, .02, .18, tuple(v * 1.3 for v in wood), .008); box(-1.93, 8.5, .53, .18, .08, .10, (.12, .1, .14), .015); words("3:07", -1.93, 8.455, .585, .06, (1, .35, .35), 0, "Bebas", 3., .002)
    hard(-.35, 7.3, 0, .55, 1.5, .92); box(-.35, 7.3, 0, .52, 1.5, .90, (.90, .86, .80), .015); [box(-.62, 6.93 + (i % 2) * .74, .08 + (i // 2) * .27, .02, .70, .24, (.96, .92, .86), .01) for i in range(6)]; [ball(-.65, 6.93 + (i % 2) * .74, .20 + (i // 2) * .27, .02, GOLD, metal=.8) for i in range(6)]; box(-.09, 7.3, 1.05, .02, .9, .9, (.60, .72, .85), .008, rough=.02); box(-.085, 7.3, 1.0, .03, 1.0, 1.0, wood, .01); box(-1.0, 5.6, .003, .9, .6, .012, (.80, .34, .40), .004); [box(-4.35 + (i % 2) * .22, 5.55 + (i // 2) * .2, 0, .18, .3, .10, (.85, .85, .88), .03, .3 * i) for i in range(2)]
    # what is worth waking up for, and what would do it
    take("Laptop", 260, .9, -2.32, 2.55, .41, lambda x, y, z: (box(x, y, z, .34, .24, .018, (.68, .70, .74), .006, metal=.5, rough=.25), box(x, y + .13, z + .015, .34, .012, .22, (.68, .70, .74), .004, tilt=(-.25, 0, 0), metal=.5, rough=.25), box(x, y + .118, z + .03, .31, .004, .19, (.65, .45, 1), 0, tilt=(-.25, 0, 0), emit=1.3)))
    take("Game Console", 180, .9, -1.45, 4.72, .48, lambda x, y, z: (box(x, y, z, .26, .20, .07, (.55, .40, .85), .02), box(x + .05, y - .102, z + .025, .08, .005, .012, (.4, 1, .7), 0, emit=2.), box(x - .02, y - .02, z + .07, .15, .08, .03, (.2, .18, .24), .015)))
    take("Film Camera", 240, .8, .55, .28, .985, lambda x, y, z: (box(x, y, z, .17, .08, .11, (.16, .14, .16), .015), box(x, y, z + .10, .12, .07, .03, STEEL, .008, metal=.7), cyl(x, y + .06, z + .055, .042, .07, (.1, .1, .12), tilt=(math.pi / 2, 0, 0), n=20), cyl(x, y + .097, z + .055, .032, .006, (.4, .3, .7), tilt=(math.pi / 2, 0, 0), n=20, rough=.02)))
    take("Rainy Day Jar", 90, .7, 4.42, 5.05, .925, lambda x, y, z: (cyl(x, y, z, .075, .17, (.95, .80, .50), n=22, rough=.15), cyl(x, y, z + .17, .06, .03, (.80, .34, .40), n=22), [box(x - .078, y + (i - 1) * .02, z + .05 + .03 * i, .004, .08, .035, (.42, .68, .42), 0) for i in range(3)]))
    take("Good Watch", 320, .7, -2.17, 8.38, .53, lambda x, y, z: (cyl(x, y, z, .05, .04, (.30, .16, .20), n=18), ring(x, y, z + .06, .033, .009, GOLD, (.5, 0, 0), metal=.9, rough=.12), cyl(x, y - .03, z + .075, .024, .012, GOLD, tilt=(math.pi / 2 - .3, 0, 0), n=16, metal=.9, rough=.12)))
    take("Jewellery Box", 380, 1.1, -.36, 7.05, .90, lambda x, y, z: (box(x, y, z, .18, .28, .10, (.42, .16, .24), .015), box(x + .08, y, z + .10, .02, .28, .12, (.42, .16, .24), .008), box(x, y, z + .095, .15, .25, .015, (.85, .75, .62), .004), [ball(x - .04 + (i % 3) * .035, y - .09 + i * .025, z + .115, .014, BRIGHT[i], n=8, rough=.05) for i in range(8)]))
    take("Signed Guitar", 450, 1.4, .72, 4.75, .02, lambda x, y, z: ([cyl(x, y + .02, z + h, r, .09, (.85, .42, .18), tilt=(math.pi / 2 - .16, 0, 0), n=26, rough=.1) for h, r in ((.26, .20), (.52, .15))], cyl(x, y - .03, z + .40, .05, .012, (.08, .06, .08), tilt=(math.pi / 2 - .16, 0, 0), n=18), box(x, y + .05, z + .55, .05, .03, .62, (.30, .16, .12), .008, tilt=(-.16, 0, 0)), box(x, y + .16, z + 1.14, .09, .025, .16, (.30, .16, .12), .012, tilt=(-.16, 0, 0))))
    with part("duck", (-1.35, 5.75, 0)): ball(-1.35, 5.75, .05, .07, (1, .82, .22), .9); ball(-1.35, 5.70, .135, .045, (1, .82, .22)); box(-1.35, 5.645, .12, .035, .04, .014, (1, .5, .15), .005)
    with part("blanket", (-3.3, 6.5, .5)):                                   # and whoever is under it
        u, w = np.meshgrid(np.linspace(-1.0, 1.0, 49), np.linspace(0, 1.50, 40)); over = np.clip((np.abs(u) - .86) / .06, 0, 1)
        body = np.exp(-(u / (.20 + .10 * w)) ** 2) * (.17 + .11 * w) * np.minimum(w / .12, 1) * (1 + .10 * np.sin(w * 6)); z = .035 + body + .016 * np.sin(u * 19 + w * 7) * np.sin(w * 9 + u * 4) + .010 * np.sin(u * 31 - w * 15); z = np.where(over > 0, z * (1 - over) - over * (np.abs(u) - .86) * 2.4, z)
        v = np.stack([-3.3 + np.clip(u, -.90, .90), 6.5 + w, .54 + z], -1); n = np.cross(np.gradient(v, axis=1), np.gradient(v, axis=0)); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9; q = np.arange(49 * 40).reshape(40, 49); a, b, c, d = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); f = np.r_[np.c_[a, b, c], np.c_[a, c, d]]
        for lo, hi, tone in ((0, 34, (.22, .44, .52)), (33, 39, (.93, .88, .80))): m = (f // 49).min(1) >= lo; m &= (f // 49).max(1) <= hi; add(v.reshape(-1, 3), n.reshape(-1, 3), f[m], tone, rough=.9)
    with part("cat", (-3.1, .95, .5)):
        c = (.92, .56, .26); lathe([(0, 0), (.15, .01), (.19, .08), (.15, .17), (0, .20)], 20, c, (-3.1, .95, .50), sq=1); ball(-3.22, 1.06, .60, .075, c, .9); [cyl(-3.22 + math.sin(a) * .045, 1.06 + math.cos(a) * .02, .655, .025, .05, c, .003, n=8) for a in (-1, 1)]; ring(-3.1, .95, .53, .19, .028, tuple(v * .85 for v in c), n=22)
    marks.update(deep=D, wide=W, door=[2.9, .75], back=[2.5, D - .75], start=[1.5, 5.4], bed=[-3.3, 7.78, .50], wake=[-1.9, 7.0], rounds=[[-1.8, 5.8], [-1.0, 3.6], [1.2, 5.2], [2.6, 5.0], [-1.6, 6.4]], noisy=[["duck", -1.35, 5.75, .38], ["board", -.2, 4.3, .65], ["board", -1.8, 5.1, .45], ["board", 3.2, 4.6, .6], ["cat", -3.1, 1.6, .9]])


PURPLE, TEAL, CREAM = (.44, .24, .62), (.16, .52, .50), (.95, .90, .78)


def chair(x, y, c, back):
    """Tucked in with its back to y * back."""
    hard(x, y, 0, .44, .42, .46); box(x, y, .43, .44, .42, .045, c, .015); [box(x + a * .18, y + b * .17, 0, .04, .04, .43, c, .006) for a in (-1, 1) for b in (-1, 1)]
    [box(x + a * .18, y + back * .19, .46, .04, .035, .50, c, .008) for a in (-1, 1)]; [box(x, y + back * .19, .60 + k * .15, .34, .022, .09, tuple(v * 1.1 for v in c), .008) for k in range(3)]; box(x, y, .475, .38, .36, .035, PURPLE if x < 1.3 else TEAL, .016)


def snap(x, y, z, a, h, frame, who, turn):
    """A framed picture of one or two small people, seen from across the room."""
    dx, dy = math.sin(turn), -math.cos(turn); sx, sy = math.cos(turn), math.sin(turn); box(x, y, z, a, .025, h, frame, .006, turn); box(x + dx * .010, y + dy * .010, z + .025, a - .05, .012, h - .05, R.choice([(.95, .80, .56), (.62, .80, .88), (.90, .70, .62)]), 0, turn)
    for i, (skin, coat, hat) in enumerate(who):
        q = (i - (len(who) - 1) / 2) * a * .36; t = h * (.40 if i % 2 else .46); X, Y = x + sx * q + dx * .02, y + sy * q + dy * .02; ball(X, Y, z + t + .02, min(a, h) * .115, skin, n=10); ball(X, Y, z + t * .40, min(a, h) * .19, coat, n=10); ball(X + dx * -.004, Y + dy * -.004, z + t + .02 + min(a, h) * .07, min(a, h) * .11, hat, .6, n=10)


def home():
    """Where they grew up: one warm room, a table that is always laid for four, and every school picture anybody ever took."""
    W, D, H = ROOM[:] = 9.2, 8.0, 2.8; x0, x1 = -W / 2, W / 2; clay, tile_, wood, dark = (.86, .60, .42), (.34, .56, .54), (.50, .29, .17), (.34, .20, .13); skirt = (.94, .88, .76); skin = (.50, .31, .22)
    planks(x0, x1, 0, D, (.60, .37, .22), .15, .20); box(0, D / 2, H, W + .4, D + .4, .1, (.90, .84, .76), 0)
    wall(0, -.1, 0, W + .4, .2, H, clay); wall(x0 - .1, D / 2, 0, .2, D, H, clay); wall(x1 + .1, D / 2, 0, .2, D, H, clay); wall(0, D + .1, 0, W + .4, .2, H, tile_)
    [box(*q, .12, skirt, .006) for q in ((0, .02, 0, W, .03), (x0 + .02, D / 2, 0, .03, D), (x1 - .02, D / 2, 0, .03, D), (0, D - .02, 0, W, .03))]; [box(*q, .05, skirt, .006) for q in ((0, .02, 1.02, W, .035), (x0 + .02, D / 2, 1.02, .035, D), (x1 - .02, 2.2, 1.02, .035, 4.4))]
    door(3.0, 0, .95, 2.1, (.46, .20, .24)); doorway(3.0, 0, .95, 2.1, skirt); box(3.0, .75, .002, .95, .6, .014, (.44, .24, .62), .004); words("WIPE\nYOUR FEET", 3.0, .75, .02, .13, CREAM, math.pi, "Bungee", flat=True, deep=.002)
    [box(1.62 + i * .17, .05, 1.55, .025, .06, .05, (.85, .72, .38), .005, metal=.6) for i in range(5)]; box(1.96, .04, 1.52, .95, .03, .11, wood, .006); box(1.70, .10, .92, .30, .10, .66, (.28, .36, .50), .05); box(2.10, .10, 1.00, .26, .09, .56, (.72, .30, .28), .05); [box(1.55 + i * .30, .26, 0, .11, .27, .10, c, .03) for i, c in enumerate([(.90, .88, .84), (.25, .22, .28), (.62, .40, .24)])]
    # the front room: sofa, a rug from before either of them, Dad's chair, the television Dad is not watching
    box(-2.5, 2.1, .003, 3.1, 2.3, .015, (.62, .24, .26), .006); box(-2.5, 2.1, .008, 2.8, 2.0, .014, (.24, .20, .40), 0); [box(-2.5 + q * .55, 2.1, .012, .10, 2.0, .014, (.90, .62, .30), 0) for q in (-2, -1, 1, 2)]; box(-2.5, 2.1, .012, .7, .7, .014, CREAM, 0, math.pi / 4)
    seat(-2.5, 3.35, 2.3, .95, (.56, .30, .34), 1); box(-2.5, 3.62, .80, 1.5, .26, .03, (.90, .74, .42), .012); [box(-3.2 + i * 1.4, 3.42, .52, .42, .16, .38, c, .07, tilt=(-.35, 0, .1 - i * .3)) for i, c in enumerate([PURPLE, TEAL])]
    seat(-.55, 1.95, .95, .9, (.30, .38, .34), 1); box(-.55, 2.15, .52, .5, .5, .10, (.85, .70, .45), .04)
    hard(-2.5, .32, 0, 1.9, .46, .52); box(-2.5, .32, 0, 1.9, .44, .50, dark, .015); [box(-2.95 + i * .9, .55, .06, .82, .02, .38, wood, .008) for i in range(2)]; box(-2.5, .30, .50, .5, .22, .03, (.1, .1, .12), .01); box(-2.5, .28, .53, 1.35, .06, .80, (.08, .08, .10), .012); box(-2.5, .315, .57, 1.25, .012, .72, (.24, .52, .86), 0, emit=1.3); [box(-2.5 + a, .324, .57 + b, w, .006, h, c, 0, emit=1.3) for a, b, w, h, c in ((0, 0, 1.25, .22, (.30, .62, .30)), (-.3, .22, .10, .22, (.95, .92, .85)), (.25, .20, .10, .26, (.90, .35, .30)), (0, .60, .5, .07, (.95, .85, .4)))]; light(-2.5, .8, .95, (.42, .62, 1), 16, .8)
    hard(-2.5, 1.95, 0, .95, .5, .4); box(-2.5, 1.95, .34, .95, .5, .05, wood, .015); [box(-2.5 + a * .4, 1.95 + b * .19, 0, .05, .05, .34, wood, .008) for a in (-1, 1) for b in (-1, 1)]; box(-2.65, 2.0, .39, .055, .17, .022, (.12, .12, .14), .008, .4); box(-2.30, 1.92, .39, .22, .28, .012, CREAM, .002, .2); cyl(-2.72, 1.80, .39, .04, .09, (.90, .55, .35), n=16)
    cyl(-4.2, .55, 0, .16, .03, dark); cyl(-4.2, .55, .03, .014, 1.45, GOLD, metal=.8, rough=.2); cyl(-4.2, .55, 1.40, .26, .30, (1, .78, .48), .16, n=28, emit=1.7); light(-4.2, .55, 1.35, (1, .70, .38), 46, .25); plant(-.75, .45, 0, 1.7, PURPLE)
    # the window: next door's bricks, somebody else's supper
    X, a = x0 - .02, 1.9; box(X, 2.5, .85, .03, a, 1.35, (.16, .16, .40), emit=.7); [box(X + .02, 2.5 + R.uniform(-a / 2, a / 2) * .9, .87 + R.uniform(0, .95), .012, R.choice([.06, .09]), .09, R.choice([(1, .8, .45), (1, .6, .5), (.6, .85, 1)]), 0, emit=1.3) for _ in range(26)]
    [box(X + .05, 2.5 + q, .85, .05, .05, 1.35, skirt, .006) for q in (-a / 2, 0, a / 2)]; [box(X + .05, 2.5, z, .05, a, .05, skirt, .006) for z in (.83, 1.5, 2.18)]; box(X + .10, 2.5, .80, .20, a + .2, .04, skirt, .01); [box(X + .10 + .025 * (i % 2), 2.5 + q * (a / 2 + .06 + i * .07), .15, .04, .08, 2.2, (.92, .72, .34), .015) for i in range(4) for q in (-1, 1)]; cyl(X + .10, 2.5, 2.34, .014, 2.6, GOLD, tilt=(math.pi / 2, 0, 0), metal=.7); light(X + .3, 2.5, 1.6, (.45, .55, 1), 16, 1.2); plant(X + .12, 3.05, .84, .55); plant(X + .12, 1.95, .84, .5, TEAL)
    # the wall of them
    hard(-4.22, 5.55, 0, .5, 1.9, .84); box(-4.25, 5.55, .06, .46, 1.9, .74, wood, .015); box(-4.25, 5.55, .80, .52, 1.96, .035, dark, .01); [box(-4.01, 5.55 + (i - 1) * .62, .12 + k * .33, .02, .56, .29, tuple(v * 1.2 for v in wood), .01) for i in range(3) for k in range(2)]; [ball(-3.99, 5.55 + (i - 1) * .62, .27 + k * .33, .018, GOLD, metal=.7) for i in range(3) for k in range(2)]
    M, K, MA, PA = (skin, PURPLE, (.10, .08, .09)), (skin, TEAL, (.10, .08, .09)), ((.48, .30, .22), (.85, .62, .25), PURPLE), ((.42, .27, .20), (.50, .34, .22), (.55, .54, .55))
    for y, z, a, h, who in ((4.75, 1.62, .42, .52, [MA, PA]), (5.30, 1.72, .30, .38, [M]), (5.30, 1.28, .34, .34, [K]), (5.76, 1.60, .46, .36, [M, K]), (5.76, 1.20, .30, .32, [M]), (6.28, 1.70, .34, .42, [K]), (6.30, 1.22, .46, .38, [MA, M, K]), (4.76, 1.18, .36, .34, [M, K])): snap(x0 + .03, y, z, a, h, R.choice([dark, GOLD, CREAM, wood]), who, math.pi / 2)
    cyl(-4.28, 6.25, .84, .075, .20, (.85, .62, .28), .05, n=20, rough=.15); [cyl(-4.28 + math.sin(i * 2.4) * .05, 6.25 + math.cos(i * 2.4) * .05, 1.0, .006, .26, (.36, .52, .28), n=6) for i in range(5)]; words("MILES 3  KAI 4", -4.02, 4.82, .90, .06, CREAM, math.pi / 2) if False else None
    with part("album", (-4.20, 5.35, .84)): box(-4.20, 5.35, .84, .34, .46, .16, (.66, .44, .28), .012); box(-4.20, 5.35, .99, .37, .49, .035, (.72, .50, .32), .012); box(-4.025, 5.35, .885, .006, .22, .075, CREAM, .002); [box(-4.20 + R.uniform(-.08, .08), 5.35 + R.uniform(-.12, .12), 1.026 + i * .003, .10, .13, .003, c, 0, R.uniform(-.5, .5)) for i, c in enumerate([CREAM, (.95, .85, .70), CREAM])]
    # the table
    hard(1.3, 4.6, 0, 2.0, 1.05, .76); box(1.3, 4.6, .71, 2.0, 1.05, .05, wood, .02, rough=.18); [box(1.3 + a * .88, 4.6 + b * .42, 0, .08, .08, .71, wood, .01) for a in (-1, 1) for b in (-1, 1)]; box(1.3, 4.6, .762, 1.9, .34, .006, (.86, .50, .28), 0); [box(1.3 + (i - 6) * .15, 4.6, .768, .05, .30, .004, PURPLE if i % 2 else CREAM, 0, math.pi / 4) for i in range(13)]
    for x, y, b in ((.85, 3.72, -1), (1.75, 3.72, -1), (.85, 5.48, 1), (1.75, 5.48, 1)):
        chair(x, y, dark, b); q = 4.6 + b * .34; cyl(x, q, .762, .135, .016, CREAM, .145, n=28, rough=.15); cyl(x, q, .776, .10, .006, (.88, .62, .34), n=22); [ball(x + R.uniform(-.06, .06), q + R.uniform(-.05, .05), .79, R.uniform(.014, .026), c, n=8) for c in ((.55, .30, .18), (.80, .40, .20), (.40, .56, .26), (.62, .34, .20), (.95, .80, .5))]; cyl(x + .22, q + b * -.05, .762, .032, .12, (.62, .78, .84), .038, n=14, rough=.08); [box(x + s * .18, q, .764, .012, .17, .006, STEEL, 0, metal=.8, rough=.2) for s in (-1, 1)]
    cyl(1.02, 4.62, .772, .17, .15, (.80, .30, .24), n=30, rough=.15); cyl(1.02, 4.62, .915, .155, .012, (.52, .28, .16), n=28); [ball(1.02 + R.uniform(-.11, .11), 4.62 + R.uniform(-.11, .11), .925, .022, R.choice([(.85, .45, .2), (.45, .6, .3), (.60, .34, .22)]), n=8) for _ in range(14)]; [box(1.02 + s * .19, 4.62, .87, .05, .07, .025, (.80, .30, .24), .01) for s in (-1, 1)]
    box(1.62, 4.60, .772, .34, .22, .05, (.72, .50, .28), .02); [box(1.52 + i * .10, 4.60, .80, .085, .15, .06, (.93, .72, .36), .02, rough=.4) for i in range(3)]; cyl(2.02, 4.62, .772, .11, .07, (.92, .90, .86), .13, n=24); [ball(2.02 + R.uniform(-.07, .07), 4.62 + R.uniform(-.07, .07), .85, .03, (.40, .60, .28), n=8) for _ in range(12)]; cyl(.60, 4.55, .772, .045, .20, (.75, .85, .90), .055, n=18, rough=.06)
    with part("vase", (1.32, 4.66, .77)):
        cyl(1.32, 4.66, .772, .05, .17, PURPLE, .04, n=20, rough=.12)
        for i in range(9): a, q = i * 2.4, .035 + .012 * i; cyl(1.32 + math.sin(a) * q * .5, 4.66 + math.cos(a) * q * .5, .92, .005, .16 + .02 * (i % 3), (.30, .50, .26), n=6); X, Y, Z = 1.32 + math.sin(a) * q, 4.66 + math.cos(a) * q, 1.10 + .025 * (i % 3); c = [(.98, .78, .25), (.92, .40, .45), (.98, .94, .88)][i % 3]; [ball(X + math.sin(k * 1.2566) * .024, Y + math.cos(k * 1.2566) * .024, Z, .020, c, .7, n=8) for k in range(5)]; ball(X, Y, Z + .010, .014, (.55, .30, .15), n=8)
    cyl(1.3, 4.6, H - 1.02, .30, .22, (.96, .70, .34), .10, n=32, emit=.9); cyl(1.3, 4.6, H - 1.04, .10, .06, (1, .92, .75), n=16, emit=3.5); cyl(1.3, 4.6, H - .80, .008, .80, (.15, .14, .16), n=8); light(1.3, 4.6, H - 1.10, (1, .74, .44), 92, .34)
    # the kitchen, and what is always on the stove
    hard(2.35, D - .33, 0, 4.4, .64, .92); box(2.35, D - .33, .08, 4.4, .60, .80, (.90, .78, .52), .012); box(2.35, D - .33, .88, 4.44, .66, .045, (.30, .22, .20), .01, rough=.1)
    [box(.44 + i * .55, D - .645, .13, .50, .02, .70, (.96, .86, .62), .012) for i in range(8) if i not in (3, 4)]; [box(.44 + i * .55, D - .665, .66, .16, .02, .02, GOLD, .005, metal=.7) for i in range(8) if i not in (3, 4)]
    box(2.36, D - .34, .02, 1.02, .64, .90, (.92, .92, .90), .015, rough=.2); box(2.36, D - .67, .20, .82, .02, .42, (.14, .13, .16), .01, rough=.08); box(2.36, D - .70, .70, .84, .03, .03, STEEL, .01, metal=.8); [cyl(2.02 + i * .17, D - .68, .815, .025, .03, (.2, .2, .22), tilt=(math.pi / 2, 0, 0), n=14) for i in range(5)]; [ring(2.36 + a * .24, D - .33 + b * .14, .93, .09, .010, (.12, .12, .14)) for a in (-1, 1) for b in (-1, 1)]
    cyl(2.60, D - .20, .94, .14, .20, (.36, .52, .66), n=26, rough=.12); cyl(2.60, D - .20, 1.14, .145, .02, (.36, .52, .66), .10, n=26, rough=.12); ball(2.60, D - .20, 1.18, .02, (.15, .12, .14)); cyl(2.12, D - .46, .94, .13, .05, (.16, .15, .18), .15, n=24); box(2.12, D - .74, .965, .03, .26, .02, (.16, .15, .18), .006); box(2.36, D - .25, 1.70, 1.02, .42, .34, (.92, .92, .90), .02); light(2.36, D - .4, 1.66, (1, .82, .56), 20, .5)
    box(4.0, D - .33, .925, .56, .42, .012, STEEL, .01, metal=.8, rough=.15); cyl(4.0, D - .12, .93, .016, .26, STEEL, n=10, metal=.8, rough=.15); box(4.0, D - .20, 1.18, .025, .18, .025, STEEL, .008, metal=.8); box(3.35, D - .33, .925, .36, .30, .03, (.70, .48, .28), .01); [cyl(3.30 + i * .11, D - .30, .955, .035, .05, c, n=12) for i, c in enumerate([(.90, .45, .2), (.45, .62, .3)])]; [cyl(.35 + i * .15, D - .20, .925, .055, .18 - i * .03, c, n=18) for i, c in enumerate([CREAM, (.85, .60, .35), TEAL])]
    for a, b, c in ((.15, 1.72, (.90, .78, .52)), (3.02, 4.55, (.90, .78, .52))): w = b - a; hard((a + b) / 2, D - .18, 1.55, w, .36, .72); box((a + b) / 2, D - .18, 1.55, w, .34, .72, c, .012); n = round(w / .5); [box(a + (i + .5) * w / n, D - .36, 1.59, w / n - .04, .02, .64, (.96, .86, .62), .012) for i in range(n)]; box((a + b) / 2, D - .20, 1.53, w - .1, .08, .015, (1, .85, .6), 0, emit=2.0); light((a + b) / 2, D - .25, 1.50, (1, .80, .52), 13, .8)
    hard(-.55, D - .40, 0, .80, .72, 1.85); box(-.55, D - .38, 0, .80, .70, 1.85, (.88, .36, .30), .04, rough=.12); box(-.55, D - .735, 1.22, .78, .02, .012, (.4, .15, .14), 0); [box(-.24, D - .77, z, .025, .04, .32, STEEL, .008, metal=.7) for z in (.85, 1.32)]
    for x, z, a, h, c, line, c2 in ((-.72, 1.42, .22, .28, CREAM, "M", PURPLE), (-.46, 1.50, .20, .24, (.98, .92, .60), "K", TEAL), (-.70, .92, .28, .20, (.80, .90, .95), "A+", (.80, .25, .25)), (-.42, .72, .20, .28, CREAM, "MOM", (.85, .40, .45))): box(x, D - .742, z, a, .006, h, c, 0, 0, (0, R.uniform(-.10, .10), 0)); words(line, x, D - .75, z + h * .55, min(h * .42, a / len(line)), c2, 0, "Bungee", deep=.002); ball(x, D - .752, z + h - .02, .014, R.choice(BRIGHT), n=8)
    # and their old room, which nobody has touched
    door(-2.9, D, .95, 2.1, (.42, .32, .52)); doorway(-2.9, D, .95, 2.1, skirt); poster(-3.02, D - .045, 1.36, .44, .30, (.98, .80, .28), (.2, .1, .25), "NO\nPARENTS"); [box(-2.62 + a, D - .05, z, .11, .008, .11, c, 0, 0, (0, .4 * a + .3, 0)) for a, z, c in ((0, 1.30, PURPLE), (.08, 1.05, TEAL), (-.12, .78, (.95, .60, .3)))]; poster(-1.75, D - .02, 1.35, .80, .60, (.98, .92, .80), (.60, .25, .28), "EAT\nFIRST", 0)
    box(x1 - .05, 2.2, 1.22, .03, 1.5, .95, dark, .01); box(x1 - .07, 2.2, 1.27, .02, 1.4, .85, (.35, .62, .72), 0); [box(x1 - .083, 2.2 + a, 1.27 + z, .008, w, h, c, 0) for a, z, w, h, c in ((0, 0, 1.4, .34, (.86, .66, .40)), (-.35, .30, .40, .30, (.60, .34, .30)), (.25, .28, .34, .42, (.72, .46, .34)), (.40, .62, .16, .16, (.98, .88, .55)))]; plant(4.2, 3.6, 0, 1.9, (.80, .48, .32))
    marks.update(deep=D, wide=W, door=[3.0, .75], back=[-2.9, D - .75], start=[2.6, 1.6], seats=dict(miles=[.85, 3.72], kai=[1.75, 3.72], mom=[.85, 5.48], dad=[1.75, 5.48]), album=[-3.7, 5.35], stove=[2.36, 6.75], sink=[3.9, 6.75], noisy=[], rounds=[], middle=[.4])


def boards(x, y, long, along, c, high=1.85, gap=None):
    """A fence of old planks, none of them quite straight. One of them has been loose for years."""
    n = int(long / .205)
    for i in range(n):
        q = -long / 2 + (i + .5) * long / n; X, Y = (x + q, y) if along == "x" else (x, y + q)
        if gap and abs(X - gap) < .33: continue
        h = high + R.uniform(-.05, .05); t = R.uniform(-.012, .012); k = tuple(v * R.uniform(.82, 1.08) for v in c); box(X, Y, 0, *((.185, .03) if along == "x" else (.03, .185)), h, k, .006, tilt=(0, t, 0) if along == "x" else (t, 0, 0)); box(X, Y, h, *((.10, .03) if along == "x" else (.03, .10)), .05, k, .006)
    for z in (.45, 1.4): box(x, y + (.035 if along == "x" else 0), z, *((long, .05) if along == "x" else (.05, long)), .09, tuple(v * .8 for v in c), .006)


def yard():
    """Mr. Abernathy's back yard, the summer they were nine and eight. The ball went over the fence."""
    W, D, H = ROOM[:] = 15.0, 13.0, 7.0; x0, x1 = -W / 2, W / 2; wood, brick, grass = (.62, .44, .30), (.70, .38, .29), (.38, .58, .24); skin = (.80, .58, .44)
    wall(0, D + .15, 0, W + 4, .3, H, brick); [hard(*q, H) for q in ((0, -.12, 0, W + .4, .24), (x0 - .12, D / 2, 0, .24, D), (x1 + .12, D / 2, 0, .24, D))]
    planks(x0 - 4, x1 + 4, -4, D, grass, .62, .95); [ball(R.uniform(x0, x1), R.uniform(.3, D - .4), .0, R.uniform(.05, .11), tuple(v * R.uniform(.8, 1.25) for v in grass), .9, n=6) for _ in range(150)]
    boards(0, 0, W, "x", wood, gap=-5.4); boards(x0, D / 2, D, "y", wood); boards(x1, D / 2, D, "y", wood); box(-5.08, -.06, 0, .185, .03, 1.8, tuple(v * .9 for v in wood), .006, tilt=(0, .38, 0))
    # the back of the building
    [box(0, D - .005, .30 + i * .30, W + 4, .012, .018, (.56, .30, .24), 0) for i in range(22)]; box(0, D - .04, 0, W + 4, .1, .34, (.62, .58, .54), .01)
    for x, z, lit in ((-5.4, 1.0, 0), (-2.9, 1.0, 1), (4.9, 1.0, 0), (-5.4, 4.2, 1), (-2.9, 4.2, 0), (.6, 4.2, 1), (4.9, 4.2, 0)):
        box(x, D - .03, z, 1.15, .05, 1.55, (.98, .78, .46) if lit else (.34, .44, .56), 0, emit=.9 if lit else 0, rough=.08); [box(x + q, D - .06, z, .07, .06, 1.55, CREAM, .008) for q in (-.58, 0, .58)]; [box(x, D - .06, z + q, 1.22, .06, .07, CREAM, .008) for q in (0, .75, 1.52)]; box(x, D - .12, z - .10, 1.40, .24, .10, (.72, .66, .60), .012); [box(x + (i - 2.5) * .10, D - .07, z + .86, .085, .02, .64, (.95, .92, .84), .01) for i in (0, 1, 4, 5)]
        if z > 2: box(x, D - .20, z - .02, 1.1, .20, .18, (.55, .30, .24), .02); [ball(x + (i - 3) * .16, D - .20, z + .22 + .03 * (i % 2), .09, R.choice([(.92, .36, .40), (.98, .72, .30), (.38, .56, .28)]), n=8) for i in range(7)]
    door(1.7, D - .06, .95, 2.1, (.28, .46, .44)); doorway(1.7, D - .06, .95, 2.1, CREAM); wall(1.7, D - .55, 0, 1.6, .9, .16, (.66, .62, .58), .015); box(1.7, D - .55, 2.45, 1.9, 1.0, .05, (.80, .32, .28), .02, tilt=(-.22, 0, 0)); [box(1.7 + (i - 2.5) * .32, D - .56, 2.475, .16, 1.0, .05, CREAM, .02, tilt=(-.22, 0, 0)) for i in range(0, 6)]; cyl(7.0, D - .12, 0, .06, H, (.52, .50, .50), n=12); words("14", 2.45, D - .03, 1.9, .20, CREAM)
    # washing on the line: the only thing out here to hide behind
    for x in (-4.6, 2.2): hard(x, 6.4, 0, .16, .16, 2.3); cyl(x, 6.4, 0, .05, 2.3, (.80, .80, .78), n=12); box(x, 6.4, 2.16, .05, .8, .05, (.80, .80, .78), .01)
    [cyl(-1.2, 6.4 + q, 2.19, .006, 6.8, (.9, .9, .88), tilt=(0, math.pi / 2, 0), n=6) for q in (-.36, .36)]
    for i, (x, w, h, c, q) in enumerate(((-3.7, 1.35, 1.50, (.96, .94, .90), -.36), (-2.1, 1.20, 1.45, (.62, .76, .86), -.36), (-.45, 1.35, 1.52, (.94, .72, .50), .36), (1.2, 1.1, 1.38, (.84, .60, .70), -.36))):
        with part(f"sheet{i}", (x, 6.4 + q, 2.19)):
            u, v_ = np.meshgrid(np.linspace(-.5, .5, 25), np.linspace(0, 1, 15)); off = .035 * np.sin(u * 17 + i) * (.3 + .7 * v_) + .02 * np.sin(u * 31 + 2 * i) * v_
            for s in (1, -1): p = np.stack([x + u * w, 6.4 + q + off + s * .006, 2.19 - v_ * h], -1); n = np.cross(np.gradient(p, axis=1), np.gradient(p, axis=0)); n *= s / np.linalg.norm(n, axis=-1, keepdims=True); n *= -np.sign(n[0, 0, 1]) * s * np.sign(s); k = np.arange(25 * 15).reshape(15, 25); a, b, c_, d = k[:-1, :-1].ravel(), k[:-1, 1:].ravel(), k[1:, 1:].ravel(), k[1:, :-1].ravel(); f = np.r_[np.c_[a, b, c_], np.c_[a, c_, d]]; n = n * (1 if (n[:, :, 1].mean() < 0) == (s < 0) else -1); add(p.reshape(-1, 3), n.reshape(-1, 3), f if s < 0 else f[:, ::-1], tuple(v * (1 if s > 0 else .94) for v in c), rough=.95)
            [box(x + t * w * .42, 6.4 + q, 2.15, .02, .03, .09, (.85, .62, .35), .004) for t in (-1, 0, 1)]
        hard(x, 6.4 + q, .5, w, .08, 1.7)
    # the tree, the dog's house, the pool, the tomatoes he measures every morning
    hard(-5.6, 9.6, 0, .55, .55, 4); cyl(-5.6, 9.6, 0, .30, 2.9, (.44, .30, .22), .19, n=16); [cyl(-5.6 + a * .45, 9.6 + b * .4, 2.6, .10, 1.5, (.44, .30, .22), .05, tilt=(-b * .6, a * .6, 0), n=10) for a, b in ((1, .3), (-1, .2), (.1, -1))]
    [ball(-5.6 + math.sin(i * 2.4) * (.35 + .085 * i), 9.6 + math.cos(i * 2.4) * (.30 + .075 * i), 4.0 + .9 * math.sin(i * 1.7) - .018 * i, R.uniform(.62, .95), (.30 * R.uniform(.8, 1.2), .52 * R.uniform(.85, 1.15), .20), .8, n=10, rough=.9) for i in range(24)]; cyl(-4.4, 9.2, .38, .24, .06, (.20, .18, .20), .24, n=22); [cyl(-4.4 + s * .16, 9.2, .42, .008, 3.0, (.75, .62, .42), n=6) for s in (-1, 1)]
    hard(-1.6, 10.6, 0, 1.1, 1.1, 1.0); box(-1.6, 10.6, 0, 1.0, 1.0, .75, (.82, .34, .28), .02); [box(-1.6 + s * .30, 10.6, .84, .80, 1.2, .06, (.30, .32, .42), .015, tilt=(0, s * .72, 0)) for s in (-1, 1)]; box(-1.6, 10.08, .02, .42, .06, .52, (.10, .07, .08), .02); box(-1.6, 10.6, .7, .62, .98, .22, (.82, .34, .28), .01); words("BISCUIT", -1.6, 10.085, .64, .13, CREAM)
    with part("dog", (-1.6, 9.45, 0)):
        c, e = (.86, .60, .34), (.40, .25, .16); ball(-1.75, 9.45, .17, .20, c, .80); ball(-1.42, 9.45, .16, .185, c, .82); [ball(-1.35 + a * .22, 9.45 + b * .20, .06, .075, c, .75, n=10) for a in (-1.6, .9) for b in (-1, 1)]; ball(-1.10, 9.40, .17, .135, c, .92); ball(-.98, 9.37, .12, .075, CREAM, .75, n=10); ball(-.915, 9.36, .135, .024, (.12, .09, .1), n=8); [ball(-1.14, 9.40 + s * .12, .19, .065, e, 1.3, n=10) for s in (-1, 1)]; [box(-1.0, 9.38 + s * .065, .205, .035, .03, .008, (.18, .10, .08), .002) for s in (-1, 1)]; cyl(-2.02, 9.52, .10, .025, .26, e, .012, tilt=(0, -1.25, .4), n=10); ring(-1.21, 9.42, .15, .115, .016, (.85, .25, .25), (0, math.pi / 2, 0)); ball(-1.17, 9.30, .06, .022, GOLD, metal=.8)
    hard(5.0, 4.0, 0, 1.7, 1.7, .32); cyl(5.0, 4.0, 0, .95, .30, (.34, .66, .86), 1.0, n=36, rough=.2); cyl(5.0, 4.0, .22, .92, .02, (.50, .82, .92), n=36, rough=.04); [ball(5.0 + math.sin(i * 1.05) * .985, 4.0 + math.cos(i * 1.05) * .985, .16, .06, [(.98, .80, .3), (.95, .45, .45)][i % 2], n=8) for i in range(6)]; ball(4.7, 4.2, .28, .075, (1, .84, .25), .9); ball(4.7, 4.14, .37, .045, (1, .84, .25))
    hard(6.2, 8.6, 0, 1.8, 3.2, .5); box(6.2, 8.6, 0, 1.8, 3.2, .16, wood, .015); box(6.2, 8.6, .10, 1.66, 3.06, .08, (.30, .19, .13), .01)
    for i in range(8): x, y = 5.8 + (i % 2) * .8, 7.45 + (i // 2) * .75; cyl(x, y, .15, .014, 1.25, (.78, .62, .40), n=8); [ball(x + R.uniform(-.13, .13), y + R.uniform(-.13, .13), .35 + k * .13, R.uniform(.09, .14), (.28, .50, .22), .8, n=8, rough=.9) for k in range(7)]; [ball(x + R.uniform(-.18, .18), y + R.uniform(-.18, .18), .4 + k * .2, .048, (.92, .24, .16), n=10, rough=.2) for k in range(4)]
    words("DO NOT\nTOUCH", 5.15, 7.05, .62, .13, (.25, .12, .12), 0, deep=.004); box(5.15, 7.07, .42, .62, .03, .40, CREAM, .008); box(5.15, 7.08, 0, .05, .04, .5, wood, .006)
    for x, y, c in ((3.0, 5.35, (.85, .28, .25)), (-.6, 3.2, (.25, .45, .72)), (4.45, 9.9, (.40, .60, .30))): hard(x, y, 0, .28, .28, .6); lathe([(0, 0), (.13, .01), (.14, .12), (.10, .26), (.05, .30)], 16, c, (x, y, 0)); ball(x, y, .34, .085, skin); lathe([(0, .62), (.02, .56), (.095, .39), (0, .38)], 16, tuple(v * 1.05 for v in (.88, .30, .26)), (x, y, 0)); ball(x, y - .06, .29, .075, (.97, .96, .94), 1.1, n=10)
    hard(-6.6, 3.4, 0, .75, .75, 1.0); cyl(-6.6, 3.4, 0, .34, .92, (.62, .64, .66), .37, n=24, metal=.6, rough=.35); cyl(-6.6, 3.4, .92, .39, .06, (.70, .72, .74), .30, n=24, metal=.6, rough=.35); hard(-6.6, 2.4, 0, .7, .7, .9); cyl(-6.6, 2.4, 0, .32, .80, (.62, .64, .66), .35, n=24, metal=.6, rough=.35); [ball(-6.6 + R.uniform(-.2, .2), 2.4 + R.uniform(-.2, .2), .84, .15, (.16, .15, .18), .8, n=8) for _ in range(5)]
    hard(4.7, 11.7, 0, .8, .6, .9); [cyl(4.7 + math.sin(a) * .26, 11.7 + math.cos(a) * .26, 0, .015, .62, (.16, .15, .17), n=8) for a in (0, 2.1, 4.2)]; ball(4.7, 11.7, .74, .33, (.80, .26, .22), .75, n=22, metal=.3, rough=.2); box(4.7, 11.36, .92, .24, .03, .02, wood, .008)
    [cyl(x, y, -.008, .24, .02, tuple(v * R.uniform(.9, 1.1) for v in (.72, .68, .62)), n=14) for x, y in ((1.7, 11.6), (1.55, 10.8), (1.25, 10.0), (.80, 9.2), (.25, 8.5), (-.3, 7.8))]
    # Mr. Abernathy, at rest: the chair, the radio, the lemonade
    hard(3.0, 10.7, 0, .75, 2.0, .42); [cyl(3.0 + s * .36, 10.7, .30, .016, 1.95, STEEL, tilt=(math.pi / 2, 0, 0), n=10, metal=.8) for s in (-1, 1)]; [box(3.0, 9.85 + i * .20, .30, .70, .13, .02, [(.95, .92, .85), (.32, .60, .55)][i % 2], .004) for i in range(10)]; [cyl(3.0 + s * .36, y, 0, .014, .31, STEEL, n=8, metal=.8) for s in (-1, 1) for y in (9.9, 11.5)]; box(3.0, 11.58, .30, .60, .34, .14, (.90, .72, .40), .06)
    hard(3.9, 10.9, 0, .4, .4, .5); box(3.9, 10.9, .40, .46, .42, .04, wood, .01); [box(3.9 + a * .18, 10.9 + b * .16, 0, .04, .04, .40, wood, .005) for a in (-1, 1) for b in (-1, 1)]; box(3.84, 10.98, .44, .26, .10, .16, (.85, .45, .30), .025); cyl(3.78, 10.925, .50, .04, .02, (.25, .2, .2), tilt=(math.pi / 2, 0, 0), n=16); cyl(3.94, 10.94, .60, .004, .34, STEEL, tilt=(0, .4, 0), n=6, metal=.8); cyl(4.0, 10.78, .44, .035, .11, (.98, .90, .50), .04, n=14, rough=.06)
    with part("ball", (2.35, 10.25, 0)): ball(2.35, 10.25, .125, .125, (.93, .45, .18), n=24, rough=.5); [ring(2.35, 10.25, .125, .1245, .0035, (.18, .10, .08), t, n=36) for t in ((0, 0, 0), (math.pi / 2, 0, 0), (0, math.pi / 2, 0))]
    with part("squeak", (.9, 7.55, 0)): [ball(.9 + a, 7.55, .05, .055, (.95, .35, .55), n=10) for a in (-.10, .10)]; cyl(.9, 7.55, .03, .035, .20, (.95, .35, .55), tilt=(0, math.pi / 2, 0), n=12) if False else box(.9, 7.55, .025, .20, .05, .05, (.95, .35, .55), .02)
    for q, (cx, cy) in enumerate(((-2.7, 4.6), (.6, 9.9), (3.6, 7.3))): [box(cx + R.gauss(0, .30), cy + R.gauss(0, .26), .004 + .008 * (i % 5), .09, .06, .006, R.choice([(.80, .46, .20), (.70, .34, .18), (.86, .62, .26)]), 0, R.uniform(0, 3), (R.uniform(-.5, .5), R.uniform(-.5, .5), 0)) for i in range(46)]
    # over the fences: the rest of the block, and the sky that went on for ever
    for i in range(34):
        a = i / 34 * math.tau; far = R.uniform(26, 38); w, h = R.uniform(4, 8), R.uniform(5, 12); x, y = math.sin(a) * far, 6 + math.cos(a) * far; k = R.uniform(.75, 1.05)
        if y > D - 1: h += 4
        with part("city"): box(x, y, -1, w, w, h, (.72 * k, .46 * k, .42 * k), 0, -a, emit=.34); [box(x + math.cos(a) * ((j % 4) - 1.5) * w * .2 - math.sin(a) * w * .505, y - math.sin(a) * ((j % 4) - 1.5) * w * .2 - math.cos(a) * w * .505, 1 + (j // 4) * 1.5, w * .10, .05, .8, (1, .80, .50), 0, -a, emit=.75) for j in range(4 * int(h / 1.6)) if R.random() < .4]
        if i % 11 == 3: cyl(x, y, h - 1, .1, 1.6, (.45, .30, .28), n=6); cyl(x, y, h + .4, 1.1, 1.8, (.52, .33, .30), n=14); cyl(x, y, h + 2.2, 1.25, .7, (.45, .28, .28), .05, n=14)
    rows_ = [(-.12, (1.0, .62, .36)), (.02, (1.0, .66, .38)), (.12, (1.0, .64, .44)), (.28, (.95, .58, .54)), (.50, (.70, .52, .66)), (.80, (.46, .46, .72)), (1.2, (.34, .40, .70)), (1.57, (.30, .37, .68))]
    for (e0, c0), (e1, c1) in zip(rows_, rows_[1:]):
        for i in range(32):
            a0, a1 = i / 32 * math.tau, (i + 1) / 32 * math.tau; q = np.array([(math.sin(a) * math.cos(e) * 60, 6 + math.cos(a) * math.cos(e) * 60, math.sin(e) * 60) for a, e in ((a0, e0), (a1, e0), (a1, e1), (a0, e1))]); n = -(q - [0, 6, 0]) / 60; west = .5 + .5 * math.sin((a0 + a1) / 2 - math.pi)
            with part("sky"):
                g0 = len(geo.get("sky", dict(c=[]))["c"]); add(q, n, [(0, 2, 1), (0, 3, 2)], (1, 1, 1), emit=1.); k = np.array([np.power(np.array(c), 2.2) * (1. + .9 * west * (e < .4)) for c, e in ((c0, e0), (c0, e0), (c1, e1), (c1, e1))]); geo["sky"]["c"][-1][:, :3] = k
    for i in range(16): a = i * 2.4; e = .16 + .05 * (i % 5); d = 52; [ball(math.sin(a) * d * math.cos(e) + R.uniform(-4, 4), 6 + math.cos(a) * d * math.cos(e) + R.uniform(-4, 4), math.sin(e) * d + R.uniform(-.6, .6), R.uniform(1.2, 2.8), (1, .74, .60), .42, n=10, emit=.95) for _ in range(6)] if False else None
    s = bpy.data.lights.new("sun", "SUN"); s.color = (1, .60, .30); s.energy = 9.; s.angle = .02; o = bpy.data.objects.new("sun", s); o.rotation_euler = (math.radians(24), math.radians(-60), 0); bpy.context.scene.collection.objects.link(o); lamps.append([-26., 2., 17., 1, .62, .32, 5200.])
    marks.update(deep=D, wide=W, door=[-5.4, .6], back=[1.7, D - 1.2], start=[-5.4, 1.5], bed=[3.0, 10.75, .36], wake=[2.1, 10.9], rounds=[[1.0, 9.2], [-1.0, 7.7], [.2, 4.6], [3.9, 6.6], [1.9, 9.6]], ball=[2.35, 10.25], noisy=[["duck", .9, 7.55, .34], ["leaves", -2.7, 4.6, .62], ["leaves", .6, 9.9, .62], ["leaves", 3.6, 7.3, .62], ["cat", -1.4, 9.2, 1.0]], middle=[0])


# ------------------------------------------------------------------ places to be when there is nothing to steal

NEON = [(1, .22, .62), (.20, .90, 1), (.62, .34, 1), (1, .74, .22), (.30, 1, .58)]


def front(dx, c, frame, blobs, wide=1.1):
    """The street side: glass either way, and the door."""
    W, D, H = ROOM; wall(0, -.1, 0, W + .4, .2, .6, c); wall(0, -.1, 2.6, W + .4, .2, H - 2.6, c); half = wide / 2 + .05
    for a, b in ((-W / 2, dx - half), (dx + half, W / 2)):
        m, w = (a + b) / 2, b - a; hard(m, -.1, .55, w, .2, 2.1); box(m, -.16, .6, w, .03, 2.0, (.26, .20, .48), 0, emit=.5, rough=.05); k = max(2, round(w / 1.3))
        [ball(m + R.uniform(-w / 2, w / 2) * .9, -.145, R.uniform(.9, 2.3), R.uniform(.05, .13), R.choice(blobs), .2, emit=.9) for _ in range(int(w * 3))]; [box(a + w * i / k, -.1, .6, .06, .14, 2.0, frame, .006) for i in range(k + 1)]
    doorway(dx, -.05, wide, 2.5, frame); door(dx, -.1, wide, 2.35, frame, glass=True); box(dx, .85, .002, 1.4, .8, .012, (.14, .13, .17), .004)


def register(x, y, z, c=(.88, .86, .80)):
    """Whoever works it stands at the back, and the drawer comes out to one side."""
    box(x, y, z, .44, .46, .13, c, .02); box(x + .06, y, z + .13, .30, .42, .14, c, .03); box(x + .12, y, z + .26, .05, .36, .22, (.20, .22, .27), .012); box(x + .085, y, z + .28, .02, .30, .16, (.35, .95, .80), 0, emit=1.6)
    with part("till", (x - .07, y, z)): box(x - .21, y, z + .01, .36, .42, .02, (.35, .36, .4), 0); box(x - .40, y, z + .005, .03, .44, .10, (.80, .78, .72), .008); [box(x - .22, y - .15 + i * .10, z + .03, .26, .085, .035, [(.42, .68, .42), (.48, .72, .46), (.95, .76, .28), (.42, .66, .50)][i], .004) for i in range(4)]


def cab(x, y, turn, c, c2, line):
    """An arcade machine, its face to -y before it is turned."""
    s, k = math.sin(turn), math.cos(turn); p = lambda a, b: (x + a * k - b * s, y + a * s + b * k); q = lambda a, b, z, w, d, h, col, bevel=.01, tip=0., **o: box(*p(a, b), z, w, d, h, col, bevel, turn, (tip, 0, 0) if not turn else (0, 0, 0), **o)
    hard(x, y, 0, *((.74, .84) if abs(k) > .7 else (.84, .74)), 1.9); dark = tuple(v * .35 for v in c)
    q(0, .10, 0, .70, .62, 1.0, c, .015); q(0, -.02, .0, .72, .78, .10, (.08, .07, .1), .01); q(0, .24, 1.0, .70, .34, .90, c, .015); [q(o * .36, .06, .08, .03, .74, 1.02, c2, .01) for o in (-1, 1)]; [q(o * .36, .18, 1.08, .03, .50, .84, c2, .01) for o in (-1, 1)]
    q(0, -.16, .98, .70, .34, .06, dark, .015); ball(*p(-.17, -.17), 1.13, .032, (1, .2, .25), rough=.2); cyl(*p(-.17, -.17), 1.03, .009, .09, STEEL, n=8, metal=.8); [cyl(*p(.02 + (i % 3) * .085, -.21 + (i // 3) * .085), 1.035, .026, .02, NEON[i % 5], n=12, emit=.5) for i in range(6)]
    q(0, .055, 1.10, .60, .02, .50, (.05, .04, .10), 0, emit=.4); q(0, .035, 1.64, .70, .26, .24, (.10, .08, .14), .01); q(0, -.10, 1.66, .64, .02, .20, c2, 0, emit=1.5); words(line, *p(0, -.115), 1.76, min(.13, 1.05 / len(line)), (1, 1, .95), turn, "Bungee", 2.2, .004)
    pic = R.choice([(0, 1, 2), (1, 3, 0), (4, 0, 3), (2, 1, 3)])                          # something is always about to be game over
    [q(-.27 + i * .06, .040, 1.12 + R.randint(0, 7) * .055, .05, .01, .045, NEON[pic[i % 3]], 0, emit=1.6) for i in range(10)]; q(0, .040, 1.12, .56, .01, .02, NEON[pic[1]], 0, emit=1.6); q(0, .038, 1.53, .30, .01, .03, (1, 1, 1), 0, emit=1.4)
    q(0, -.225, .30, .30, .02, .34, (.13, .12, .16), .008); [q(o * .06, -.24, .50, .05, .01, .07, (1, .55, .15), 0, emit=1.8) for o in (-1, 1)]; light(*p(0, -.42), 1.35, NEON[pic[0]], 14, .4, .6)


def arcade():
    W, D, H = ROOM[:] = 10.6, 9.6, 3.3; x0, x1 = -W / 2, W / 2; c1, c2, frame = (.42, .30, .62), (.26, .18, .44), (.34, .20, .48)
    tiles(x0, x1, 0, D, .8, (.30, .19, .46), (.24, .14, .40), .55, .002)
    for i in range(130): x, y, a = R.uniform(x0 + .2, x1 - .2), R.uniform(.2, D - .2), R.uniform(0, 3); [box, lambda x, y, z, a_, b, h, c, bevel, turn, **k: ring(x, y, z + .002, .07, .012, c, **k)][i % 3 == 0](x, y, .002, R.uniform(.10, .26), .03, .003, NEON[i % 5], 0, a, emit=.42)      # that carpet
    box(0, D / 2, H, W + .4, D + .4, .1, (.22, .19, .30), 0); [box(0, y, H - .16, W, .10, .16, (.30, .26, .40), .01) for y in (2.4, 4.8, 7.2)]
    wall(0, D + .1, 0, W + .4, .2, H, c1); wall(x1 + .1, D / 2, 0, .2, D, H, c1); wall(x0 - .1, D / 2, 0, .2, D, H, c1); front(0, c2, frame, [(1, .4, .7), (.4, .8, 1), (.8, .5, 1)], 1.2)
    [box(*q, 0) for q in ((0, D - .02, 0, W, .05, .9, c2), (x1 - .02, D / 2, 0, .05, D, .9, c2), (x0 + .02, D / 2, 0, .05, D, .9, c2))]; [box(*q, NEON[i], 0, emit=3.) for i, q in enumerate(((0, D - .05, 2.86, W - .2, .02, .03), (x1 - .05, D / 2, 2.86, .02, D - .3, .03), (x0 + .05, D / 2, 2.86, .02, D - .3, .03)))]
    names = ["NIGHT SHIFT", "MOON DINER", "PIGEON PANIC", "KNUCKLES", "STAR TAXI", "GUMBALL", "BIG FISH", "RAT RACE", "LAVA CAT", "MOP HERO", "ZIP!", "OLD KING"]; cols = [(.62, .16, .30), (.14, .36, .56), (.45, .18, .58), (.72, .46, .14), (.12, .46, .40), (.24, .22, .52)]
    [cab(x0 + .50, 1.75 + i * .92, math.pi / 2, cols[i % 6], tuple(v * 1.5 for v in cols[(i + 2) % 6]), names[i]) for i in range(5)]; [cab(x1 - .50, 1.75 + i * .92, -math.pi / 2, cols[(i + 3) % 6], tuple(v * 1.5 for v in cols[(i + 1) % 6]), names[5 + i]) for i in range(5)]
    # the big one, on its own little stage
    wall(0, 5.35, 0, 1.9, 1.9, .10, (.10, .08, .14), .01); box(0, 5.35, .035, 1.94, 1.94, .03, NEON[0], 0, emit=1.8); cab(0, 5.45, 0, (.12, .10, .16), (.95, .72, .20), "GETAWAY"); [box(q * .62, 5.55, .10, .08, .08, 2.1, (.12, .10, .16), .01) for q in (-1, 1)]; [ball(q * .62, 5.55, 2.28, .10, NEON[0], emit=3.) for q in (-1, 1)]
    box(0, 5.55, 2.08, 1.36, .10, .36, (.10, .08, .14), .02); words("BEAT  LEX", 0, 5.49, 2.26, .19, (1, .80, .30), 0, "Bungee", 3.); light(0, 4.6, 2.6, (1, .55, .75), 24, .6)
    # the claw
    X, Y = 2.75, 7.9; hard(X, Y, 0, 1.2, 1.1, 2.3); box(X, Y, 0, 1.2, 1.1, .82, (.86, .22, .34), .03); box(X, Y, .82, 1.1, 1.0, .03, (.95, .85, .60), 0, emit=.35); [box(X + a * .565, Y + b * .515, .82, .06, .06, 1.12, (.95, .82, .35), .01) for a in (-1, 1) for b in (-1, 1)]; box(X, Y, 1.94, 1.2, 1.1, .36, (.86, .22, .34), .03)
    words("CLAW", X, Y - .57, 2.12, .22, (1, 1, .9), 0, "Bungee", 2.6); [ball(X + R.uniform(-.42, .42), Y + R.uniform(-.38, .38), .93 + R.uniform(0, .16), R.uniform(.08, .12), BRIGHT[i % 8], n=10) for i in range(34)]; box(X, Y + .46, .85, 1.06, .02, 1.08, (.98, .70, .82), 0, emit=.45); light(X, Y - .1, 1.85, (1, .92, .86), 16, .6)
    with part("claw", (X, Y - .1, 1.92)): cyl(X, Y - .1, 1.62, .012, .30, STEEL, n=8, metal=.8); cyl(X, Y - .1, 1.56, .06, .07, STEEL, n=14, metal=.8); [cyl(X + math.sin(a) * .06, Y - .1 + math.cos(a) * .06, 1.40, .012, .17, STEEL, tilt=(-.45 * math.cos(a), .45 * math.sin(a), 0), n=8, metal=.8) for a in (0, 2.1, 4.2)]
    [box(X, Y - .52, .86, 1.04, .015, 1.06, (.75, .95, .95), 0, clear=.88, rough=.02), [box(X + a * .56, Y, .86, .015, .92, 1.06, (.75, .95, .95), 0, clear=.88, rough=.02) for a in (-1, 1)]]; box(X, Y - .66, .72, .9, .22, .08, (.12, .10, .15), .01); ball(X - .2, Y - .66, .88, .035, (1, .2, .25)); cyl(X + .2, Y - .66, .80, .04, .03, (.3, 1, .5), emit=1.2)
    # air hockey nobody has the puck for
    hard(2.55, 5.2, 0, 1.0, 1.9, .82); box(2.55, 5.2, .16, 1.0, 1.9, .60, (.13, .30, .58), .05); [box(2.55 + a * .38, 5.2 + b * .80, 0, .12, .12, .2, (.1, .1, .13), .01) for a in (-1, 1) for b in (-1, 1)]; box(2.55, 5.2, .76, .88, 1.78, .02, (.80, .94, 1), 0, emit=.85); box(2.55, 5.2, .782, .88, .02, .003, (1, .25, .4), 0, emit=1.4); ring(2.55, 5.2, .784, .17, .008, (1, .25, .4), emit=1.4)
    [box(2.55 + a * .47, 5.2, .76, .06, 1.9, .07, (.95, .95, .98), .015) for a in (-1, 1)]; [box(2.55, 5.2 + b * .92, .76, 1.0, .06, .07, (.95, .95, .98), .015) for b in (-1, 1)]; [cyl(2.55 + a, 5.2 + b, .782, .05, .03, c, n=16) for a, b, c in ((.2, -.6, (1, .3, .3)), (-.15, .55, (.3, .9, .5)))]; light(2.55, 5.2, 2.2, (.65, .82, 1), 20, 1.)
    # prizes, and the person who guards them
    hard(-2.45, 7.35, 0, 3.5, .7, 1.04); box(-2.45, 7.35, 0, 3.4, .60, .96, (.28, .14, .40), .02); [box(-3.95 + i * .60, 7.04, .12, .46, .02, .70, cols[i % 6], .01) for i in range(6)]; box(-2.45, 7.35, .96, 3.5, .74, .08, (.92, .88, .96), .015, rough=.1); box(-2.45, 6.975, .90, 3.4, .015, .04, NEON[1], 0, emit=2.4); register(-3.55, 7.35, 1.04)
    for z in (1.05, 1.52, 1.99):
        box(-2.45, D - .18, z - .04, 3.3, .32, .04, (.32, .20, .46), .005); x = -3.95
        while x < -.95: g = R.uniform(.09, .14); c = R.choice(BRIGHT); ball(x, D - .20, z + g * .9, g, c, 1, n=12); ball(x, D - .24, z + g * 2.2, g * .72, c, n=12); [ball(x + q * g * .55, D - .22, z + g * 2.85, g * .26, c, n=8) for q in (-1, 1)]; [ball(x + q * g * .28, D - .24 - g * .66, z + g * 2.3, g * .10, (.05, .05, .07), n=6) for q in (-1, 1)]; x += g * 2.4 + .05
    words("PRIZES", -2.45, D - .06, 2.62, .34, (1, .80, .30), 0, "Bungee", 3.); light(-2.45, 8.2, 2.7, (1, .82, .60), 40, 1.2)
    [(ring(q, D - .08, 2.35, .30, .025, NEON[i], (math.pi / 2, 0, 0), emit=3.5), light(q, D - .4, 2.35, NEON[i], 8, .4)) for i, q in enumerate((.6, 1.5))]
    box(4.55, 7.3, 0, .62, .70, 1.75, (.18, .42, .40), .03); hard(4.55, 7.3, 0, .7, .75, 1.75); box(4.22, 7.3, .95, .02, .52, .55, (.95, .95, .80), 0, emit=.8); words("CHANGE", 4.215, 7.3, 1.62, .11, (1, .85, .4), -math.pi / 2, "Bungee", 2.2)
    [light(x, y, H - .3, c, 120, 1.6) for x, y, c in ((-2.4, 2.2, (.86, .58, 1)), (2.4, 2.2, (.58, .74, 1)), (-2.2, 4.9, (1, .56, .78)), (1.0, 7.4, (.72, .62, 1)))]; [light(q * (W / 2 - .25), D / 2, 2.8, NEON[i], 60, 3.) for i, q in ((1, 1), (2, -1))]
    door(x0 + .02, 8.75, .95, 2.15, (.34, .24, .46), "y", sign="EXIT"); poster(1.05, D - .02, 1.1, .62, .85, (.95, .35, .50), (1, 1, .9), "NO\nREFUNDS")
    take("Prize Duck", 70, .8, -1.35, 7.35, 1.04, lambda x, y, z: (ball(x, y, z + .11, .12, (1, .84, .24), .9), ball(x, y - .03, z + .26, .085, (1, .84, .24)), box(x, y - .13, z + .24, .07, .07, .025, (1, .5, .15), .008), [ball(x + q * .035, y - .10, z + .29, .012, (.05, .05, .07), n=6) for q in (-1, 1)]))
    take("Roll of Tokens", 40, .5, -2.4, 7.35, 1.04, lambda x, y, z: [cyl(x + (i % 3) * .07 - .07, y + (i // 3) * .08, z, .03, .04 + .03 * (i % 4), GOLD, n=16, metal=.9, rough=.15) for i in range(6)])
    marks.update(deep=D, wide=W, door=[0, .75], clerk=[-2.5, 8.2], ask=[-2.5, 6.4], till=[-3.55, 7.35, 1.05], back=[x0 + .75, 8.75], boss=[1.3, 8.4], office=[x0, 7.7, 4.6, D - 7.7], behind=[x0, 7.6, 4.5, D - 7.6], browse=[[-3.9, 2.7], [3.9, 2.7], [-3.9, 5.4], [1.5, 5.2], [-1.6, 5.9], [1.6, 7.6]], play=[0, 4.75], claw=[2.75, 7.0], change=[4.0, 7.3])


def washer(x, y, z, c, lit, turn=0.):
    """One round window, always going."""
    s, k = math.sin(turn), math.cos(turn); p = lambda a, b: (x + a * k - b * s, y + a * s + b * k); q = lambda a, b, zz, w, d, h, col, bevel=.01, **o: box(*p(a, b), zz, w, d, h, col, bevel, turn, **o); t = (math.pi / 2, 0, turn)
    q(0, 0, z, .74, .72, 1.0, (.92, .93, .95), .03, rough=.25); q(0, -.37, z + .80, .68, .02, .13, (.24, .28, .36), .005); [q(-.24 + i * .09, -.385, z + .84, .05, .015, .045, NEON[(i * 3) % 5], 0, emit=.9) for i in range(3)]; q(.18, -.385, z + .835, .20, .012, .06, (.3, 1, .6) if lit else (.9, .3, .2), 0, emit=1.2)
    for r, w, col, m in ((.255, .028, STEEL, .8), (.215, .018, (.16, .18, .22), 0)): ring(*p(0, -.375), z + .42, r, w, col, t, metal=m, rough=.2)
    cyl(*p(0, -.365), z + .42 - .02, .21, .04, (.10, .13, .20), tilt=t, n=24, rough=.05)
    for i in range(7): a = i * 2.4 + x * 3; g = .035 + .017 * i; ball(*p(math.sin(a) * g, -.375), z + .40 + math.cos(a) * g * .8, .062, c[i % 3], n=9) if lit else None


def wash():
    W, D, H = ROOM[:] = 10.2, 8.8, 3.2; x0, x1 = -W / 2, W / 2; c1, dado, frame = (.88, .92, .94), (.30, .50, .70), (.14, .20, .42); mix = lambda: R.sample(BRIGHT, 3)
    tiles(x0, x1, 0, D, .6, (.90, .92, .94), (.52, .68, .82), .14); box(0, D / 2, H, W + .4, D + .4, .1, (.90, .92, .94), 0); [box(0, i * D / 6, H - .012, W, .03, .02, (.72, .76, .8), 0) for i in range(1, 6)]; [box(x0 + i * W / 8, D / 2, H - .012, .03, D, .02, (.72, .76, .8), 0) for i in range(1, 8)]
    wall(0, D + .1, 0, W + .4, .2, H, c1); wall(x1 + .1, D / 2, 0, .2, D, H, c1); wall(x0 - .1, D / 2, 0, .2, D, H, c1); front(0, dado, frame, [(1, .8, .5), (.6, .85, 1), (.9, .6, 1)], 1.2)
    [box(*q, dado, 0) for q in ((0, D - .02, 0, W, .05, 1.15), (x1 - .02, D / 2, 0, .05, D, 1.15), (x0 + .02, D / 2, 0, .05, D, 1.15))]; [box(*q, (.97, .97, .95), .008) for q in ((x1 - .03, D / 2, 1.15, .07, D, .06), (x0 + .03, D / 2, 1.15, .07, D, .06))]
    # dryers stacked two high along the back, washers down the left and back to back in the middle
    hard(.95, D - .40, 0, 6.6, .8, 2.1); [washer(-1.95 + i * .80, D - .40, k * 1.02, mix(), R.random() < .7) for i in range(8) for k in (0, 1)]; box(.95, D - .36, 2.04, 6.6, .74, .16, (.30, .34, .42), .01); words("DRY   25c", .95, D - .75, 2.42, .26, (.40, .85, 1), 0, "Bungee", 2.8)
    hard(x0 + .42, 3.5, 0, .82, 4.0, 1.0); [washer(x0 + .42, 1.9 + i * .80, 0, mix(), R.random() < .6, math.pi / 2) for i in range(5)]; box(x0 + .20, 3.5, 1.0, .36, 4.0, .05, (.80, .84, .88), .01); words("WASH", x0 + .07, 3.5, 2.05, .38, (.40, .85, 1), math.pi / 2, "Bungee", 2.8)
    [(cyl(x0 + .22, 2.0 + i * .52, 1.05, .055, .16, BRIGHT[i], n=14), cyl(x0 + .22, 2.0 + i * .52, 1.21, .03, .05, (.95, .95, .95), n=12)) for i in range(5)]
    # somewhere to fold, somewhere to wait
    wall(-.7, 4.1, .82, 1.1, 2.9, .06, (.94, .90, .82), .015); hard(-.7, 4.1, 0, 1.0, 2.8, .82); box(-.7, 4.1, .06, .9, 2.7, .76, (.74, .58, .40), .015); [box(-1.16 + a * .92, 3.0 + i * .74, .16, .02, .62, .54, (.82, .66, .47), .01) for i in range(4) for a in (0, 1)]
    for i in range(9): x, y = -.95 + (i % 2) * .48, 2.95 + (i // 2) * .56; c = BRIGHT[i % 8]; [box(x + R.uniform(-.01, .01), y, .88 + k * .045, .30, .26, .04, tuple(min(1, v * R.uniform(.8, 1.2)) for v in (c if k % 2 else (.95, .94, .92))), .012) for k in range(R.randint(1, 4))]
    for i in range(6):
        y = 1.6 + i * .62 + (.35 if i > 2 else 0); hard(x1 - .42, y, 0, .5, .56, .5); box(x1 - .46, y, .42, .46, .50, .05, (.80, .24, .24), .03); box(x1 - .20, y, .50, .06, .50, .46, (.80, .24, .24), .03, tilt=(0, .12, 0)); [cyl(x1 - .46 + a * .18, y + b * .18, 0, .014, .42, STEEL, n=8, metal=.8) for a in (-1, 1) for b in (-1, 1)]
    for x, y, s in ((1.55, 6.2, 1), (-2.4, 6.3, .9), (2.7, 1.0, 1)):
        hard(x, y, 0, .6, .6, .7); lathe([(0, 0), (.22 * s, 0), (.30 * s, .46 * s), (.32 * s, .46 * s), (.32 * s, .50 * s), (.27 * s, .50 * s), (.20 * s, .06), (0, .06)], 22, (.82, .52, .30), (x, y, 0)); [ball(x + math.sin(k * 2.4) * .13 * s, y + math.cos(k * 2.4) * .13 * s, .46 * s + .02 * (k % 3), .11 * s, BRIGHT[(k + int(x * 3)) % 8], .7, n=10, rough=.9) for k in range(7)]
    # Pearl's corner: she has seen everything come out in the wash
    hard(3.55, 6.35, 0, 2.9, .7, 1.04); box(3.55, 6.35, 0, 2.86, .60, .96, (.32, .44, .64), .02); box(3.55, 6.35, .96, 3.0, .74, .08, (.95, .92, .86), .015, rough=.1); register(2.75, 6.35, 1.04)
    cyl(4.55, 6.35, 1.04, .13, .02, (.9, .9, .92), n=20); [ball(4.55 + math.sin(a) * .06, 6.35 + math.cos(a) * .06, 1.09, .035, BRIGHT[i], n=10) for i, a in enumerate((0, 2, 4))]; box(3.7, 6.30, 1.04, .34, .24, .02, (.98, .97, .92), .004); words("LOST\n&\nFOUND", 4.0, 6.03, .52, .15, (.95, .92, .80), 0, "Bungee", 0, .006)
    [box(x1 - .20, 7.4, 1.35 + .42 * i, .34, 1.4, .03, (.80, .84, .88), .004) for i in range(3)]; [box(x1 - .22, 6.85 + (i % 5) * .27, 1.38 + .42 * (i // 5), .26, .20, R.uniform(.12, .28), BRIGHT[(i * 3) % 8], .03) for i in range(15)]
    # snacks, soap, and a television nobody chose
    hard(-4.45, .62, 0, .95, .8, 1.9); box(-4.45, .62, 0, .92, .76, 1.86, (.20, .66, .72), .03); box(-4.45, 1.005, .62, .60, .02, 1.05, (.90, .97, 1), 0, emit=.55); [box(-4.65 + (i % 4) * .13, 1.02, .68 + (i // 4) * .25, .09, .02, .17, BRIGHT[i % 8], .004) for i in range(16)]; words("SNAX", -4.45, 1.01, 1.76, .14, (1, 1, .8), math.pi, "Bungee", 2.2)
    box(x1 - .32, 3.6, 2.35, .30, .86, .56, (.12, .12, .15), .03, tilt=(0, 0, 0)); box(x1 - .48, 3.6, 2.40, .02, .74, .44, (.45, .70, 1), 0, emit=1.3); [box(x1 - .495, 3.35 + i * .12, 2.44 + .05 * (i % 3), .01, .09, .14, NEON[i % 5], 0, emit=1.4) for i in range(5)]
    poster(-3.2, D - .02, 1.35, .70, .85, (.98, .80, .30), (.55, .15, .15), "CHECK\nYOUR\nPOCKETS"); poster(x1 - .02, 5.35, 1.35, .60, .75, (.95, .55, .62), (1, 1, .95), "NO\nDYEING", -math.pi / 2)
    [lamp_panel(x, y, H, 1.5, .34, (.93, .97, 1), 60) for x, y in ((-2.9, 2.2), (1.2, 2.2), (-2.9, 5.6), (1.2, 5.4), (3.6, 4.0))]; light(3.6, 7.2, 2.7, (1, .86, .66), 34, .6); ball(3.6, 7.2, H - .07, .16, (1, .92, .75), .4, emit=2.5)
    door(x0 + .02, 7.0, .95, 2.15, (.40, .50, .60), "y", sign="EXIT")
    take("Lost Cufflinks", 85, .7, 4.86, 6.22, 1.05, lambda x, y, z: [(cyl(x + q * .05, y, z, .022, .02, GOLD, n=14, metal=.9, rough=.15), gem(x + q * .05, y, z + .015, .012, (.2, .5, 1))) for q in (-1, 1)])
    take("Somebody's Fur", 140, 1.2, -.95, 5.2, .88, lambda x, y, z: [ball(x + R.uniform(-.16, .16), y + R.uniform(-.12, .12), z + .05 + R.uniform(0, .06), .10, (.55 + .1 * (i % 2), .38, .26), .6, n=9, rough=.95) for i in range(12)])
    marks.update(deep=D, wide=W, door=[0, .75], clerk=[3.6, 7.2], ask=[3.0, 5.5], till=[2.75, 6.35, 1.05], back=[x0 + .75, 7.0], boss=[-2.9, 7.4], office=[2.1, 6.7, 3.0, 2.1], behind=[2.1, 6.6, 3.0, 2.2], browse=[[-3.6, 2.6], [-3.6, 4.6], [.5, 7.2], [.4, 3.2], [3.7, 2.7], [-1.9, 6.0]], washer=[x0 + 1.0, 3.5], dryers=[[-1.55 + i * 1.6, D - .95] for i in range(4)], snacks=[-4.4, 1.35], tv=[3.7, 3.6])


def column(x, y, h, c):
    """Stone, with a gold collar at both ends."""
    B = dict(metal=.8, rough=.2); hard(x, y, 0, .74, .74, h); box(x, y, 0, .80, .80, .22, c, .02, rough=.2); lathe([(.35, .22), (.35, .30), (.31, .34), (.295, h - .62), (.33, h - .56), (.33, h - .48)], 28, c, (x, y, 0), rough=.15); ring(x, y, .33, .315, .022, GOLD, n=28, **B); ring(x, y, h - .58, .315, .026, GOLD, n=28, **B)
    lathe([(.33, h - .48), (.44, h - .30), (.44, h - .26)], 28, GOLD, (x, y, 0), **B); box(x, y, h - .26, .92, .92, .26, c, .02)


def bank():
    """Meridian Trust: marble in front, patience behind the glass, and the reason he came at the very back."""
    W, D, H = ROOM[:] = 15., 14.6, 4.6; x0, x1 = -W / 2, W / 2; y0 = 10.6; c1, wood, stone, green = (.87, .83, .74), (.46, .25, .17), (.92, .89, .82), (.10, .30, .25); B = dict(metal=.8, rough=.2); navy = (.13, .16, .30)
    tiles(x0, x1, 0, D, .95, stone, (.24, .36, .33), .05, .003); box(0, D / 2, H, W + .4, D + .4, .1, (.93, .90, .83), 0)
    [box(0, y, H - .26, W, .30, .26, wood, .02) for y in (2.6, 5.4, 8.2)]; [box(x, 4.1, H - .20, .26, 8.2, .20, wood, .02) for x in (-4.9, 0, 4.9)]
    wall(0, D + .1, 0, W + .4, .2, H, c1); wall(x1 + .1, D / 2, 0, .2, D, H, c1); wall(x0 - .1, D / 2, 0, .2, D, H, c1); front(0, wood, GOLD, [(1, .7, .4), (1, .45, .6), (.5, .8, 1)], 1.6)
    for s in (-1, 1): box(s * (W / 2 - .02), 4.1, 0, .05, 8.2, 1.05, wood, 0); box(s * (W / 2 - .03), 4.1, 1.05, .08, 8.2, .06, GOLD, .008, **B); box(s * (W / 2 - .03), 4.1, 3.55, .08, 8.2, .08, GOLD, .008, **B)
    for x, y in ((-4.9, 2.6), (4.9, 2.6), (-4.9, 5.4), (4.9, 5.4)): column(x, y, H - .02, stone)
    # tall windows on the city side of the room, and the two who started all this between them
    for y in (1.3, 4.0, 6.8):
        box(x1 - .05, y, 1.45, .10, 1.25, 1.9, GOLD, .012, **B); box(x1 - .10, y, 1.52, .03, 1.10, 1.76, (.24, .22, .48), 0, emit=.6, rough=.05); [ball(x1 - .11, y + R.uniform(-.45, .45), R.uniform(1.7, 3.1), R.uniform(.04, .10), R.choice([(1, .7, .4), (1, .45, .6), (.5, .8, 1)]), .2, emit=.9) for _ in range(7)]; box(x1 - .12, y, 1.52, .03, .05, 1.76, GOLD, 0, **B); box(x1 - .12, y, 2.5, .03, 1.1, .05, GOLD, 0, **B)
    for y, c, k in ((1.5, (.20, .28, .42), (.95, .95, .95)), (4.0, (.42, .18, .20), (.30, .20, .15))):
        box(x0 + .05, y, 1.50, .10, 1.1, 1.45, GOLD, .015, **B); box(x0 + .11, y, 1.58, .02, .96, 1.29, (.20, .17, .14), 0); ball(x0 + .13, y, 2.32, .17, (.70, .50, .38), n=16); box(x0 + .12, y, 1.60, .05, .62, .52, c, .02); ball(x0 + .12, y, 2.45, .16, k, .6); box(x0 + .15, y, 1.75, .02, .12, .30, (.95, .93, .88), 0)
    words("FOUNDER", x0 + .07, 1.5, 1.32, .11, GOLD, math.pi / 2, "Bebas", .3); words("ALSO FOUNDER", x0 + .07, 4.0, 1.32, .11, GOLD, math.pi / 2, "Bebas", .3)
    # a carpet, a table to sign things on, and ropes to stand between
    box(0, 3.9, .004, 1.9, 7.2, .012, (.13, .32, .27), .004); [box(s * .90, 3.9, .008, .06, 7.1, .012, GOLD, 0) for s in (-1, 1)]; cyl(0, 2.6, .004, 1.25, .014, (.62, .48, .22), n=48); cyl(0, 2.6, .008, 1.12, .016, green, n=48); words("M", 0, 2.6, .026, 1.3, GOLD, 0, "Bungee", .15, .004, True)
    hard(0, 4.35, 0, 1.9, .75, 1.05); box(0, 4.35, .98, 1.95, .80, .06, (.16, .15, .18), .015, rough=.06); [box(s * .75, 4.35, 0, .16, .60, .98, wood, .02) for s in (-1, 1)]; box(0, 4.35, .1, 1.4, .08, .8, wood, .01)
    for s in (-1, 1): cyl(s * .55, 4.35, 1.04, .09, .02, GOLD, n=20, **B); cyl(s * .55, 4.35, 1.06, .012, .22, GOLD, n=10, **B); box(s * .55, 4.35, 1.28, .30, .13, .08, (.12, .55, .36), .03, emit=.7); light(s * .55, 4.35, 1.25, (1, .88, .62), 5, .2, .3)
    [box(-.2 + i * .13, 4.30, 1.04, .10, .16, .02 + .01 * i, (.96, .95, .90), .003) for i in range(4)]
    for s in (-1, 1):
        for i in range(4):
            x, y = s * 1.55, 5.35 + i * .62; cyl(x, y, 0, .13, .025, GOLD, n=20, **B); cyl(x, y, .02, .022, .90, GOLD, n=12, **B); ball(x, y, .95, .042, GOLD, **B)
            if i < 3: [box(x, y + .31 + (k - 3) * .078, .80 - .11 * (1 - ((k - 3) / 3.5) ** 2), .035, .085, .035, (.62, .10, .16), .014) for k in range(7)]
        hard(s * 1.55, 6.28, 0, .12, 1.95, .9)
    # machines for people in a hurry, one desk for people with a problem
    for i, y in enumerate((5.55, 6.55)):
        x = x0 + .36; hard(x, y, 0, .7, .8, 1.9); box(x, y, 0, .66, .78, 1.88, navy, .03); box(x + .335, y, 1.02, .02, .52, .40, (.35, .85, 1), 0, emit=1.6); box(x + .36, y, .86, .12, .56, .05, (.72, .74, .78), .01); [box(x + .37, y - .12 + (k % 3) * .10, .912, .06, .07, .012, (.92, .92, .92), .003) for k in range(3)]; box(x + .34, y, .66, .02, .40, .06, (.05, .05, .07), 0); words("24", x + .345, y, 1.66, .20, (1, .85, .35), math.pi / 2, "Bungee", 2.)
    hard(5.9, 6.35, 0, .9, 1.7, .8); box(5.9, 6.35, .74, .95, 1.75, .06, wood, .015); [box(5.9, 6.35 + s * .75, 0, .85, .14, .74, wood, .015) for s in (-1, 1)]; box(5.75, 6.55, .80, .05, .46, .32, (.14, .15, .2), .01); box(5.72, 6.55, .84, .01, .40, .24, (.5, .85, 1), 0, emit=.8); words("LOANS", 5.44, 6.0, .92, .13, GOLD, -math.pi / 2, "Bungee", .5); box(5.46, 6.0, .80, .03, .5, .22, wood, .004)
    for x, y, c in ((4.75, 6.6, green), (6.75, 6.35, (.40, .12, .16))): hard(x, y, 0, .5, .5, .5); cyl(x, y, 0, .20, .42, (.15, .14, .17), .05, n=16); box(x, y, .42, .50, .50, .09, c, .04); box(x + (.23 if x > 6 else -.23), y, .48, .08, .48, .52, c, .035)
    for y in (3.35, 4.05, 4.75): box(x1 - .42, y, .40, .52, .60, .10, green, .04); box(x1 - .20, y, .48, .09, .58, .46, green, .035); [cyl(x1 - .42 + a * .2, y + b * .22, 0, .016, .40, GOLD, n=8, **B) for a in (-1, 1) for b in (-1, 1)]
    hard(x1 - .42, 4.05, 0, .56, 2.05, .5); [plant(x, y, 0, 1.7, (.14, .32, .28)) for x, y in ((-6.9, .55), (6.9, .55), (-6.9, 7.6))]; [hard(x, y, 0, .5, .5, .8) for x, y in ((-6.9, .55), (6.9, .55), (-6.9, 7.6))]
    # the counter: marble, brass and glass, five windows, two of them ever open
    a0, a1, yc = -3.8, 6.2, 8.2; m = (a0 + a1) / 2; w = a1 - a0; hard(m, yc, 0, w, .8, 1.10); box(m, yc, 0, w, .66, 1.04, wood, .02); box(m, yc, 1.04, w + .1, .86, .06, stone, .015, rough=.05); box(m, yc - .34, .98, w, .02, .05, GOLD, .004, **B); box(m, yc - .34, .04, w, .02, .07, GOLD, .004, **B)
    [box(a0 + (i + .5) * w / 10, yc - .335, .18, w / 10 - .14, .03, .72, tuple(v * 1.35 for v in wood), .012) for i in range(10)]
    for i in range(6): box(a0 + i * w / 5, yc - .05, 1.10, .07, .10, 1.25, GOLD, .01, **B)
    box(m, yc - .05, 2.35, w + .1, .20, .34, wood, .02); box(m, yc - .16, 2.33, w, .02, .04, GOLD, .004, **B)
    for i in range(5):
        x = a0 + (i + .5) * w / 5; box(x, yc - .05, 1.34, w / 5 - .1, .012, 1.0, (.80, .95, .95), 0, clear=.97, rough=.02); cyl(x, yc - .165, 2.41, .115, .02, (.98, .95, .86), tilt=(math.pi / 2, 0, 0), n=24, emit=.8 if i in (1, 3) else .15); words(str(i + 1), x, yc - .185, 2.42, .15, (.15, .12, .1), 0, "Bungee", 0, .004)
        if i in (1, 3): light(x, yc + .5, 2.9, (1, .88, .66), 16, .6)
        else: box(x, yc - .04, 1.36, .52, .02, .16, (.12, .12, .15), .004); words("CLOSED", x, yc - .055, 1.44, .10, (1, .5, .4), 0, "Bebas", .8, .003)
        if i in (0, 2, 4): box(x + .2, yc + .16, 1.10, .42, .05, .32, (.14, .15, .2), .01, tilt=(.15, 0, 0)); box(x + .2, yc + .20, 1.13, .36, .01, .24, (.5, .85, 1), 0, emit=.7, tilt=(.15, 0, 0))
    register(a0 + 1.5 * w / 5 + .55, yc + .1, 1.10); words("MERIDIAN TRUST", m, y0 - .10, 3.72, .50, GOLD, 0, "Bungee", 1.1, .03); words("YOUR MONEY IS SAFE. PROBABLY.", m, y0 - .09, 3.28, .17, (.80, .74, .60), 0, "Bebas", .5)
    # behind it: the manager on the left, and the door everybody looks at
    ox = -3.9; oy = 9.4; wall(0, y0, 2.62, W, .30, H - 2.62, c1); [wall((a + b) / 2, y0, 0, b - a, .30, 2.62, c1) for a, b in ((ox, 1.1), (3.3, x1))]
    [wall((a + b) / 2, 8.2, 0, b - a, .14, H, c1) for a, b in ((x0, -6.1), (-5.1, ox))]; wall(-5.6, 8.2, 2.35, 1.0, .14, H - 2.35, c1); doorway(-5.6, 8.2, 1.0, 2.3, wood); words("MANAGER", -5.6, 8.07, 2.55, .16, GOLD, 0, "Bebas", .5)
    [wall(ox, (a + b) / 2, 0, .14, b - a, H, c1) for a, b in ((8.2, oy - .5), (oy + .5, D))]; wall(ox, oy, 2.35, .14, 1.0, H - 2.35, c1); doorway(ox, oy, 1.0, 2.3, wood, "y"); box(ox, y0 - .0, 0, .02, .01, .01, wood, 0)
    vx = 2.2; S = dict(metal=.7, rough=.22); G = (.55, .58, .64); hard(vx, y0, 0, 2.2, .3, 2.62)
    for k in range(20):                                                       # the wall is square, the way in is round
        a = (k + .5) / 20 * math.tau; X, Z = math.sin(a) * 1.34, 1.31 + math.cos(a) * 1.34; box(vx + X, y0 - .02, Z - .16, .50, .36, .32, (.44, .47, .52), .02, tilt=(0, a, 0), **S) if Z > .1 else None
    ring(vx, y0 - .20, 1.31, 1.20, .05, GOLD, (math.pi / 2, 0, 0), n=48, **B)
    with part("safe_door", (vx - 1.2, y0 - .16, 0)):
        t = (math.pi / 2, 0, 0); cyl(vx, y0 - .16, 1.31 - .16, 1.16, .32, G, 1.10, t, 56, **S); cyl(vx, y0 - .35, 1.31 - .05, .86, .10, (.63, .66, .72), tilt=t, n=48, **S); ring(vx, y0 - .41, 1.31, .84, .022, GOLD, t, n=48, **B); cyl(vx, y0 - .46, 1.31 - .06, .16, .14, (.30, .32, .38), tilt=t, n=24, **S); ring(vx, y0 - .55, 1.31, .40, .030, GOLD, t, n=36, **B)
        [cyl(vx + math.sin(a) * .20, y0 - .55, 1.31 + math.cos(a) * .20 - .20, .018, .40, GOLD, tilt=(0, a, 0), n=10, **B) for a in (0, math.tau / 5, 2 * math.tau / 5, 3 * math.tau / 5, 4 * math.tau / 5)]; [cyl(vx + math.sin(k * math.tau / 16) * .98, y0 - .345, 1.31 + math.cos(k * math.tau / 16) * .98 - .03, .045, .06, STEEL, tilt=t, n=14, metal=.8, rough=.15) for k in range(16)]
        box(vx - 1.22, y0 - .28, .80, .16, .20, .26, G, .02, **S); box(vx - 1.22, y0 - .28, 1.60, .16, .20, .26, G, .02, **S)
    # in there: shelves of it, a wall of little doors, and gold on the floor like it was nothing
    vm = (ox + x1) / 2; box(vm, (y0 + D) / 2 + .1, .003, x1 - ox - .2, D - y0 - .3, .01, (.36, .38, .44), 0, rough=.15); [box(q, D - .03, 0, .10, .05, H, (.46, .49, .55), .01, **S) for q in (-3.6, -1.0, 1.7, 4.4, 7.2)]
    for x in (-1.4, 1.5):
        hard(x, D - .32, 0, 2.6, .55, 1.95); [box(x, D - .32, z, 2.6, .52, .04, STEEL, .006, metal=.6, rough=.3) for z in (.12, .72, 1.32, 1.92)]; [box(x + s * 1.28, D - .32, 0, .05, .52, 1.95, STEEL, .006, metal=.6, rough=.3) for s in (-1, 1)]
        [cash(x - .85 + i * .57, D - .34, z + .04) for i in range(4) for z in (.12, 1.32) if R.random() > .2]
    take("Vault Cash", 950, 1.7, -1.9, D - .38, .76, cash); take("More Vault Cash", 950, 1.7, -.9, D - .38, .76, cash); take("So Much Cash", 950, 1.7, 1.0, D - .38, .76, cash); take("Bearer Bonds", 1200, 1.4, 2.0, D - .38, .76, lambda x, y, z: [box(x + R.uniform(-.01, .01), y, z + i * .022, .36, .26, .02, (.93, .88, .74) if i % 2 else (.55, .72, .60), .003) for i in range(8)])
    hard(3.7, 12.7, 0, 1.0, .8, .55); box(3.7, 12.7, 0, 1.0, .8, .10, (.55, .40, .26), .01); [box(3.38 + (i % 4) * .215, 12.50 + (i // 4 % 3) * .20, .10 + (i // 12) * .085, .19, .17, .075, GOLD, .014, metal=.95, rough=.16) for i in range(48)]; take("Gold Bars", 1500, 2.2, 3.7, 12.7, .445, bars)
    k = 0; hard(x1 - .22, 12.6, 0, .44, 3.0, 2.3); box(x1 - .20, 12.6, 0, .40, 3.0, 2.3, (.42, .40, .36), .01, **S); marks["boxes"] = []
    for r in range(7):
        for q in range(9):
            y, z = 11.32 + q * .32, .10 + r * .31; mine = (r, q) in ((4, 2), (3, 5), (4, 7))
            if mine:
                n = len(marks["boxes"]); marks["boxes"].append([x1 - .42, y, z + .14]); box(x1 - .405, y, z, .01, .28, .27, (.04, .04, .05), 0)
                with part(f"box{n}", (x1 - .42, y - .14, z)): box(x1 - .42, y, z, .03, .285, .275, GOLD, .008, **B); cyl(x1 - .44, y + .07, z + .13, .022, .02, (.2, .2, .22), tilt=(0, math.pi / 2, 0), n=12)
            else: box(x1 - .41, y, z, .02, .285, .275, (.60, .56, .48) if (r + q) % 2 else (.56, .52, .45), .008, **S); cyl(x1 - .425, y + .07, z + .13, .016, .012, (.2, .2, .22), tilt=(0, math.pi / 2, 0), n=8)
    y = marks["boxes"][0]; take("Old Coins", 700, .8, y[0] - .06, y[1], y[2] - .10, lambda x, y, z: [cyl(x + (i % 2) * .03, y - .08 + (i // 2 % 5) * .04, z + (i // 10) * .012, .022, .010, GOLD, n=12, **B) for i in range(28)]); y = marks["boxes"][1]; take("Half a Sandwich", 5, .5, y[0] - .05, y[1], y[2] - .10, lambda x, y, z: (box(x, y, z, .10, .18, .03, (.86, .66, .38), .01), box(x, y, z + .03, .11, .19, .02, (.45, .72, .30), .006), box(x, y, z + .05, .10, .18, .03, (.86, .66, .38), .01)))
    y = marks["boxes"][2]; take("Somebody's Diamonds", 1100, .8, y[0] - .06, y[1], y[2] - .10, lambda x, y, z: (box(x, y, z, .10, .22, .02, (.14, .10, .24), .004), [gem(x + (i % 2 - .5) * .05, y - .08 + (i // 2) * .04, z + .02, .018, (.85, .95, 1)) for i in range(10)]))
    # the manager's room: a big desk for a small man
    dx, dy = -5.7, 12.0; hard(dx, dy, 0, 1.9, .85, .78); box(dx, dy, .72, 1.95, .90, .07, wood, .02, rough=.2); [box(dx + s * .72, dy, 0, .42, .78, .72, wood, .02) for s in (-1, 1)]; box(dx + .3, dy + .1, .79, .46, .05, .32, (.14, .15, .2), .01); box(dx + .3, dy + .135, .82, .40, .01, .25, (.5, .85, 1), 0, emit=.7); cyl(dx - .6, dy, .79, .08, .02, GOLD, n=18, **B); box(dx - .6, dy, .98, .28, .12, .07, (.12, .55, .36), .03, emit=.7); cyl(dx - .6, dy, .80, .012, .2, GOLD, n=8, **B)
    box(dx, dy + .85, .42, .62, .56, .12, (.22, .12, .10), .05); box(dx, dy + 1.12, .52, .62, .12, .82, (.22, .12, .10), .05); cyl(dx, dy + .85, 0, .26, .42, (.15, .14, .17), .05, n=16); box(-5.7, 10.6, .004, 2.4, 3.2, .012, (.46, .14, .18), .004); box(dx, D - .04, 1.5, 1.5, .06, 1.0, GOLD, .015, **B); box(dx, D - .075, 1.57, 1.36, .02, .86, (.30, .50, .62), 0); [box(dx - .5 + i * .25, D - .09, 1.6, .16, .01, .2 + .09 * ((i * 3) % 5), (.92, .72, .36), 0) for i in range(5)]
    hard(x0 + .24, 10.4, 0, .46, 2.2, 2.2); box(x0 + .24, 10.4, 0, .44, 2.2, 2.2, wood, .015); [box(x0 + .47, 9.45 + i * .19, .15 + .42 * k, .04, .15, .32, BRIGHT[(i * 3 + k) % 8], .006) for i in range(11) for k in range(4) if R.random() > .15]; plant(-4.3, 14.1, 0, 1.4); hard(-4.3, 14.1, 0, .4, .4, .6)
    take("Manager's Watch", 260, .7, dx - .15, dy - .15, .79, lambda x, y, z: watches(x, y, z, (.15, .25, .5))); door(x0 + .02, 13.85, .95, 2.15, (.30, .36, .34), "y", sign="EXIT")
    # light: one very expensive lamp, brass bowls down both sides, cold in the vault
    cz = H - 1.15; [ring(0, 4.0, cz + i * .22, .85 - i * .26, .022, GOLD, n=44, **B) for i in range(3)]; cyl(0, 4.0, cz, .014, 1.1, GOLD, **B); [ball(math.sin(k * math.tau / 14) * .85, 4.0 + math.cos(k * math.tau / 14) * .85, cz + .07, .042, (1, .88, .66), emit=5.) for k in range(14)]; [gem(math.sin(k * math.tau / 28) * .85, 4.0 + math.cos(k * math.tau / 28) * .85, cz - .13, .026, (.9, .95, 1)) for k in range(28)]; light(0, 4.0, cz - .1, (1, .87, .66), 300, 1.4)
    for x in (-6.2, -2.5, 2.5, 6.2):
        for y in (1.4, 6.9): lathe([(0, 0), (.20, .03), (.26, .12), (.24, .12), (0, .04)], 24, (1, .90, .70), (x, y, H - .62), emit=2.2); cyl(x, y, H - .52, .012, .5, GOLD, n=8, **B); light(x, y, H - .72, (1, .87, .66), 84, .5)
    [lamp_panel(x, 12.6, H, 1.6, .4, (.82, .92, 1), 95) for x in (-1.6, 2.2, 5.8)]; lamp_panel(1.2, 9.5, H, 5.0, .3, (1, .92, .78), 120); ball(-5.7, 11.3, H - .08, .18, (1, .92, .75), .4, emit=2.5); light(-5.7, 11.3, H - .3, (1, .86, .66), 110, .7); box(3.0, D - .1, H - .35, .2, .2, .12, (.12, .12, .15), .02)
    marks.update(deep=D, wide=W, door=[0, .75], clerk=[-.85, 9.0], ask=[-.85, 7.0], clerk2=[3.25, 9.0], till=[-.25, 8.3, 1.15], back=[x0 + .75, 13.85], safe=[vx, y0 - .9], bolt=[vx, 1.31, -y0], swing=2.5, boss=[-5.7, 11.0], guard=[-2.4, 1.2], guards=[[3.2, 1.6], [2.9, 5.0], [-3.2, 5.2]], office=[x0, 8.2, 3.6, D - 8.2], vault=[ox, y0, x1 - ox, D - y0], behind=[ox, 8.2, x1 - ox, y0 - 8.2], browse=[[-2.6, 3.4], [2.6, 3.6], [-3.0, 6.6], [3.2, 7.0], [0, 7.2], [-6.2, 6.1]])


ROOMS = [("corner", corner), ("gems", gems), ("flat", flat), ("home", home), ("yard", yard), ("arcade", arcade), ("wash", wash), ("bank", bank)]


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


def soft(a):
    """Eyes get used to the dark: the shadows come up, the bright places stay."""
    return a * np.maximum(a.mean(-1, keepdims=True), 1e-4) ** ((.88, .74, .64, .80, .92, .70, .90, .80)[WHICH] - 1)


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
        if (g["c"][:, 5] > 0).all(): continue
        me = bpy.data.meshes.new(kind); f = g["f"]; me.vertices.add(len(g["v"])); me.vertices.foreach_set("co", g["v"].astype("f4").ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel().astype("i4")); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, "i4")); me.polygons.foreach_set("loop_total", np.full(len(f), 3, "i4")); me.materials.append(matte); me.materials.append(shine)
        me.polygons.foreach_set("material_index", (g["c"][f[:, 0], 3] > 0).astype("i4")); me.uv_layers.new(name="lm").data.foreach_set("uv", g["uv"][f.ravel()].astype("f4").ravel())
        me.color_attributes.new("tint", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[g["c"][:, :3], np.ones(len(g["v"]))].astype("f4").ravel()); me.attributes.new("emit", "FLOAT", "POINT").data.foreach_set("value", g["c"][:, 3].astype("f4"))
        me.update(); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); me.use_auto_smooth = True; me.normals_split_custom_set(g["n"][f.ravel()].astype("f4")); o = bpy.data.objects.new(kind, me); sc.collection.objects.link(o); objs[kind] = o

    def bake(o, to):
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; sc.render.bake.margin = 4; bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, target=to)
    bake(objs["big"], "IMAGE_TEXTURES"); px = np.empty(SIZE * SIZE * 4, "f4"); im.pixels.foreach_get(px); px = px.reshape(SIZE, SIZE, 4)[:, :, :3]; got = px.max(2) > 0
    ways = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)]
    for _ in range(2): near = np.stack([np.where((np.roll(got, w, (0, 1)) & got)[..., None], np.roll(px, w, (0, 1)), px) for w in ways]); px = np.median(near, 0)      # lone sparks go first
    for far in (1, 2, 4, 1):                                                 # then the grain: each spot looks to its neighbours, unless they are really different
        ws = np.zeros((SIZE, SIZE)); s = np.zeros_like(px); ref = px.mean(2)
        for w in ways: w = (w[0] * far, w[1] * far); q = np.roll(px, w, (0, 1)); e = np.exp(-((q.mean(2) - ref) / (.03 + .30 * ref)) ** 2) * got * np.roll(got, w, (0, 1)); ws += e; s += q * e[..., None]
        px = np.where(ws[..., None] > 0, s / np.maximum(ws, 1e-6)[..., None], px)
    px = soft(px); print("LIGHTMAP", np.percentile(px[got], [5, 50, 95]).round(2), flush=True); px[-10:, -10:] = 4.
    q = bpy.data.images.new("o", SIZE, SIZE); q.colorspace_settings.name = "Non-Color"; q.pixels.foreach_set(np.dstack([np.sqrt(np.clip(px / 4., 0, 1)), np.ones((SIZE, SIZE))]).astype("f4").ravel()); q.filepath_raw = f"{OUT}/{name}_light.png"; q.file_format = "PNG"; q.save()
    # the light that reaches a person, from six sides, every 80 cm
    nx, ny = round(ROOM[0] / .8), round(ROOM[1] / .8); c0 = np.array([((i + .5) / nx * ROOM[0] - ROOM[0] / 2, (j + .5) / ny * ROOM[1], 1.25) for j in range(ny - 1, -1, -1) for i in range(nx)]); tri = []
    for q in np.array([(1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0), (0, 1, 0)], float): u = np.cross(q, (0, 0, 1) if abs(q[2]) < .5 else (1, 0, 0)); e = np.cross(q, u); tri.append([q * .03 + .02 * (u * math.cos(t) + e * math.sin(t)) for t in (0, 2.0944, 4.18879)])
    co = (c0[:, None, None] + np.array(tri)[None]).reshape(-1, 3); k = len(co); pm = bpy.data.meshes.new("probes"); pm.from_pydata(co.tolist(), [], np.arange(k).reshape(-1, 3).tolist()); pm.materials.append(bpy.data.materials.new("white")); lit = pm.color_attributes.new("light", "FLOAT_COLOR", "CORNER"); pm.color_attributes.active_color = lit; po = bpy.data.objects.new("probes", pm); sc.collection.objects.link(po); po.visible_shadow = po.visible_diffuse = False
    bake(po, "VERTEX_COLORS"); v = np.empty(k * 4, "f4"); pm.color_attributes["light"].data.foreach_get("color", v); bpy.data.objects.remove(po); v = v.reshape(ny, nx, 6, 3, 4)[..., :3].mean(3); dark = v.max((2, 3)) < .02
    v[dark] = v[~dark].mean(0); v = np.sqrt(np.clip(soft(v) * (1, 1.25, 1.8, 1.3, 1., 1.6, 1., 1.25)[WHICH] / 6, 0, 1)).transpose(0, 2, 1, 3).reshape(ny, nx * 6, 3); v = np.concatenate([v[::-1], v[::-1]])          # Blender keeps the bottom row first; both floors are the same
    q = bpy.data.images.new("p", nx * 6, ny * 2, alpha=True); q.colorspace_settings.name = "Non-Color"; q.alpha_mode = "CHANNEL_PACKED"; q.pixels.foreach_set(np.dstack([v, np.full(v.shape[:2], .8333)]).astype("f4").ravel()); q.filepath_raw = f"{OUT}/{name}_probes.png"; q.file_format = "PNG"; q.save(); print("PEOPLE", nx, ny, "mean", round(float((v ** 2 * 6).mean()), 2), flush=True)
    # what the room looks like from its middle, for whatever is shiny
    cd = bpy.data.cameras.new("c"); cd.type = "PANO"; cd.panorama_type = "EQUIRECTANGULAR"; c = bpy.data.objects.new("c", cd); sc.collection.objects.link(c); c.location = (marks.get("middle", [0])[0], marks["deep"] * .45, 1.6); c.rotation_euler = (math.pi / 2, 0, 0); sc.camera = c; sc.render.resolution_x, sc.render.resolution_y = 512, 256; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = "Standard"; cy.samples = 48; sc.render.filepath = f"{OUT}/{name}_env.png"; bpy.ops.render.render(write_still=True); cy.samples = SAMPLES
    blob, views, acc, meshes, nodes, tris = b"", [], [], [], [], 0

    def put(a, kind, target, comp, **k):
        nonlocal blob
        b = a.tobytes(); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), target=target)); blob += b + b"\0" * (-len(b) % 4); acc.append(dict(bufferView=len(views) - 1, componentType=comp, count=len(a), type=kind, **k)); return len(acc) - 1
    for kind, g in geo.items():
        v, n, c, f = g["v"], g["n"], g["c"], g["f"]; L = np.ones((len(v), 3))
        if kind in objs and kind not in ("big", "glow"):
            o = objs[kind]; a = o.data.color_attributes.new("light", "FLOAT_COLOR", "CORNER"); o.data.color_attributes.active_color = a; o.data.color_attributes.render_color_index = o.data.color_attributes.find("light"); bake(o, "VERTEX_COLORS"); a = o.data.color_attributes["light"]; q = np.empty(f.size * 4, "f4"); a.data.foreach_get("color", q); q = q.reshape(-1, 4)[:, :3]; m = np.maximum(np.bincount(f.ravel(), minlength=len(v)), 1); L = np.stack([np.bincount(f.ravel(), q[:, i], len(v)) for i in range(3)], 1) / m[:, None]
            kk = np.c_[np.round(v * 300), np.round(n * 3)].astype("i8"); _, inv = np.unique(kk, axis=0, return_inverse=True); inv = inv.ravel(); m = np.bincount(inv); L = np.stack([np.bincount(inv, L[:, i]) / m for i in range(3)], 1)[inv]; L = soft(L)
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
