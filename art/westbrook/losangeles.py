"""Los Angeles at golden hour: Halfmoon Pictures, the Moonbeam Drive-In, a boulevard with a movie palace on it, the river, and the hills with their name on.
Same kit and the same grid of nine crossings as town.py. Usage: losangeles.py raw.npz map.json"""
import sys
from PIL import ImageFont
from textures import LOT
from block import *
from block import K, S_, r, rounded, tree
from town import PLAN, bench, dumpster, face, house, part, pave, road, write
from dress import bulbs, painted, planter, potted, rack, table
from miami import hedge, lounger, palm, pool, strip, umbrella

a_ = np.array; P = "plaster"
GOLD, RED, AQUA, ROSE, CREAMY = (1, .74, .36), (1, .32, .26), (.36, .92, .95), (1, .50, .58), (1, .90, .74)
WHITE, BONE, SAND, TERRA, SAGE, SKYB, ROSY, MUSTARD, CLAY = (.95, .93, .90), (.94, .88, .78), (.92, .80, .64), (.82, .46, .32), (.66, .76, .62), (.62, .80, .86), (.93, .70, .64), (.92, .72, .38), (.74, .54, .44)
INK, DARK = (.15, .13, .18), (.24, .22, .27)
BED = -4.0                                   # the river's floor


def lamp(x, y, z=CURB, power=250):
    """Two round lights on a green post, the kind they have been meaning to replace for ninety years."""
    c = (.34, .50, .46); K.tube("metal", (x, y, z), (x, y, z + .7), .17, .11, n=8, col=c); K.tube("metal", (x, y, z + .7), (x, y, z + 4.1), .07, .055, n=7, col=c, rows=2); K.box("metal", (x, y, z + 3.95), (.07, 1.3, .07), col=c, bottom=True)
    for s in (-1, 1): rounded(x, y + s * .62, z + 4.0, 1, [(.24 - .24 * np.cos(q), .02 + .24 * np.sin(q), .02 + .24 * np.sin(q), .02 + .24 * np.sin(q), 1) for q in np.linspace(.35, 3.1, 7)], 0, "glow", a_(CREAMY) * 1.15, 12)
    K.light((x, y, z + 3.7), (1, .82, .58), power, .4)


def tall(x, y, z=CURB): palm(x, y, r.uniform(11, 16), z, bark=(.60, .56, .53))


def tiles(x0, y0, x1, y1, z, rise=1.5, col=(.86, .42, .27), over=.5):
    """A red tile roof, ridge along the longer side."""
    x0, y0, x1, y1 = x0 - over, y0 - over, x1 + over, y1 + over; c = a_(col)
    if x1 - x0 >= y1 - y0:
        m = (y0 + y1) / 2; e = min(rise * 1.2, (x1 - x0) / 4); A, B = a_([x0 + e, m, z + rise]), a_([x1 - e, m, z + rise]); f = [((x0, y0, z), (x1, y0, z), B, A), ((x1, y1, z), (x0, y1, z), A, B), ((x1, y0, z), (x1, y1, z), B, B), ((x0, y1, z), (x0, y0, z), A, A)]
    else:
        m = (x0 + x1) / 2; e = min(rise * 1.2, (y1 - y0) / 4); A, B = a_([m, y0 + e, z + rise]), a_([m, y1 - e, z + rise]); f = [((x1, y0, z), (x1, y1, z), B, A), ((x0, y1, z), (x0, y0, z), A, B), ((x0, y0, z), (x1, y0, z), A, A), ((x1, y1, z), (x0, y1, z), B, B)]
    for a, b, p, q in f:
        a, b, p, q = (a_(v, float) for v in (a, b, p, q)); n = max(2, int(np.linalg.norm(b - a) / .42))
        for i in range(n): s, t = i / n, (i + 1) / n; g = .80 + .32 * (i % 2) + r.uniform(-.05, .05); K.add("concrete", [a + (b - a) * s, a + (b - a) * t, q + (p - q) * t, q + (p - q) * s], a_([[0, 0], [.2, 0], [.2, 1], [0, 1]]) + r.random(), [(0, 1, 2), (0, 2, 3)], c * g)
    K.quad("concrete", (x0, y1, z), (x1 - x0, 0, 0), (0, y0 - y1, 0), col=c * .5, seg=3)


# ---- streets --------------------------------------------------------------------------------------------------
def streets():
    HW = 5.
    for x in (-60, 0, 60): road(x - HW, -70, x + HW, 70, 1.1)
    for y in (-65, 0, 65):
        for a, b in ((-55, -5), (5, 55)): road(a, y - HW, b, y + HW, 1.1)
    warm = (1.10, 1.0, .92)
    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        x0, x1 = sorted((sx * 5, sx * 55)); y0, y1 = sorted((sy * 5, sy * 60)); d = 5 if sy < 0 else 4
        a, b = sorted((sy * 5, sy * (5 + d))); pave(x0, a, x1, b, col=warm, seg=1.1); a, b = sorted((sy * 56, sy * 60)); pave(x0, a, x1, b, col=warm)
        a, b = sorted((sy * (5 + d), sy * 56)); pave(x0, a, x0 + 4, b, col=warm); pave(x1 - 4, a, x1, b, col=warm)
        for o, u in (((x0, y0, 0), E * (x1 - x0)), ((x1, y1, 0), W * (x1 - x0)), ((x0, y1, 0), S_ * (y1 - y0)), ((x1, y0, 0), N * (y1 - y0))): K.quad("concrete", o, u, Z * CURB, col=WHITE, seg=3)
    pave(-65, 70, 65, 74, "s", col=warm); pave(-65, -74, 65, -70, "n", col=warm); pave(-70, -74, -65, 74, "e", col=warm); pave(65, -74, 70, 74, "w", col=warm)
    yel, paint = (.98, .76, .32), (.95, .92, .86); m = lambda x, y, w, d, c: K.quad("plain", (x - w / 2, y - d / 2, .012), (w, 0, 0), (0, d, 0), col=c, seg=4)
    for x in (-60, 0, 60):
        for y in np.arange(-54, 55, 5.5):
            if abs(y) > 8: m(x, y, .13, 2.6, yel)
        for y in (-65, 0, 65):
            for s in (-1, 1):
                if abs(y + s * 7) < 68: [m(x - 4.5 + i, y + s * 6.8, .5, 2.4, paint) for i in range(10)]
                if abs(x + s * 7) < 62: [m(x + s * 6.8, y - 4.5 + i, 2.4, .5, paint) for i in range(10)]
    for y in (-65, 0, 65):
        for x in np.arange(-49, 50, 5.5):
            if abs(x) > 8: m(x, y, 2.6, .13, yel)
    for x in np.arange(-50, 51, 12.5):
        if abs(x) > 6: lamp(x, 5.8); lamp(x + 5 if x != 12.5 else 10.6, -5.8)
        lamp(x + 2, 59.2 if int(x) % 2 else 70.8); lamp(x - 2, -59.2 if int(x) % 2 else -70.8)
    for y in (-52, -38, -22, -11, 14, 28, 42, 54): lamp(5.8, y); lamp(-5.8, y + 3); lamp(54.2, y + 1); lamp(65.8, y - 3); lamp(-65.8, y); lamp(-54.2, y - 2)
    for x in (-47, -36, -22.4, -13, 13, 24.6, 36.6, 47): tall(x, 6.4)
    for x in (-51, -42, -30, -16, 9, 30.6, 38.2): tall(x, -6.4)                       # the boulevard's
    for x in (-52, -34, -16, 10, 28, 46): tall(x, 72.4); tall(x + 6, -72.4)
    for y in (-60, -44, -28, -12, 12, 28, 44, 60): tall(68.2, y); tall(-68.4, y + 6)
    for y in (-46, -18, 20, 48): tall(6.6, y); tall(-6.8, y - 5)
    for i, x in enumerate(np.arange(11, 53, 3.4)):                                                        # the Walk of Moons: a brass one for everybody who ever cried on camera
        for y in (-7.0,): K.sign("moon", (x - .62, y - .62, CURB + .012), E * 1.24, N * 1.24, .55)
        if x < 30: K.sign("moon", (-x - .62, -7.62, CURB + .012), E * 1.24, N * 1.24, .55)
    for x, y in ((12.6, 7.4), (-12, -7.8), (44, -8), (-44, 7.4)): bench(x, y, 0 if y < 0 else np.pi)


# ---- Halfmoon Pictures ----------------------------------------------------------------------------------------
def stage(x0, y0, x1, y1, n, doors, tint):
    """A sound stage: a very big box with a round lid, a number on it, and doors an elephant could use."""
    H = 8.6; PLAN["blocks"].append((x0, y0, x1, y1)); w = x1 - x0; inside = ("plaster", (.52, .50, .58))
    for k, o, hu, L in (("s", (x0, y0), E, w), ("e", (x1, y0), N, y1 - y0), ("n", (x1, y1), W, w), ("w", (x0, y1), S_, y1 - y0)):
        o = a_([*o, 0.]); nn = np.cross(hu, Z); hole = [(d[1], 0, d[2], d[3]) for d in doors if d[0] == k]
        K.wall(P, o, hu * L, H, tint, hole, seg=1.5); K.wall(P, o + hu * L - nn * .3, -hu * L, H, inside[1], [(L - l - q, b, q, h) for l, b, q, h in hole], seg=1.6)
        for l, b, q, h in hole: K.reveal("metal", o + hu * l, hu, q, h, .3, (.5, .5, .55)); yaw = np.arctan2(hu[1], hu[0]); K.box("metal", o + hu * (l + q + q * .52) + nn * .14, (q * 1.04, .22, h + .3), yaw, a_(tint) * .72, seg=1.4); K.box("metal", o + hu * (l + q) + nn * .10 + Z * (h + .15), (q * 2.2, .2, .22), yaw, (.3, .3, .34), bottom=True)
        for q in np.arange(1.5, L - 1, 3.9): K.box(P, o + hu * q + nn * .12, (.55, .24, H), np.arctan2(hu[1], hu[0]), a_(tint) * .92, top=False, seg=2) if not any(l - .6 < q < l + v * 2.1 + .6 for l, _, v, _ in hole) else None
    k = 9; t = np.linspace(0, np.pi, k + 1); arc = np.stack([(x0 + x1) / 2 - np.cos(t) * (w / 2 + .3), np.full(k + 1, 0.), H + np.sin(t) * 2.6], 1)
    for i in range(k): K.quad("metal", (*arc[i][:1], y0 - .3, arc[i][2]), (0, y1 - y0 + .6, 0), arc[i + 1] - arc[i], col=(1.05, .98, .92), seg=2); K.quad("metal", (arc[i + 1][0], y0, arc[i + 1][2] - .1), (0, y1 - y0, 0), arc[i] - arc[i + 1], col=(.36, .36, .43), seg=5); K.box(P, ((x0 + x1) / 2 + (w / 2 + .1) * (1 if i else -1), (y0 + y1) / 2, H - .2), (.6, y1 - y0 + .6, .5), col=a_(tint) * .8, bottom=True, seg=3) if i < 2 else None
    for y, s in ((y0 - .3, 1), (y1 + .3, -1)): c = a_([(x0 + x1) / 2, y, H]); [K.add(P, np.vstack([c, arc + [0, y, 0]]) + [0, q, 0], np.vstack([[0, 0], arc[:, [0, 2]] * .5]), [(0, i + 2, i + 1) if s * f > 0 else (0, i + 1, i + 2) for i in range(k)], t_) for f, q, t_ in ((1, 0, tint), (-1, s * .3, inside[1]))]
    for o, hu in (((x0 + 1.4, y0, 4.6), E), ((x1, y1 - 5.6, 4.6), N), ((x0, y1 - 1.6, 4.6), S_)): nn = np.cross(hu, Z); K.box("plain", a_(o) + hu * 1.6 + nn * .06 - Z * .1, (3.4, .12, 3.4), np.arctan2(hu[1], hu[0]), (.3, .2, .2)); K.sign(f"stage{n}", a_(o) + nn * .13, hu * 3.2, Z * 3.2, .72)
    for x in np.arange(x0 + 3, x1 - 2, 4.): [K.line("metal", [(x, y0 + .4, H - .5), (x, y1 - .4, H - .5)], .05, 4, (.24, .24, .28))]
    for y in np.arange(y0 + 3, y1 - 2, 5.): K.line("metal", [(x0 + .4, y, H - .4), (x1 - .4, y, H - .4)], .05, 4, (.24, .24, .28))
    K.quad("concrete", (x0, y0, CURB + .01), (w, 0, 0), (0, y1 - y0, 0), col=(.80, .77, .82), seg=1.1)


def stand(x, y, to, col=(1, .84, .62), power=150, z=CURB):
    """A film light on three legs, looking at something."""
    top = a_([x, y, z + 2.5]); d = a_(to, float) - top; d /= np.linalg.norm(d)
    for q in (0, 2.1, 4.2): K.tube("metal", (x + np.cos(q) * .5, y + np.sin(q) * .5, z), (x, y, z + 1.0), .022, n=5, col=(.3, .3, .34), cap=False)
    K.tube("metal", (x, y, z + .9), top, .025, n=5, col=(.6, .6, .65)); K.tube("metal", top - d * .3, top + d * .22, .20, .28, n=12, col=INK); K.tube("glow", top + d * .2, top + d * .23, .25, n=12, col=a_(col) * 1.6)
    if power: K.light(top + d * .7, col, power, .3)


def cart_(x, y, yaw, col=(.95, .92, .86)):
    """What everybody on a studio lot gets about in."""
    c, s = np.cos(yaw), np.sin(yaw); Q = lambda a, b, h=0.: a_([x + a * c - b * s, y + a * s + b * c, CURB + h])
    K.box("plain", Q(0, 0, .28), (2.1, 1.1, .16), yaw, INK, bottom=True); K.box("plain", Q(.85, 0, .44), (.5, 1.1, .42), yaw, col); K.box("plain", Q(-.7, 0, .44), (.75, 1.1, .36), yaw, col); K.box("plain", Q(-.35, 0, .80), (.55, 1.0, .12), yaw, (.55, .30, .24)); K.box("plain", Q(-.62, 0, .90), (.12, 1.0, .45), yaw, (.55, .30, .24)); K.box("plain", Q(-.1, 0, 1.92), (1.9, 1.2, .08), yaw, col, bottom=True)
    for a in (-.95, .75):
        for b in (-.5, .5): K.tube("metal", Q(a, b, .7), Q(a * .9, b, 1.92), .02, n=5, col=(.8, .8, .82), cap=False)
    for a in (-.65, .65):
        for b in (-.55, .55): K.tube("plain", Q(a, b * .92, .24), Q(a, b * 1.08, .24), .24, n=12, col=INK)


def trailer(x, y, yaw, L=6.4, name=None):
    """Somebody's home between takes."""
    c, s = np.cos(yaw), np.sin(yaw); Q = lambda a, b, h=0.: a_([x + a * c - b * s, y + a * s + b * c, CURB + h]); u, v = Q(1, 0) - Q(0, 0), Q(0, 1) - Q(0, 0); k = 8; t = np.linspace(-.35, np.pi + .35, k + 1); sec = np.stack([-np.cos(t) * 1.22, 1.55 + np.sin(t) * 1.12], 1); sec = np.vstack([[-1.15, .5], sec, [1.15, .5]])
    for i in range(len(sec) - 1): a, b = sec[i], sec[i + 1]; K.quad("metal", Q(L / 2, a[0], a[1]), -u * L, v * (b[0] - a[0]) + Z * (b[1] - a[1]), col=(1.25, 1.2, 1.15), seg=1)
    for e in (-1, 1): K.add("metal", [Q(e * L / 2, 0, 1.5)] + [Q(e * L / 2, q[0], q[1]) for q in sec], np.vstack([[0, 0], sec]), [(0, i + 2, i + 1) if e > 0 else (0, i + 1, i + 2) for i in range(len(sec) - 1)], (1.1, 1.05, 1.0))
    K.box("plain", Q(0, 0, .3), (L, 2.0, .24), yaw, INK, bottom=True); [K.tube("plain", Q(a, b * .9, .3), Q(a, b * 1.1, .3), .32, n=12, col=INK) for a in (-.6, .6) for b in (-1, 1)]
    K.quad("wood", Q(-1.0, -1.255, .55), u * .95, Z * 1.85, (.0, 0, .4, .9), (.92, .30, .26)); K.box("concrete", Q(-.52, -1.7, 0), (1.1, .7, .35), yaw, (.7, .7, .7))
    for a in (.7, 2.0, -2.6): K.quad("windows", Q(a, -1.26, 1.4), u * .9, Z * .6, (.254, .004, .496, .246), np.full(3, .95)); K.quad("windows", Q(a + .9, 1.26, 1.4), -u * .9, Z * .6, (.254, .254, .496, .496), np.full(3, .8))
    for i in range(7): K.quad("plain", Q(.4 + i * .4, -2.9, 2.35), u * .4, v * 1.6 + Z * .45, col=[TERRA, WHITE][i % 2])
    if name: K.sign(name, Q(-.86, -1.30, 1.6), u * .66, Z * .55, .7)
    K.light(Q(.6, -2.0, 2.1), GOLD, 60, .3)


def halfmoon():
    PLAN["blocks"] += [(-25, 21, -9, 30)]; tint = (.94, .87, .77)
    K.quad("asphalt", (-51, 9, CURB + .004), (42, 0, 0), (0, 47, 0), tile=5, col=(1.25, 1.16, 1.06), seg=1.05)
    # the wall, with the gate in the middle of it
    def wall(x0, y0, x1, y1, h=3.4):
        m = a_([(x0 + x1) / 2, (y0 + y1) / 2, CURB]); s = (abs(x1 - x0) or .4, abs(y1 - y0) or .4, h); K.box(P, m, s, col=tint, seg=1.3); K.box("concrete", m + Z * h, (s[0] + .16, s[1] + .16, .16), col=TERRA, bottom=True, seg=3)
        n = int(max(s[:2]) / 5)
        for i in range(n + 1): K.box(P, (x0 + (x1 - x0) * i / max(n, 1), y0 + (y1 - y0) * i / max(n, 1), CURB), (.7, .7, h + .35), col=a_(tint) * 1.05); K.box("concrete", (x0 + (x1 - x0) * i / max(n, 1), y0 + (y1 - y0) * i / max(n, 1), CURB + h + .35), (.86, .86, .16), col=TERRA, bottom=True)
    wall(-51, 9.2, -34.6, 9.2); wall(-25.4, 9.2, -9, 9.2); wall(-51, 9.2, -51, 56); wall(-9, 9.2, -9, 56); wall(-51, 56, -9, 56)
    for x in (-34.2, -25.8): K.box(P, (x, 9.4, CURB), (1.7, 1.9, 6.4), col=tint, seg=1.2); K.box("concrete", (x, 9.4, CURB + 6.4), (2.0, 2.2, .3), col=TERRA, bottom=True); K.box(P, (x, 9.4, CURB + 6.7), (1.2, 1.3, .9), col=tint); K.box("glow", (x, 9.4, CURB + 7.6), (.5, .5, .6), col=a_(GOLD) * 1.3); K.quad("plain", (x - .5, 8.44, 1.4), E * 1.0, Z * 3.2, col=(.60, .30, .24)); K.box("glow", (x, 8.40, 4.9), (.3, .2, .5), col=a_(CREAMY) * 1.2)
    k = 14; t = np.linspace(0, np.pi, k + 1); q = np.stack([-30 - np.cos(t) * 3.5, 5.6 + np.sin(t) * 2.3], 1); inn = np.stack([-30 - np.cos(t) * 3.5, 4.9 + np.sin(t) * 1.7], 1)
    for i in range(k):
        for y, s in ((9.0, 1), (9.8, -1)): v = [(inn[i][0], y, inn[i][1]), (inn[i + 1][0], y, inn[i + 1][1]), (q[i + 1][0], y, q[i + 1][1] + .5), (q[i][0], y, q[i][1] + .5)]; K.add(P, v[::s], a_(v)[::s][:, [0, 2]] * .5, [(0, 1, 2), (0, 2, 3)], tint)
        for f, s in ((inn, -1), (q + [0, .5], 1)): v = [(f[i][0], 9.0, f[i][1]), (f[i + 1][0], 9.0, f[i + 1][1]), (f[i + 1][0], 9.8, f[i + 1][1]), (f[i][0], 9.8, f[i][1])]; K.add(P, v[::s], np.zeros((4, 2)), [(0, 1, 2), (0, 2, 3)], TERRA if s > 0 else tint)
        strip((inn[i][0], 8.94, inn[i][1]), (inn[i + 1][0], 8.94, inn[i + 1][1]), GOLD, .05)
    K.box("plain", (-30, 9.0, 6.25), (6.6, .3, 1.34), col=INK, bottom=True); K.sign("halfmoon", (-33.2, 8.83, 6.32), E * 6.4, Z * 1.2, 1.35); K.light((-30, 7.0, 5.6), GOLD, 300, .8); K.light((-30, 11.4, 4.4), CREAMY, 160, .5)
    K.box(P, (-30, 12.6, CURB), (1.9, 2.6, 1.1), col=tint); K.box("plain", (-30, 12.6, CURB + 1.1), (1.8, 2.5, 1.2), col=(.10, .16, .20)); K.box("concrete", (-30, 12.6, CURB + 2.3), (2.6, 3.3, .2), col=TERRA, bottom=True); K.quad("windows", (-30.6, 11.33, 1.35), E * 1.2, Z * .9, (.004, .004, .246, .246), np.full(3, 1.0)); K.light((-30, 10.8, 2.3), CREAMY, 50, .2)
    for s in (-1, 1): K.box("metal", (-30 + s * 1.6, 11.2, CURB), (.3, .3, 1.05), col=(.9, .35, .2)); [K.tube("plain", a_([-30 + s * 1.6, 11.2, 1.1]) + a_([s * .30, 0, .95]) * i * .55, a_([-30 + s * 1.6, 11.2, 1.1]) + a_([s * .30, 0, .95]) * (i + 1) * .55, .05, n=6, col=[(.95, .3, .2), WHITE][i % 2]) for i in range(6)]
    # two stages and the lane between them
    stage(-51, 32, -33, 56, 4, [("e", 4.0, 5.0, 4.6), ("s", 7.0, 4.4, 4.2)], (.95, .88, .78)); stage(-27, 32, -9, 56, 9, [("w", 14.5, 4.6, 4.4), ("s", 9.4, 3.0, 3.6)], (.86, .84, .86))
    x, y = -30., 52.6                                                                                     # the water tower, moon and all
    for dx in (-1, 1):
        for dy in (-1, 1): K.tube("metal", (x + dx * 2.4, y + dy * 2.4, CURB), (x + dx * 1.7, y + dy * 1.7, 15.5), .13, n=6, col=(.80, .82, .84), rows=3); K.quad("col", (x + dx * 2.4 - .2, y + dy * 2.4, CURB), E * .4, Z * 3); K.quad("col", (x + dx * 2.4, y + dy * 2.4 - .2, CURB), N * .4, Z * 3)
        for z0 in (3, 7.4, 11.4): f = lambda z: 2.4 - .7 * z / 15.5; K.line("metal", [(x + dx * f(z0), y - f(z0), z0), (x + dx * f(z0 + 4), y + f(z0 + 4), z0 + 4)], .035, 4, (.7, .7, .74)); K.line("metal", [(x - f(z0), y + dx * f(z0), z0), (x + f(z0 + 4), y + dx * f(z0 + 4), z0 + 4)], .035, 4, (.7, .7, .74))
    rounded(x, y, 15.2, 1, [(0, 1.2, 1.2, 1.2, 1), (.9, 2.9, 2.9, 2.9, 1), (4.6, 2.9, 2.9, 2.9, 1), (5.4, 2.6, 2.6, 2.6, 1), (6.9, .15, .15, .15, 1)], 0, P, (.95, .90, .80), 20); K.tube("metal", (x, y, 16.0), (x, y, 16.12), 3.3, n=20, col=(.6, .6, .64))
    for hu, o in ((E, (x - 2.4, y - 2.96, 16.7)), (W, (x + 2.4, y + 2.96, 16.7)), (S_, (x - 2.96, y + 2.4, 16.7)), (N, (x + 2.96, y - 2.4, 16.7))): K.sign("halfmoon", o, hu * 4.8, Z * .9 * 1.9, 1.1)
    K.box("glow", (x, y, 22.2), (.3, .3, .4), col=(1.6, .3, .25)); K.light((x, y - 4.6, 15.4), GOLD, 200, .6)
    # wardrobe, and the yard in front of it
    K.box(P, (-17, 25.5, 0), (16, 9, 4.4), col=SAGE, seg=1.3); K.box("concrete", (-17, 25.5, 4.4), (16.6, 9.6, .3), col=TERRA, bottom=True, seg=3); K.sign("wardrobe", (-21, 20.96, 3.3), E * 8, Z * .67, 1.0)
    for x in (-23.4, -20.2, -13.8, -10.8): K.quad("windows", (x - .7, 20.97, 1.2), E * 1.4, Z * 1.6, (.504, .254, .746, .496), np.full(3, .95)); K.box("concrete", (x, 20.9, 1.06), (1.7, .2, .14), col=WHITE, bottom=True)
    K.quad("wood", (-17.8, 20.97, CURB), E * 1.7, Z * 2.6, col=(.4, .7, .66)); K.light((-17, 19.6, 3.2), CREAMY, 90, .4)
    for i, x in enumerate((-22.6, -20.6, -13.4)):                                                        # racks of other people's clothes
        y = 18.6; K.line("metal", [(x - .8, y, CURB), (x - .8, y, 1.75), (x + .8, y, 1.75), (x + .8, y, CURB)], .025, 5, (.7, .7, .74)); [K.box("plain", (x - .68 + j * .17, y, .62), (.07, .46, 1.08), .1, [RED, GOLD, AQUA, WHITE, (.4, .2, .5), (.2, .3, .5), ROSE, (.3, .6, .4), INK][(i * 4 + j) % 9], bottom=True) for j in range(9)]
    trailer(-14.6, 13.6, 0, 6.6, "rex"); trailer(-22.0, 13.4, 0, 5.2)
    for x, y, q, c in ((-28.2, 20.4, 1.4, WHITE), (-28.4, 24.2, 1.7, (.62, .80, .78)), (-31.8, 41, 1.5, (.95, .74, .42))): cart_(x, y, q, c)
    # the back lot: his own street, built out of plywood
    bl = [(-50.4, -45.2, "brick_red", (1, 1, 1), 3, "deli"), (-45.2, -40.0, "brick_tan", (1, 1, 1), 2, "kicks"), (-40.0, -35.0, "brick_plum", (1.1, 1, 1.05), 3, "arcade")]
    for x0, x1, mat, c, up, nm in bl:
        h = GF + up * FH; K.quad(mat, (x0, 26, GF), E * (x1 - x0), Z * (h - GF), col=c, seg=1.6); K.glass((x0, 26, 0), E, x1 - x0, GF, up, FH, (.92, .88, .80), .55); K.cornice((x0, 26, 0), E, x1 - x0, h + .1, (.92, .88, .80), False); K.shop((x0, 26, 0), E, x1 - x0, GF, nm, dict(deli=0, kicks=5, arcade=2)[nm], (.16, .14, .20), glow=(1, .8, .6), power=60)
        K.quad("wood", (x1, 26.6, 0), W * (x1 - x0), Z * h, col=(1.25, 1.05, .82), seg=1.7); K.quad("wood", (x0, 26.6, h), E * (x1 - x0), S_ * .6, col=(1.1, .95, .75))
        for x in np.arange(x0 + .4, x1, 1.5): K.box("wood", (x, 26.7, 0), (.09, .16, h), col=(1.2, .95, .7), seg=3); K.line("wood", [(x, 26.7, h * .62), (x, 29.8, CURB)], .05, 4, (1.2, .95, .7)); K.box("concrete", (x, 29.8, CURB), (.4, .6, .22), col=(.8, .78, .75))
    K.quad("wood", (-35, 26, 0), N * .6, Z * (GF + 3 * FH), col=(1.2, 1.0, .8), seg=2); K.quad("wood", (-50.4, 26.6, 0), S_ * .6, Z * (GF + 3 * FH), col=(1.2, 1.0, .8), seg=2)
    pave(-50.6, 23.4, -35, 26, "s", col=(1, .98, .98), seg=1.2); m = lambda x, y, w, d, c: K.quad("plain", (x - w / 2, y - d / 2, CURB + .02), (w, 0, 0), (0, d, 0), col=c, seg=4); [m(-48 + i * 4, 19.2, 2.2, .13, (.98, .76, .32)) for i in range(4)]
    K.tube("metal", (-43, 23.9, CURB), (-43, 23.9, 5.2), .07, n=8, col=(.2, .2, .24)); K.box("metal", (-43, 23.3, 5.15), (.12, 1.4, .1), col=(.2, .2, .24)); K.box("glow", (-43, 22.8, 5.0), (.3, .6, .12), col=(1.5, 1.2, .8), bottom=True); K.light((-43, 22.8, 4.7), (1, .80, .56), 260, .3); K.tube("metal", (-46.6, 24.1, CURB), (-46.6, 24.1, .85), .16, .13, n=10, col=RED)
    stand(-37.2, 17.0, (-43, 26, 3), CREAMY, 180); stand(-48.6, 15.6, (-45, 26, 3), CREAMY, 180); camera(-42.4, 15.2, 1.4)
    for x, y in ((-33.4, 22), (-26.4, 30.4), (-10.6, 31)): dumpster(x, y, 0 if x < -30 else 1.57, (.20, .34, .40))
    for x, y in ((-49, 11.2), (-36.4, 11), (-24, 11), (-10.6, 10.8)): palm(x, y, r.uniform(6, 8)); hedge(x - 1.5, y - .9, x + 1.5, y - .3, .7)


def camera(x, y, yaw, z=CURB):
    c, s = np.cos(yaw), np.sin(yaw); Q = lambda a, b, h: a_([x + a * c - b * s, y + a * s + b * c, z + h])
    for a in (-.45, .45):
        for b in (-.35, .35): K.tube("plain", Q(a, b - .05, .12), Q(a, b + .05, .12), .12, n=9, col=INK)
    K.box("metal", Q(0, 0, .2), (1.2, .9, .1), yaw, (.5, .5, .55), bottom=True); K.tube("metal", Q(0, 0, .3), Q(0, 0, 1.25), .09, .07, n=8, col=(.4, .4, .45)); K.box("plain", Q(0, 0, 1.25), (.75, .3, .38), yaw, INK, bottom=True); K.tube("plain", Q(.36, 0, 1.44), Q(.72, 0, 1.44), .12, .15, n=12, col=(.22, .22, .26)); K.tube("glow", Q(.71, 0, 1.44), Q(.73, 0, 1.44), .11, n=12, col=(.25, .32, .5))
    for a in (-.2, .22): K.tube("plain", Q(a, -.06, 1.82), Q(a, .06, 1.82), .20, n=14, col=(.24, .24, .28))
    K.box("glow", Q(-.3, .16, 1.55), (.05, .02, .05), yaw, (1.8, .2, .2))


def stages():
    """What is going on inside: a hotel lobby with three walls, and a room made of screens."""
    # Stage 4: TWO OF ME
    x0, x1, y1 = -49, -35, 54.6; z = CURB + .02
    for i in range(14):
        for j in range(9): K.quad("plain", (x0 + i, 45.4 + j, z + .10), E, N, col=((.86, .80, .70) if (i + j) % 2 else (.26, .20, .24)), seg=1)
    K.quad("wood", (x0, 45.4, CURB), E * 14, Z * .12, col=(.7, .5, .4))
    wallp = (.36, .52, .50); K.box(P, ((x0 + x1) / 2, y1, z), (14, .2, 4.6), col=wallp, seg=1.1); K.box(P, (x0, 50.1, z), (.2, 9.0, 4.6), col=wallp, seg=1.1); K.box(P, (x1, 50.1, z), (.2, 9.0, 4.6), col=wallp, seg=1.1)
    for x in np.arange(x0 + .6, x1, .8): K.quad("plain", (x, y1 - .115, z + 1.2), E * .12, Z * 3.3, col=(.90, .74, .42), seg=4)
    K.box("wood", ((x0 + x1) / 2, y1 - .16, z), (14, .14, 1.15), col=(.62, .34, .26)); K.box("wood", (x0 + .16, 50.1, z), (.14, 9, 1.15), col=(.62, .34, .26)); K.box("wood", (x1 - .16, 50.1, z), (.14, 9, 1.15), col=(.62, .34, .26))
    for x in (-46, -38): K.quad("plain", (x - 1.1, y1 - .24, z + .1), E * 2.2, Z * 2.9, col=(.66, .36, .26)); K.quad("lobby", (x - .9, y1 - .26, z + .15), E * 1.8, Z * 2.6, (.06 if x < -42 else .56, .1, .15 if x < -42 else .65, .72), np.full(3, .8)); K.box("glow", (x - 1.5, y1 - .3, z + 2.2), (.24, .16, .4), col=a_(GOLD) * 1.3, bottom=True); K.box("glow", (x + 1.5, y1 - .3, z + 2.2), (.24, .16, .4), col=a_(GOLD) * 1.3, bottom=True)
    K.box("wood", (-42, 52.6, z + .1), (4.4, 1.0, 1.1), col=(.50, .24, .20)); K.box("plain", (-42, 52.6, z + 1.2), (4.7, 1.2, .08), col=(.95, .92, .86), bottom=True); K.tube("plain", (-41, 52.5, z + 1.28), (-41, 52.5, z + 1.36), .12, n=12, col=(.95, .8, .4)); potted(-47.6, 53.2, z + .1, 1.3); potted(-36.4, 53.2, z + .1, 1.3)
    K.quad("plain", (-43.4, 46.0, z + .115), E * 2.8, N * 6.0, col=(.70, .16, .20), seg=1)
    for (x, y), c in zip(((-46, 47.2), (-42, 49.6), (-38, 47.2)), (RED, GOLD, AQUA)): K.box("glow", (x, y, z + .105), (.62, .13, .012), .5, a_(c) * 1.1); K.box("glow", (x, y, z + .107), (.13, .62, .012), .5, a_(c) * 1.1)      # hit your marks
    K.box("glow", (-42, 54.3, z + 3.2), (3.4, .12, .9), col=(1.0, .75, .4)); K.box("plain", (-42, 54.24, z + 3.24), (3.2, .06, .82), col=(.30, .10, .12))
    camera(-42, 40.6, np.pi / 2, z); camera(-46.4, 41.8, 1.2, z); [K.box("metal", (-42 + s * .36, 40.4, z), (.05, 5.4, .05), col=(.7, .7, .74)) for s in (-1, 1)] and None; [K.box("wood", (-42, 38 + i * .8, z), (1.1, .14, .03), col=(.8, .6, .4)) for i in range(7)]
    for x, y, t in ((-48.2, 42.6, (-46, 49, 1)), (-36.2, 42.4, (-38, 49, 1)), (-44.8, 43.2, (-42, 50, 1))): stand(x, y, t, (1, .88, .70), 210, z)
    K.box("wood", (-39.4, 39.2, z), (.6, .5, .5), 1.4, (.7, .5, .36)); K.box("plain", (-39.4, 39.2, z + .5), (.62, .52, .06), 1.4, INK); K.box("plain", (-39.35, 38.95, z + .7), (.62, .05, .34), 1.4 - 1.57 + 1.57, INK); K.sign("quiet", (-44.8, 31.96, 4.9), E * 1.6, Z * .8, 1.6); K.sign("live", (-33 + .32, 36.0 + 5.6, 4.9), N * 1.6, Z * .8, 1.6)
    for x, y in ((-49.6, 36.4), (-49.6, 38.0), (-49.4, 34.4)): K.box("plain", (x, y, z), (1.2, .9, .9), .1, (.20, .20, .24)); K.box("metal", (x, y, z + .9), (1.22, .92, .05), .1, (.6, .6, .65))
    table(-36.0, 35.0); [K.tube("plain", (-36.2 + i * .16, 35.0, CURB + .78), (-36.2 + i * .16, 35.0, CURB + .90), .05, n=8, col=WHITE) for i in range(4)]; K.light((-42, 47.5, 6.4), (1, .86, .70), 700, .8); K.light((-42, 36.5, 6.2), (.72, .76, 1), 420, .8); K.light((-48, 36, 5.6), (1, .84, .66), 220, .6); K.light((-36, 36, 5.6), (.72, .76, 1), 220, .6)
    # Stage 9: every wall is looking at you
    cx, cy, R_ = -18., 43., 6.6; H = 4.8; n = 28; gap = lambda q: abs((q + np.pi / 2 + np.pi) % (2 * np.pi) - np.pi) < .34 or abs((q - 1.05 + np.pi) % (2 * np.pi) - np.pi) < .24
    K.tube("plain", (cx, cy, z), (cx, cy, z + .03), R_ + .1, n=40, col=(.07, .07, .09))
    for i in range(n):
        a, b = i / n * 2 * np.pi, (i + 1) / n * 2 * np.pi; f = lambda q, d=0.: a_([cx + np.cos(q) * (R_ + d), cy + np.sin(q) * (R_ + d), z])
        if gap((a + b) / 2): continue
        K.quad("leds", f(b) + Z * .25, f(a) - f(b), Z * H, (0, 0, 1, 1)); K.quad("plain", f(a, .22), f(b, .22) - f(a, .22), Z * (H + .4), col=(.12, .12, .15)); K.quad("plain", f(b, 0) + Z * (H + .25), f(a) - f(b), Z * .15, col=(.3, .3, .35)); K.quad("plain", f(b) , f(a) - f(b), Z * .25, col=(.05, .05, .07))
        K.box("metal", f((a + b) / 2, .45), (.10, .5, H - .4), (a + b) / 2, (.35, .35, .40), top=False, seg=3)
    for q in (-np.pi / 2 - .36, -np.pi / 2 + .36, 1.05 - .27, 1.05 + .27): p = a_([cx + np.cos(q) * R_, cy + np.sin(q) * R_, z]); K.box("plain", p, (.5, .16, H + .45), q, (.10, .10, .13)); K.box("glow", p + Z * .3, (.06, .20, H - .1), q, (.55, .80, 1.3))
    K.tube("metal", (cx, cy, z), (cx, cy, z + .22), 1.5, n=28, col=(.75, .78, .85)); K.tube("glow", (cx, cy, z + .15), (cx, cy, z + .19), 1.53, n=28, col=(.55, .85, 1.4)); K.tube("plain", (cx, cy, z + .22), (cx, cy, z + .24), 1.36, n=28, col=(.86, .88, .92))
    for i in range(16):                                                                                  # sixteen lenses on a hoop, all pointed at the same chair
        q = i / 16 * 2 * np.pi; p = a_([cx + np.cos(q) * 2.0, cy + np.sin(q) * 2.0, z + 3.3]); K.box("plain", p, (.22, .16, .20), q, INK, bottom=True); K.tube("glow", p + a_([-np.cos(q) * .1, -np.sin(q) * .1, .1]), p + a_([-np.cos(q) * .15, -np.sin(q) * .15, .1]), .06, n=8, col=(.4, .7, 1.5)); q2 = (i + 1) / 16 * 2 * np.pi; K.line("metal", [p + Z * .28, (cx + np.cos(q2) * 2.0, cy + np.sin(q2) * 2.0, z + 3.58)], .04, 5, (.7, .72, .78))
        if i % 4 == 0: K.line("metal", [p + Z * .28, p + Z * 4.6], .02, 4, (.4, .4, .45))
    for q in np.linspace(0, 2 * np.pi, 5)[:-1] + .4: K.light((cx + np.cos(q) * 3.8, cy + np.sin(q) * 3.8, 3.4), (.66, .80, 1), 300, .8); K.light((cx + np.cos(q) * 8.6, cy + np.sin(q) * 8.0, 5.6), (.62, .70, 1), 170, .6)
    part("x", 51.4, -26.7, -9.3, 8.6, [(-12.4, -10.8, 0, 2.4)], .2, (P, (.30, .30, .36)), (P, (.36, .34, .40)), CURB)
    K.sign("mirr", (-20.6, 51.24, 6.2), E * 5.2, Z * 1.3, 1.3); K.light((-18, 50.2, 5.4), (.6, .8, 1), 90, .5)
    for x in np.arange(-25.6, -13.5, 1.9):                                                               # the archive: him, in tins, with dates on
        K.box("metal", (x, 55.2, CURB), (1.8, .5, .06), col=(.4, .42, .48)); [K.box("metal", (x + s * .88, 55.2, CURB), (.05, .5, 2.6), col=(.4, .42, .48)) for s in (-1, 1)]
        for k in range(4): K.box("metal", (x, 55.2, CURB + .55 + k * .62), (1.8, .5, .04), col=(.5, .52, .58), bottom=True); [K.tube("metal", (x - .6 + j * .4, 55.15, CURB + .59 + k * .62), (x - .6 + j * .4, 55.15, CURB + .59 + k * .62 + r.choice([.10, .2, .3])), .18, n=12, col=[(.85, .85, .9), (.75, .70, .62), (.62, .70, .80)][int(r.integers(0, 3))]) for j in range(4) if r.random() < .85]
    K.light((-22, 53.2, 3.8), (.76, .88, 1), 260, .4); K.light((-14, 53.2, 3.8), (.76, .88, 1), 260, .4); K.tube("plain", (-24.6, 53.0, z), (-24.6, 53.0, z + .95), .36, .30, n=16, col=(.92, .94, .98)); K.light((-24.6, 53.0, 2.6), (.75, .88, 1.1), 50, .2)
    for x in (-23.6, -13.2):                                                                             # desks for the people who look at him all day
        K.box("plain", (x, 34.6, z), (3.0, .9, .78), col=(.16, .16, .20)); K.box("metal", (x, 34.6, z + .78), (3.2, 1.0, .05), col=(.7, .72, .78), bottom=True)
        for i in range(3): K.box("plain", (x - .95 + i * .95, 34.9, z + .9), (.82, .06, .54), col=INK, bottom=True); K.quad("leds", (x - 1.32 + i * .95, 34.86, z + .94), E * .74, Z * .46, (0, 0, .5, .5))
        K.light((x, 34.0, 1.9), (.6, .8, 1), 40, .3)
    K.light((-18, 34.4, 6.0), (.74, .84, 1), 460, .8)


# ---- the Moonbeam ---------------------------------------------------------------------------------------------
def moonbeam():
    PLAN["blocks"].append((21, 17, 39, 27)); K.quad("asphalt", (9, 9, CURB + .004), (42, 0, 0), (0, 47, 0), tile=5, col=(1.35, 1.2, 1.05), seg=1.0)
    x0, w, y, z, h = 15., 30., 53.0, 4.4, 14.4
    K.box("plain", (x0 + w / 2, y + .5, z - .4), (w + 1.2, .9, h + .8), col=(.96, .94, .90), bottom=True, seg=2.4); K.quad("reel", (x0, y, z), E * w, Z * h, (0, 0, 1, 1)); K.light((x0 + w / 2, y - 7, z + 5), (.72, .80, 1.0), 900, 4)
    for x in np.arange(x0 + 1, x0 + w, 5.6): K.box("metal", (x, y + 1.3, 0), (.35, .5, z + h), col=(.70, .32, .24), seg=3); K.line("metal", [(x, y + 1.4, z + h - 2), (x, y + 2.8, .2)], .10, 5, (.70, .32, .24)); [K.line("metal", [(x, y + 1.4, q), (min(x + 5.6, x0 + w - .4), y + 1.4, q + 4.2)], .05, 4, (.62, .30, .24)) for q in (4.6, 9.2, 13.4)]
    K.quad("lot", (x0 + w - 2, y + .97, z + 6.6), W * 26, Z * 4.9, (.002, .191, .498, .373), np.full(3, 1.4)); K.light((x0 + w / 2, y + 5, z + 8), AQUA, 420, 1.5); [K.quad("plain", (x0 + w + .5 - i * 2.6, y + .96, z), W * 1.3, Z * 5.4, col=[TERRA, (.95, .82, .5)][i % 2], seg=3) for i in range(12)]
    strip((x0 - .4, y - .02, z - .3), (x0 + w + .4, y - .02, z - .3), AQUA, .07); strip((x0 - .4, y - .02, z + h + .3), (x0 + w + .4, y - .02, z + h + .3), ROSE, .07)
    for x in (x0 - .1, x0 + w + .1): K.quad("col", (x - .3, y, 0), E * .6, Z * 5)
    # rows with a speaker for every car
    for j, yy in enumerate((33.4, 39.6, 45.6)):
        K.quad("concrete", (12, yy - .5, CURB + .006), E * 36, N * 1.0, col=(.95, .86, .76), seg=1.3)
        for x in np.arange(13.6, 48, 5.6): K.tube("metal", (x, yy, CURB), (x, yy, 1.25), .045, n=6, col=(.86, .84, .80)); [K.box("plain", (x + s * .16, yy, 1.12), (.20, .13, .28), col=[AQUA, ROSE, GOLD][j]) for s in (-1, 1)]; [K.quad("plain", (x + 2.75, yy - 5.2, CURB + .012), E * .1, N * 4.6, col=(.95, .92, .86), seg=5)]
    # the snack bar, which is also the projection booth, which is also where they live now
    H = 3.7; zf = CURB; tint = (.92, .80, .62); teal = (.28, .58, .58)
    part("x", 17.1, 21, 39, H, [(23.0, 24.4, 0, 2.3), (27, 35, 1.1, 2.5)], .24, (P, teal), (P, (.96, .88, .76)), zf); part("y", 21.1, 17, 27, H, [], .24, (P, teal), (P, (.96, .88, .76)), zf); part("y", 38.9, 17, 27, H, [(19.0, 21.4, 0, 2.6)], .24, (P, teal), (P, (.96, .88, .76)), zf)
    part("x", 26.9, 21, 39, H, [(22.6, 26.4, 0, 2.8), (28.0, 37.6, 1.05, 2.8)], .24, (P, (.96, .88, .76)), (P, teal), zf)
    for i in range(18):
        for j in range(10): K.quad("plain", (21 + i, 17 + j, zf + .012), E, N, col=((.90, .84, .74) if (i + j) % 2 else (.70, .28, .24)), seg=1)
    K.quad(P, (21, 27, zf + H - .02), E * 18, S_ * 10, col=(.95, .90, .82), seg=1.5)
    t = zf + H; K.add("plain", [(19.4, 15.6, t + 1.5), (40.6, 15.6, t + .1), (40.6, 29.6, t + .1), (19.4, 29.6, t + 1.5)], np.zeros((4, 2)), [(0, 1, 2), (0, 2, 3)], WHITE); K.add("plain", [(19.4, 29.6, t + 1.2), (40.6, 29.6, t - .2), (40.6, 15.6, t - .2), (19.4, 15.6, t + 1.2)], np.zeros((4, 2)), [(0, 1, 2), (0, 2, 3)], (.85, .70, .55))
    for (a, b, c, d) in (((19.4, 15.6, 1.2), (40.6, 15.6, -.2), .3, 0), ((40.6, 29.6, -.2), (19.4, 29.6, 1.2), .3, 0), ((19.4, 29.6, 1.2), (19.4, 15.6, 1.2), .3, 0), ((40.6, 15.6, -.2), (40.6, 29.6, -.2), .3, 0)): a, b = a_(a) + Z * t, a_(b) + Z * t; K.add("plain", [a, b, b + Z * c, a + Z * c], np.zeros((4, 2)), [(0, 1, 2), (0, 2, 3)], RED); strip(a + Z * .02, b + Z * .02, ROSE, .05)
    for k, (o, hu, w_) in enumerate((((21, 17, t), E, 18), ((39, 27, t), W, 18))): hh = 1.4; K.add(P, [a_(o), a_(o) + hu * w_, a_(o) + hu * w_ + Z * (.0 if k == 0 else 1.2), a_(o) + Z * (1.2 if k == 0 else 0)], a_([[0, 0], [9, 0], [9, .1], [0, .6]]), [(0, 1, 2), (0, 2, 3)], teal)
    K.box(P, (24, 22, t), (4.4, 4.4, 3.2), col=tint, seg=1.2); K.box("concrete", (24, 22, t + 3.2), (4.9, 4.9, .2), col=TERRA, bottom=True); K.quad("plain", (23.2, 24.22, t + 1.7), E * 0 + W * -1.6, Z * .7, col=(.9, .95, 1.2)); K.box("glow", (24, 24.24, t + 1.7), (1.3, .06, .6), col=(1.3, 1.45, 1.8), bottom=True)      # where the picture comes out
    K.box("plain", (33.4, 16.0, t + .9), (9.6, .3, 1.9), col=INK, bottom=True); K.sign("moonbeam", (28.75, 15.83, t + .96), E * 9.3, Z * 1.76, 1.45); K.light((33, 13.4, t + 1.0), AQUA, 260, .8)
    for i in range(12): q = i / 12 * 6.283; L = 1.5 if i % 2 else .9; c = a_([40.4, 16.2, t + 3.6]); K.line("glow", [c, c + a_([np.cos(q) * L, 0, np.sin(q) * L])], .035, 4, a_(GOLD) * 1.4); K.tube("glow", c + a_([np.cos(q) * L, -.08, np.sin(q) * L]), c + a_([np.cos(q) * L, .08, np.sin(q) * L]), .10, n=8, col=a_(ROSE) * 1.5)
    K.tube("metal", (40.4, 16.2, 0), (40.4, 16.2, t + 3.6), .10, n=8, col=(.8, .8, .84))
    # inside: a counter, a popcorn machine nobody may touch, screens, a sofa out of a car
    K.box("wood", (33, 25.0, zf), (8.6, .9, 1.0), col=(.75, .36, .28)); K.box("plain", (33, 25.0, zf + 1.0), (8.9, 1.1, .07), col=WHITE, bottom=True); [K.box("plain", (29.2 + i * 1.1, 24.52, zf + .2), (.9, .04, .6), col=[GOLD, TERRA][i % 2]) for i in range(8)]
    K.box("plain", (30.2, 25.0, zf + 1.07), (.95, .75, .4), col=RED); K.box("glow", (30.2, 25.0, zf + 1.47), (.85, .65, .7), col=(1.3, .95, .5)); K.box("plain", (30.2, 25.0, zf + 2.17), (.95, .75, .2), col=RED); K.light((30.2, 24.2, 2.6), GOLD, 90, .3); [K.tube("plain", (35 + i * .3, 25.1, zf + 1.07), (35 + i * .3, 25.1, zf + 1.32), .08, .10, n=8, col=[RED, WHITE][i % 2]) for i in range(6)]
    K.box("wood", (27.6, 18.0, zf), (4.2, .8, .76), col=(.60, .42, .34)); [(K.box("plain", (26.2 + i * 1.35, 17.8, zf + .95), (1.15, .08, .70), col=INK, bottom=True), K.quad("glow", (26.2 + i * 1.35 + .52, 17.85, zf + 1.0), W * 1.04, Z * .6, (0, 0, 1, 1), [(.15, .6, .7), (.2, .3, .9), (.7, .25, .6)][i])) for i in range(3)]; K.light((27.6, 18.9, 1.9), AQUA, 70, .3)
    K.box("plain", (35.6, 18.3, zf), (3.4, 1.0, .42), col=(.52, .12, .16)); K.box("plain", (35.6, 17.75, zf + .42), (3.4, .3, .62), col=(.60, .14, .18)); K.quad("plain", (33, 19.6, zf + .02), E * 5, N * 3.4, col=(.20, .24, .40), seg=1); K.box("wood", (35.6, 20.4, zf), (1.6, .7, .42), col=(.62, .44, .34))
    K.box("metal", (21.9, 25.6, zf), (.9, .85, 2.0), col=(.40, .68, .66)); potted(37.9, 25.4, zf, 1.0); potted(21.9, 18.2, zf, 1.1); K.sign("poster1", (21.24, 24.0, zf + 1.1), S_ * 1.0, Z * 1.5, .6); K.sign("rex", (21.24, 22.4, zf + 1.1), S_ * 1.1, Z * 1.47, .6); K.sign("two", (21.24, 20.8, zf + 1.1), S_ * 1.1, Z * 1.47, .6)
    for x in (25, 30, 35): K.tube("glow", (x, 21.6, zf + H - .7), (x, 21.6, zf + H - .3), .30, .10, n=12, col=(1.5, 1.05, .6)); K.light((x, 21.6, zf + H - 1.1), (1, .82, .58), 130, .3)
    bulbs((21.3, 17.4, zf + 3.4), (38.6, 26.6, zf + 3.4), .5, (WARM, ROSE, AQUA), 21, 60)
    # the way in, off the boulevard
    for x in (17.6, 44.4): K.box(P, (x, 11.2, CURB), (2.0, 2.4, 2.6), col=(.95, .86, .62)); K.box("concrete", (x, 11.2, CURB + 2.6), (2.8, 3.2, .18), col=RED, bottom=True); K.quad("windows", (x - .6, 9.98, 1.3), E * 1.2, Z * 1.0, (.254, .004, .496, .246), np.full(3, 1.0)); K.light((x, 9.4, 2.5), CREAMY, 60, .2)
    K.box("metal", (30.5, 9.9, CURB), (.4, .4, 9.0), col=(.85, .84, .80)); K.box("plain", (30.5, 9.9, 6.2), (8.6, .4, 1.8), col=INK, bottom=True); K.sign("moonbeam", (26.35, 9.68, 6.28), E * 8.3, Z * 1.62, 1.5); K.box("plain", (30.5, 9.9, 3.9), (7.0, .35, 1.9), col=WHITE, bottom=True); K.sign("showing2", (27.1, 9.71, 3.96), E * 6.8, Z * 1.78, .75); K.light((30.5, 8.2, 5.8), AQUA, 300, .8)
    q0 = a_([30.5, 9.9, 9.2]); [K.tube("glow", q0 + a_([np.cos(t) * 1.3, 0, 1.3 + np.sin(t) * 1.3]), q0 + a_([np.cos(t + .32) * 1.3, 0, 1.3 + np.sin(t + .32) * 1.3]), .10, n=6, col=a_(GOLD) * 1.5) for t in np.arange(.9, 5.4, .32)]; [K.tube("glow", q0 + a_([.35 + np.cos(t) * 1.0, 0, 1.45 + np.sin(t) * 1.0]), q0 + a_([.35 + np.cos(t + .3) * 1.0, 0, 1.45 + np.sin(t + .3) * 1.0]), .08, n=6, col=a_(GOLD) * 1.3) for t in np.arange(1.2, 5.0, .3)]
    for a, b in (((9.2, 9.2), (9.2, 56)), ((50.8, 56), (50.8, 9.2)), ((9.2, 56), (50.8, 56))): a, b = a_([*a, CURB], float), a_([*b, CURB], float); m, L = (a + b) / 2, np.linalg.norm(b - a); d = (b - a) / L; K.box("wood", m, (L if abs(d[0]) > .5 else .14, L if abs(d[1]) > .5 else .14, 2.1), col=(.95, .74, .54), seg=1.3); [K.box("wood", a + d * q, (.2, .2, 2.4), col=(.7, .5, .4)) for q in np.arange(0, L, 4.6)]
    for a, b in (((19, 9.6), (27.4, 9.6)), ((33.6, 9.6), (43, 9.6))): hedge(a[0], a[1] - .4, b[0], b[1] + .4, .9)
    for x, y in ((10.6, 20), (10.6, 40), (49.4, 26), (49.4, 46), (20, 15), (42.6, 28.4)): palm(x, y, r.uniform(7, 10))
    bulbs((21, 27.6, 4.6), (13.6, 45.6, 3.6), .8, (WARM, ROSE), 19, 0); bulbs((39, 27.6, 4.2), (47.2, 45.6, 3.6), .8, (WARM, AQUA), 19, 0); dumpster(41.6, 19.6, 1.57); K.tube("metal", (13.6, 45.6, 0), (13.6, 45.6, 3.7), .05, n=6, col=WHITE); K.tube("metal", (47.2, 45.6, 0), (47.2, 45.6, 3.7), .05, n=6, col=WHITE)


# ---- the boulevard and behind it ------------------------------------------------------------------------------
def boulevard():
    # the Palisade
    x0, y0, x1, y1 = 11., -34., 28., -13.; H = 13.; PLAN["blocks"].append((9, y0, x1, -10)); c = (x0 + x1) / 2; tq = (.36, .64, .62); K.quad("sidewalk", (9, -13, CURB), E * 19, N * 3, col=(1.1, .8, .76), seg=1.2); K.quad("sidewalk", (9, -34, CURB), E * 2, N * 21, col=(1.05, .96, .9))
    K.box(P, (c, (y0 + y1) / 2, 0), (x1 - x0, y1 - y0, H), col=BONE, seg=1.5); K.box("concrete", (c, (y0 + y1) / 2, H), (x1 - x0 + .5, y1 - y0 + .5, .4), col=tq, bottom=True, seg=3)
    for i, x in enumerate(np.linspace(x0 + 1.0, x1 - 1.0, 9)): k = 1 - abs(i - 4) / 4; K.box(P, (x, y1 + .25, 5.4), (1.1, .5, H - 5.4 + .8 + k * 3.4), col=tq if i % 2 else BONE, seg=1.3); strip((x, y1 + .54, 5.6), (x, y1 + .54, H + .5 + k * 3.4), [ROSE, GOLD][i % 2], .05)
    K.box("plain", (c, y1 + 1.8, 4.1), (14.6, 3.6, 1.5), col=(.24, .10, .14), bottom=True); K.quad("glow", (c - 7.1, y1 + 3.4, 4.08), E * 14.2, S_ * 3.2, (0, 0, 1, 1), (1.15, .92, .6)); K.sign("showing2", (c + 3.0, y1 + 3.62, 4.18), W * 6.0, Z * 1.34, .95)
    for a, b in (((c - 7.3, y1 + 3.64), (c + 7.3, y1 + 3.64)), ((c - 7.34, y1), (c - 7.34, y1 + 3.6)), ((c + 7.34, y1), (c + 7.34, y1 + 3.6))):
        for z in (4.2, 5.52):
            a3, b3 = a_([*a, z]), a_([*b, z]); L = np.linalg.norm(b3 - a3); [K.box("glow", a3 + (b3 - a3) * i / int(L / .42), (.12, .12, .12), col=a_(GOLD) * (1.6 if i % 2 else 1.1), bottom=True) for i in range(int(L / .42) + 1)]
    K.sign("palisade", (c + 5.6, y1 + .56, 6.3), W * 11.2, Z * 2.1, 1.5); K.light((c, y1 + 2.4, 3.2), GOLD, 420, 1.0); K.light((c, y1 + 4.2, 7.6), ROSE, 340, 1.0)
    bx = x1 + .1; K.box("plain", (bx - .9, y1 + 1.2, 6.6), (.5, 2.3, 12.4), col=(.40, .10, .16), bottom=True, seg=3)                                        # the blade
    for i in range(8): [K.quad("lot", (bx - .9 + s * .27, y1 + 1.2 - s * .72, 17.2 - i * 1.36), N * 1.44 * s, Z * 1.2, letter(i), np.full(3, 1.3)) for s in (-1, 1)]
    [strip((bx - .9 + s * .27, y1 + 1.2 + q, 6.8), (bx - .9 + s * .27, y1 + 1.2 + q, 18.8), GOLD, .05) for s in (-1, 1) for q in (-1.05, 1.05)]; K.light((bx + 1.6, y1 + 1.6, 12), ROSE, 260, 1.0)
    K.box("plain", (c, y1 + 1.3, CURB), (2.0, 1.8, 1.1), col=(.62, .18, .20)); K.box("glow", (c, y1 + 1.3, CURB + 1.1), (1.8, 1.6, 1.15), col=(1.0, .72, .42)); K.box("plain", (c, y1 + 1.3, CURB + 2.25), (2.2, 2.0, .3), col=tq, bottom=True)
    for x in (c - 6.4, c - 4.6, c + 4.6, c + 6.4): K.sign("rex" if abs(x - c) > 5 else "two", (x + .6, y1 + .06, 1.0), W * 1.2, Z * 1.6, .85); K.box("metal", (x, y1 + .03, .92), (1.36, .05, 1.76), col=(.9, .7, .36), bottom=True)
    for x in (c - 2.6, c + 2.6): K.box("plain", (x, y1 + .05, CURB), (2.0, .1, 2.7), col=(.55, .16, .16)); K.quad("lobby", (x + .9, y1 + .12, .4), W * 1.8, Z * 2.3, (.36 if x < c else .86, .1, .44 if x < c else .94, .75), np.full(3, .9))
    K.quad("plain", (c - 1.2, -12.9, CURB + .014), E * 2.4, N * 3.6, col=(.66, .12, .16), seg=1)
    # its neighbours
    house(28, -30, 38, -10, 2, P, ROSY, WHITE, "n", ("faux", 5, INK, None, CREAMY), "")
    # the Comet: a roof that is leaving without the building
    PLAN["blocks"].append((39, -24, 51, -11)); K.box(P, (45, -18.2, 0), (11.6, 11.6, .9), col=(.30, .56, .56), seg=1.2); K.box("plain", (45, -18.2, .9), (11.2, 11.2, 2.4), col=(.10, .12, .16))
    for (o, hu, w_) in (((50.62, -12.58, 0), W, 11.2), ((39.38, -12.58, 0), S_, 11.2), ((50.62, -23.8, 0), N, 11.2)): nn = np.cross(hu, Z); [K.quad("rooms", a_(o, float) + hu * (i * 2.24 + .1) + nn * .03 + Z * 1.0, hu * 2.04, Z * 2.2, (i * .35 + .1, 7.02, i * .35 + .42, 7.98), np.full(3, .92)) for i in range(5)]; [K.box("metal", a_(o, float) + hu * i * 2.24 + nn * .05 + Z * .9, (.12, .12, 2.4), col=(.92, .92, .92)) for i in range(6)]
    f = lambda x, y: 3.5 + ((x - 39) / 12) ** 2 * 2.6 + abs(y + 18.2) * .05; gx, gy = np.linspace(36.8, 53.4, 12), np.linspace(-26, -10.6, 6); v = a_([[x, y, f(x, y)] for x in gx for y in gy])
    for d, col, flip in ((.34, RED, 0), (0, (.98, .90, .74), 1)): q = [(i * 6 + j, (i + 1) * 6 + j, (i + 1) * 6 + j + 1, i * 6 + j + 1) for i in range(11) for j in range(5)]; q = [t[::-1] for t in q] if flip else q; K.add("plain", v + [0, 0, d], v[:, :2], [t for a, b, c_, e in q for t in ((a, b, c_), (a, c_, e))], col)
    for a, b in [(v[i * 6 + 5], v[(i + 1) * 6 + 5]) for i in range(11)] + [(v[66 + j], v[67 + j]) for j in range(5)] + [(v[j], v[j + 1]) for j in range(5)] + [(v[i * 6], v[(i + 1) * 6]) for i in range(11)]: K.add("plain", [a, b, b + Z * .34, a + Z * .34], np.zeros((4, 2)), [(0, 1, 2), (0, 2, 3)], WHITE); strip(a + Z * .1, b + Z * .1, AQUA, .05)
    K.box("plain", (44.4, -11.3, 5.0), (8.6, .3, 1.7), col=INK, bottom=True); K.sign("comet", (48.6, -11.13, 5.05), W * 8.4, Z * 1.58, 1.4); [K.box("metal", (x, -11.3, 3.7), (.14, .14, 1.4), col=WHITE) for x in (41, 44.4, 47.8)]; K.light((45, -10.2, 3.2), AQUA, 330, .8); K.light((45, -11.4, 2.2), CREAMY, 150, .5); K.light((38.0, -18, 2.2), CREAMY, 120, .5)
    s0 = a_([52.6, -11.4, 0]); K.tube("metal", s0, s0 + Z * 10, .14, n=8, col=(.86, .86, .88))
    for i in range(14): q = i / 14 * 6.283; L = 1.7 if i % 2 else 1.05; c3 = s0 + Z * 10; K.line("glow", [c3, c3 + a_([np.cos(q) * L * .7, np.cos(q) * L * .7, np.sin(q) * L])], .045, 4, a_(GOLD) * 1.5)
    [K.line("glow", [s0 + Z * (10 + i * .3) + a_([-.6 - i * .2, -.6 - i * .2, 0]), s0 + Z * (8.8 + i * .5) + a_([-3.4 + i * .5, -3.4 + i * .5, 0])], .05, 4, a_([ROSE, AQUA, GOLD][i]) * 1.4) for i in range(3)]; K.light(s0 + a_([-1, 1.4, 9]), GOLD, 200, .6)
    # behind: parking, a truck that sells tacos, a wall somebody painted
    K.quad("asphalt", (9, -42, CURB + .004), E * 42, N * 8, tile=5, col=(1.3, 1.18, 1.05), seg=1.1); K.quad("asphalt", (28, -34, CURB + .004), E * 23, N * 24, tile=5, col=(1.3, 1.18, 1.05), seg=1.3)
    K.quad("plain", (12.3, -34.02, .7), E * 14.6, Z * 7.0, col=(.95, .90, .80)); wall_art(12.6, 26.6, -34.05)
    [K.quad("plain", (31 + i * 3.1, -33.6, CURB + .014), E * .1, N * 4.4, col=(.95, .92, .86), seg=5) for i in range(7)]
    truck(17.0, -39.4, np.pi); [table(12.6 + i * 3.4, -36.4, [(.86, .22, .22), (.95, .72, .25), (.2, .55, .55)][i]) for i in range(3)]; bulbs((10.6, -35, 4.0), (25.6, -35, 4.2), .8, (WARM, ROSE, AQUA), 21, 150); bulbs((10.6, -41, 4.0), (25.6, -41, 4.2), .8, (WARM, GOLD), 21, 120); [K.tube("metal", (x, y, 0), (x, y, 4.2), .05, n=6, col=WHITE) for x in (10.6, 25.6) for y in (-35.0, -41.0)]
    # and the shops on Alameda
    house(9, -56, 22, -42, 1, P, (.96, .74, .80), WHITE, "s", ("dozen", 4, (.42, .14, .22), None, ROSE), "ew"); house(22, -56, 36, -42, 2, "brick_white", (1.05, .92, .84), WHITE, "s", ("vintage", 5, (.30, .18, .12), ((.86, .52, .28), WHITE), GOLD), ""); house(36, -56, 51, -42, 3, P, CLAY, BONE, "s", ("golden", 7, (.24, .12, .10), None, GOLD), "e")
    dx, dy, dz = 15.5, -53.6, GF + FH + 2.7; n, m = 26, 12; v = [(dx + np.cos(a) * (2.5 + 1.05 * np.cos(b)), dy + np.sin(b) * 1.05, dz + 2.5 + np.sin(a) * (2.5 + 1.05 * np.cos(b))) for a in np.linspace(0, 6.283, n + 1) for b in np.linspace(0, 6.283, m + 1)]; F = [t for i in range(n) for j in range(m) for t in ((i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1), (i * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1))]      # thirteen feet of doughnut
    v = a_(v); K.add("plain", v, np.zeros((len(v), 2)), F, (.86, .58, .32)); k = v.copy(); q = k - a_([dx, dy, dz + 2.5]); k = k + q / np.linalg.norm(q, axis=1, keepdims=True) * .0; ice = [t for t in F if np.mean(v[list(t), 1]) < dy - .15]; w_ = v.copy(); w_[:, 1] -= .10; K.add("plain", w_, np.zeros((len(v), 2)), ice, (.98, .46, .62))
    for i in range(70): a, b = r.uniform(0, 6.283), r.uniform(-2.5, -.65); p = a_([dx + np.cos(a) * (2.5 + 1.05 * np.cos(b)), dy + np.sin(b) * 1.05 - .13, dz + 2.5 + np.sin(a) * (2.5 + 1.05 * np.cos(b))]); K.box("plain", p, (.26, .07, .07), r.uniform(0, 3), [WHITE, GOLD, AQUA, (.5, .8, .4)][i % 4], bottom=True)
    K.box("metal", (dx, dy, GF + FH), (1.6, .8, 2.9), col=(.6, .6, .64)); K.light((dx, dy - 3.6, dz + 1.0), ROSE, 260, .8)


def letter(i):
    """One letter off the front of the building, for the blade."""
    x, y, w, h = LOT["palisade"]; f = ImageFont.truetype("fonts/Monoton-Regular.ttf", 100); L = f.getlength("PALISADE"); a, b = (x + 100 + 824 * f.getlength("PALISADE"[:k]) / L for k in (i, i + 1))
    return a / 2048, (y + 34) / 1024, b / 2048, (y + h - 34) / 1024


def wall_art(x0, x1, y):
    """The back of the Palisade: a coyote, some hills, and the sun she stole."""
    def m(pts, c, d=0.):
        pts = [((x1 - (x1 - x0) * u), .9 + 6.6 * v) for u, v in pts]; s = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])); pts = pts if s > 0 else pts[::-1]
        K.add("plain", [(x_, y - d, z_) for x_, z_ in pts], np.zeros((len(pts), 2)), [(0, i, i + 1) for i in range(1, len(pts) - 1)], c)
    t = np.linspace(0, 6.283, 22)[:-1]; m([(0, .55), (1, .55), (1, 1), (0, 1)], (.96, .50, .34), .01); m([(0, 0), (1, 0), (1, .3), (0, .3)], (.24, .30, .46), .01)
    m([(.70 + .13 * np.cos(q), .60 + .28 * np.sin(q)) for q in t], (1, .90, .56), .02); m([(0, .22), (.24, .50), (.5, .22)], (.56, .26, .42), .03); m([(.3, .22), (.62, .44), (1, .22)], (.42, .20, .40), .035); m([(0, 0), (1, 0), (1, .26), (0, .24)], (.20, .24, .36), .04)
    for p in ([(.14, .12), (.42, .12), (.44, .40), (.20, .42)], [(.38, .34), (.52, .34), (.56, .62), (.44, .66)], [(.45, .60), (.56, .58), (.665, .60), (.60, .70), (.50, .74)], [(.47, .72), (.52, .72), (.485, .92)], [(.53, .72), (.57, .70), (.56, .89)], [(.14, .12), (.20, .12), (.19, .0), (.16, .0)], [(.36, .12), (.42, .12), (.42, .0), (.38, .0)], [(.02, .30), (.16, .40), (.18, .30), (.06, .14)]): m(p, (.92, .62, .36), .05)
    m([(.565, .655), (.585, .655), (.578, .675)], INK, .06); m([(.65, .60), (.672, .595), (.668, .625)], INK, .06); m([(.08, .16), (.02, .30), (.055, .33)], WHITE, .06)


def truck(x, y, yaw):
    """Tacos La Luna, open since nobody can remember."""
    c, s = np.cos(yaw), np.sin(yaw); Q = lambda a, b, h=0.: a_([x + a * c - b * s, y + a * s + b * c, CURB + h]); u, v = Q(1, 0) - Q(0, 0), Q(0, 1) - Q(0, 0)
    K.box("plain", Q(-.6, 0, .45), (5.0, 2.2, 2.3), yaw, (.96, .52, .30), bottom=True); K.box("plain", Q(2.5, 0, .45), (1.3, 2.1, 1.1), yaw, (.96, .52, .30), bottom=True); K.box("plain", Q(2.35, 0, 1.55), (1.0, 2.0, .85), yaw, (.10, .14, .18)); K.box("plain", Q(-.6, 0, .9), (5.04, 2.24, .3), yaw, (.98, .90, .72)); [K.tube("plain", Q(a, b * .98, .42), Q(a, b * 1.14, .42), .42, n=14, col=INK) for a in (-2.0, 2.2) for b in (-1, 1)]
    K.quad("rooms", Q(1.0, 1.115, 1.35), -u * 3.0, Z * 1.05, (.18, .30, .72, .72), np.full(3, .92)); K.box("metal", Q(-.5, 1.3, 1.28), (3.2, .4, .06), yaw, (.85, .85, .9), bottom=True); K.box("plain", Q(-.6, 1.0, 2.75), (4.8, .14, .95), yaw, INK); K.sign("tacos", Q(1.75, 1.08, 2.80), -u * 4.7, Z * .85, 1.4)
    for i in range(7): K.quad("plain", Q(1.1 - i * .46, 2.4, 2.35), -u * .46, -v * 1.28 + Z * .25, col=[RED, WHITE][i % 2])
    K.light(Q(-.5, 2.2, 2.0), GOLD, 210, .4)


# ---- Silver Hills: a house, a court, some flats ------------------------------------------------------------------
def silver_hills():
    # the flats round their yard
    for (x0, y0, x1, y1), up, c, fr in (((-51, -56, -41, -36), 1, BONE, "w"), ((-41, -56, -31, -48), 1, ROSY, "s"), ((-41, -41, -31, -35.4), 1, SAND, "n")):
        PLAN["blocks"].append((x0, y0, x1, y1)); h = 6.7
        for k in "senw": o, hu, w = face(k, x0, y0, x1, y1); K.quad(P, o, hu * w, Z * h, col=c, seg=1.5); K.glass(o, hu, w, 0.1, 2, 3.2, (.60, .34, .26), .5, bay=3.0)
        tiles(x0, y0, x1, y1, h)
    K.quad("concrete", (-41, -48, CURB), E * 10, N * 7, col=(1.2, .86, .70), seg=1.2); K.tube("concrete", (-36, -44.5, CURB), (-36, -44.5, .75), 1.3, n=20, col=BONE); K.tube("glow", (-36, -44.5, .6), (-36, -44.5, .70), 1.12, n=20, col=(.18, .50, .56)); K.tube("concrete", (-36, -44.5, .7), (-36, -44.5, 1.6), .16, .12, n=10, col=BONE); K.tube("concrete", (-36, -44.5, 1.6), (-36, -44.5, 1.75), .3, .6, n=14, col=BONE); K.light((-36, -44.5, 2.4), GOLD, 160, .4)
    for x, y in ((-40, -47), (-40, -42), (-32, -47), (-32, -42)): potted(x, y, CURB, 1.2)
    bulbs((-41, -46, 4.6), (-31, -43, 4.6), .7, (WARM, GOLD), 13, 90)
    # Rex Valentine's house, which is mostly windows so people can see him in it
    x0, y0, x1, y1 = -51., -32., -31., -20.; PLAN["blocks"].append((x0, y0, x1, y1)); f = CURB + .25; H = 3.1; PLAN["pool"].append((-49, -18.6, -37, -13.6)); [K.quad("grass", (a, b, CURB), E * (c - a), N * (d - b), col=(1.0, 1.1, .85), seg=1.2) for a, b, c, d in ((-51, -20, -49, -10), (-37, -20, -31, -10), (-49, -20, -37, -18.6), (-49, -13.6, -37, -10))]; K.quad("grass", (-51, -36, CURB), E * 20, N * 4, col=(1.0, 1.05, .8), seg=1.4)
    K.box("concrete", ((x0 + x1) / 2, -26, 0), (x1 - x0, 12, f), col=(1.1, 1.05, 1.0), seg=1.3); K.quad("wood", (x0 + .3, y0 + .3, f + .01), E * (x1 - x0 - .6), N * 11.4, col=(1.25, 1.0, .78), seg=1.2); K.box("concrete", ((x0 + x1) / 2, -25.4, f + H), (x1 - x0 + 2.4, 15.4, .38), col=WHITE, bottom=True, seg=1.4); strip((x0 - 1.1, -17.76, f + H + .05), (x1 + 1.1, -17.76, f + H + .05), GOLD, .05)
    part("x", y0 + .1, x0, x1, H, [(-40.2, -38.8, 0, 2.3)], .24, (P, WHITE), (P, (.95, .90, .84)), f); part("y", x0 + .1, y0, y1, H, [], .24, ("wood", (.95, .76, .58)), (P, WHITE), f); part("y", x1 - .1, y0, y1, H, [(-27, -25.4, 0, 2.3)], .24, (P, (.95, .90, .84)), ("wood", (.95, .76, .58)), f)
    for x in (x0 + .1, -46.0, -41, -36, x1 - .1): K.box("metal", (x, y1, f), (.14, .14, H), col=INK)
    for i in range(3): K.box("wood", (-49.4 + i * 5.2, -31.7, f + 1.1), (1.5, .08, 1.9), col=GOLD, bottom=True); K.sign(["rex", "two", "rex"][i], (-48.75 + i * 5.2, -31.64, f + 1.2), W * 1.3, Z * 1.7, .8)      # he likes them
    K.box("plain", (-44.6, -25.4, f), (3.6, 1.2, .42), col=(.97, .94, .90)); K.box("plain", (-44.6, -25.95, f + .42), (3.6, .3, .5), col=(.97, .94, .90)); K.box("plain", (-47.6, -23.2, f), (1.2, 2.8, .42), col=(.97, .94, .90)); K.quad("plain", (-47.6, -25, f + .025), E * 6.4, N * 4.4, col=(.90, .74, .50), seg=1); K.tube("plain", (-44.4, -23.0, f), (-44.4, -23.0, f + .38), .8, n=20, col=INK); K.box("wood", (-36.2, -30.9, f), (5.0, .5, 1.1), col=(.55, .32, .26)); [K.tube("metal", (-38 + i * .7, -30.9, f + 1.1), (-38 + i * .7, -30.9, f + 1.1 + .22 + .1 * (i % 3)), .10, .05, n=8, col=(1.0, .82, .40)) for i in range(6)]
    K.box("plain", (-34.6, -23.0, f), (2.6, .9, .95), col=WHITE); K.box("plain", (-34.6, -23.0, f + .95), (2.8, 1.1, .06), col=INK, bottom=True); potted(-50.1, -21.2, f, 1.4); potted(-32.2, -30.6, f, 1.3)
    for x in (-47, -41, -35): K.tube("glow", (x, -25, f + H - .25), (x, -25, f + H - .02), .2, n=12, col=(1.5, 1.2, .8)); K.light((x, -25, f + H - .6), (1, .86, .64), 130, .3)
    pool(-49, -18.6, -37, -13.6); K.quad("concrete", (-50.6, -20, CURB + .012), E * 15, N * 1.1, col=WHITE, seg=2); [lounger(x, -11.8, np.pi / 2, [WHITE, GOLD][i % 2], CURB) for i, x in enumerate((-47, -44.6, -42.2))]; umbrella(-45.8, -12.0, TERRA, CURB)
    for a, b in ((-51, -39.6), (-37.4, -31)): hedge(a, -10.9, b, -10.3, 1.5)
    hedge(-31.0, -20, -30.4, -10.4, 1.5); hedge(-51.0, -20, -50.6, -10.4, 1.5); [palm(x, y, r.uniform(6, 9)) for x, y in ((-34, -13), (-33, -17.4), (-50, -34), (-36, -34))]
    # the court
    K.quad("concrete", (-27, -12, CURB), E * 18, N * 2, col=(1.05, .95, .88), seg=1.4)
    x0, y0, x1, y1 = -27., -32., -9., -12.; K.quad("plain", (x0, y0, CURB + .006), E * 18, N * 20, col=(.86, .42, .30), seg=1.0); K.quad("plain", (x0 + 1.5, y0 + 1.5, CURB + .010), E * 15, N * 17, col=(.24, .44, .56), seg=1.0); L = lambda a, b, c, d: K.quad("plain", (a, b, CURB + .016), E * (c - a), N * (d - b), col=WHITE, seg=4); cx = (x0 + x1) / 2
    for a, b, c, d in ((x0 + 1.5, y0 + 1.5, x1 - 1.5, y0 + 1.6), (x0 + 1.5, y1 - 1.6, x1 - 1.5, y1 - 1.5), (x0 + 1.5, y0 + 1.5, x0 + 1.6, y1 - 1.5), (x1 - 1.6, y0 + 1.5, x1 - 1.5, y1 - 1.5), (x0 + 1.5, -22.05, x1 - 1.5, -21.95)): L(a, b, c, d)
    for s, yb in ((1, y0 + 1.5), (-1, y1 - 1.5)):
        t = np.linspace(0, np.pi, 19); p = np.stack([cx + np.cos(t) * 5.6, yb + s * (1.2 + np.sin(t) * 5.6)], 1); [K.line("plain", [(*p[i], CURB + .012), (*p[i + 1], CURB + .012)], .035, 3, WHITE) for i in range(18)]; K.quad("plain", (cx - 1.8, min(yb, yb + s * 4.6), CURB + .013), E * 3.6, N * 4.6, col=(.92, .66, .30), seg=1)
        K.tube("metal", (cx, yb - s * .6, 0), (cx, yb - s * .6, 3.4), .09, n=8, col=INK); K.line("metal", [(cx, yb - s * .6, 3.3), (cx, yb + s * .5, 3.6)], .06, 6, INK); K.box("plain", (cx, yb + s * .55, 2.95), (1.8, .06, 1.15), col=WHITE, bottom=True)
        for i in range(12): a, b = i / 12 * 6.283, (i + 1) / 12 * 6.283; q = lambda t_, rr, z_: a_([cx + np.cos(t_) * rr, yb + s * .86 + np.sin(t_) * rr, z_]); K.tube("metal", q(a, .24, 3.12), q(b, .24, 3.12), .018, n=4, col=(.98, .40, .14), cap=False); K.line("plain", [q(a, .24, 3.12), q(b, .15, 2.7)], .006, 3, WHITE); K.line("plain", [q(b, .24, 3.12), q(a, .15, 2.7)], .006, 3, WHITE)
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x0, y1), (x0, y0))): a, b = a_([*a, CURB], float), a_([*b, CURB], float); K.quad("fence", a, b - a, Z * 3.4, tile=1.0, col=(.9, .9, .95), seg=3); K.quad("col", a, b - a, Z * 3.4); n = int(np.linalg.norm(b - a) / 3); [K.tube("metal", a + (b - a) * i / n, a + (b - a) * i / n + Z * 3.4, .04, n=6, col=(.7, .7, .74)) for i in range(n + 1)]
    [K.box("metal", (x, -11.4, CURB), (3.4, .5, .45), col=(.86, .86, .9)) for x in (-24, -14)]; [K.light((x, y, 5.4), (1, .92, .76), 260, .4) or K.tube("metal", (x, y, 0), (x, y, 6), .07, n=6, col=INK) or K.box("glow", (x, y, 5.9), (.7, .4, .14), col=(1.5, 1.3, 1.0), bottom=True) for x, y in ((x0 - .3, -22), (x1 + .3, -22))]
    # a corner of juice and a car park
    house(-27, -56, -9, -43, 2, P, (.98, .82, .52), WHITE, "s", ("juice", 7, (.44, .20, .10), ((.98, .62, .24), WHITE), GOLD), "ew"); K.quad("asphalt", (-27, -43, CURB + .004), E * 18, N * 11, tile=5, col=(1.3, 1.18, 1.05), seg=1.2); [K.quad("plain", (-25.4 + i * 3.1, -42.6, CURB + .014), E * .1, N * 4.4, col=(.95, .92, .86), seg=5) for i in range(6)]
    K.quad("concrete", (-31, -48, CURB), E * 4, N * 16, col=(1.05, .95, .88), seg=1.4); K.quad("concrete", (-31, -56, CURB), E * 4, N * 8, col=(1.05, .95, .88), seg=1.4); K.quad("concrete", (-31, -32, CURB), E * 4, N * 22, col=(1.05, .95, .88), seg=1.4); [tree(x, y) for x, y in ((-29, -38), (-29, -16), (-29, -52))]


# ---- the river: concrete, mostly --------------------------------------------------------------------------------
def river():
    PLAN["water"].append((-100, -92, -78, 92)); c = (1.18, 1.06, .94); X = (-70., -78., -100., -108.); L = 92.
    K.quad("concrete", (X[2], -L, BED), E * 9, N * 2 * L, col=c, seg=1.5); K.quad("concrete", (-87, -L, BED), E * 9, N * 2 * L, col=c, seg=1.5); K.quad("concrete", (-91, -L, BED - .45), E * 4, N * 2 * L, col=a_(c) * .55, seg=2); K.quad("concrete", (-91, -L, BED), N * 2 * L, Z * -.45, col=c, seg=3); K.quad("concrete", (-87, L, BED), S_ * 2 * L, Z * -.45, col=c, seg=3)
    # the near bank is a slope, except where it is a way down
    for y0, y1 in ((-L, -58), (-26, 26), (58, L)): K.quad("concrete", (X[1], y1, BED), S_ * (y1 - y0), a_([X[0] - X[1], 0, CURB - BED]), col=c, seg=1.6)
    for s in (-1, 1):
        a, b = s * 58., s * 26.                                                                         # top and foot of the ramp
        v = a_([(X[0], a, CURB), (X[0] - 6, a, CURB), (X[0] - 6, b, BED), (X[0], b, BED)]); n = 20; g = [[v[0] + (v[3] - v[0]) * i / n + (v[1] - v[0]) * j / 4 for j in range(5)] for i in range(n + 1)]; g = a_(g).reshape(-1, 3); F = [t for i in range(n) for j in range(4) for t in ((i * 5 + j, i * 5 + j + 1, i * 5 + j + 6), (i * 5 + j, i * 5 + j + 6, i * 5 + j + 5))]; F = F if s > 0 else [t[::-1] for t in F]; K.add("concrete", g, g[:, :2] / 2, F, a_(c) * .92)
        w = [(X[0], a, CURB), (X[0], b, CURB), (X[0], b, BED)]; K.add("concrete", w, a_(w)[:, 1:] / 2, [(0, 1, 2)], c); w = [(X[0] - 6, a, CURB), (X[0] - 6, b, BED), (X[1], b, BED), (X[1], a, BED)]; K.add("concrete", w, a_(w)[:, 1:] / 2, [(0, 1, 2), (0, 2, 3)], c); w = [(X[0] - 6, a, CURB), (X[1], a, BED), (X[0], a, BED), (X[0], a, CURB)]; K.add("concrete", w, a_(w)[:, [0, 2]] / 2, [(0, 1, 2), (0, 2, 3)], c)
        for x in (X[0] - 1, X[0] - 5): K.box("metal", (x, a + s * 1.2, CURB), (.3, .3, 1.0), col=(.98, .72, .2))
        K.quad("sidewalk", (X[0] - 6, min(a, a + s * 3), CURB), E * 6, N * 3, col=(1.1, 1, .92))
        [K.tube("metal", (X[0] + .1, y, CURB), (X[0] + .1, y, 1.2), .04, n=6, col=(.86, .84, .8)) for y in np.arange(min(a, b), max(a, b) + .1, 2.0)]; [K.tube("metal", (X[0] + .1, min(a, b), CURB + h), (X[0] + .1, max(a, b), CURB + h), .03, n=5, col=(.86, .84, .8), cap=False) for h in (.5, 1.0)]; K.quad("col", (X[0] + .1, min(a, b), 0), N * 32, Z * 3); K.quad("col", (X[0] + .1, max(a, b), 0), S_ * 32, Z * 3)
    K.quad("concrete", (X[2], -L, BED), N * 2 * L, a_([X[3] - X[2], 0, CURB - BED]), col=c, seg=1.6); K.quad("col", (X[3], -L, BED), N * 2 * L, Z * 14); K.quad("col", (X[3], L, BED), S_ * 2 * L, Z * 14)
    for s in (-1, 1): K.quad("col", (X[3], s * 90, BED), E * 40, Z * 12); K.quad("col", (X[3] + 40, s * 90, BED), W * 40, Z * 12)
    for y0, y1 in ((-74, -61), (-26, -7), (7, 26), (61, 74)): [K.tube("metal", (X[0] + .1, y, CURB), (X[0] + .1, y, 1.2), .04, n=6, col=(.86, .84, .8)) for y in np.arange(y0, y1 + .1, 2.2)]; [K.tube("metal", (X[0] + .1, y0, CURB + h), (X[0] + .1, y1, CURB + h), .03, n=5, col=(.86, .84, .8), cap=False) for h in (.5, 1.0)]
    # the bridge, with its two rows of arches
    for y in (-6.5, 6.5):
        K.box("concrete", (-90, y, -.75), (40, .8, 1.0), col=(1.25, 1.12, 1.0), bottom=True, seg=2)
        for i in range(4):
            x = -70 - i * 10.; t = np.linspace(0, np.pi, 9); q = np.stack([x - 5 + np.cos(t) * 4.8, np.full(9, y), .25 + np.sin(t) * 5.0], 1)
            [K.line("concrete", [q[j], q[j + 1]], .32, 6, (1.25, 1.12, 1.0)) for j in range(8)]; [K.box("concrete", (q[j][0], y, .2), (.22, .22, q[j][2] - .2), col=(1.2, 1.08, .96), top=False) for j in (2, 3, 4, 5, 6)]
        for x in np.arange(-72, -108, -7.2): K.tube("metal", (x, y, .2), (x, y, 4.0), .06, n=6, col=(.3, .38, .36)); K.tube("glow", (x, y, 4.0), (x, y, 4.3), .22, .16, n=10, col=a_(CREAMY) * 1.2)
    K.quad("asphalt", (-110, -6.2, .0), E * 40, N * 12.4, tile=5, col=(1.1, 1.05, 1), seg=1.5); K.quad("concrete", (-110, 6.2, -.75), E * 40, S_ * 12.4, col=(.8, .74, .70), seg=2); K.quad("col", (-71, -6, 0), N * 12, Z * 4); K.quad("col", (-71, 6, 0), S_ * 12, Z * 4); [K.box("concrete", (-71.2, y, CURB), (.6, 2.2, .9), col=[WHITE, (.95, .45, .2)][i % 2]) for i, y in enumerate((-4.4, -2.2, 0, 2.2, 4.4))]
    for x in (-83, -96): [K.box("concrete", (x, y, BED), (1.0, 1.6, 3.4), col=c, top=False, seg=1.6) for y in (-4.4, 0, 4.4)]; [K.box("concrete", (x, 0, -1.0), (1.3, 12.6, .4), col=c, bottom=True, seg=2)]
    # what people have written down there
    pal = [RED, AQUA, GOLD, ROSE, (.5, .35, .85), (.4, .75, .4)]; sl = a_([X[3] - X[2], 0, CURB - BED]) / 9.06; o = lambda y, k: a_([X[2], y, BED]) + sl * k
    for i, y in enumerate(np.arange(-80, 81, 9.5)):
        if abs(y) < 8: continue
        w = r.uniform(4, 7.4); a, b = pal[i % 6], pal[(i + 2) % 6]; nn = a_([.42, 0, .9]) * .03
        for j in range(int(w / 1.1)): u0 = y + j * 1.1; q = r.uniform(-.25, .25); K.add("plain", [o(u0 + 1.25, 1.0 + q) + nn, o(u0, .9) + nn, o(u0 + .15, 3.6 + q) + nn, o(u0 + 1.15, 3.3 + q) + nn][::-1], np.zeros((4, 2)), [(0, 1, 2), (0, 2, 3)], a); K.add("plain", [o(u0 + 1.0, 1.4 + q) + nn * 2, o(u0 + .28, 1.4) + nn * 2, o(u0 + .36, 3.0) + nn * 2, o(u0 + .85, 2.9 + q) + nn * 2][::-1], np.zeros((4, 2)), [(0, 1, 2), (0, 2, 3)], b)
    for x, y, c_ in ((-82, 40, (.5, .3, .25)), (-95, -38, (.3, .4, .5)), (-81, -72, (.6, .5, .3)), (-96, 66, (.45, .3, .4))): K.box("plain", (x, y, BED), (1.9, .9, .5), r.uniform(0, 3), c_); K.box("plain", (x + .2, y + .4, BED + .5), (1.7, .3, .45), r.uniform(0, .4), c_)
    [K.tube("metal", (x, y, BED), (x, y, BED + .95), .32, n=12, col=q) for x, y, q in ((-80.4, 15, (.8, .4, .2)), (-80.9, 16.4, (.3, .5, .6)), (-97, 20, (.7, .7, .3)))]


# ---- the hills --------------------------------------------------------------------------------------------------
def hill(x, y):
    d = np.clip(x - 72, 0, None); k = np.sin(y * .052 + 1.2) * 4.5 + np.sin(y * .11 + x * .06) * 2.0 + np.sin(x * .14 - y * .03) * 1.3; z = .1 + d * .30 + np.clip(d - 26, 0, None) * .26 + k * np.clip(d / 26, 0, 1); flat = np.clip(1 - np.maximum(np.abs(x - 90) - 6, np.abs(y) - 9) / 6, 0, 1); flat = flat * flat * (3 - 2 * flat)
    return z * (1 - flat) + 6.4 * flat


def hills():
    gx = np.concatenate([np.arange(70, 104, 2.), np.arange(104, 170, 4.5)]); gy = np.concatenate([np.arange(-150, -78, 6.), np.arange(-78, 78, 2.4), np.arange(78, 151, 6.)]); m = len(gy); v = a_([[x, y, hill(x, y)] for x in gx for y in gy]); f = [t for i in range(len(gx) - 1) for j in range(m - 1) for t in ((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1), (i * m + j, (i + 1) * m + j + 1, i * m + j + 1))]
    g = .5 + .5 * np.sin(v[:, 0] * .3 + np.sin(v[:, 1] * .17) * 2) * np.sin(v[:, 1] * .21); q = np.clip(np.sin(v[:, 0] * .37 + 1) * np.sin(v[:, 1] * .29 + v[:, 0] * .11) * 1.6 + .1, 0, 1)[:, None]; K.add("sand", v, v[:, :2] / 3, f, (a_([.80, .66, .46]) * (1 - q) + a_([.50, .52, .34]) * q) * (.86 + .22 * g)[:, None])
    K.quad("col", (103, -76, 0), N * 152, Z * 40); K.quad("col", (103, 76, 0), S_ * 152, Z * 40); [K.quad("col", (66, s * 76, 0), E * 40, Z * 30) or K.quad("col", (106, s * 76, 0), W * 40, Z * 30) for s in (-1, 1)]
    PLAN["park"].append((70, -76, 103, 76))
    # up to the lookout
    path = [a_([70.2, -34.]), a_([77, -30.]), a_([80.5, -20]), a_([83.6, -11.]), a_([87, -6.])]
    for a, b in zip(path[:-1], path[1:]):
        k = int(np.linalg.norm(b - a) / .55)
        for i in range(k): p = a + (b - a) * (i + .5) / k; z = hill(*p); K.box("wood", (*p, z - .05), (.62, 2.1, .12), np.arctan2(*(b - a)[::-1]), (1.2, .92, .68), seg=2)
    K.quad("concrete", (84.6, -8.6, 6.44), E * 11, N * 17.2, col=(1.15, 1.02, .90), seg=1.2)
    for a, b in (((84.6, 8.6), (84.6, -4.4)), ((95.6, 8.6), (84.6, 8.6)), ((89, -8.6), (95.6, -8.6))): a, b = a_([*a, 6.4], float), a_([*b, 6.4], float); L = np.linalg.norm(b - a); d = (b - a) / L; K.box(P, (a + b) / 2, (max(abs(L * d[0]), .3), max(abs(L * d[1]), .3), .85), col=BONE); K.box("concrete", (a + b) / 2 + Z * .85, (max(abs(L * d[0]), .42), max(abs(L * d[1]), .42), .1), col=TERRA, bottom=True)
    for y in (-2, 3, 7): K.tube("metal", (85.4, y, 6.4), (85.4, y, 7.5), .07, n=7, col=(.3, .5, .52)); K.tube("metal", (85.7, y, 7.6), (85.0, y, 7.72), .10, .15, n=10, col=(.3, .5, .52))
    [lamp(x, y, 6.44, 260) for x, y in ((86.2, -7.6), (94.6, 7.6), (94.6, -7.4))]; [K.box("wood", (x, 5.6, 6.44 + .4), (1.9, .5, .08), col=(1.1, .8, .6), bottom=True) or K.box("metal", (x, 5.6, 6.44), (1.6, .1, .4), col=INK) for x in (88.6, 92.4)]
    # people who can afford the view
    for x, y, w, d, c in ((79.5, 26, 9, 8, WHITE), (92, 34, 12, 8, SAND), (84, 52, 11, 9, ROSY), (80, -50, 10, 8, SAGE), (94, -44, 12, 9, WHITE), (90, -64, 10, 9, BONE), (100, 62, 13, 9, WHITE), (118, -30, 13, 9, SAND), (110, 60, 13, 9, BONE), (112, -66, 13, 9, ROSY)):
        z = max(hill(x - w / 2, y), hill(x, y)); K.box(P, (x, y, z - 5), (w, d, 8.2), col=c, seg=1.8); K.box("concrete", (x - .6, y, z + 3.2), (w + 2, d + 1.4, .3), col=WHITE, bottom=True, seg=3); [K.quad("windows", (x - w / 2 - .03, y + d / 2 - .4 - i * (d - .8) / 3, z + .5), S_ * ((d - .8) / 3 - .2), Z * 2.2, (.004 + .25 * (i % 4), .004, .246 + .25 * (i % 4), .246), np.full(3, 1.15)) for i in range(3)]; K.box("concrete", (x - w / 2 - 1.6, y, z - .1), (3.2, d + 1, .2), col=(1.1, 1.0, .9), bottom=True, seg=3); [K.box("concrete", (x - w / 2 - 2.8, y + s * d * .4, z - 6), (.35, .35, 6), col=WHITE, top=False, seg=4) for s in (-1, 1)]
        K.light((x - w / 2 - 1.4, y, z + 2.2), GOLD, 120, .8)
    for i in range(95):
        x, y = r.uniform(76, 128), r.uniform(-90, 90)
        if (82 < x < 99 and abs(y) < 11) or min(np.linalg.norm(a_([x, y]) - (a + (b - a) * q)) for a, b in zip(path[:-1], path[1:]) for q in (0, .5, 1)) < 3.4: continue
        z = hill(x, y); s = r.uniform(.5, 1.5)
        if i % 5 == 0: palm(x, y, r.uniform(6, 11), z - .2)
        elif i % 5 == 1: K.tube("plain", (x, y, z - .3), (x, y, z + 5.5 * s + 2), .8 * s + .3, .05, n=7, col=(.18, .30, .18), rows=3)          # cypress
        else:
            for _ in range(5): p = a_([x + r.normal(0, .7 * s), y + r.normal(0, .7 * s), z + r.uniform(.1, .8) * s]); u = a_([r.normal(), r.normal(), r.normal()]); u /= np.linalg.norm(u); w = np.cross(u, Z + .01); w /= np.linalg.norm(w); K.quad("leaves", p - (u + w) * s * .7, u * 1.4 * s, w * 1.4 * s, (0, 0, .8, .8), (.95, .95, .55), seg=2)
    # the name, in letters as tall as a house
    G = dict(S=[[(1, .85), (.75, 1), (.25, 1), (0, .8), (.1, .58), (.9, .42), (1, .2), (.75, 0), (.25, 0), (0, .15)]], I=[[(.5, 0), (.5, 1)]], L=[[(0, 1), (0, 0), (.9, 0)]], V=[[(0, 1), (.5, 0), (1, 1)]], E=[[(.95, 1), (0, 1), (0, 0), (.95, 0)], [(0, .5), (.75, .5)]], R=[[(0, 0), (0, 1), (.8, .98), (.95, .75), (.8, .52), (0, .5)], [(.5, .5), (1, 0)]], H=[[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, .5), (1, .5)]])
    y = 44.
    for ch in "SILVER HILLS":
        w = 3.0 if ch != "I" else 1.4
        if ch != " ":
            z = hill(124, y - w) + 2.6 + r.uniform(-.5, .5); lean = r.uniform(-.04, .04)
            for l in G[ch]:
                for p, q in zip(l[:-1], l[1:]):
                    A, B = (a_([124 + lean * v_, y - u * (w + 1.6) + (.8 if ch == "I" else 0), z + v_ * 7.2]) for u, v_ in (p, q)); d = B - A; L = np.linalg.norm(d); d /= L; s = np.cross(d, a_([1, 0, 0])) * .52; A, B = A - d * .42, B + d * .42; q = [A - s, B - s, B + s, A + s]; w_ = np.cross(q[1] - q[0], q[2] - q[1])[0] < 0; f = [(0, 1, 2), (0, 2, 3)]; b_ = [t[::-1] for t in f]; K.add("plain", q, np.zeros((4, 2)), f if w_ else b_, (1.0, .98, .94)); K.add("plain", a_(q) + [.5, 0, 0], np.zeros((4, 2)), b_ if w_ else f, (.6, .56, .54)); [K.add("plain", [q[i], q[j], q[j] + a_([.5, 0, 0]), q[i] + a_([.5, 0, 0])][::k_], np.zeros((4, 2)), f, (.86, .82, .78)) for i, j in ((0, 1), (1, 2), (2, 3), (3, 0)) for k_ in ((-1,) if w_ else (1,))]
            [K.line("metal", [(124.3, y - q, z + 5), (127, y - q, hill(127, y - q) - .5)], .08, 4, (.5, .46, .44)) for q in (.4, w)]; K.light((120, y - w / 2, z + 1), CREAMY, 260, 1)
        y -= w + 3.4 if ch != " " else 3.4


# ---- the far sides of the ring, and further -----------------------------------------------------------------------
def rows():
    pal = [BONE, ROSY, SAGE, SAND, SKYB, CLAY, MUSTARD, WHITE]; sh = [("golden", 7, (.24, .12, .10), None, GOLD), None, ("regret", 6, INK, None, RED), ("noodle", 7, (.42, .10, .13), ((.78, .18, .16), (.95, .85, .6)), GOLD), None, ("laundry", 1, (.12, .20, .38), None, (.62, .82, 1)), ("vintage", 5, (.30, .18, .12), None, GOLD), None]; x = -69.
    for i, w in enumerate((18, 15, 20, 16, 19, 15, 18, 13)): house(x, 74, x + w, 89, [2, 4, 1, 3, 5, 2, 3, 1][i], [P, "brick_white", P, "brick_tan", P, P, "brick_white", P][i], pal[i], WHITE, "s", sh[i], "w" if i == 0 else "e" if i == 7 else ""); house(x, -89, x + w, -74, [3, 1, 4, 2, 1, 5, 2, 3][i], [P, P, "brick_white", P, "brick_tan", P, P, P][i], pal[(i + 3) % 8], WHITE, "n", sh[(i + 3) % 8], "w" if i == 0 else "e" if i == 7 else ""); x += w


def far():
    def tower(x, y, w, l, h, k):
        o = r.random(2); T = 230; k = a_(k)
        for f, (p, u, wd, t) in enumerate((((x, y, -1), E, w, (1.0, .72, .58)), ((x + w, y, -1), N, l, (.62, .50, .58)), ((x + w, y + l, -1), W, w, (1.0, .72, .58)), ((x, y + l, -1), S_, l, (1.5, .95, .66)))): K.quad("towers", p, u * wd, Z * h, (o[0] + f * .13, o[1] - h / T * 2, o[0] + f * .13 + wd / T, o[1]), k * t)
        K.quad("towers", (x, y, h - 1), (w, 0, 0), (0, l, 0), (0, 0, .001, .001), k * 1.4)
        if h > 70: K.box("glow", (x + w / 2, y + l / 2, h), (1.0, 1.0, 1.6), col=(1.6, .4, .3))
    haze = lambda: a_([3.2, 2.5, 2.4]) * r.uniform(.9, 1.2)
    def shape(x, y, w, l, h, near):
        c = a_([.86, .60, .46]) * (1 - near) + a_([.52, .37, .42]) * near
        for p, u, wd, t in (((x + w, y, -1), N, l, a_([.86, .84, .92])), ((x + w, y + l, -1), W, w, a_([1.10, 1.02, .94])), ((x, y, -1), E, w, a_([.94, .92, .96]))):
            n_ = 5
            for i in range(n_): f = 1 - .22 * (i / (n_ - 1)); K.quad("glow", a_(p) + Z * (h + 1) * i / n_, u * wd, Z * (h + 1) / n_, col=(c * t * (.80 + .20 * f) * (1 - .10 * i / n_) + a_([.10, .055, .02]) * (1 - i / n_)) * 1.0)
        if near > .5:
            for _ in range(int(h * l / 90)): q = r.random(2); K.quad("glow", (x + w + .3, y + 1 + (l - 3) * q[0], 3 + (h - 6) * q[1]), N * 1.6, Z * 1.1, col=(1.3, .92, .52))
        if h > 75: K.box("glow", (x + w / 2, y + l / 2, h), (1.0, 1.0, 9), col=c * .9); K.box("glow", (x + w / 2, y + l / 2, h + 9), (1.4, 1.4, 1.4), col=(1.6, .4, .3))
    for i in range(64): y = r.normal(-150, 56); k = r.random(); shape(-460 + 150 * k, y, r.uniform(14, 26), r.uniform(14, 28), r.uniform(26, 56) + max(0, 130 - abs(y + 150) * 1.4) * r.uniform(.3, 1), k)      # downtown
    for i in range(40): x, y = r.uniform(-300, -118), r.uniform(-260, 260); K.box(P, (x, y, -1), (r.uniform(12, 26), r.uniform(12, 26), r.uniform(5, 12)), col=a_([BONE, SAND, CLAY, WHITE][i % 4]) * .9, seg=14)
    for s in (-1, 1):
        for i in range(30): x, y = r.uniform(-90, 66), s * r.uniform(112, 260); tower(x, y if s > 0 else y - 20, r.uniform(13, 22), r.uniform(13, 22), r.uniform(8, 26) + (r.uniform(10, 40) if i % 6 == 0 else 0), haze() * .8)
        [palm(x + r.uniform(-4, 4), s * r.uniform(94, 104), r.uniform(12, 18), 0) for x in np.arange(-64, 66, 13)]
        K.quad("grass", (-110, 89 if s > 0 else -330, -.25), (180, 0, 0), (0, 241, 0), col=(1.0, .9, .8), seg=40)
    K.quad("grass", (-460, -330, -.3), (350, 0, 0), (0, 660, 0), col=(.95, .86, .76), seg=50)
    ys = np.linspace(-520, 520, 60); pts = [(-520 + 60 * np.sin(y * .006), y, 26 + 20 * np.sin(y * .013 + 2) + 13 * np.sin(y * .031) + 6 * np.sin(y * .09)) for y in ys]                                  # mountains, blue with distance
    for a, b in zip(pts[:-1], pts[1:]): K.add("glow", [(a[0], a[1], -8), (b[0], b[1], -8), b, a][::-1], np.zeros((4, 2)), [(0, 1, 2), (0, 2, 3)], (.78, .52, .50))


if __name__ == "__main__":
    PLAN.update(pool=[]); streets(); halfmoon(); stages(); moonbeam(); boulevard(); silver_hills(); river(); hills(); rows(); far()
    write(sys.argv[1], sys.argv[2], mood=[.46, .58, .84, 1.0, .78, .60, 1.8, 7.0, 1, .73, .47, -.87, .37, .27], far=(0, 0, 165), zones=dict(stage4=(-51.2, -32.8, 31.8, 56.4, -9, 7.6), stage9=(-27.2, -8.8, 31.8, 56.4, -9, 7.6), booth=(20.8, 39.2, 16.8, 27.2, -9, 3.8)), grid=(-110, -92, 34, 36, 7, 6))
