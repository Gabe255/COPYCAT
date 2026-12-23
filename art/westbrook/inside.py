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


ROOMS = [("corner", corner), ("gems", gems), ("flat", flat)]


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
    return a * np.maximum(a.mean(-1, keepdims=True), 1e-4) ** ((.88, .74, .64)[WHICH] - 1)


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
    v[dark] = v[~dark].mean(0); v = np.sqrt(np.clip(soft(v) * (1, 1.25, 1.8)[WHICH] / 6, 0, 1)).transpose(0, 2, 1, 3).reshape(ny, nx * 6, 3); v = np.concatenate([v[::-1], v[::-1]])          # Blender keeps the bottom row first; both floors are the same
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
