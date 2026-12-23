"""Westbrook, first block: Marlow St (east-west) meets Tenth Ave (north-south). Writes the raw geometry for bake.py."""
import sys
import numpy as np
from kit import Kit, Z, lin

K = Kit(3); r = K.r
E, W, N, S_ = (np.array(v, float) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)))
GF, FH = 4.2, 3.3                       # ground floor and upper floor heights
MY, TX = 9.0, 8.0                       # building line on Marlow / Tenth
RM, RT, CURB = 5.0, 4.0, .15            # half road widths
ROOF = GF + 4 * FH
WARM, PINK, TEAL, VIOLET, SODIUM = (1, .86, .66), (1, .40, .70), (.34, .95, .92), (.68, .42, 1), (1, .80, .56)


def ground():
    q = K.quad
    X, Y = 70, 52
    q("asphalt", (-X, -RM, 0), (2 * X, 0, 0), (0, 2 * RM, 0), tile=5)
    for y0, y1 in ((-Y, -RM), (RM, Y)): q("asphalt", (-RT, y0, 0), (2 * RT, 0, 0), (0, y1 - y0, 0), tile=5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * RT, sx * X)); y0, y1 = sorted((sy * RM, sy * MY)); a0, a1 = sorted((sx * RT, sx * TX)); b0, b1 = sorted((sy * MY, sy * Y))
            q("sidewalk", (x0, y0, CURB), (x1 - x0, 0, 0), (0, y1 - y0, 0)); q("sidewalk", (a0, b0, CURB), (a1 - a0, 0, 0), (0, b1 - b0, 0))
            kerb = (.82, .8, .78)
            o, u = ((x0, sy * RM, 0), (x1 - x0, 0, 0)) if sy > 0 else ((x1, sy * RM, 0), (x0 - x1, 0, 0)); q("concrete", o, u, (0, 0, CURB), col=kerb)
            c0, c1 = sorted((sy * RM, sy * Y)); o, u = ((sx * RT, c1, 0), (0, c0 - c1, 0)) if sx > 0 else ((sx * RT, c0, 0), (0, c1 - c0, 0)); q("concrete", o, u, (0, 0, CURB), col=kerb)
    paint, yel = (.86, .85, .80), (.92, .72, .26)
    m = lambda x, y, w, d, c: q("plain", (x - w / 2, y - d / 2, .012), (w, 0, 0), (0, d, 0), col=c)
    for s in (-1, 1):
        for i in range(12): m(s * (RT + 5.5 + i * 5), .0, 2.6, .13, yel)
        for i in range(8): m(0, s * (RM + 5.5 + i * 5), .13, 2.6, yel)
        for i in range(10): m(s * (RT + 1.6), -RM + .5 + i, 2.4, .5, paint)
        for i in range(8): m(-RT + .5 + i, s * (RM + 1.6), .5, 2.4, paint)
        m(s * (RT + 3.6), -s * RM / 2, .35, RM - .6, paint); m(s * RT / 2, s * (RM + 3.6), RT - .6, .35, paint)
    for x, y in ((2.2, 1.6), (-16, -2.2), (24, 2.4), (-40, 1.5), (.6, 24)): K.tube("metal", (x, y, 0), (x, y, .015), .42, n=18, col=(.42, .42, .46))


def plain_sides(x0, y0, x1, y1, h, mat, col, skip=""):
    for k, o, u in (("s", (x0, y0, 0), E * (x1 - x0)), ("e", (x1, y0, 0), N * (y1 - y0)), ("n", (x1, y1, 0), W * (x1 - x0)), ("w", (x0, y1, 0), S_ * (y1 - y0))):
        if k not in skip: K.quad(mat, o, u, Z * h, col=col, seg=2.2)


def building(x0, y0, x1, y1, up, mat, col, trim, faces, lit=.45, big=True, cut=None):
    """faces: which sides have windows, e.g. "sw"."""
    h = GF + up * FH
    plain_sides(x0, y0, x1, y1, h, mat, col, faces)
    for k in faces:
        o, hu, w = dict(s=((x0, y0, 0), E, x1 - x0), e=((x1, y0, 0), N, y1 - y0), n=((x1, y1, 0), W, x1 - x0), w=((x0, y1, 0), S_, y1 - y0))[k]
        K.facade(o, hu, w, GF, up, FH, mat, col, trim, lit)
        K.box("concrete", np.array(o) + hu * w / 2 + np.cross(hu, Z) * .08 + Z * (GF - .14), (w, .22, .26), np.arctan2(hu[1], hu[0]), trim, bottom=True)
        for a, b in [(0, w)] if not cut or k != "w" else [(0, y1 - cut[1]), (y1 - cut[0], w)]: K.cornice(np.array(o) + hu * a, hu, b - a, h + .2, trim, big)      # cut: no ledge where the fire escape passes
    return h


def rooftop_bits(x0, y0, x1, y1, z, tank=False):
    for _ in range(int(r.integers(2, 4))):
        x, y = r.uniform(x0 + 1.6, x1 - 1.6), r.uniform(y0 + 1.6, y1 - 1.6)
        K.box("metal", (x, y, z + .2), (1.5, 1.1, .95), r.choice([0, 1.57]), (.8, .8, .84)); K.tube("plain", (x, y, z + 1.15), (x, y, z + 1.2), .38, n=12, col=(.16, .16, .2))
    if tank:
        x, y = (x0 + x1) / 2, y1 - 4
        for dx in (-1, 1):
            for dy in (-1, 1): K.tube("metal", (x + dx, y + dy, z), (x + dx * .9, y + dy * .9, z + 2.6), .08, n=6, col=(.4, .36, .38))
        K.tube("wood", (x, y, z + 2.6), (x, y, z + 5.4), 1.65, 1.6, n=18, col=(.74, .66, .62), rows=3); K.tube("wood", (x, y, z + 5.4), (x, y, z + 6.7), 1.8, .05, n=18, col=(.5, .44, .46), cap=False)
        for k in (3.1, 4.0, 4.9): K.tube("metal", (x, y, z + k), (x, y, z + k + .07), 1.69, n=18, col=(.3, .28, .3), cap=False)


def corner_shop(x0, x1, y, facing, name, view, frame, **k):
    o, hu = ((x0, y, 0), E) if facing == "s" else ((x1, y, 0), W)
    K.shop(np.array(o, float) + Z * CURB * 0, hu, x1 - x0, GF, name, view, frame, **k)


def buildings():
    cream, stone, sand = (.92, .88, .80), (.74, .70, .72), (.86, .78, .66)
    ink, moss, wine, navy, plum = (.16, .14, .20), (.12, .26, .22), (.42, .10, .13), (.12, .17, .34), (.26, .12, .32)
    # north side, east of Tenth: the party building on the corner
    building(8, 9, 26, 25, 4, "brick_red", (1, 1, 1), cream, "sw", .55, cut=(10.5, 18.3))
    corner_shop(8, 26, 9, "s", "deli", 0, moss, awning=((.20, .52, .40), (.92, .88, .76)), glow=(1, .86, .55), power=230, extra="late")
    K.wall("brick_red", (8, 25, 0), S_ * 16, GF); K.sign("poster0", (7.985, 23.2, 1.0), S_ * .8, Z * 1.2, .35); K.sign("poster2", (7.985, 22.2, 1.0), S_ * .8, Z * 1.2, .35); K.sign("poster3", (7.985, 21.2, 1.0), S_ * .8, Z * 1.2, .35)
    rows = [  # x0, x1, floors up, brick, tint, trim, shop name, view, frame, awning, light, facing
        (26, 38, 3, "brick_tan", (1, 1, 1), stone, "kicks", 3, ink, None, (.9, .8, 1), "s"), (38, 52, 5, "brick_plum", (1.05, 1, 1.05), sand, "arcade", 2, plum, None, (.6, .6, 1), "s"),
        (52, 70, 2, "brick_white", (.95, .95, 1), stone, "barber", 0, wine, ((.74, .16, .18), (.94, .92, .88)), (1, .9, .8), "s"),
        (-24, -8, 4, "brick_tan", (1, .96, .92), cream, "pizza", 3, wine, ((.78, .18, .16), (.95, .9, .78)), (1, .74, .4), "s"), (-37, -24, 2, "brick_white", (.98, .94, .90), stone, "laundry", 1, navy, None, (.62, .82, 1), "s"),
        (-52, -37, 5, "brick_red", (.94, .9, .95), sand, None, 0, ink, None, None, "s"), (-70, -52, 3, "brick_plum", (1, 1, 1), stone, None, 0, plum, None, None, "s"),
        (-25, -8, 3, "brick_plum", (1.08, 1, 1.05), sand, "records", 2, plum, ((.5, .24, .62), (.92, .86, .9)), (1, .5, .85), "n"), (-39, -25, 5, "brick_tan", (.96, .94, .96), stone, None, 0, moss, None, None, "n"),
        (-54, -39, 3, "brick_red", (1, 1, 1), cream, "barber", 1, navy, None, (1, .9, .8), "n"), (-70, -54, 4, "brick_white", (.9, .88, .92), stone, None, 0, ink, None, None, "n"),
        (52, 70, 4, "brick_tan", (1, .95, .92), cream, "laundry", 1, navy, None, (.62, .82, 1), "n")]
    for x0, x1, up, mat, col, trim, name, view, frame, aw, gl, face in rows:
        y0, y1 = (9, 25) if face == "s" else (-25, -9)
        side = {(-24, "s"): "e", (-25, "n"): "e"}.get((x0, face), "")
        h = building(x0, y0, x1, y1, up, mat, col, trim, face + side)
        if side: K.wall(mat, (x1, y0, 0), N * 16, GF, col)
        if name: corner_shop(x0, x1, 9 if face == "s" else -9, face, name, view, frame, awning=aw, glow=gl)
        else: K.shutter((x0, 9, 0) if face == "s" else (x1, -9, 0), E if face == "s" else W, x1 - x0, GF, frame, [f"poster{int(i)}" for i in r.permutation(4)[:3]])
        K.roof(x0, y0, x1, y1, h, mat, col); rooftop_bits(x0, y0, x1, y1, h, tank=up in (5, 2) and face == "s")
    # up and down Tenth Ave
    for x0, x1, y0, y1, up, mat, f in ((8, 24, 25, 40, 2, "brick_white", "w"), (8, 24, 40, 56, 5, "brick_plum", "w"), (-24, -8, 25, 41, 5, "brick_red", "e"), (-24, -8, 41, 56, 3, "brick_tan", "e"),
                                       (8, 24, -41, -25, 4, "brick_red", "w"), (8, 24, -56, -41, 3, "brick_white", "w"), (-24, -8, -42, -25, 4, "brick_white", "e"), (-24, -8, -56, -42, 5, "brick_tan", "e")):
        h = building(x0, y0, x1, y1, up, mat, (1, 1, 1), stone, f); w = y1 - y0
        K.shutter((x0, y1, 0) if f == "w" else (x1, y0, 0), S_ if f == "w" else N, w, GF, (.2, .18, .26), ["poster1", "poster3"]); K.roof(x0, y0, x1, y1, h, mat, (1, 1, 1)); rooftop_bits(x0, y0, x1, y1, h, up == 5)
    # buildings that close the ends of the streets
    for x0, y0, x1, y1, up, mat, f in ((70, -24, 84, 24, 5, "brick_red", "w"), (-84, -24, -70, 24, 4, "brick_tan", "e"), (-22, 52, 22, 66, 5, "brick_tan", "s"), (-22, -66, 22, -52, 4, "brick_plum", "n")):
        building(x0, y0, x1, y1, up, mat, (.9, .88, .92), stone, f, .5)
        o, hu, w = dict(w=((x0, y1, 0), S_, y1 - y0), e=((x1, y0, 0), N, y1 - y0), s=((x0, y0, 0), E, x1 - x0), n=((x1, y1, 0), W, x1 - x0))[f]
        for i in range(3): K.shutter(np.array(o, float) + hu * w / 3 * i, hu, w / 3, GF, (.2, .18, .26))
        K.quad("roof", (x0, y0, GF + up * FH), (x1 - x0, 0, 0), (0, y1 - y0, 0), seg=4)
    K.box("metal", (-30, 17, GF + 2 * FH), (.3, .3, 2.2)); K.box("metal", (-34, 17, GF + 2 * FH), (.3, .3, 2.2))           # billboard over the laundry
    K.box("plain", (-32, 16.9, GF + 2 * FH + 2.2), (9.3, .3, 4.8), col=ink, bottom=True); K.sign("billboard", (-36.5, 16.74, GF + 2 * FH + 2.35), E * 9, Z * 4.5, 1.1); K.light((-32, 14, GF + 2 * FH + 4), (1, .55, .75), 260, .8)


def fire_escape():
    """Two lanes on the Tenth Ave side: walk along the wall, climb in the outer lane, always the same way."""
    x1, y0, L = 8.0, 10.6, 7.6; iron = (.24, .22, .30); lane = 1.15; x0 = x1 - 2 * lane
    def plate(xa, xb, ya, yb, z):
        K.box("metal", ((xa + xb) / 2, (ya + yb) / 2, z - .08), (xb - xa, yb - ya, .08), col=iron, bottom=True)
    def rail(a, b, solid=True):
        a, b = np.array(a, float), np.array(b, float)
        for h in (.55, 1.05): K.tube("metal", a + Z * h, b + Z * h, .025, n=5, col=iron, cap=False)
        n = max(1, int(np.linalg.norm((b - a)[:2]) / .55))
        for i in range(n + 1): p = a + (b - a) * i / n; K.tube("metal", p, p + Z * 1.05, .016, n=4, col=iron, cap=False)
        if solid: K.quad("col", a, b - a, Z * 1.1); K.quad("col", b, a - b, Z * 1.1)
    zs = [CURB] + [GF + k * FH for k in range(5)]
    for k, z in enumerate(zs):
        lo, hi = (y0 + 1.2, y0 + 1.2 + (5.2 if k == 0 else 4.7))
        if k:
            plate(x1 - lane, x1, y0, y0 + L, z); plate(x0, x1 - lane, y0, y0 + 1.2, z); prev = y0 + 1.2 + (5.2 if k == 1 else 4.7); plate(x0, x1 - lane, prev, y0 + L, z)
            rail((x0, y0, z), (x1, y0, z)); rail((x1, y0 + L, z), (x0, y0 + L, z)); rail((x0, y0 + L, z), (x0, prev, z)); rail((x0, y0 + 1.2, z), (x0, y0, z))
            if k == 5: rail((x0, y0 + 1.2, z), (x1 - lane, y0 + 1.2, z)); 
            rail((x1 - lane, (hi if k < 5 else y0 + 1.2), z), (x1 - lane, prev, z)) if k == 5 else None
            for y in (y0 + .3, y0 + L / 2, y0 + L - .3): e = x1 - lane + .05 if y == y0 + L / 2 else x0 + .2; K.tube("metal", (x1, y, z - 1.1), (e, y, z - .1), .035, n=5, col=iron, cap=False)
        if k < 5:
            z2 = zs[k + 1]; n = 14 if k else 18
            for i in range(n): K.box("metal", ((x0 + x1 - lane) / 2, lo + (hi - lo) * (i + .5) / n, z + (z2 - z) * (i + 1) / n - .05), (lane - .1, .27, .05), col=(.32, .30, .38), bottom=True)
            for x in (x0 + .04, x1 - lane - .04): K.tube("metal", (x, lo, z), (x, hi, z2), .045, n=5, col=iron, cap=False); rail((x, lo, z), (x, hi, z2))
            run = (hi - lo) / n; K.quad("col", (x0, lo - run, z), (lane, 0, 0), (0, hi - lo, z2 - z)); K.quad("col", (x0, hi - run, z2), (lane, 0, 0), (0, run, 0))   # smooth ramp over the step edges
    K.light((x0 + .5, y0 + 3, GF - .5), SODIUM, 60)
    return y0


def rounded(cx, cy, z0, L, prof, yaw, mat, col, n=16):
    """Loft of rounded rectangles: prof rows are (height, half length front, half length back, half width, squareness)."""
    a = np.linspace(0, 2 * np.pi, n + 1); V, UV, C = [], [], []
    for h, lf, lb, w, e in prof:
        c, s = np.cos(a), np.sin(a); x = np.sign(c) * np.abs(c) ** e * np.where(c > 0, lf, lb); y = np.sign(s) * np.abs(s) ** e * w
        V.append(np.stack([cx + x * np.cos(yaw) - y * np.sin(yaw), cy + x * np.sin(yaw) + y * np.cos(yaw), np.full(n + 1, z0 + h)], 1)); UV.append(np.stack([a, np.full(n + 1, h)], 1))
    f = []
    for k in range(len(prof) - 1):
        for i in range(n): q = k * (n + 1) + i; f += [(q, q + 1, q + n + 2), (q, q + n + 2, q + n + 1)]
    q = (len(prof) - 1) * (n + 1); f += [(q, q + i, q + i + 1) for i in range(1, n - 1)]
    K.add(mat, np.concatenate(V), np.concatenate(UV), f, col)


def car(x, y, yaw, col, van=False):
    c, s = np.cos(yaw), np.sin(yaw); P = lambda a, b, h: np.array([x + a * c - b * s, y + a * s + b * c, h]); fw, rt = np.array([c, s, 0]), np.array([-s, c, 0]); col = np.asarray(col)
    body = [(.26, 2.0, 2.0, .80, .38), (.34, 2.12, 2.1, .88, .34), (.62, 2.18, 2.14, .92, .34), (.80, 2.10, 2.12, .90, .36), (.93, 1.95, 2.02, .84, .42)]
    rounded(x, y, 0, 4.3, body, yaw, "plain", col, 24)
    if van:
        rounded(*P(-.35, 0, 0)[:2], .9, 0, [(0, 1.75, 1.68, .85, .3), (.55, 1.45, 1.66, .82, .3)], yaw, "plain", (.08, .10, .15), 20); rounded(*P(-.38, 0, 0)[:2], 1.42, 0, [(0, 1.5, 1.68, .84, .3), (.42, 1.35, 1.66, .80, .3), (.52, 1.15, 1.5, .66, .35)], yaw, "plain", col * .98, 20)
    else:
        rounded(*P(-.25, 0, 0)[:2], .9, 0, [(0, 1.25, 1.30, .82, .36), (.40, .74, .92, .68, .40)], yaw, "plain", (.08, .10, .15), 20); rounded(*P(-.33, 0, 0)[:2], 1.27, 0, [(0, .84, .88, .70, .40), (.07, .74, .80, .63, .44), (.10, .5, .55, .45, .5)], yaw, "plain", col, 20)
        for b in (-1, 1): K.tube("plain", P(.98, b * .80, .92), P(.44, b * .67, 1.32), .035, n=5, col=col, cap=False); K.tube("plain", P(-1.52, b * .78, .92), P(-1.12, b * .66, 1.32), .05, n=5, col=col, cap=False); K.tube("plain", P(-.30, b * .83, .92), P(-.28, b * .69, 1.32), .035, n=5, col=col, cap=False)
    for a in (-1.32, 1.34):
        for b in (-1, 1):
            o, i = P(a, b * .93, .34), P(a, b * .60, .34)
            K.tube("plain", i, o, .37, n=18, col=(.03, .03, .04)); K.tube("plain", P(a, b * .90, .34), P(a, b * .935, .34), .34, n=18, col=(.09, .09, .10)); K.tube("metal", P(a, b * .925, .34), P(a, b * .945, .34), .21, .16, n=10, col=(.85, .86, .92))
    for b in (-1, 1):
        K.box("glow", P(2.03, b * .58, .60), (.16, .36, .14), yaw, (.55, .54, .48)); K.box("glow", P(-2.02, b * .60, .62), (.14, .38, .13), yaw, (.62, .06, .08)); K.box("plain", P(.62, b * .98, .92), (.13, .17, .12), yaw, col * .8, bottom=True)
    K.box("plain", P(2.13, 0, .40), (.08, 1.1, .16), yaw, (.07, .07, .09), bottom=True); K.box("metal", P(2.15, 0, .44), (.06, .42, .10), yaw, (.9, .88, .7), bottom=True); K.box("metal", P(-2.12, 0, .44), (.06, .42, .10), yaw, (.9, .88, .7), bottom=True)


def lamp(x, y, dx, dy, col=SODIUM, power=520):
    iron = (.20, .20, .27); z = CURB
    K.tube("metal", (x, y, z), (x, y, z + .7), .15, .10, n=10, col=iron); K.tube("metal", (x, y, z + .7), (x, y, z + 5.6), .07, .05, n=8, col=iron, rows=5)
    p = [np.array([x + dx * t, y + dy * t, z + 5.6 + .5 * np.sin(t * 1.3)]) for t in np.linspace(0, 1.4, 6)]; K.line("metal", p, .04, 6, iron)
    e = p[-1]; K.tube("metal", e - Z * .02, e + Z * .14, .30, .12, n=14, col=iron); K.tube("glow", e + Z * .0, e - Z * .10, .26, .16, n=14, col=np.asarray(col) * 1.0); K.light(e - Z * .4, col, power, .18)


def tree(x, y, h=4.6):
    K.box("concrete", (x, y, CURB), (1.3, 1.3, .06), col=(.5, .46, .44)); top = np.array([x + r.uniform(-.2, .2), y + r.uniform(-.2, .2), h * .62])
    K.tube("wood", (x, y, CURB), top, .11, .06, n=7, col=(.46, .38, .36), rows=3)
    for i in range(5):
        a = i * 1.26 + r.uniform(0, .6); q = top + np.array([np.cos(a) * 1.0, np.sin(a) * 1.0, r.uniform(.6, 1.3)]); K.tube("wood", top - Z * .3, q, .045, .015, n=5, col=(.46, .38, .36), cap=False)
    for i in range(26):
        d = r.normal(size=3); d /= np.linalg.norm(d); c = top + np.array([0, 0, .95]) + d * np.array([1.25, 1.25, .95]) * r.uniform(.55, 1)
        u = np.cross(d, r.normal(size=3)); u /= np.linalg.norm(u); v = np.cross(d, u); s = r.uniform(.95, 1.35); g = .75 + .35 * (d[2] * .5 + .5); u0, v0 = r.random(2) * .5
        K.quad("leaves", c - u * s / 2 - v * s / 2, u * s, v * s, (u0, v0, u0 + .5, v0 + .5), (g, g, g * .95), seg=2)


def street_things():
    for x in (-60, -44, -28, -13.5, 15, 31, 46, 60):
        lamp(x, RM + .6, 0, -1); lamp(x + 7.5 if abs(x + 7.5) > 6 else 21, -RM - .6, 0, 1)
    for y in (18, 34, -18, -34): lamp(RT + .6 if y < 0 else -RT - .6, y, -1 if y < 0 else 1, 0)
    for x in (-53, -36, -20, 22, 38.5, 53): tree(x, RM + 1.0)
    for x in (-46, -29, -14, 30, 40, 58): tree(x, -RM - 1.0)
    for y in (30, 42, -28, -40): tree(RT + 1.0, y) if y < 0 else tree(-RT - 1.0, y)
    cars = [(-34, 3.9, 0, (.50, .16, .18)), (-27.5, 3.9, 0, (.20, .30, .46)), (-49, 3.9, 0, (.78, .74, .66)), (28, 3.9, 0, (.36, .18, .50)), (35, 3.9, 0, (.16, .17, .20)), (49, 3.9, 0, (.20, .46, .44)),
            (-19, -3.9, np.pi, (.86, .62, .22)), (-32, -3.9, np.pi, (.70, .70, .74)), (-42, -3.9, np.pi, (.24, .38, .28)), (33.5, -3.9, np.pi, (.74, .32, .22)), (44, -3.9, np.pi, (.26, .26, .32)), (2.9, 32, np.pi / 2, (.5, .5, .56)), (-2.9, -30, -np.pi / 2, (.22, .22, .36)), (-2.9, 22, -np.pi / 2, (.62, .22, .3))]
    for i, (x, y, a, c) in enumerate(cars): car(x, y, a + r.uniform(-.02, .02), c, van=i in (2, 6, 10))
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):                                             # traffic lights and street names
        x, y = sx * (RT + .7), sy * (RM + .7); iron = (.18, .20, .22)
        K.tube("metal", (x, y, CURB), (x, y, 5.0), .09, .07, n=8, col=iron, rows=4); K.tube("metal", (x, y, 4.8), (x, y - sy * 3.4, 5.1), .05, n=6, col=iron)
        c = np.array([x - sx * .0, y - sy * 3.4, 4.35]); K.box("plain", c - Z * .15, (.30, .32, 1.02), col=(.82, .62, .16), bottom=True)
        for i, g in enumerate(((.10, .55, .30), (.22, .16, .04), (.24, .05, .04))):
            for n in (1, -1): K.tube("glow", c + np.array([n * .15, 0, .02 + i * .31]), c + np.array([n * .19, 0, .02 + i * .31]), .11, n=12, col=np.array(g) * (1.6 if i == 0 else .7))
        for k, u, z in (("street1", E, 3.5), ("street2", N, 3.8)):
            K.sign(k, np.array([x, y, z]) - u * .65 + np.cross(u, Z) * .02, u * 1.3, Z * .25, .55); K.sign(k, np.array([x, y, z]) + u * .65 - np.cross(u, Z) * .02, -u * 1.3, Z * .25, .55)
    red = (.72, .16, .14)
    for x, y in ((11.5, RM + .7), (-22, -RM - .7)):
        K.tube("plain", (x, y, CURB), (x, y, .75), .13, n=10, col=red); K.tube("plain", (x, y, .75), (x, y, .92), .15, .04, n=10, col=red); K.tube("plain", (x - .24, y, .58), (x + .24, y, .58), .07, n=8, col=red); K.tube("plain", (x, y, CURB), (x, y, .24), .19, n=10, col=red)
    for x, y in ((13.2, 5.9), (-12, 5.9), (-10.5, -5.9), (29, 5.9), (-30.5, 5.9)):
        K.tube("metal", (x, y, CURB), (x, y, 1.05), .27, .31, n=12, col=(.28, .34, .33)); K.tube("metal", (x, y, 1.05), (x, y, 1.12), .33, n=12, col=(.2, .24, .24)); K.tube("plain", (x, y, 1.125), (x, y, 1.13), .2, n=12, col=(.03, .03, .04))
    for x, y in ((24.6, 8.2), (25.3, 8.3), (24.9, 7.7), (-38, 8.2), (-37.5, 7.8), (-26.3, -8.2), (-26.9, -7.9)): rounded(x, y, CURB, 1, [(0, .30, .32, .30, .8), (.25, .38, .36, .36, .9), (.48, .24, .22, .24, 1), (.60, .06, .07, .06, 1)], r.uniform(0, 3), "plain", (.10, .10, .14), 10)
    for x, y, c in ((10.2, 5.8, (.20, .40, .70)), (9.6, 5.8, (.80, .56, .16)), (-15, 5.8, (.64, .18, .24))): K.box("metal", (x, y, .35), (.48, .42, .85), col=c); K.box("plain", (x, y, CURB), (.1, .1, .25), col=(.1, .1, .1)); K.quad("plain", (x + .19, y + .215, .72), (-.38, 0, 0), (0, 0, .38), col=(.88, .86, .8))
    for x, y in ((-18, 8.0), (33, 8.0), (-12.5, -8.0)):                                             # benches
        for k in range(3): K.box("wood", (x, y - .15 + k * .15, .55), (1.7, .12, .05), bottom=True); 
        for k in (-.7, .7): K.box("metal", (x + k, y, CURB), (.07, .42, .40), col=(.2, .2, .26))
    K.box("metal", (27.2, 26.5, 0), (.1, .1, .1))


def garage():
    x0, x1, y0, y1, H = 8.0, 28.0, -25.0, -9.0, 7.2; col, trim = (.98, .95, .92), (.80, .72, .62); t = .35
    door, small = (11.0, 0, 6.2, 4.1), (3.2, 0, 1.3, 2.5)                                        # measured along the front, from the east end
    front = [(28 - 17.2, 0, 6.2, 4.1), (28 - 24.6, 0, 1.3, 2.5)]
    K.wall("brick_tan", (x1, y1, 0), W * 20, H, col, front); K.quad("brick_tan", (x1, y0, 0), N * 16, Z * H, col=col); K.quad("brick_tan", (x0, y1, 0), S_ * 16, Z * H, col=col)
    K.quad("brick_tan", (x0, y0, 0), E * 20, Z * H, col=col, seg=3)
    for l, b, w, h in front: K.reveal("concrete", np.array([x1 - l, y1, b + .0]), W, w, h, t, trim)
    K.cornice((x1, y1, 0), W, 20, H + .2, trim); K.roof(x0, y0, x1, y1, H, "brick_tan", col)
    K.box("concrete", (14.1 - 0, y1 + .08, 4.1), (6.8, .3, .4), col=trim, bottom=True); K.box("shutter", (14.1, y1 - t - .25, 3.65), (6.2, .5, .6), col=(.8, .8, .86), bottom=True, tile=1)
    K.box("plain", (14.1, y1 + .16, 4.72), (7.7, .28, 1.52), col=(.16, .14, .16), bottom=True); K.sign("garage", (17.85, y1 + .31, 4.78), W * 7.5, Z * 1.40, 1.4); K.light((14.1, y1 + 1.6, 4.4), (1, .66, .34), 260, .6)
    K.quad("concrete", (x0, y1, CURB + .012), (20, 0, 0), (0, .01, 0))
    # inside
    a0, a1, b0, b1, h = x0 + t, x1 - t, y0 + t, y1 - t, 6.6; z = CURB
    K.quad("concrete", (a0, b0, z), (a1 - a0, 0, 0), (0, b1 - b0 + t, 0), col=(.92, .90, .90)); K.quad("roof", (a0, b1, h), (a1 - a0, 0, 0), (0, b0 - b1, 0), col=(.9, .8, .75))
    K.quad("brick_white", (a0, b0, 0), N * (b1 - b0), Z * h); K.quad("brick_white", (a1, b1, 0), S_ * (b1 - b0), Z * h); K.quad("brick_white", (a1, b0, 0), W * (a1 - a0), Z * h)
    K.wall("brick_white", (a0, b1, 0), E * (a1 - a0), h, (1, 1, 1), [(10.9 + 0 - .25 - 0 + .0 - (a0 - 8) + .0, 0, 6.2, 4.1) if False else (11.0 - a0, 0, 6.2, 4.1), (23.3 - a0, 0, 1.3, 2.5)])
    for x in np.arange(a0 + 1.5, a1, 3.2): K.box("metal", (x, (b0 + b1) / 2, h - .35), (.16, b1 - b0, .3), col=(.42, .24, .20), bottom=True)
    lift = (14.0, -15.6)
    for s in (-1, 1): K.box("metal", (lift[0] + s * 1.45, lift[1], z), (.3, .4, 3.0), col=(.78, .30, .14)); K.box("metal", (lift[0] + s * .95, lift[1], z + 1.35), (.9, .16, .1), col=(.25, .25, .3), bottom=True)
    n0 = len(K.parts); car(lift[0], lift[1], np.pi / 2, (.62, .16, .30))
    K.parts[n0:] = [(m, v + Z * 1.45, u, f, c) for m, v, u, f, c in K.parts[n0:]]
    K.box("metal", (9.2, -16, z), (1.0, 6.0, .92), col=(.52, .20, .16), top_mat="wood"); K.quad("wood", (a0 + .02, -19, 1.5), N * 6, Z * 1.6, col=(.7, .62, .56))
    for i in range(16): yy = -18.7 + i * .36; hh = r.uniform(.3, .8); K.box("metal", (a0 + .07, yy, 2.9 - hh), (.05, .07, hh), col=(.8, .8, .84), bottom=True); K.box("plain", (a0 + .08, yy, 2.55 - hh), (.06, .1, .34), col=[(.78, .2, .14), (.16, .34, .6), (.9, .66, .14)][i % 3], bottom=True)
    for i, (x, y) in enumerate(((10.6, -11), (10.6, -11), (10.6, -11), (17.9, -12.3), (17.9, -12.3))): zz = z + (i % 3) * .24; K.tube("plain", (x, y, zz), (x, y, zz + .23), .36, n=16, col=(.05, .05, .06))
    K.box("plain", (18.6, -11, z), (.8, .5, 1.05), col=(.74, .16, .14)); [K.box("metal", (18.6, -10.74, z + .12 + k * .18), (.7, .03, .12), col=(.85, .85, .88), bottom=True) for k in range(5)]
    # lounge
    K.quad("plain", (20.6, -18.6, z + .015), (5.4, 0, 0), (0, 4.0, 0), col=(.36, .17, .42)); K.quad("plain", (20.85, -18.35, z + .02), (4.9, 0, 0), (0, 3.5, 0), col=(.86, .66, .38)); K.quad("plain", (21.05, -18.15, z + .025), (4.5, 0, 0), (0, 3.1, 0), col=(.50, .20, .34))
    def sofa(x, y, yaw, w, c):
        s, q = np.sin(yaw), np.cos(yaw); P = lambda a, b, h: (x + a * q - b * s, y + a * s + b * q, z + h); c = np.asarray(c)
        rounded(*P(0, 0, 0), 0, [(.1, w / 2, w / 2, .48, .25), (.42, w / 2, w / 2, .48, .25), (.46, w / 2 - .05, w / 2 - .05, .43, .25)], yaw, "plain", c * .8, 20); rounded(*P(0, .36, .1), 0, [(0, w / 2, w / 2, .16, .3), (.72, w / 2, w / 2, .16, .3), (.80, w / 2 - .08, w / 2 - .08, .08, .4)], yaw, "plain", c, 20)
        for k in (-1, 1): rounded(*P(k * (w / 2 - .06), 0, .1), 0, [(0, .15, .15, .5, .3), (.5, .15, .15, .5, .3), (.57, .08, .08, .42, .4)], yaw, "plain", c, 16)
        m = int(w / .85)
        for i in range(m): rounded(*P((i - (m - 1) / 2) * (w - .4) / m, -.06, .46), 0, [(0, (w - .4) / m / 2, (w - .4) / m / 2, .36, .3), (.12, (w - .4) / m / 2, (w - .4) / m / 2, .36, .3), (.17, (w - .5) / m / 2 - .04, (w - .5) / m / 2 - .04, .30, .4)], yaw, "plain", c * 1.12, 16)
    sofa(23.3, -14.6, 0, 3.0, (.20, .40, .42)); sofa(20.9, -16.6, np.pi / 2, 2.0, (.52, .30, .20)); K.box("wood", (23.3, -16.6, z), (1.4, .7, .42)); K.box("plain", (23.6, -16.5, z + .42), (.4, .4, .06), col=(.85, .3, .2))
    K.box("wood", (23.3, -18.95, z), (2.6, .5, .55), col=(.5, .42, .4)); K.box("plain", (23.3, -19.05, z + .62), (2.1, .1, 1.2), col=(.05, .05, .07)); K.sign("arcade", (22.35, -18.99, z + .72), E * 1.9, Z * 1.0, 1.0) if False else K.quad("glow", (24.25, -18.99, z + .70), W * -1.9 * -1, Z * 1.04, (0, 0, 1, 1), (.20, .42, .60))
    K.light((23.3, -17.8, 1.4), (.4, .7, 1), 28)
    # Kai's corner, under the loft
    K.box("wood", (12.4, -24.0, z), (4.4, 1.0, .76), col=(.62, .62, .7))
    for i in range(3): K.box("plain", (11.0 + i * 1.35, -24.3, z + .95), (1.2, .06, .72), col=(.05, .05, .07), bottom=True); K.quad("glow", (11.55 + i * 1.35, -24.265, z + .99), W * 1.1, Z * .64, (0, 0, 1, 1), [(.10, .62, .60), (.16, .40, .66), (.10, .66, .50)][i])
    K.light((12.4, -23.0, 1.7), TEAL, 60, .3); K.box("plain", (15.1, -24.0, z), (.4, .7, .75), col=(.1, .1, .14)); K.quad("glow", (15.3, -23.645, z + .1), W * .4, Z * .06, (0, 0, 1, 1), (.2, 1, .9))
    # arcade machine, clothes rail, kitchen
    for x, c in ((26.9, (.46, .16, .56)), (25.9, (.14, .34, .52))): K.box("plain", (x, -10.1, z), (.8, .8, 1.0), col=c); K.box("plain", (x, -9.85, z + 1.0), (.8, .3, .95), col=c); K.sign("arcade" if x > 26 else "open", (x + .36, -10.02, z + 1.7), W * .72, Z * .18, 1.4); K.quad("glow", (x + .32, -10.02, z + 1.08), W * .64, Z * .52, (0, 0, 1, 1), (.5, .2, .7) if x > 26 else (.16, .5, .66))
    K.light((26.4, -11.0, 1.6), PINK, 30)
    K.tube("metal", (25.4, -23.9, 1.9), (27.4, -23.9, 1.9), .025, n=6); [K.tube("metal", (x, -23.9, z), (x, -23.9, 1.9), .025, n=6) for x in (25.4, 27.4)]
    for i in range(9): K.box("plain", (25.6 + i * .2, -23.9, 1.05), (.10, .5, .78), col=[(.30, .14, .42), (.88, .82, .70), (.12, .11, .14), (.52, .24, .62), (.2, .24, .34)][i % 5], bottom=True)
    K.box("wood", (19.4, -24.2, z), (4.0, .8, .9), col=(.5, .6, .62), top_mat="concrete"); K.box("metal", (22.0, -24.1, z), (.85, .85, 1.95), col=(.92, .62, .46)); K.box("wood", (19.4, -24.45, 2.0), (4.0, .4, .8), col=(.5, .6, .62), bottom=True)
    for x, y in ((14, -12.2), (23.3, -16), (18.5, -21.5), (10.5, -20.5)): K.tube("plain", (x, y, h), (x, y, 4.6), .012, n=4, col=(.05, .05, .05), cap=False); K.tube("metal", (x, y, 4.35), (x, y, 4.65), .42, .10, n=16, col=(.14, .24, .24)); K.tube("glow", (x, y, 4.42), (x, y, 4.36), .16, .12, n=10, col=(1, .86, .62)); K.light((x, y, 4.1), (1, .80, .55), 210, .16)


def court():
    x0, x1, y0, y1 = 28.0, 52.0, -25.0, -9.0; z = CURB; q = lambda a, b, w, d, c, k=0: K.quad("concrete", (a, b, z + .012 + k * .004), (w, 0, 0), (0, d, 0), col=c)
    q(x0, y0, x1 - x0, y1 - y0, (.36, .22, .46)); q(x0 + 2, y0 + 1.8, 20, 12.4, (.22, .52, .54), 1); w = (.93, .91, .86)
    for a, b, l, d in ((30, -23.2, 20, .08), (30, -10.88, 20, .08), (30, -23.2, .08, 12.4), (49.92, -23.2, .08, 12.4), (39.96, -23.2, .08, 12.4), (34.6, -19.2, .08, 4.4), (45.3, -19.2, .08, 4.4), (30, -19.2, 4.6, .08), (30, -14.88, 4.6, .08), (45.3, -19.2, 4.6, .08), (45.3, -14.88, 4.6, .08)): q(a, b, l, d, w, 3)
    q(30.08, -19.12, 4.5, 4.24, (.72, .36, .30), 2); q(45.4, -19.12, 4.5, 4.24, (.72, .36, .30), 2)
    t = np.linspace(0, 2 * np.pi, 41)
    for cx, a, b, R in ((40, 0, 2 * np.pi, 1.8), (31.4, -1.25, 1.25, 6.4), (48.6, np.pi - 1.25, np.pi + 1.25, 6.4)):
        s = np.linspace(a, b, 41); o = np.stack([cx + R * np.cos(s), -17 + R * np.sin(s), np.full(41, z + .026)], 1); i = np.stack([cx + (R - .08) * np.cos(s), -17 + (R - .08) * np.sin(s), np.full(41, z + .026)], 1)
        K.add("concrete", np.vstack([o, i]), np.zeros((82, 2)), [f for k in range(40) for f in ((k, k + 1, k + 42), (k, k + 42, k + 41))], w)
    for s, x in ((1, 29.3), (-1, 50.7)):
        K.tube("metal", (x, -17, z), (x, -17, 3.5), .09, n=8, col=(.3, .3, .36), rows=3); K.tube("metal", (x, -17, 3.4), (x + s * 1.2, -17, 3.6), .06, n=6, col=(.3, .3, .36)); K.box("plain", (x + s * 1.25, -17, 2.95), (.06, 1.8, 1.1), col=(.92, .92, .94), bottom=True); K.box("plain", (x + s * 1.29, -17, 3.1), (.01, .62, .46), col=(.8, .3, .2))
        rim = [(x + s * 1.52 + .23 * np.cos(a), -17 + .23 * np.sin(a), 3.2) for a in np.linspace(0, 6.283, 15)]; K.line("plain", rim, .015, 5, (.92, .40, .14)); K.tube("fence", (x + s * 1.52, -17, 2.8), (x + s * 1.52, -17, 3.2), .14, .23, n=12, col=(1.2, 1.2, 1.2), cap=False)
    for a, b in (((28.1, -9.1), (37.6, -9.1)), ((40.4, -9.1), (51.9, -9.1))):
        L = b[0] - a[0]; K.quad("fence", (b[0], b[1], z), (-L, 0, 0), Z * 3.6, (0, 0, L * 2, 7.2), (.8, .8, .9)); n = int(L / 2.3) + 1
        for i in range(n + 1): x = a[0] + L * i / n; K.tube("metal", (x, a[1], z), (x, a[1], 3.8), .04, n=6, col=(.42, .42, .5))
        for h in (.1, 3.6): K.tube("metal", (a[0], a[1], z + h), (b[0], b[1], z + h), .03, n=5, col=(.42, .42, .5), cap=False)
    K.quad("brick_tan", (28, -25, 0), N * 16, Z * 7.2, col=(.98, .95, .92)) if False else None
    K.quad("brick_plum", (52, -25, 0), W * 24, Z * 4.4, col=(1, 1, 1)); K.box("concrete", (40, -25.1, 4.4), (24, .4, .14), col=(.7, .7, .74)); K.sign("mural", (51.985, -10.6, .7), S_ * 13, Z * 6.5, .42)
    for x in (34, 46): K.tube("metal", (x, -24.6, z), (x, -24.6, 7.0), .07, n=8, col=(.3, .3, .36), rows=4); K.box("metal", (x, -24.3, 6.9), (1.1, .5, .3), col=(.3, .3, .36), bottom=True); K.quad("glow", (x + .5, -24.04, 6.92), W * 1.0, Z * .26, (0, 0, 1, 1), (1, .98, .92)); K.light((x, -23.4, 6.7), (.86, .92, 1), 700, .5)
    for i in range(3): K.box("wood", (40, -24.2 + i * .5 - .2, z + .85 - i * .35), (6, .45, .08), col=(.8, .8, .9), bottom=True)
    for x in (37.4, 40, 42.6): K.box("metal", (x, -23.9, z), (.08, 1.3, .5), col=(.3, .3, .36))


def party(gap):
    z = ROOF; K.roof(8, 9, 26, 25, z, "brick_red", (1, 1, 1), mat="roof", gap=gap)
    K.quad("wood", (9.0, 9.6, z + .03), (16.2, 0, 0), (0, 11.2, 0), col=(.86, .78, .76))                                            # deck
    # stair house
    K.box("brick_red", (23.4, 22.6, z), (4.2, 4.0, 2.9)); K.box("concrete", (23.4, 22.6, z + 2.9), (4.5, 4.3, .16), col=(.7, .66, .68), bottom=True); K.box("plain", (21.27, 22.6, z), (.08, 1.1, 2.2), col=(.20, .32, .34)); K.box("glow", (21.2, 22.6, z + 2.45), (.12, .5, .14), col=(1, .72, .4), bottom=True); K.light((20.8, 22.6, z + 2.3), SODIUM, 45)
    # stage: DJ booth, speakers, the big neon
    K.box("wood", (15.5, 22.8, z), (7.6, 3.2, .36), col=(.40, .34, .42)); s = z + .36
    K.box("plain", (15.5, 22.1, s), (2.6, .8, 1.02), col=(.12, .10, .18)); 
    for i in range(9): K.box("glow", (14.35 + i * .288, 21.68, s + .12), (.10, .03, .14 + .09 * (i * 5 % 7)), col=[VIOLET, PINK, TEAL][i % 3])
    for x in (14.85, 16.15): K.tube("plain", (x, 22.1, s + 1.02), (x, 22.1, s + 1.07), .24, n=20, col=(.04, .04, .05)); K.tube("glow", (x, 22.1, s + 1.071), (x, 22.1, s + 1.075), .08, n=12, col=(.6, .3, .9))
    K.box("metal", (15.5, 22.1, s + 1.02), (.42, .5, .08), col=(.25, .25, .3))
    for x in (12.3, 18.7):
        K.box("plain", (x, 22.6, s), (1.1, .9, 2.1), col=(.07, .07, .09))
        for h, q in ((.5, .40), (1.35, .40), (1.88, .13)): K.tube("metal", (x, 22.14, s + h), (x, 22.10, s + h), q, q * .9, n=18, col=(.3, .3, .34)); K.tube("plain", (x, 22.10, s + h), (x, 22.09, s + h), q * .8, q * .3, n=18, col=(.05, .05, .06))
    for x in (11.9, 19.1): K.tube("metal", (x, 24.3, z), (x, 24.3, z + 5.2), .06, n=6, col=(.24, .22, .3))
    for h in (2.9, 5.0): K.tube("metal", (11.9, 24.3, z + h), (19.1, 24.3, z + h), .04, n=6, col=(.24, .22, .3))
    x_, y_, w_, h_ = __import__("textures").SIGNS["westbrook"]
    K.quad("neon", (11.7, 24.2, z + 3.0), E * 7.6, Z * 1.9, (x_ / 2048, y_ / 2048, (x_ + w_) / 2048, (y_ + h_) / 2048), (1.35, 1.35, 1.35)); K.light((15.5, 23.0, z + 3.9), VIOLET, 330, .9)
    # dance floor
    pal = [VIOLET, PINK, TEAL, (1, .70, .36)]
    for i in range(6):
        for j in range(6):
            c = np.array(pal[(i * 2 + j * 3 + (i * j) % 3) % 4]) * (.72 if (i + j) % 2 else .46); K.box("glow", (13.0 + i * 1.0, 14.4 + j * 1.0, z + .03), (.94, .94, .06), col=c)
    K.box("metal", (15.5, 16.9, z + .03), (6.2, 6.2, .035), col=(.12, .11, .16))
    for x, y, c in ((13.6, 15.4, VIOLET), (17.4, 15.4, PINK), (13.6, 18.4, TEAL), (17.4, 18.4, PINK)): K.light((x, y, z + 1.0), c, 40, .7)
    # bar
    K.box("wood", (23.4, 14.2, z), (.8, 5.2, 1.08), col=(.52, .36, .34)); K.box("concrete", (23.35, 14.2, z + 1.08), (1.0, 5.5, .07), col=(.3, .28, .34), bottom=True); K.box("glow", (22.96, 14.2, z + .10), (.03, 5.0, .05), col=TEAL); K.light((22.4, 14.2, z + .35), TEAL, 34, .5)
    K.box("wood", (25.3, 14.2, z), (.35, 5.0, 2.3), col=(.42, .30, .32))
    for h in (.95, 1.4, 1.85):
        K.box("glow", (25.1, 14.2, z + h - .035), (.03, 4.7, .03), col=(1, .62, .32))
        for i in range(17): c = [(.20, .55, .40), (.80, .40, .16), (.60, .20, .50), (.24, .40, .74), (.86, .74, .36)][int(r.integers(0, 5))]; y = 12.0 + i * .275; K.tube("plain", (25.02, y, z + h), (25.02, y, z + h + .22), .045, n=6, col=c); K.tube("plain", (25.02, y, z + h + .22), (25.02, y, z + h + .32), .018, n=5, col=c)
    K.light((24.4, 14.2, z + 2.2), WARM, 70, .4)
    for y in (12.2, 13.5, 14.8, 16.1): K.tube("metal", (22.2, y, z), (22.2, y, z + .72), .03, n=6); K.tube("plain", (22.2, y, z + .72), (22.2, y, z + .80), .2, n=14, col=(.56, .20, .30)); K.tube("metal", (22.2, y, z), (22.2, y, z + .03), .2, n=12)
    # lounge by the south-west corner
    def seat(x, y, w, d, yaw, c):
        rounded(x, y, z, 0, [(.06, w / 2, w / 2, d / 2, .25), (.38, w / 2, w / 2, d / 2, .25), (.44, w / 2 - .06, w / 2 - .06, d / 2 - .06, .3)], yaw, "plain", c, 20); q = np.array([np.sin(yaw), -np.cos(yaw)]) * (d / 2 - .12); rounded(x + q[0], y + q[1], z, 0, [(.3, w / 2, w / 2, .15, .3), (.80, w / 2, w / 2, .13, .3), (.88, w / 2 - .06, w / 2 - .06, .07, .4)], yaw, "plain", np.asarray(c) * .9, 20)
        for k in (-1, 0, 1)[:: 1 if w > 2 else 2]: rounded(x + np.cos(yaw) * k * w * .3 + q[0] * .45, y + np.sin(yaw) * k * w * .3 + q[1] * .45, z + .42, 0, [(0, .22, .22, .1, .4), (.36, .20, .20, .08, .4), (.40, .1, .1, .03, .5)], yaw + .1 * k, "plain", [(.90, .72, .34), (.30, .70, .68), (.88, .82, .72)][k + 1], 12)
    seat(12.6, 10.5, 3.4, .95, 0, (.42, .20, .50)); seat(9.9, 12.4, 2.4, .95, -np.pi / 2, (.42, .20, .50)); K.box("wood", (12.5, 12.4, z), (1.3, .8, .40), col=(.8, .7, .7)); [K.tube("plain", (12.2 + i * .22, 12.4 + .1 * (i % 2), z + .4), (12.2 + i * .22, 12.4 + .1 * (i % 2), z + .54), .04, .05, n=8, col=c) for i, c in enumerate(((.9, .3, .3), (.3, .6, .9), (.95, .8, .4), (.9, .9, .9)))]
    K.tube("glow", (13.0, 12.4, z + .4), (13.0, 12.4, z + .56), .07, n=8, col=(1, .7, .35)); K.light((12.4, 12.2, z + .95), SODIUM, 30, .3); seat(17.6, 10.5, 2.6, .95, 0, (.20, .42, .46))
    for x, y in ((9.0, 20.4), (9.0, 21.6), (20.6, 10.1), (21.6, 10.1), (24.9, 10.2), (24.9, 18.6)):
        K.box("wood", (x, y, z), (.75, .75, .6), col=(.44, .36, .40)); K.quad("plain", (x - .33, y - .33, z + .57), (.66, 0, 0), (0, .66, 0), col=(.12, .09, .08))
        for i in range(9): d = r.normal(size=3); d[2] = abs(d[2]) * .4; d /= np.linalg.norm(d); u = np.cross(d, r.normal(size=3)); u /= np.linalg.norm(u); v = np.cross(d, u); c = np.array([x, y, z + 1.0]) + d * .22; a, b = r.random(2) * .6; K.quad("leaves", c - u * .45 - v * .45, u * .9, v * .9, (a, b, a + .4, b + .4), (1, 1, .95), seg=2)
    # poles and strings of bulbs
    poles = [(8.6, 9.6), (25.4, 9.6), (25.4, 20.0), (8.6, 20.4)]; mid = np.array([17, 15.5, z + 4.3])
    for x, y in poles: K.tube("metal", (x, y, z), (x, y, z + 3.6), .05, n=6, col=(.24, .22, .3))
    ends = [np.array([x, y, z + 3.55]) for x, y in poles]; runs = [(ends[0], ends[1]), (ends[1], ends[2]), (ends[3], ends[0]), (ends[3], ends[2]), (ends[0], ends[2]), (ends[1], ends[3]), (np.array([17, 9.4, z + 3.5]), np.array([15.5, 24.3, z + 5.0]))]
    for a, b in runs:
        L = np.linalg.norm(b - a); n = int(L / .85); p = [a + (b - a) * t - Z * 4 * .55 * t * (1 - t) for t in np.linspace(0, 1, n + 1)]; K.line("plain", p, .012, 3, (.04, .04, .05))
        for q in p[1:-1]: K.tube("glow", q - Z * .03, q - Z * .10, .022, .055, n=6, col=(1, .80, .46)); K.tube("glow", q - Z * .10, q - Z * .16, .055, .02, n=6, col=(1, .80, .46))
        for t in (.3, .7): K.light(a + (b - a) * t - Z * .9, (1, .74, .42), 46, .5)


def far_city():
    for i in range(170):
        a = r.uniform(0, 6.283); d = r.uniform(0, 1) ** .7 * 210 + 95; x, y = np.cos(a) * d, np.sin(a) * d
        w, l = r.uniform(12, 24, 2); h = r.uniform(12, 34) + (r.uniform(20, 90) if d > 170 else 0); k = np.array([1, .95, 1.1]) * r.uniform(.45, .8) * (1.15 - d / 420)
        o = r.random(2); T = 230
        for f, (p, u, wd) in enumerate((((x, y, 0), E, w), ((x + w, y, 0), N, l), ((x + w, y + l, 0), W, w), ((x, y + l, 0), S_, l))): K.quad("towers", p, u * wd, Z * h, (o[0] + f * .13, o[1] - h / T * 2, o[0] + f * .13 + wd / T, o[1]), k)
        K.quad("towers", (x, y, h), (w, 0, 0), (0, l, 0), (0, 0, .001, .001), k * .7)
        if h > 70: K.box("glow", (x + w / 2, y + l / 2, h), (.5, .5, 5), col=(.10, .10, .14)); K.box("glow", (x + w / 2, y + l / 2, h + 5), (1.0, 1.0, 1.0), col=(1, .16, .16))
    K.quad("towers", (-330, -330, -.4), (660, 0, 0), (0, 660, 0), (0, 0, .001, .001), (.5, .5, .6))


if __name__ == "__main__":
    ground(); buildings(); y0 = fire_escape(); garage(); court(); party((y0, y0 + 7.6) if False else (y0 + 6.0, y0 + 7.5)); street_things(); far_city()
    mats = sorted({p[0] for p in K.parts}); V, UV, F, C, M = [], [], [], [], []; n = 0
    for m, v, u, f, c in K.parts: V.append(v); UV.append(u); F.append(f + n); C.append(c); M.append(np.full(len(f), mats.index(m))); n += len(v)
    np.savez(sys.argv[1], v=np.concatenate(V), uv=np.concatenate(UV), f=np.concatenate(F), c=np.concatenate(C), m=np.concatenate(M), mats=np.array(mats), lights=np.array(K.lights))
    print("verts", n, "tris", sum(len(f) for f in F), "lights", len(K.lights), {m: int((np.concatenate(M) == i).sum()) for i, m in enumerate(mats)})
