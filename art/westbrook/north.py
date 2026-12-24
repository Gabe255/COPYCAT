"""Westbrook north of the tracks: the canal alley, Linden St, the clock at the end of Tenth Ave, Linden Park, Market Hall, the library, the rec centre, and the houses beyond East Ave.
town.py calls north() last, so nothing rolled here moves anything in the older streets."""
from town import *
from block import BINS, K, PLAN, S_, r
from dress import bar, bike, board, bulbs, cart, escape, leaves, planter, potted, rack, table

CREAM, STONE, SAND, INK = (.92, .88, .80), (.74, .70, .72), (.86, .78, .66), (.16, .14, .20)
MOSS, WINE, NAVY, PLUM = (.12, .26, .22), (.42, .10, .13), (.12, .17, .34), (.26, .12, .32)
YEL, PAINT = (.92, .72, .26), (.86, .85, .80)
FERN, LINDEN, HERON = 140., 125., 214.


def flat(mat, x0, y0, x1, y1, z=CURB, **k): K.quad(mat, (x0, y0, z), (x1 - x0, 0, 0), (0, y1 - y0, 0), **k)
def dash(x, y, w, d, c=YEL): K.quad("plain", (x - w / 2, y - d / 2, .012), (w, 0, 0), (0, d, 0), col=c, seg=4)
def keep_in(a, b, h=9.): K.quad("col", (*a, 0), np.array([b[0] - a[0], b[1] - a[1], 0.]), Z * h)


def streets_():
    road(-84, 70, -74, 219); road(74, 70, 84, 219); road(-RT, 70, RT, 120, 1.3); road(-74, 120, 74, 130); road(84, 120, 145, 130); road(-74, 209, 74, 219); road(84, 209, 145, 219); road(135, 130, 145, 209)
    for x0, y0, x1, y1, k in ((-88, 70, -84, 223, "e"), (-74, 70, -RT, 74, "swe"), (RT, 70, 74, 74, "swe"), (84, 70, 88, 116, "w"), (-74, 74, -70, 116, "w"), (-TX, 74, -RT, 116, "e"), (RT, 74, TX, 116, "w"), (70, 74, 74, 116, "e"),
                              (-74, 116, -RT, 120, "nwe"), (RT, 116, 74, 120, "nwe"), (84, 116, 149, 120, "nw"), (-74, 130, 74, 134, "swe"), (-74, 205, 74, 209, "nwe"), (-74, 134, -70, 205, "w"), (70, 134, 74, 205, "e"),
                              (84, 130, 135, 134, "swe"), (84, 205, 135, 209, "nwe"), (84, 134, 88, 205, "w"), (131, 134, 135, 205, "e"), (145, 120, 149, 223, "w"), (-84, 219, 145, 223, "s")): pave(x0, y0, x1, y1, k, seg=1.9)
    for x in (-RX, RX):
        for y in np.arange(76, 206, 5.5):
            if not 112 < y < 136: dash(x, y, .13, 2.6)
    for y in np.arange(76, 114, 5.5): dash(0, y, .13, 2.6)
    for y in np.arange(136, 206, 5.5): dash(FERN, y, .13, 2.6)
    for y in (LINDEN, HERON):
        for x in np.arange(-68, 132, 5.5):
            if not (68 < x < 90 or y == LINDEN and abs(x) < 8): dash(x, y, 2.6, .13)
    for y in (LINDEN, HERON):                                                                         # crossings
        for i in range(10): dash(-72.2, y - 4.5 + i, 2.4, .5, PAINT); dash(72.2, y - 4.5 + i, 2.4, .5, PAINT); dash(86, y - 4.5 + i, 2.4, .5, PAINT)
    for i in range(8): dash(-3.5 + i, 118.2, .5, 2.4, PAINT); dash(-6 + i * 1.7, 125, .5, 9.0, PAINT)
    for x, y in ((-30, 123), (22, 127.4), (100, 122.6), (-77, 160), (81, 178), (142, 170), (2, 96)): K.tube("metal", (x, y, 0), (x, y, .015), .42, n=18, col=(.42, .42, .46))


def lamps_():
    for i, y in enumerate(np.arange(80, 216, 19.0)):
        if abs(y - LINDEN) > 7 and abs(y - HERON) > 6: lamp(-85.4, y, 1, 0) if i % 2 else lamp(-72.6, y, -1, 0); lamp(85.4, y, -1, 0) if i % 2 else lamp(72.6, y, 1, 0)
    for i, x in enumerate(np.arange(-62, 132, 17.0)):
        if not 70 < x < 88: (lamp(x, 118.6, 0, 1) if i % 2 or abs(x) < 6 else lamp(x, 131.4, 0, -1)); (lamp(x, 207.6, 0, 1) if i % 2 else lamp(x, 220.4, 0, -1))
    for i, y in enumerate((142, 160, 178, 196)): lamp(133.6 if i % 2 else 146.4, y, 1 if i % 2 else -1, 0)
    for y in (82, 98, 112): lamp(-5.4 if y != 98 else 5.4, y, 1 if y != 98 else -1, 0, (1, .74, .42), 430)
    for x, y, u, t in ((-71.6, 118, "linden", 0), (71.6, 118, "linden", 0), (6.4, 117.6, "linden", 0), (87, 131.4, "linden", 0), (-71.6, 207, "heron", 0), (71.6, 207, "heron", 0), (133.4, 132, "fern", 0), (133.4, 206.8, "fern", 0)):
        K.tube("metal", (x, y, CURB), (x, y, 3.6), .05, n=6, col=(.3, .32, .34)); K.sign(u, (x - .7, y - .03, 3.2), E * 1.4, Z * .33, .55); K.sign(u, (x + .7, y + .03, 3.2), W * 1.4, Z * .33, .55)


def windows(k, x0, y0, x1, y1, up, trim=STONE, lit=.45): o, hu, w = face(k, x0, y0, x1, y1); K.glass(o, hu, w, GF, up, FH, trim, lit)


def canal_block():
    """Between the tracks and Linden St: the backs of the old row, an alley, and a new row looking north."""
    for k, x0, x1, up in (("nw", -72, -58, 2), ("n", -58, -40, 5), ("n", -40, -25, 3), ("ne", -25, -8, 4), ("n", 22, 36, 3), ("n", 36, 52, 4), ("ne", 52, 66, 2)):
        for f in k: windows(f, x0, 74, x1, 88, up)
    house(8, 74, 22, 88, 3, "brick_tan", (1, .96, .92), CREAM, "s", ("noodle", 3, WINE, ((.78, .18, .16), (.95, .85, .6)), (1, .6, .35)), "wn")
    flat("asphalt", -70, 88, -8, 100, tile=5, seg=2.2, col=(1.5, 1.4, 1.45)); flat("asphalt", 8, 88, 70, 100, tile=5, seg=2.2, col=(1.5, 1.4, 1.45))
    flat("asphalt", 66, 74, 70, 88, tile=5, seg=2.2, col=(1.5, 1.4, 1.45)); flat("asphalt", -42, 100, -38, 116, tile=5, seg=2.2, col=(1.5, 1.4, 1.45)); flat("asphalt", 38, 100, 42, 116, tile=5, seg=2.2, col=(1.5, 1.4, 1.45))
    any_ = lambda x0, x1, up, m, t, shop=None, win="s": house(x0, 100, x1, 116, up, m, tuple(r.uniform(.9, 1.05, 3)), t, "n", shop, win)
    any_(-70, -57, 4, "brick_red", CREAM, None, "sw"); any_(-57, -42, 2, "brick_white", STONE, ("tools", 5, (.36, .24, .08), ((.88, .62, .16), (.94, .9, .82)), (1, .84, .5)), "se")
    any_(-38, -24, 3, "brick_tan", SAND, ("books", 3, MOSS, None, (1, .88, .66)), "sw"); any_(-24, -8, 4, "brick_plum", CREAM, ("coffee", 4, (.24, .14, .10), ((.52, .30, .20), (.94, .88, .78)), (1, .76, .48)), "se")
    any_(8, 24, 3, "brick_white", SAND, ("bakery", 4, (.48, .20, .24), ((.90, .52, .56), (.96, .92, .88)), (1, .78, .62)), "sw"); any_(24, 38, 5, "brick_plum", STONE, ("token2", 2, PLUM, None, (.8, .5, 1)), "se")
    any_(42, 56, 2, "brick_red", CREAM, None, "sw"); any_(56, 70, 4, "brick_tan", STONE, ("corner", 0, MOSS, ((.20, .52, .40), (.92, .88, .76)), (1, .86, .55)), "se")
    for x, y, n, c in ((-60, 99.95, (0, -1), SODIUM), (-33, 88.05, (0, 1), TEAL), (-16, 99.95, (0, -1), WARM), (15, 88.05, (0, 1), VIOLET), (31, 99.95, (0, -1), SODIUM), (50, 88.05, (0, 1), PINK), (63, 99.95, (0, -1), WARM), (-41.95, 108, (1, 0), SODIUM), (41.95, 108, (-1, 0), TEAL)): wall_lamp(x, y, n, c, 260)
    for x, y, a in ((-52, 89.0, 0), (-28, 98.9, 0), (28, 89.0, 0), (47, 98.9, 0), (67.0, 80, 1.57)): dumpster(x, y, a, [(.16, .36, .30), (.40, .18, .16), (.18, .24, .42)][int(r.integers(0, 3))])
    for i, (x, y) in enumerate(((-48.6, 89), (-47.6, 89.1), (-48.1, 89), (-20, 98.8), (20, 98.9), (21, 98.8), (34, 89.1), (56, 98.8), (57, 98.9), (56.4, 98.8))): K.box("wood", (x, y, CURB + (.8 if i in (2, 9) else 0)), (.85, .85, .8), r.uniform(-.2, .2), (.8, .66, .5))
    for x, c in ((-46, (WARM, PINK)), (-14, (WARM,)), (18, (TEAL, WARM)), (44, (WARM, VIOLET))): bulbs((x, 88, 6.6), (x + 4, 100, 6.8), .9, c, 13, 90)
    escape((-52, 88, 0), W, 5); escape((50, 88, 0), W, 4); escape((-20, 100, 0), E, 4)
    for x in (-54.4, -44.4, 10.4, 21.6): planter(x, 116.5)
    for x in (-19.6, -12.4): table(x, 117.6, (.24, .40, .36))
    for x in (12.0, 20.0): table(x, 117.6, (.80, .46, .48))
    rack(28, 117.8, ((.80, .28, .20), (.20, .52, .56))); board(-29, 117.6, 3.2, "poster2"); board(60, 117.6, 3.1, "poster0");


def west_and_heron():
    M = ["brick_red", "brick_tan", "brick_plum", "brick_white"]; T = [CREAM, STONE, SAND]
    shops = {1: ("florist", 0, MOSS, ((.86, .5, .62), (.95, .92, .88)), (1, .7, .8)), 3: ("diner", 1, NAVY, None, (.55, .85, 1)), 5: ("laundry", 1, NAVY, None, (.62, .82, 1)), 7: ("records", 2, PLUM, None, (1, .5, .85))}
    for i, (y0, y1, up) in enumerate(((74, 90, 4), (90, 104, 2), (104, 118, 5), (118, 134, 3), (134, 150, 4), (150, 164, 2), (164, 182, 5), (182, 198, 3), (198, 223, 4))): house(-102, y0, -88, y1, up, M[(i * 3 + 1) % 4], tuple(r.uniform(.88, 1.06, 3)), T[i % 3], "e", shops.get(i))
    for i, (x0, x1, up) in enumerate(((-88, -70, 3), (-70, -54, 5), (-54, -36, 2), (-36, -17, 4))): house(x0, 223, x1, 237, up, M[(i * 3) % 4], tuple(r.uniform(.88, 1.06, 3)), T[(i + 1) % 3], "s", {2: ("pizza", 7, WINE, None, (1, .74, .4))}.get(i), "e" if i == 3 else "")
    for i, (x0, x1, up) in enumerate(((46, 60, 3), (60, 74, 5))): house(x0, 223, x1, 237, up, M[i + 1], (1, .97, .94), T[i], "s", {1: ("barber", 0, WINE, ((.74, .16, .18), (.94, .92, .88)), (1, .9, .8))}.get(i), "w" if i == 0 else "e")
    for i, (y0, y1, up) in enumerate(((72, 86, 3), (86, 99, 4))): house(88, y0, 102, y1, up, M[3 - i], (1, .96, .95), T[i], "w", None, "n" if i else "")
    # where Canal St stops at either end
    for x, n in ((-88.0, 1), (88.0, -1)): K.box("brick_tan", (x - n * .2, 66.4, 0), (.4, 15, 5.2), col=(.8, .74, .72), seg=1.6); K.box("concrete", (x - n * .2, 66.4, 5.2), (.6, 15.2, .2), col=STONE, seg=3); keep_in((x, 59), (x, 74), 12.)
    # the parade on East Ave that turns its back on the plaza
    for i, (y0, y1, up, shop, win) in enumerate(((134, 150, 3, ("deli", 0, MOSS, ((.20, .52, .40), (.92, .88, .76)), (1, .86, .55)), "sw"), (150, 165, 2, ("kicks", 3, INK, None, (.9, .8, 1)), "w"), (165, 182, 4, ("pawn", 3, MOSS, None, (1, .85, .5)), "w"), (182, 205, 5, ("noodle", 7, WINE, ((.78, .18, .16), (.95, .85, .6)), (1, .6, .35)), "nw"))):
        house(54, y0, 70, y1, up, M[(i + 2) % 4], tuple(r.uniform(.9, 1.05, 3)), T[i % 3], "e", shop, win); K.shutter((53.88, y1, 0), S_, y1 - y0, GF - .1, (.34, .30, .42), ["poster1", "poster3"])
    escape((54, 178, 0), S_, 4); escape((-88, 170, 0), N, 5)


# ---- the park --------------------------------------------------------------------------------------------------------
def ring(mat, cx, cy, a, b, z0, z1, n=44, rows=1, col=(1, 1, 1), square=False, tile=2.):
    """Ground between two ovals, or between an oval and the rectangle round it. a, b: half width and half depth."""
    t = np.linspace(0, 2 * np.pi, n + 1)
    if square: t = np.sort(np.r_[t, [np.arctan2(s * b[1], c * b[0]) % (2 * np.pi) for s in (1, -1) for c in (1, -1)]])
    c, s = np.cos(t), np.sin(t); inner = np.stack([c * a[0], s * a[1]], 1); outer = np.stack([c * b[0], s * b[1]], 1)
    if square: outer = np.stack([c, s], 1) / np.maximum(np.abs(c) / b[0], np.abs(s) / b[1])[:, None]
    P = np.concatenate([np.c_[inner + (outer - inner) * k + [cx, cy], np.full(len(t), z0 + (z1 - z0) * k)] for k in np.linspace(0, 1, rows + 1)]); m = len(t); f = []
    for q in range(rows):
        for i in range(m - 1): p = q * m + i; f += [(p, p + m, p + m + 1), (p, p + m + 1, p + 1)]
    K.add(mat, P, P[:, :2] / tile, f, col)


GRASS, GRAVEL = (.80, .98, .80), (1.0, .88, .74)
POND = (-49., 176., 12., 8.5)


def shrub(x, y, s=1.): leaves((x, y, CURB + .25 * s), np.array([.8, .8, .75]) * s, int(9 * s), .75 * s, (.85, 1, .85))


def park():
    x0, y0, x1, y1 = -70., 134., -27., 205.; PLAN["park"].append((x0, y0, x1, y1)); cx, cy, a, b = POND; hx, hy = 17.5, 14.
    PLAN["pool"].append((cx - a + 1, cy - b + 1, cx + a - 1, cy + b - 1))
    for q in ((x0, y0, x1, cy - hy), (x0, cy + hy, x1, y1), (x0, cy - hy, cx - hx, cy + hy), (cx + hx, cy - hy, x1, cy + hy)): flat("grass", *q, seg=2.6, col=GRASS)
    ring("sidewalk", cx, cy, (a + .5, b + .5), (a + 3.0, b + 3.0), CURB, CURB, rows=2, col=GRAVEL); ring("grass", cx, cy, (a + 3.0, b + 3.0), (hx, hy), CURB, CURB, rows=2, col=GRASS, square=True)
    ring("concrete", cx, cy, (a, b), (a + .5, b + .5), CURB, CURB, col=(.8, .76, .72)); ring("concrete", cx, cy, (a - 2.4, b - 2.4), (a, b), -.42, CURB, rows=2, col=(.42, .44, .40)); ring("concrete", cx, cy, (.3, .3), (a - 2.4, b - 2.4), -.45, -.42, rows=3, col=(.20, .26, .24))
    path = lambda *q: flat("sidewalk", *q, z=CURB + .014, seg=1.9, col=GRAVEL)
    path(cx - 1.4, y0, cx + 1.4, cy - b - 2.6); path(cx - 1.4, cy + b + 2.6, cx + 1.4, y1); path(cx + a + 2.6, cy - 1.4, x1, cy + 1.4); path(x0, cy - 1.4, cx - a - 2.6, cy + 1.4); path(-48, 145, x1, 147.4); path(-48, 196, -41, 198)
    # a little red bridge over the pond
    n = 26; arch = lambda k: CURB + 1.15 * np.sin(np.pi * k); red = (.62, .16, .16); L = 2 * b + 1.4
    for i in range(n): k0, k1 = i / n, (i + 1) / n; q = cy - L / 2 + L * k0; K.quad("wood", (cx - 1.3, q, arch(k0) + .03), E * 2.6, np.array([0, L / n * .94, arch(k1) - arch(k0)]), col=(.80, .62, .52), seg=3)
    for s in (-1.3, 1.3):
        for h in (.03, .55, 1.0): K.line("wood", [(cx + s, cy - L / 2 + L * k, arch(k) + h) for k in np.linspace(0, 1, 11)], .05, 5, red)
        for k in np.linspace(0, 1, 9): K.box("wood", (cx + s, cy - L / 2 + L * k, arch(k)), (.11, .11, 1.1), col=red)
        p, q = np.array([cx + s, cy - L / 2, CURB]), np.array([cx + s, cy + L / 2, CURB]); K.quad("col", p, q - p, Z * 2.4)
    for k in (.0, 1.): [K.tube("glow", (cx + s, cy - L / 2 + L * k, CURB + 1.15), (cx + s, cy - L / 2 + L * k, CURB + 1.45), .10, .13, n=8, col=(1, .66, .32)) for s in (-1.3, 1.3)]; K.light((cx, cy - L / 2 + L * k, 1.7), (1, .66, .36), 120, .3)
    for i in range(9): g = r.uniform(0, 6.28); w = r.uniform(.3, .7); rounded(cx + np.cos(g) * (a - .8), cy + np.sin(g) * (b - .8), -.35, 1, [(0, w, w * .8, w * .9, .8), (w * .7, w * .8, w * .7, w * .7, .9), (w * .95, w * .3, w * .3, w * .3, 1)], g, "concrete", (.58, .56, .58), 7)
    for i in range(22):                                                                                # reeds
        g = r.uniform(0, 6.28)
        if abs(np.cos(g)) > .25: p = np.array([cx + np.cos(g) * (a - r.uniform(1, 2)), cy + np.sin(g) * (b - r.uniform(1, 2)), -.3]); K.tube("plain", p, p + [r.uniform(-.1, .1), r.uniform(-.1, .1), r.uniform(.8, 1.3)], .025, .01, n=3, col=(.30, .44, .22), cap=False)
    for x, y, g in ((-55, 178, .4), (-54, 176.8, .9), (-43.4, 173, 2.6), (-42, 179.4, 4)):               # ducks, asleep
        w = np.array([np.cos(g), np.sin(g)]); rounded(x, y, -.14, 1, [(0, .20, .24, .13, .9), (.13, .20, .27, .14, .9), (.22, .08, .16, .07, 1)], g, "plain", (.58, .46, .34), 9); K.tube("plain", (*(np.array([x, y]) + w * .16), .02), (*(np.array([x, y]) + w * .2), .24), .06, .065, n=7, col=(.10, .30, .22)); K.tube("plain", (*(np.array([x, y]) + w * .24), .19), (*(np.array([x, y]) + w * .36), .17), .035, .02, n=5, col=(.95, .66, .2))
    # trees, benches, lamps
    for x, y, h in ((-66, 138, 6.4), (-56, 139.5, 5.6), (-41, 138, 6.6), (-32, 139, 5.4), (-31, 152, 6.2), (-67, 165, 6.8), (-31, 166, 5.8), (-67.4, 188, 6.0), (-31, 187, 6.6), (-66, 202, 5.8), (-57, 201.5, 6.6), (-34.5, 156.5, 5.4), (-62, 192, 5.2), (-68, 153, 5.6)): tree(x, y, h)
    for x, y in ((-60, 137), (-37, 136.6), (-30, 144), (-29.6, 149), (-69, 160), (-69, 171.5), (-68, 181), (-30, 172), (-30, 180), (-53, 203.6), (-44.4, 203.4), (-46.2, 140), (-52, 140), (-46.4, 193), (-51.8, 193)): shrub(x, y, r.uniform(.9, 1.4))
    for x, y, g in ((-52.4, 163.0, 0), (-45.6, 163.0, 0), (-33.4, 171.6, 1.57), (-33.4, 180.4, -1.57), (-64.6, 171.6, 1.57), (-45, 143.8, 0), (-36, 143.8, 0)): bench(x, y, g)
    for x, y, s in ((cx + 2.3, 141, -1), (cx - 2.3, 157, 1), (cx + 2.3, 191, -1), (-33, 173.6, 0), (-64.6, 178.4, 0), (-38, 148.4, 0)): lamp(x, y, s * .6 if s else 0, 0 if s else -.6, (1, .78, .50), 430)
    # gates, hedge and low wall round the outside: open at the paths
    for q0, q1, axis, at in ((x0, cx - 2, "x", y0), (cx + 2, x1, "x", y0), (x0, cx - 2, "x", y1), (cx + 2, x1, "x", y1), (y0, cy - 2, "y", x0), (cy + 2, y1, "y", x0)):
        m, L = (q0 + q1) / 2, q1 - q0; c = (m, at, CURB) if axis == "x" else (at, m, CURB); g = 0 if axis == "x" else np.pi / 2
        K.box("concrete", c, (L, .34, .42), g, (.80, .74, .70), seg=2.2)
        for h in (.60, 1.02): K.box("metal", (c[0], c[1], CURB + h), (L, .05, .05), g, (.16, .26, .22), bottom=True, seg=4)
        for i in range(int(L / .42)): p = q0 + .2 + i * .42; K.quad("metal", (p - .015, at, CURB + .42) if axis == "x" else (at, p - .015, CURB + .42), (E if axis == "x" else N) * .035, Z * .72, col=(.16, .26, .22), seg=3)
    for x, y in ((cx - 2, y0), (cx + 2, y0), (cx - 2, y1), (cx + 2, y1), (x0, cy - 2), (x0, cy + 2)): K.box("brick_red", (x, y, CURB), (.62, .62, 2.0), col=(1, .95, .95)); K.box("concrete", (x, y, CURB + 2.0), (.8, .8, .16), col=STONE, bottom=True); K.tube("glow", (x, y, CURB + 2.16), (x, y, CURB + 2.5), .15, .19, n=10, col=(1, .78, .46))
    for y, u in ((y0 - .02, E), (y1 + .02, W)): K.sign("parksign", np.array([cx, y, CURB + 2.95]) - u * 1.9, u * 3.8, Z * .6, .8); K.box("metal", (cx, y + (.05 if y < 150 else -.05), CURB + 2.88), (4.6, .07, .74), col=(.16, .26, .22), bottom=True); [bar((cx + s * 2, y, CURB + 2.1), (cx + s * 2, y, CURB + 3.3), .05, (.16, .26, .22), 5) for s in (-1, 1)]; K.light((cx, y, 2.6), (1, .8, .5), 160, .3)
    playground(-60.5, 150.); bandstand(-36.5, 197.)


def playground(x, y):
    ring("plain", x, y, (.2, .2), (6.6, 6.0), CURB + .015, CURB + .015, n=30, rows=3, col=(.24, .44, .46)); ring("plain", x, y, (4.9, 4.3), (5.3, 4.7), CURB + .022, CURB + .022, n=30, col=(.86, .52, .26))
    red, blu, yel = (.80, .24, .22), (.22, .46, .68), (.92, .70, .24)
    for s in (-1, 1): [K.tube("metal", (x - 3.2 + s * 2.2, y + 2.6 + q, CURB), (x - 3.2 + s * 2.0, y + 2.6, CURB + 2.5), .05, n=6, col=red, cap=False) for q in (-.9, .9)]        # swings
    K.tube("metal", (x - 5.3, y + 2.6, CURB + 2.5), (x - 1.1, y + 2.6, CURB + 2.5), .05, n=6, col=red)
    for q in (-4.2, -2.2): [bar((x + q + d, y + 2.6, CURB + 2.5), (x + q + d, y + 2.6 + .12, CURB + .55), .012, (.6, .6, .66)) for d in (-.22, .22)]; K.box("plain", (x + q, y + 2.72, CURB + .5), (.5, .2, .05), col=INK, bottom=True)
    for a in (-1, 1): [K.box("wood", (x + 3.0 + a * .7, y + .4 + b * .7, CURB), (.12, .12, 2.9), col=yel) for b in (-1, 1)]                                                        # a fort and its slide
    K.box("wood", (x + 3.0, y + .4, CURB + 1.4), (1.5, 1.5, .1), col=(.8, .6, .44), bottom=True); K.quad("metal", (x + 2.6, y - .35, CURB + 1.48), E * .8, np.array([0, -2.9, -1.36]), col=blu, seg=1); [K.quad("metal", (x + 3.0 + s * .4, y - .35, CURB + 1.48), np.array([0, -2.9, -1.36]), Z * .22, col=blu, seg=1) for s in (-1, 1)]
    for s in (-1, 1): K.quad("plain", (x + 3.0 + s * 1.0, y - .6, CURB + 2.75), np.array([0, 2.0, 0]), np.array([-s * 1.0, 0, .8]), col=red, seg=2)
    for i in range(5): K.box("wood", (x + 3.0, y + 1.25 + .16 * (4 - i), CURB + .24 * (i + 1)), (.8, .1, .06), col=yel, bottom=True)
    for q, c in ((-3.6, blu), (-1.6, yel)): K.tube("metal", (x + q, y - 2.4, CURB), (x + q, y - 2.4, CURB + .4), .10, .08, n=8, col=(.6, .6, .66)); rounded(x + q, y - 2.4, CURB + .38, 1, [(0, .4, .36, .13, .7), (.2, .44, .38, .16, .7), (.32, .3, .3, .10, .9)], .4, "plain", c, 10); K.tube("plain", (x + q + .3, y - 2.3, CURB + .5), (x + q + .4, y - 2.26, CURB + .95), .10, .09, n=7, col=c)
    lamp(x + 6.4, y + 4.2, -.6, 0, (1, .78, .50), 430)


def bandstand(x, y):
    oct_ = lambda rr, z: [np.array([x + rr * np.cos(i * np.pi / 4 + .3927), y + rr * np.sin(i * np.pi / 4 + .3927), z]) for i in range(9)]
    K.tube("concrete", (x, y, 0), (x, y, CURB + .28), 3.9, n=8, col=(.82, .76, .74)); K.tube("wood", (x, y, CURB + .28), (x, y, CURB + .46), 3.6, n=8, col=(.86, .70, .58)); white = (.90, .88, .84)
    for i, p in enumerate(oct_(3.3, CURB + .46)[:8]):
        K.tube("wood", p, p + Z * 2.8, .09, n=8, col=white); q = oct_(3.3, CURB + .46)[i + 1]
        if i != 5: [bar(p + Z * h, q + Z * h, .03, white, 4) for h in (.35, .85)]
        K.line("wood", [p + Z * 2.75, (p + q) / 2 + Z * 2.5, q + Z * 2.75], .04, 4, white)
    K.tube("roof", (x, y, CURB + 3.2), (x, y, CURB + 5.2), 4.3, .3, n=8, col=(1.2, .8, .8), rows=2, cap=False); K.tube("metal", (x, y, CURB + 5.1), (x, y, CURB + 6.0), .10, .02, n=6, col=(.9, .7, .34))
    for i in range(8): p, q = oct_(4.2, CURB + 3.18)[i:i + 2]; bulbs(p, q, .22, (WARM, PINK, TEAL), 7, 0)
    K.light((x, y, 3.4), (1, .80, .54), 420, .6); K.box("wood", (x - .6, y + .5, CURB + .46), (.5, .5, .04), col=INK); K.tube("metal", (x - .6, y - .4, CURB + .46), (x - .6, y - .4, CURB + 1.9), .02, n=5, col=(.7, .7, .74)); K.tube("metal", (x - .6, y - .4, CURB + 1.88), (x - .55, y - .3, CURB + 2.0), .04, .055, n=8, col=INK)


# ---- the plaza -------------------------------------------------------------------------------------------------------
def clock_tower(x, y):
    """What you see from the other end of Tenth Ave."""
    w = 2.7; h = 21.; st = (.90, .84, .76); PLAN["blocks"].append((x - w, y - w, x + w, y + w))
    K.box("concrete", (x, y, CURB), (w * 2 + 1.6, w * 2 + 1.6, .3), col=st, seg=2); K.box("brick_red", (x, y, CURB + .3), (w * 2, w * 2, h - 1), col=(1.05, .96, .92), seg=2.4)
    for sx in (-1, 1):
        for sy in (-1, 1): K.box("concrete", (x + sx * w, y + sy * w, CURB + .3), (.62, .62, h - 1), col=st, seg=3)
    for z, d, t in ((4.4, .5, .3), (14.2, .5, .3), (20.2, 1.0, .5)): K.box("concrete", (x, y, z), (w * 2 + d * 2, w * 2 + d * 2, t), col=st, bottom=True, seg=3)
    for n, u in ((S_, E), (E, N), (N, W), (W, S_)):
        o = np.array([x, y, 0]) + n * (w + .02); c = o + Z * 17.3; t = np.linspace(0, 2 * np.pi, 33)
        for rr, dd, m, col in ((2.15, .10, "metal", (.86, .66, .32)), (1.95, .14, "glow", (1.0, .90, .66))):
            K.add(m, [c + n * dd] + [c + n * dd + (u * np.cos(a) + Z * np.sin(a)) * rr for a in t], np.full((34, 2), .5), [(0, i + 1, i + 2) for i in range(32)], col)
        for i in range(12): a = i * np.pi / 6; q = u * np.cos(a) + Z * np.sin(a); v = np.cross(n, q); K.quad("plain", c + n * .16 + q * (1.5 if i % 3 else 1.35) - v * .05, v * .10, q * (.28 if i % 3 else .45), col=(.10, .08, .12), seg=3)
        for a, L, t_ in ((np.pi / 2 - .52, 1.0, .16), (np.pi / 2 + 1.05, 1.5, .10)): q = u * np.cos(a) + Z * np.sin(a); v = np.cross(n, q); K.quad("plain", c + n * .19 - q * .2 - v * t_ / 2, v * t_, q * (L + .2), col=(.10, .08, .12), seg=3)
        for z in (6.4, 10.2): K.quad("glow", o + n * .03 - u * .45 + Z * z, u * .9, Z * 2.4, (0, 0, 1, 1), (.95, .62, .30)); K.box("concrete", o + Z * (z - .2) + n * .1, (1.3, .3, .2), np.arctan2(u[1], u[0]), st, bottom=True); [K.quad("plain", o + n * .05 - u * .45 + u * q + Z * z, u * .05, Z * 2.4, col=INK) for q in (.0, .43, .85)]
        K.box("wood", o + Z * CURB + Z * .3, (1.5, .16, 2.6), np.arctan2(u[1], u[0]), (.34, .20, .18)); K.box("concrete", o + Z * 3.05, (2.0, .3, .3), np.arctan2(u[1], u[0]), st, bottom=True); K.light(o + n * 2.2 + Z * 4.8, (1, .78, .5), 260, .5); K.light(c + n * 2.6, (1, .88, .62), 260, .8)
    top = CURB + h - .2; v = [np.array([x + sx * (w + .6), y + sy * (w + .6), top]) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; tip = np.array([x, y, top + 6.2])
    for i in range(4): K.add("roof", [v[i], v[(i + 1) % 4], tip], [[0, 0], [3.3, 0], [1.6, 3.2]], [(0, 1, 2)], (.7, 1.15, 1.05))
    K.tube("metal", tip - Z * .3, tip + Z * 1.6, .07, .01, n=6, col=(.9, .7, .34))


def gable(mat, x0, y0, x1, y1, z, rise, over, wall, tint, axis="x", thick=.16):
    """Two slopes along x or y with walls filling the ends."""
    if axis == "x": A = [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]; mid = (y0 + y1) / 2; ends = [((x0, y0), (x0, y1)), ((x1, y0), (x1, y1))]; half = (y1 - y0) / 2
    else: A = [(x0, y0), (x0, y1), (x1, y0), (x1, y1)]; mid = (x0 + x1) / 2; ends = [((x0, y0), (x1, y0)), ((x0, y1), (x1, y1))]; half = (x1 - x0) / 2
    d = rise / half
    for s in (0, 1):
        a, b = np.array([*A[s * 2], z], float), np.array([*A[s * 2 + 1], z], float); u = (b - a) / np.linalg.norm(b - a); out = np.array([0, 1. if s else -1., 0]) if axis == "x" else np.array([1. if s else -1., 0, 0])
        o = a - u * over + out * over - Z * d * over; run = -out * (half + over) + Z * d * (half + over); L = np.linalg.norm(b - a) + 2 * over
        K.quad(mat, o, u * L, run, col=tint, seg=2.2); K.quad("wood", o - Z * thick, u * L, Z * thick, col=wall[1], seg=4)
        for q in (o, o + u * L): K.quad("wood", q - Z * thick, run, Z * thick, col=wall[1], seg=4)
    for p, q in ends: p, q = np.array([*p, z], float), np.array([*q, z], float); K.add(wall[0], [p, q, (p + q) / 2 + Z * rise], [[0, 0], [half, 0], [half / 2, -rise / 2]], [(0, 1, 2)], wall[2])


def market_hall():
    """Open on three sides all night. Pillars, a long roof with its own lamps, and stalls."""
    x0, y0, x1, y1, h = 13., 139., 35., 166., 5.6; st = (.88, .80, .70); PLAN["hall"].append((x0, y0, x1, y1))
    flat("concrete", x0, y0, x1, y1, z=CURB + .02, col=(.74, .60, .54), seg=2)
    for k, holes in (("s", ((3, 4.2), (9, 4.2), (15, 4.2))), ("n", ((3, 4.2), (9, 4.2), (15, 4.2))), ("w", ((2, 4), (8, 4), (15, 4), (21, 4))), ("e", ((8, 4), (15, 4)))):
        o, hu, w = face(k, x0, y0, x1, y1); o = np.array(o, float); n = np.cross(hu, Z); H = [(a, 0, b, 3.7) for a, b in holes]
        K.wall("brick_red", o, hu * w, h, (1.05, .98, .94), H, seg=2.2); K.wall("brick_tan", o + hu * w - n * .4, -hu * w, h, (1, .94, .88), [(w - a - b, 0, b, 3.7) for a, b in holes], seg=2.2)
        for a, b in holes: K.reveal("concrete", o + hu * a, hu, b, 3.7, .4, st); K.box("concrete", o + hu * (a + b / 2) + n * .06 + Z * 3.7, (b + .7, .24, .34), np.arctan2(hu[1], hu[0]), st, bottom=True, seg=3); K.quad("glow", o + hu * (a + .4) + n * .02 + Z * 4.3, hu * (b - .8), Z * .7, (0, 0, 1, 1), (.98, .66, .34))
        K.box("concrete", o + hu * w / 2 + n * .1 + Z * (h - .2), (w + .4, .4, .24), np.arctan2(hu[1], hu[0]), st, bottom=True, seg=3)
    gable("roof", x0, y0, x1, y1, h, 4.6, .8, ("brick_red", (.30, .34, .34), (1.05, .98, .94)), (.8, 1.05, 1.0), "y")
    for y in np.arange(y0 + 3.4, y1 - 1, 5.0):                                                          # trusses
        K.box("metal", (24, y, h - .1), (x1 - x0, .14, .2), col=(.24, .32, .32), bottom=True, seg=4); bar((24, y, h), (24, y, h + 4.2), .05, (.24, .32, .32), 5); [bar((24, y, h + .3), (24 + s * 6, y, h + 2.0), .05, (.24, .32, .32), 5) for s in (-1, 1)]
        for x in (18.4, 24., 29.6): K.tube("metal", (x, y, h - .1), (x, y, h - .8), .015, n=4, col=INK, cap=False); K.tube("metal", (x, y, h - 1.1), (x, y, h - .8), .34, .08, n=12, col=(.20, .36, .34)); K.tube("glow", (x, y, h - 1.16), (x, y, h - 1.06), .13, n=8, col=(1.3, 1.0, .62))
        K.light((24., y, h - 1.4), (1, .82, .56), 420, .8)
    K.sign("market", (12.70, 156.8, 4.55), S_ * 8.6, Z * 1.6, 1.35); K.box("plain", (12.86, 152.5, 4.48), (.26, 8.9, 1.74), col=(.16, .08, .06), bottom=True); K.sign("market", (19.7, 138.70, 4.55), E * 8.6, Z * 1.6, 1.35); K.box("plain", (24, 138.86, 4.48), (8.9, .26, 1.74), col=(.16, .08, .06), bottom=True)
    fruit = [(.92, .30, .20), (.96, .66, .18), (.56, .74, .26), (.80, .22, .34), (.98, .84, .30), (.44, .24, .50)]
    for i, (x, y, c) in enumerate(((19.4, 143.6, (.80, .26, .22)), (28.6, 143.6, (.20, .46, .42)), (19.4, 150.2, (.90, .64, .22)), (28.6, 150.2, (.44, .26, .54)), (19.4, 156.8, (.24, .42, .62)), (28.6, 156.8, (.82, .42, .50)), (19.4, 162.4, (.40, .56, .30)), (28.6, 162.4, (.72, .30, .18)))):
        s = 1 if x < 24 else -1; K.box("wood", (x, y, CURB), (1.5, 3.4, .85), col=(.70, .52, .42), seg=2)
        for q in (-1.6, 1.6): [K.box("wood", (x + d, y + q, CURB), (.08, .08, 2.5), col=(.86, .80, .72)) for d in (-.7, .7)]
        for k in range(7): K.quad("plain", (x + 1.15, y - 1.75 + k * .5, CURB + 2.35), N * .5, np.array([-1.15, 0, .5]), col=c if k % 2 else (.94, .90, .84), seg=4); K.quad("plain", (x - 1.15, y - 1.25 + k * .5, CURB + 2.35), S_ * .5, np.array([1.15, 0, .5]), col=c if k % 2 else (.94, .90, .84), seg=4)
        if i % 4 in (0, 3):                                                                              # crates of fruit
            for k in range(6): q = y - 1.4 + (k % 3) * 1.1; d = -.36 + (k // 3) * .72; K.box("wood", (x + d, q, CURB + .85), (.62, .95, .14), col=(.86, .70, .54), seg=2); [rounded(x + d + a, q + b, CURB + .95, 1, [(0, .08, .08, .08, 1), (.09, .11, .11, .11, 1), (.17, .05, .05, .05, 1)], 0, "plain", np.array(fruit[(k + i) % 6]) * r.uniform(.85, 1.1), 6) for a in (-.16, .12) for b in (-.32, -.08, .16, .36)]
        elif i % 4 == 1:                                                                                # flowers
            for k in range(8): q = y - 1.45 + (k % 4) * .95; d = -.36 + (k // 4) * .72; K.tube("metal", (x + d, q, CURB + .85), (x + d, q, CURB + 1.15), .14, .18, n=9, col=(.42, .54, .54)); leaves((x + d, q, CURB + 1.2), np.array([.2, .2, .28]), 4, .34, [(1.6, .7, .8), (1.7, 1.3, .5), (1.4, .8, 1.5), (1.5, 1.5, 1.4)][k % 4])
        else:                                                                                            # things in jars
            for k in range(20): q = y - 1.5 + (k % 10) * .33; d = -.3 + (k // 10) * .5; K.tube("plain", (x + d, q, CURB + .85), (x + d, q, CURB + 1.08), .09, n=8, col=np.array(fruit[(k * 5 + i) % 6]) * .9); K.tube("metal", (x + d, q, CURB + 1.08), (x + d, q, CURB + 1.13), .085, n=8, col=(.8, .74, .5))
        K.light((x, y, CURB + 2.2), (1, .80, .52), 60, .3)


def library():
    x0, y0, x1, y1, h = 16., 175., 38., 203., 7.2; st, dk = (.92, .87, .79), (.22, .16, .16); PLAN["blocks"].append((x0, y0, x1, y1)); L = CURB + .45; mid = (y0 + y1) / 2
    K.wall("concrete", (x0, y1, 0), S_ * (y1 - y0), h, st, [(4, 1.5, 2.4, 4.4), (8.2, 1.5, 2.4, 4.4), (12.5, 0, 3.0, 4.4), (17.4, 1.5, 2.4, 4.4), (21.6, 1.5, 2.4, 4.4)], seg=1.8)
    for k in "sen":
        o, hu, w = face(k, x0, y0, x1, y1); K.quad("concrete", o, hu * w, Z * h, col=st, seg=2.2); n = np.cross(hu, Z); m = int(w / 4.4)
        for i in range(m): a = np.array(o, float) + hu * ((i + .5) * w / m - .8) + n * .03 + Z * 1.6; K.quad("glow", a, hu * 1.6, Z * 4.0, (0, 0, 1, 1), (.92, .66, .38)); [K.box("metal", a + hu * q + n * .03, (.07, .08, 4.0), np.arctan2(hu[1], hu[0]), dk) for q in (0, .8, 1.6)]; [K.box("metal", a + hu * .8 + n * .03 + Z * q, (1.6, .08, .07), np.arctan2(hu[1], hu[0]), dk, bottom=True) for q in (0, 1.3, 2.6, 3.95)]; K.box("concrete", a + hu * .8 + n * .08 - Z * .2, (2.1, .3, .2), np.arctan2(hu[1], hu[0]), st, bottom=True)
    for k in "senw": o, hu, w = face(k, x0, y0, x1, y1); K.cornice(o, hu, w, h + .1, st, k == "w")
    flat("roof", x0, y0, x1, y1, z=h, seg=5); K.box("metal", (27, 189, h), (8, 14, .5), col=(.4, .44, .46)); K.box("glow", (27, 189, h + .5), (7.4, 13.4, .06), col=(.62, .48, .30))
    for q in (4, 8.2, 17.4, 21.6): a = np.array([x0, y1 - q, 1.5]); K.reveal("concrete", a, S_, 2.4, 4.4, .4, st); K.quad("glow", a + E * .3, S_ * 2.4, Z * 4.4, (0, 0, 1, 1), (.92, .66, .38)); [K.box("metal", a + E * .22 + S_ * t, (.08, .07, 4.4), col=dk) for t in (.8, 1.6)]; [K.box("metal", a + E * .22 + S_ * 1.2 + Z * t, (.08, 2.4, .07), col=dk, bottom=True) for t in (1.4, 2.9)]
    K.reveal("concrete", np.array([x0, y1 - 12.5, 0]), S_, 3.0, 4.4, .4, st)
    for i in range(3): K.box("concrete", (x0 - 1.9 + i * .2, mid, CURB + i * .15), (4.2 - i * .4, 15 - i * .5, .15), col=st, seg=2)                                 # steps
    for y in (-6.2, -3.4, 3.4, 6.2): K.tube("concrete", (x0 - 2.7, mid + y, L), (x0 - 2.7, mid + y, 5.9), .42, .36, n=16, col=st, rows=5); K.box("concrete", (x0 - 2.7, mid + y, L), (1.1, 1.1, .22), col=st); K.box("concrete", (x0 - 2.7, mid + y, 5.75), (1.0, 1.0, .25), col=st, bottom=True)
    K.box("concrete", (x0 - 1.6, mid, 5.95), (3.4, 15.4, .9), col=st, bottom=True, seg=2); a, b, c = np.array([x0 - 3.3, mid + 7.7, 6.85]), np.array([x0 - 3.3, mid - 7.7, 6.85]), np.array([x0 - 3.3, mid, 8.9]); K.add("concrete", [a, b, c], [[0, 0], [7, 0], [3.5, 1]], [(0, 1, 2)], st)
    for p in (a, b): K.quad("roof", p, c - p, E * 3.4, col=(1.2, 1.1, 1.1), seg=3)
    K.box("plain", (x0 - 3.36, mid, 5.98), (.12, 4.8, .84), col=(.12, .14, .20), bottom=True); K.sign("library", (x0 - 3.43, mid + 2.25, 5.99), S_ * 4.5, Z * .82, 1.3)
    for s in (-1, 1): K.tube("metal", (x0 - 3.6, mid + s * 7.9, CURB), (x0 - 3.6, mid + s * 7.9, 2.6), .08, .06, n=8, col=dk); K.tube("glow", (x0 - 3.6, mid + s * 7.9, 2.6), (x0 - 3.6, mid + s * 7.9, 3.1), .22, .26, n=12, col=(1, .84, .58)); K.light((x0 - 4.0, mid + s * 7.0, 3.2), (1, .80, .54), 260, .4); lion(x0 - 4.4, mid + s * 5.0)
    # inside
    a, b, c, d = x0 + .4, y0 + .3, x1 - .3, y1 - .3; pl = (.86, .80, .70); flat("wood", x0, b, c, d, z=L, col=(.78, .60, .50), seg=1.8); K.quad("plaster", (a, d, h - .3), E * (c - a), S_ * (d - b), col=(.84, .80, .74), seg=2.4)
    K.wall("plaster", (a, b, L), N * (d - b), h - .3 - L, pl, [(28 - 4 - 2.4 - .3, 1.0, 2.4, 4.3), (28 - 8.2 - 2.4 - .3, 1.0, 2.4, 4.3), (28 - 15.5 - .3, 0, 3.0, 3.9), (28 - 19.8 - .3, 1.0, 2.4, 4.3), (28 - 24 - .3, 1.0, 2.4, 4.3)], seg=1.8)
    K.quad("plaster", (a, d, L), E * (c - a), Z * (h - .3 - L), col=(.44, .56, .52), seg=1.8); K.quad("plaster", (c, b, L), W * (c - a), Z * (h - .3 - L), col=(.44, .56, .52), seg=1.8); K.quad("plaster", (c, d, L), S_ * (d - b), Z * (h - .3 - L), col=(.44, .56, .52), seg=1.8)
    def shelf(x, y, w, yaw=0., tall=2.5, both=True):
        c_, s_ = np.cos(yaw), np.sin(yaw); K.box("wood", (x, y, L), (w, .56, tall), yaw, (.52, .34, .28), seg=1.6)
        for side in ((1, -1) if both else (1,)):
            for q in range(5):
                t = -w / 2 + .1
                while t < w / 2 - .5: k = r.uniform(.35, .9); k = min(k, w / 2 - .1 - t); col = [(.62, .24, .22), (.24, .40, .44), (.76, .62, .36), (.30, .24, .42), (.36, .46, .28), (.80, .74, .62)][int(r.integers(0, 6))]; K.box("plain", (x + c_ * (t + k / 2) + s_ * side * .285, y + s_ * (t + k / 2) - c_ * side * .285, L + .14 + q * .47), (k - .03, .05, r.uniform(.28, .38)), yaw, col, seg=3); t += k
    for y in (179.0, 182.4): shelf(26.5, y, 11.)
    for y in (195.6, 199.0): shelf(26.5, y, 11.)
    shelf(c - .3, mid, 14., -np.pi / 2, 3.4, False); shelf(27, b + .3, 14., np.pi, 3.0, False); shelf(27, d - .3, 14., 0., 3.0, False)
    for x in (24.0, 29.6):                                                                               # reading tables, green lamps
        K.box("wood", (x, mid, L + .70), (1.3, 5.0, .07), col=(.60, .38, .30), bottom=True, seg=2); [K.box("wood", (x + p, mid + q, L), (.1, .1, .7), col=(.46, .30, .24)) for p in (-.5, .5) for q in (-2.3, 2.3)]
        for q in (-1.5, 0, 1.5): K.tube("metal", (x, mid + q, L + .77), (x, mid + q, L + 1.10), .02, n=5, col=(.9, .7, .34)); K.tube("glow", (x, mid + q, L + 1.08), (x, mid + q, L + 1.24), .20, .09, n=12, col=(.35, .85, .50)); K.box("plain", (x + .3, mid + q + .3, L + .77), (.3, .4, .04), .3 * q, (.9, .86, .78))
        K.light((x, mid, L + 1.7), (1, .84, .56), 150, .4)
        for s in (-1, 1): [K.box("wood", (x + s * 1.0, mid + q, L), (.44, .44, .46), col=(.54, .34, .28), seg=3) for q in (-1.5, 0, 1.5)]; [K.box("wood", (x + s * 1.2, mid + q, L + .46), (.05, .44, .5), col=(.54, .34, .28), seg=3) for q in (-1.5, 0, 1.5)]
    K.box("wood", (19.0, 184.4, L), (1.0, 3.6, 1.05), col=(.56, .36, .30), seg=1.6); K.box("wood", (19.0, 184.4, L + 1.05), (1.2, 3.8, .06), col=(.70, .48, .38), bottom=True); K.tube("metal", (19, 185.6, L + 1.11), (19, 185.6, L + 1.4), .02, n=5, col=(.9, .7, .34)); K.tube("glow", (19, 185.6, L + 1.38), (19, 185.6, L + 1.54), .2, .09, n=12, col=(.35, .85, .5)); [K.box("plain", (18.9, 183.6 + (i % 2) * .5, L + 1.11 + i * .05), (.24, .34, .05), i * .2, [(.62, .24, .22), (.24, .4, .44), (.76, .62, .36)][i % 3]) for i in range(6)]
    rounded(19.0, 194.2, L + .7, 1, [(-.42, .08, .08, .08, 1), (-.3, .3, .3, .3, 1), (0, .43, .43, .43, 1), (.3, .3, .3, .3, 1), (.42, .06, .06, .06, 1)], 0, "plain", (.20, .44, .54), 18); K.tube("wood", (19, 194.2, L), (19, 194.2, L + .3), .32, .10, n=10, col=(.5, .32, .26))
    for x in (21.5, 32.0):
        for y in (181, 189, 197): K.light((x, y, h - 1.4), (1, .84, .62), 330, .8); K.tube("metal", (x, y, h - .3), (x, y, h - .9), .015, n=4, col=dk, cap=False); K.tube("glow", (x, y, h - 1.2), (x, y, h - .9), .30, .22, n=12, col=(1.0, .82, .56))
    flat("plain", 17.2, mid - 1.3, 32, mid + 1.3, z=L + .012, col=(.48, .12, .16), seg=2)


def lion(x, y):
    """Has read everything."""
    st = (.80, .76, .72); K.box("concrete", (x, y, CURB), (2.1, .95, .8), col=(.86, .82, .76)); z = CURB + .8; g = np.pi
    rounded(x, y, z, 1, [(0, .85, .8, .34, .5), (.28, .80, .78, .36, .6), (.46, .5, .6, .26, .8)], g, "concrete", st, 12); rounded(x - .62, y, z + .25, 1, [(0, .26, .30, .30, .9), (.3, .36, .36, .40, 1), (.62, .28, .30, .34, 1), (.82, .1, .1, .12, 1)], g, "concrete", (.70, .64, .58), 12); K.box("concrete", (x - .98, y, z + .42), (.2, .26, .24), col=st)
    for s in (-1, 1): K.box("concrete", (x - .95, y + s * .22, z), (.7, .2, .18), col=st)


def plaza():
    """A square with a clock at one end, the library at the other, and Market Hall open all night."""
    flat("sidewalk", -27, 134, 54, 205, seg=2.1, col=(1.10, .98, .90)); PLAN["paved"].append((-27, 134, 54, 205))
    for y in (156.6, 168.6): flat("concrete", -27, y, 12.6, y + .5, z=CURB + .012, col=(.62, .40, .36), seg=3)
    clock_tower(0, 147); fountain(-9.0, 189.0); market_hall(); library()
    for x, y in ((-20, 140), (-20, 154), (-20, 167), (-20, 200), (4.5, 162), (4.5, 172), (8, 201), (44.5, 141), (44.5, 153), (44.5, 168), (44.5, 200), (-12, 163)): K.box("concrete", (x, y, CURB), (1.9, 1.9, .42), col=(.82, .76, .72)); tree(x, y, 5.0)
    for x, y, a in ((-20, 147, 1.57), (-20, 160.5, 1.57), (-9, 183.0, 0), (-9, 195.2, 0), (-15.4, 189, 1.57), (-2.6, 189, 1.57), (6.6, 156, 1.57), (44.5, 147, 1.57), (44.5, 161, 1.57)): bench(x, y, a)
    for x, y in ((-24, 137), (9, 137), (-24, 160), (7.4, 167), (-24, 180), (4.4, 180), (4.4, 198), (-24, 202), (40.4, 170), (47, 136), (47, 188)): lamp(x, y, .6 if x < 0 else -.6, 0, (1, .74, .42), 430)
    for a, b in (((-20, 154, 5.4), (0, 150.4, 6.2)), ((0, 150.4, 6.2), (13, 158, 5.6)), ((-20, 167, 5.4), (-1, 150.4, 6.2))): bulbs(a, b, 1.2, (WARM, PINK, TEAL, WARM), 21, 120)
    for x, y, c in ((40.2, 142, (.22, .46, .44)), (40.2, 147, (.74, .24, .20)), (40.2, 152, (.86, .62, .22)), (8.6, 143, (.24, .40, .36)), (8.6, 149, (.80, .46, .48))): table(x, y, c)
    cart(-13.5, 151.0, 1.2); cart(46.4, 178, -1.57); rack(-26, 171, ((.80, .28, .20), (.20, .52, .56), (.88, .70, .26), (.44, .26, .62)), 1.5)
    for y in (176.5, 181): potted(41, y, CURB, 1.2)
    # the bus shelter on Linden St
    for x in (-15.4, -11.0): K.box("metal", (x, 133.2, CURB), (.1, .1, 2.5), col=(.3, .32, .38)); K.box("metal", (x, 131.9, CURB), (.1, .1, 2.5), col=(.3, .32, .38))
    K.box("metal", (-13.2, 132.5, CURB + 2.5), (5.0, 1.8, .12), col=(.24, .30, .40), bottom=True); K.box("glow", (-13.2, 132.6, CURB + 2.44), (3.6, .2, .05), col=(.85, .95, 1), bottom=True); K.light((-13.2, 132.3, 2.3), (.85, .95, 1), 170, .4); bench(-13.2, 133.0); K.sign("bus", (-15.4, 131.55, 2.7), E * 1.4, Z * .44, 1.0); K.sign("bus", (-14.0, 131.62, 2.7), W * 1.4, Z * .44, 1.0); K.sign("poster3", (-10.95, 132.0, .8), N * 1.05, Z * 1.6, 1.0)


# ---- the rec centre --------------------------------------------------------------------------------------------------
def hoop_(x, y, n):
    """n: the way the board looks."""
    u = np.cross(Z, n); yaw = np.arctan2(u[1], u[0]); o = np.array([x, y, 0.]); K.tube("metal", o - n * 1.2 + Z * CURB, o - n * 1.2 + Z * 3.0, .09, n=8, col=(.3, .32, .38)); bar(o - n * 1.2 + Z * 3.0, o - n * .1 + Z * 3.4, .06, (.3, .32, .38), 6)
    K.box("plain", o + Z * 2.95, (1.8, .06, 1.1), yaw, (.92, .92, .94), bottom=True); K.box("plain", o + n * .035 + Z * 3.1, (.6, .02, .04), yaw, (.82, .24, .18), bottom=True); K.line("metal", [o + n * .30 + (u * np.cos(a) + n * np.sin(a)) * .23 + Z * 3.05 for a in np.linspace(0, 6.283, 15)], .015, 4, (.95, .42, .16))
    for i in range(8): a = i * .785; bar(o + n * .30 + (u * np.cos(a) + n * np.sin(a)) * .23 + Z * 3.05, o + n * .30 + (u * np.cos(a + .3) + n * np.sin(a + .3)) * .13 + Z * 2.62, .006, (.95, .95, .95))


def rec():
    x0, y0, x1, y1, h = -17., 223., 14., 245., 8.4; st = (.86, .80, .72); PLAN["blocks"].append((x0, y0, x1, y1))
    for k in "senw":
        o, hu, w = face(k, x0, y0, x1, y1); o = np.array(o, float); n = np.cross(hu, Z); yaw = np.arctan2(hu[1], hu[0]); K.quad("brick_red", o, hu * w, Z * h, col=(1.0, .92, .90), seg=2.4); K.cornice(o, hu, w, h + .2, st, False); K.box("concrete", o + hu * w / 2 + n * .05 + Z * 1.1, (w, .12, .24), yaw, st, seg=3)
        if k in "se":
            m = int(w / 5.0)
            for i in range(m):
                a = o + hu * ((i + .5) * w / m - 1.5) + n * .03 + Z * (4.6 if k == "s" else 2.4)
                K.quad("glow", a, hu * 3.0, Z * 2.2, (0, 0, 1, 1), (.95, .78, .50)); [K.box("metal", a + hu * q + n * .03, (.06, .06, 2.2), yaw, (.2, .24, .28)) for q in (0, .75, 1.5, 2.25, 3.0)]; [K.box("metal", a + hu * 1.5 + n * .03 + Z * q, (3.0, .06, .06), yaw, (.2, .24, .28), bottom=True) for q in (0, 1.1, 2.15)]
    K.quad("roof", (x0, y0, h), (x1 - x0, 0, 0), (0, y1 - y0, 0), seg=4); t = np.linspace(0, np.pi, 9)                                                                      # a barrel roof
    for i in range(8): p = lambda a: np.array([x0 + 1, y0 + 11 - np.cos(a) * 10, h + np.sin(a) * 3.6]); K.quad("metal", p(t[i]), E * (x1 - x0 - 2), p(t[i + 1]) - p(t[i]), col=(.46, .56, .58), seg=3)
    for x in (x0 + 1, x1 - 1): K.add("brick_red", [np.array([x, y0 + 11, h])] + [np.array([x, y0 + 11 - np.cos(a) * 10, h + np.sin(a) * 3.6]) for a in t], np.zeros((10, 2)), [(0, i + 1, i + 2) for i in range(8)], (1, .92, .9))
    K.box("concrete", (-1.5, 222.2, 3.6), (10, 1.9, .3), col=st, bottom=True); K.box("plain", (-1.5, 221.3, 3.9), (9.6, .16, 1.7), col=(.10, .16, .24), bottom=True); K.sign("rec", (-5.9, 221.2, 3.94), E * 8.8, Z * 1.62, 1.35)
    for x in (-4.4, -2.5, -.6, 1.3): K.quad("glow", (x - .8, 222.97, CURB), E * 1.6, Z * 2.6, (0, 0, 1, 1), (.80, .56, .30)); K.box("metal", (x, 222.94, CURB), (.08, .1, 2.6), col=(.7, .72, .78))
    for x in (-5.8, 2.8): K.box("concrete", (x, 222.4, CURB), (.5, .5, 3.5), col=st)
    K.light((-1.5, 220.6, 3.2), (1, .84, .6), 420, .6); K.sign("poster0", (5.4, 222.96, 1.4), E * .9, Z * 1.35, .6); K.sign("poster2", (6.6, 222.96, 1.4), E * .9, Z * 1.35, .6)
    for x in (-13, 9.5): planter(x, 222.4, 1.4)
    # the court beside it
    a, b, c, d = 15.5, 224.0, 45.0, 242.0; flat("asphalt", 14, 223, 46, 245, tile=5, seg=2.2, col=(1.4, 1.35, 1.4)); flat("plain", a + 1.5, b + 1.5, c - 1.5, d - 1.5, z=CURB + .012, col=(.18, .36, .46), seg=2.2); m = (b + d) / 2; q0, q1 = a + 1.5, c - 1.5; PLAN["paved"].append((a, b, c, d))
    ln = lambda x, y, w, dd: K.quad("plain", (x - w / 2, y - dd / 2, CURB + .022), (w, 0, 0), (0, dd, 0), col=(.92, .92, .90), seg=5); ln((q0 + q1) / 2, m, .08, 15); ln((q0 + q1) / 2, b + 1.5, q1 - q0, .08); ln((q0 + q1) / 2, d - 1.5, q1 - q0, .08); ln(q0, m, .08, 15); ln(q1, m, .08, 15)
    for s, x in ((1, q0), (-1, q1)):
        flat("plain", min(x, x + s * 5.4), m - 1.9, max(x, x + s * 5.4), m + 1.9, z=CURB + .017, col=(.76, .34, .22), seg=2.4); ln(x + s * 5.4, m, .08, 3.8); [ln(x + s * 2.7, m + w * 1.9, 5.4, .08) for w in (-1, 1)]; K.line("plain", [(x + s * (1.2 + 6.4 * np.sin(g)), m - 6.4 * np.cos(g), CURB + .02) for g in np.linspace(.0, np.pi, 17)], .03, 3, (.92, .92, .90)); hoop_(x + s * 1.0, m, E * s)
    K.line("plain", [((q0 + q1) / 2 + 1.8 * np.cos(g), m + 1.8 * np.sin(g), CURB + .02) for g in np.linspace(0, 6.283, 21)], .03, 3, (.92, .92, .90))
    for p, q in (((a, b), ((a + c) / 2 - 1.2, b)), (((a + c) / 2 + 1.2, b), (c, b)), ((c, b), (c, d)), ((c, d), (a, d)), ((a, d), (a, b))):                                   # chain link, with a way in
        p, q = np.array([*p, CURB]), np.array([*q, CURB]); L = np.linalg.norm(q - p); K.quad("fence", p, q - p, Z * 3.6, seg=4)
        for i in range(int(L / 3.6) + 1): K.tube("metal", p + (q - p) * i / int(L / 3.6), p + (q - p) * i / int(L / 3.6) + Z * 3.7, .04, n=5, col=(.44, .46, .50))
        for z in (.1, 3.65): bar(p + Z * z, q + Z * z, .025, (.44, .46, .50), 4)
    for x, y in ((a + .6, b + .6), (c - .6, d - .6), (a + .6, d - .6), (c - .6, b + .6)): K.tube("metal", (x, y, CURB), (x, y, 7.0), .09, .07, n=7, col=(.3, .32, .38)); K.box("glow", (x, y, 7.0), (.5, .5, .14), .78, (1, .96, .86), bottom=True); g = np.array([(a + c) / 2 - x, m - y]) * .12; K.light((x + g[0], y + g[1], 6.6), (1, .95, .84), 521, .5)
    for x in (24, 27, 34, 37): bench(x, d - .9)
    board((a + c) / 2 + 2.0, 222.2, 0.1, "poster0")


# ---- where people live -----------------------------------------------------------------------------------------------
SIDING = [(.92, .90, .84), (.52, .66, .70), (.90, .76, .48), (.66, .74, .58), (.86, .56, .48), (.60, .56, .72), (.80, .82, .86), (.82, .66, .56)]
DOORS = [(.70, .18, .16), (.16, .36, .42), (.90, .66, .22), (.22, .24, .40)]
FLATS = []                              # a window left open: x, y, the way out


def cottage(x, y, way, i, wide=14.):
    """A house with a porch and a front garden. x, y: the middle of its front edge, way: towards the street."""
    n = dict(s=S_, n=N, e=E, w=W)[way]; u = np.cross(Z, n); yaw = np.arctan2(u[1], u[0]); o = np.array([x, y, 0.]); P = lambda a, b, h=CURB: o + u * a - n * b + Z * h
    side = 1 if i % 2 else -1; wall, trim, door = SIDING[(i * 3) % 8], (.94, .92, .88), DOORS[(i * 5 + 1) % 4]; m = "brick_red" if i % 7 == 3 else "brick_tan" if i % 7 == 6 else "shutter"; tint = (1.05, 1, .98) if m != "shutter" else np.array(wall) * 1.15
    w, d, b0, H = 8.6, 8.4, 4.4, 5.9; F = CURB + .45; q0, q1 = P(-w / 2, b0), P(w / 2, b0 + d); PLAN["blocks"].append((min(q0[0], q1[0]), min(q0[1], q1[1]), max(q0[0], q1[0]), max(q0[1], q1[1])))
    g0, g1 = P(-wide / 2, 0), P(wide / 2, 17.); flat("grass", min(g0[0], g1[0]), min(g0[1], g1[1]), max(g0[0], g1[0]), max(g0[1], g1[1]), seg=3.2, col=np.array(GRASS) * r.uniform(.88, 1.05)); dx = side * 1.6
    K.quad("sidewalk", P(dx - .7, 2.3, CURB + .014), u * 1.4, n * 2.3, col=(1, .94, .88), seg=2.4)
    # walls
    for a, k, L in ((P(-w / 2, b0, 0), u, w), (P(w / 2, b0, 0), -n, d), (P(w / 2, b0 + d, 0), -u, w), (P(-w / 2, b0 + d, 0), n, d)): K.quad(m, a, k * L, Z * H, col=tint, seg=2.4); K.quad("concrete", a + np.cross(k, Z) * .04, k * L, Z * .5, col=(.62, .58, .58), seg=3)
    for a, b in ((-w / 2, b0), (w / 2, b0), (w / 2, b0 + d), (-w / 2, b0 + d)): K.box("wood", P(a, b, 0), (.2, .2, H), yaw, trim, seg=4)
    lit = .55; K.glass(P(-w / 2, b0, 0), u, w, 3.05, 1, 2.9, trim, lit, 2.9); K.glass(P(-side * 4.1 if side > 0 else 1.0, b0, 0) if side > 0 else P(1.0, b0, 0), u, 3.0, .35, 1, 2.9, trim, .8, 3.0)
    K.glass(P(w / 2, b0, 0), -n, d, 3.05, 1, 2.9, trim, lit, 3.2); K.glass(P(-w / 2, b0 + d, 0), n, d, 3.05, 1, 2.9, trim, lit, 3.2); K.glass(P(w / 2, b0 + d, 0), -u, w, 3.05, 1, 2.9, trim, lit, 3.4)
    K.glass(P(side * w / 2, b0 if side > 0 else b0 + d, 0), -n * side, d, .35, 1, 2.9, trim, lit, 3.2)      # the other side downstairs has one window, and somebody left it open
    a, b = P(-w / 2, b0, 0), P(w / 2, b0 + d, 0); x0, x1, y0, y1 = min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]); along = "x" if (abs(u[0]) > .5) == (i % 3 != 0) else "y"
    gable("brick_white", x0, y0, x1, y1, H, 2.7, .5, (m, trim, tint), [(.34, .30, .36), (.44, .28, .26), (.26, .34, .40), (.36, .36, .30)][i % 4], along)
    ch = P(-side * 2.4, b0 + d * .6, H + .4); K.box("brick_red", ch, (.75, .75, 2.9), yaw, (1, .9, .88)); K.box("concrete", ch + Z * 2.9, (.95, .95, .14), yaw, STONE, bottom=True)
    # the porch
    pw = 5.6; pc = side * 1.0; K.box("wood", P(pc, b0 - 1.05, 0), (pw, 2.1, F), yaw, (.80, .72, .64), seg=2); [K.box("concrete", P(dx, b0 - 2.1 - .16 - k * .3, 0), (1.5, .34, F - .15 * (k + 1)), yaw, (.76, .72, .70), seg=3) for k in range(2)]
    for a in (-pw / 2 + .12, pw / 2 - .12, dx - .95 if side < 0 else dx - .95): K.box("wood", P(pc + a if abs(a) > 2 else a, b0 - 2.0, F), (.16, .16, 2.25), yaw, trim, seg=4)
    K.quad("brick_white", P(pc - pw / 2 - .25, b0 - 2.4, F + 2.15), u * (pw + .5), -n * 2.4 + Z * .62, col=(.36, .32, .38), seg=2.4); K.quad("wood", P(pc - pw / 2 - .25, b0 - 2.4, F + 2.0), u * (pw + .5), Z * .15, col=trim, seg=4)
    for s_ in (-1, 1): K.add("wood", [P(pc + s_ * (pw / 2 + .25), b0 - 2.4, F + 2.0), P(pc + s_ * (pw / 2 + .25), b0, F + 2.0), P(pc + s_ * (pw / 2 + .25), b0, F + 2.77)], np.zeros((3, 2)), [(0, 1, 2)], trim)
    lo, hi = pc - pw / 2 + .12, pc + pw / 2 - .12
    for a, b in ((lo, dx - .95), (dx + .95, hi)):
        if b - a > .5: [bar(P(a, b0 - 2.0, F + h), P(b, b0 - 2.0, F + h), .03, trim, 4) for h in (.25, .85)]; K.quad("col", P(a, b0 - 2.0, F), u * (b - a), Z * .9); [K.quad("wood", P(a + k * .3, b0 - 2.0, F + .25), u * .05, Z * .6, col=trim, seg=4) for k in range(1, int((b - a) / .3))]
    K.quad("wood", P(dx - .5, b0 - .03, F), u * 1.0, Z * 2.05, col=door, seg=2); [K.quad("wood", P(dx + e, b0 - .04, F), u * .12, Z * 2.17, col=trim, seg=4) for e in (-.62, .5)]; K.quad("wood", P(dx - .62, b0 - .04, F + 2.05), u * 1.24, Z * .12, col=trim, seg=4); K.quad("glow", P(dx - .3, b0 - .045, F + 1.35), u * .6, Z * .45, (0, 0, 1, 1), (1, .72, .38)); K.tube("metal", P(dx + .36, b0 - .1, F + 1.0), P(dx + .36, b0 - .04, F + 1.0), .035, n=7, col=(.9, .7, .34))
    if i % 5: K.box("glow", P(dx + side * -1.0, b0 - .12, F + 1.75), (.14, .14, .24), yaw, (1, .74, .42), bottom=True); K.light(P(dx, b0 - .9, F + 1.8), (1, .74, .46), 95, .2)
    # what is out front
    kind = i % 3
    for a, b in ((-wide / 2 + .1, dx - .9), (dx + .9, wide / 2 - .1)):
        c, L = (a + b) / 2, b - a
        if kind == 0: [K.box("wood", P(c, .25, CURB + h), (L, .05, .08), yaw, trim, bottom=True, seg=5) for h in (.25, .62)]; [K.quad("wood", P(a + k * .24, .21, CURB + .05), u * .12, Z * .82, col=trim, seg=4) for k in range(int(L / .24))]; K.quad("col", P(a, .25), u * L, Z * .85)
        elif kind == 1: K.box("grass", P(c, .45), (L, .7, .95), yaw, (.50, .74, .50), seg=1.6)
        else: K.box("brick_red", P(c, .3), (L, .3, .6), yaw, (.95, .9, .9), seg=2); K.box("concrete", P(c, .3, CURB + .6), (L + .1, .42, .08), yaw, STONE, bottom=True, seg=4)
    K.box("wood", P(-wide / 2, 10.6), (.10, 12.4, 1.7), yaw, (.62, .48, .40), seg=2.4)                                                            # the fence they share
    K.box("wood", P(0, 16.9), (wide, .10, 2.0), yaw, (.62, .48, .40), seg=2.4)
    a = dx + side * 1.4; K.box("wood", P(a, .75), (.09, .09, 1.0), yaw, trim); K.box("metal", P(a, .75, CURB + 1.0), (.24, .44, .24), yaw, door, bottom=True)
    if i % 2: q = P(-side * 5.2, 2.6); tree(q[0], q[1], r.uniform(4.6, 6.2))
    else: q = P(-side * 4.6, 3.2); shrub(q[0], q[1], 1.3); q = P(-side * 3.0, 3.6); shrub(q[0], q[1], .9)
    q = P(side * 5.6, 5.0); K.box("plain", q, (.55, .6, 1.0), yaw, [(.18, .30, .24), (.20, .26, .40)][i % 2]); K.box("plain", q + Z * 1.0, (.62, .68, .08), yaw, (.12, .14, .16), bottom=True)
    if i % 4 == 1: q = P(side * 5.0, 2.2); bike(q[0], q[1], yaw + .4, DOORS[i % 4])
    if i % 4 == 2: q = P(pc - side * 1.9, b0 - 1.0, F); K.box("wood", q + Z * .42, (1.5, .5, .06), yaw, (.86, .84, .80), bottom=True); K.box("wood", q - n * .28 + Z * .48, (1.5, .05, .45), yaw, (.86, .84, .80), bottom=True); [bar(q + u * e + Z * .48, q + u * e + Z * 2.3, .012, INK) for e in (-.7, .7)]
    if i % 6 == 4: bulbs(P(pc - pw / 2, b0 - 2.4, F + 2.0), P(pc + pw / 2, b0 - 2.4, F + 2.0), .18, (WARM, TEAL, PINK), 13, 0)
    v = P(-side * w / 2, b0 + d * .5); FLATS.append((round(float(v[0]), 2), round(float(v[1]), 2), "ewns"[[tuple(k) for k in (E, W, N, S_)].index(tuple((-u * side + 0.).round(3)))]))


def homes_():
    i = 0
    for y in (142, 156, 170, 184, 198): cottage(88, y - .5, "w", i); cottage(131, y - .5, "e", i + 1); i += 2
    for y in (128, 142, 156, 170, 184, 198, 212): cottage(149, y, "w", i); i += 1
    for x in (95, 109, 123, 137): cottage(x, 116, "n", i); i += 1
    for x in (81.4, 95.6, 109.8, 124, 138.2): cottage(x, 223, "s", i, 14.2); i += 1
    # the lane behind the gardens
    flat("asphalt", 105, 134, 114, 205, tile=5, seg=2.6, col=(1.4, 1.35, 1.4))
    for x, y, n, c in ((105.2, 150, (1, 0), SODIUM), (113.8, 170, (-1, 0), WARM), (105.2, 190, (1, 0), SODIUM)): K.tube("wood", (x, y, CURB), (x, y, 5.4), .11, .09, n=7, col=(.44, .34, .30), rows=3); wall_lamp(x, y, n, c, 260)
    for a, b in (((105.2, 150, 5.2), (113.8, 170, 5.2)), ((113.8, 170, 5.2), (105.2, 190, 5.2))): K.line("plain", [np.array(a) + (np.array(b) - np.array(a)) * t - Z * 3.0 * t * (1 - t) for t in np.linspace(0, 1, 9)], .014, 3, (.06, .05, .08))
    dumpster(106.2, 160, 1.57); dumpster(112.8, 181, 1.57, (.40, .18, .16))
    for x, y in ((112.9, 144), (112.8, 145.2), (106.0, 176), (106.1, 197)): K.box("plain", (x, y, CURB), (.6, .55, 1.0), r.uniform(-.2, .2), (.20, .30, .26))
    for q in ((144, 99, 149, 116), (149, 99, 166, 121), (149, 219, 166, 223), (145.3, 223, 166, 240)): flat("grass", *q, seg=4, col=GRASS)
    # the very edge of town: a long brick wall, trees behind it
    for x0, y0, x1, y1 in ((102, 98.6, 166, 99), (166, 98.6, 166.4, 240.4), (74, 240, 166, 240.4), (14, 245, 74, 245.4)): K.box("brick_tan", ((x0 + x1) / 2, (y0 + y1) / 2, 0), (x1 - x0, y1 - y0, 3.2), col=(.8, .74, .72), seg=2.6); K.box("concrete", ((x0 + x1) / 2, (y0 + y1) / 2, 3.2), (x1 - x0 + .2, y1 - y0 + .2, .16), col=STONE, seg=5)
    for a, b in (((102, 99), (166, 99)), ((166, 99), (166, 240)), ((166, 240), (74, 240)), ((74, 245), (14, 245)), ((74, 237), (74, 246)), ((14, 245), (14, 246))): keep_in(a, b, 12.)
    for x, y in ((112, 95), (128, 94.6), (146, 95), (170, 120), (170, 150), (170.4, 176), (170, 204), (152, 244), (116, 244), (90, 244), (52, 249), (34, 249)): tree(x, y, 7.6)
    flat("grass", 102, 86, 178, 98.6, z=.05, seg=6, col=np.array(GRASS) * .6); flat("grass", 166.4, 98.6, 178, 252, z=.05, seg=6, col=np.array(GRASS) * .6); flat("grass", 14, 240.4, 166.4, 254, z=.0, seg=6, col=np.array(GRASS) * .6)


def beyond():
    """More skyline, where this district took its place."""
    for i in range(64):
        x, y = r.uniform(-230, 300), 275 + r.uniform(0, 1) ** 1.4 * 130; w, l = r.uniform(12, 24, 2); h = r.uniform(14, 40) + (r.uniform(10, 80) if y > 300 else 0); k = np.array([1, .95, 1.1]) * r.uniform(1.5, 2.6) * .55; o = r.random(2); T = 230
        for f, (p, u, wd) in enumerate((((x, y, 0), E, w), ((x + w, y, 0), N, l), ((x + w, y + l, 0), W, w), ((x, y + l, 0), S_, l))): K.quad("towers", p, u * wd, Z * h, (o[0] + f * .13, o[1] - h / T * 2, o[0] + f * .13 + wd / T, o[1]), k)
        K.quad("towers", (x, y, h), (w, 0, 0), (0, l, 0), (0, 0, .001, .001), k * .7)
        if h > 74: K.box("glow", (x + w / 2, y + l / 2, h), (.5, .5, 5), col=(.10, .10, .14)); K.box("glow", (x + w / 2, y + l / 2, h + 5), (1.0, 1.0, 1.0), col=(1, .16, .16))


def north():
    streets_(); lamps_(); canal_block(); west_and_heron(); park(); plaza(); rec(); homes_(); beyond()
