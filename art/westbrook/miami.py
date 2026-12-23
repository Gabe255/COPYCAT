"""Miami, an hour after the sun went: Coral Drive and its hotels, the beach, the Seahorse Motel, Art Walk, Banyan Park, and a very large white boat.
Same kit and the same grid of nine crossings as town.py. Usage: miami.py raw.npz map.json"""
import sys
from block import *
from block import K, S_, r, rounded, tree
from town import PLAN, bench, dumpster, face, house, pave, road, wall_lamp, write
from dress import bar, board, bulbs, cart, leaves, painted, planter, potted, rack, table

CX, RY, HW = 60.0, 65.0, 5.0                # Coral Drive is x 60, Palm Ave x 0, Bay Road x -60; streets at y -65, 0, 65
CORAL, AQUA, MINT, GOLD = (1, .42, .34), (.30, .90, 1), (.45, 1, .75), (1, .76, .38)
WHITE, CREAM, BLUSH, SKY, LEMON, SEA, LILAC, PEACH = (.94, .92, .92), (.95, .90, .82), (.95, .77, .78), (.70, .86, .92), (.96, .90, .72), (.72, .90, .83), (.83, .78, .93), (.96, .82, .71)
YX, YZ = -90.0, 1.2                          # the boat: its middle, and how high its deck is
a_ = np.array


def palm(x, y, h=8.0, z=CURB, lean=None, bark=(.72, .60, .52)):
    a = r.uniform(0, 6.283) if lean is None else lean; b = h * r.uniform(.06, .16); m = max(6, round(h * .75)); t = np.linspace(0, 1, m + 1)
    p = np.stack([x + np.cos(a) * b * t ** 2, y + np.sin(a) * b * t ** 2, z + h * t], 1); shade = a_(bark) * r.uniform(.9, 1.1)
    for i in range(m): [K.tube("concrete", p[i] + (p[i + 1] - p[i]) * q, p[i] + (p[i + 1] - p[i]) * (q + .5), .165 - .084 * (i + q) / m, .192 - .084 * (i + q) / m, n=7, col=shade, cap=False) for q in (0, .5)]
    top = p[-1]; K.tube("wood", top - Z * .5, top + Z * .1, .17, .24, n=7, col=(.50, .46, .30))
    n = int(r.integers(12, 16))
    for i in range(n):
        q = a + i * 6.283 / n + r.uniform(-.2, .2); lift = r.uniform(.1, 1.0) if i % 3 else r.uniform(-.5, .1); L = r.uniform(2.6, 3.5); d, s = a_([np.cos(q), np.sin(q), 0]), a_([-np.sin(q), np.cos(q), 0]); k = np.linspace(0, 1, 5); W_ = .62
        c = top + d * (L * k)[:, None] * (1 - .12 * k[:, None]) + Z * (lift * k * 1.6 - (1.1 + lift) * k ** 2 * 1.35)[:, None]
        v = np.concatenate([c - s * W_ - Z * .10, c + Z * .06, c + s * W_ - Z * .10]); uv = np.concatenate([np.stack([k, np.full(5, w)], 1) for w in (0., .5, 1.)]); f = [t_ for e in (0, 5) for j in range(4) for t_ in ((e + j, e + j + 1, e + j + 6), (e + j, e + j + 6, e + j + 5))]
        K.add("frond", v, uv, f, a_([1, 1, .92]) * r.uniform(.8, 1.1))
    for i in range(4): q = r.uniform(0, 6.283); rounded(top[0] + np.cos(q) * .26, top[1] + np.sin(q) * .26, top[2] - .38, 1, [(0, .06, .06, .06, 1), (.10, .13, .13, .13, 1), (.24, .06, .06, .06, 1)], 0, "plain", (.42, .30, .20), 7)


def globe(x, y, col=(1, .84, .62), power=330):
    """Coral Drive's lamps: a white post and a round light."""
    K.tube("metal", (x, y, CURB), (x, y, CURB + .5), .14, .09, n=10, col=(.86, .90, .92)); K.tube("metal", (x, y, CURB + .5), (x, y, 3.7), .06, .05, n=8, col=(.86, .90, .92), rows=3)
    rounded(x, y, 3.7, 1, [(.27 - .27 * np.cos(q), .02 + .27 * np.sin(q), .02 + .27 * np.sin(q), .02 + .27 * np.sin(q), 1) for q in np.linspace(.35, 3.1, 8)], 0, "glow", a_(col) * 1.2, 14); K.light((x, y, 3.5), col, power, .28)


def strip(a, b, col, t=.04): K.tube("glow", a, b, t, n=5, col=a_(col) * 1.45, cap=False)


def hedge(x0, y0, x1, y1, h=.8):
    """Clipped, but not by anybody careful."""
    K.box("grass", ((x0 + x1) / 2, (y0 + y1) / 2, CURB), (x1 - x0, y1 - y0, h), col=(.62, .82, .60), seg=.7); w, d = x1 - x0, y1 - y0; area = [w * d, w * h, w * h, d * h, d * h]
    for _ in range(int(min(sum(area) * 5, 260))):
        k = r.choice(5, p=a_(area) / sum(area)); s, t = r.random(2); p, n = [((x0 + w * s, y0 + d * t, h), (0, 0, 1)), ((x0 + w * s, y0, h * t), (0, -1, 0)), ((x0 + w * s, y1, h * t), (0, 1, 0)), ((x0, y0 + d * s, h * t), (-1, 0, 0)), ((x1, y0 + d * s, h * t), (1, 0, 0))][k]
        n = a_(n, float) + r.normal(0, .35, 3) + [0, 0, .25]; n /= np.linalg.norm(n); u = np.cross([.31, .2, .93] if abs(n[2]) < .8 else [1, .1, 0], n); u /= np.linalg.norm(u); v = np.cross(n, u); q = r.uniform(.22, .34); K.quad("leaves", a_(p) + [0, 0, CURB] + n * .03 - (u + v) * q, u * 2 * q, v * 2 * q, (0, 0, 1, 1), a_([.80, 1.0, .74]) * r.uniform(.8, 1.15), seg=2)


# ---- hotels ---------------------------------------------------------------------------------------------------
def deco(x0, y0, x1, y1, up, front, tint, trim, neon, name, view=3, crest=None, sides="", back=None):
    """A pastel hotel: eyebrows over every row of windows, neon along them, a fin up the middle."""
    h = GF + up * FH; PLAN["blocks"].append((x0, y0, x1, y1)); tint, trim = a_(tint), a_(trim)
    for k in "senw":
        o, hu, w = face(k, x0, y0, x1, y1); o = a_(o, float)
        if k == front: continue
        K.quad("plaster", o, hu * w, Z * h, col=tint * .96, seg=2.2)
        if k in sides: K.glass(o, hu, w, GF, up, FH, trim, .4); [K.box("concrete", o + hu * w / 2 + np.cross(hu, Z) * .22 + Z * (GF + q * FH + 2.88), (w, .45, .13), np.arctan2(hu[1], hu[0]), trim, bottom=True, seg=2) for q in range(up)]
    o, hu, w = face(front, x0, y0, x1, y1); o = a_(o, float); n = np.cross(hu, Z); yaw = np.arctan2(hu[1], hu[0]); c = o + hu * w / 2
    K.quad("plaster", o + Z * GF, hu * w, Z * (h - GF), col=tint, seg=1.3); K.glass(o, hu, w, GF, up, FH, trim, .5, bay=2.4)
    for k in range(up):
        z = GF + k * FH + 2.88; K.box("concrete", c + n * .40 + Z * z, (w - .8, .82, .14), yaw, trim, bottom=True, seg=1.4)
        for a, b in ((.5, w / 2 - 2.8), (w / 2 + 2.8, w - .5)): strip(o + hu * a + n * .83 + Z * (z + .07), o + hu * b + n * .83 + Z * (z + .07), neon if k % 2 == 0 else (1, .55, .75))
    for k in range(3): K.box("concrete", c + n * .06 + Z * (h + .15 + k * .26), (w, .14, .12), yaw, trim, bottom=True, seg=2)
    for a, wd, d, up_ in ((0, 2.5, 1.25, 3.6), (-1.85, 1.2, 1.0, 1.9), (1.85, 1.2, 1.0, 1.9)):
        K.box("plaster", c + hu * a + n * (d / 2 - .1) + Z * GF, (wd, d, h - GF + up_), yaw, trim if a == 0 else tint * 1.04, seg=1.3)
    for s in (-1, 1): strip(c + hu * s * 1.29 + n * 1.17 + Z * (GF + .4), c + hu * s * 1.29 + n * 1.17 + Z * (h + 3.6), neon); strip(c + hu * s * 2.48 + n * .92 + Z * (GF + .4), c + hu * s * 2.48 + n * .92 + Z * (h + 1.9), neon)
    if crest: K.sign(crest, c - hu * 1.1 + n * 1.17 + Z * (h - 1.0), hu * 2.2, Z * 3.85, 1.7); K.light(c + n * 2.4 + Z * (h + .8), neon, 260, .6)
    else:
        for i in range(5): K.tube("glow", c + n * (1.17 - .02) + Z * (h + 2.7 - i * .75), c + n * 1.22 + Z * (h + 2.7 - i * .75), .52 - i * .07, n=18, col=a_(neon) * 1.3); K.tube("plain", c + n * 1.18 + Z * (h + 2.7 - i * .75), c + n * 1.235 + Z * (h + 2.7 - i * .75), .43 - i * .07, n=18, col=trim)
    K.shop(o, hu, w, GF, name, view, tint * .55, glow=neon, power=230)
    K.box("concrete", c + n * .75 + Z * (GF - .18), (w, 1.5, .22), yaw, trim, bottom=True, seg=1.4); strip(o + hu * .1 + n * 1.52 + Z * (GF - .07), o + hu * (w - .1) + n * 1.52 + Z * (GF - .07), neon, .05)
    K.roof(x0, y0, x1, y1, h, "plaster", tint); K.light(c + n * 2.2 + Z * (GF + 1.6), neon, 200, .8)
    if up > 3: rooftop_bits(x0, y0, x1, y1, h, tank=False)
    return h


def shops():
    P = "plaster"; ink, moss, wine, navy, plum = (.16, .14, .20), (.12, .30, .26), (.46, .14, .20), (.12, .20, .38), (.30, .14, .36)
    # Coral Drive, north to south
    deco(35, 41, 49, 56, 5, "e", PEACH, WHITE, CORAL, "coraline", "lobby", sides="n"); deco(35, 27, 49, 41, 3, "e", BLUSH, WHITE, PINK, "paloma", "lobby"); deco(35, 9, 49, 24, 4, "e", SKY, WHITE, AQUA, "azul", "lobby", sides="s")
    deco(35, -24, 49, -9, 5, "e", (.96, .74, .79), (.98, .93, .92), PINK, "flamingo", "lobby", "bird", sides="n"); deco(35, -42, 49, -27, 3, "e", SEA, WHITE, MINT, "tide", "lobby"); deco(35, -56, 49, -42, 4, "e", LEMON, WHITE, GOLD, "diner", 3, sides="s")
    # Flamingo Way and Palm Ave
    house(9, 9, 22, 21, 2, P, LILAC, WHITE, "s", ("surf", 0, navy, ((.30, .66, .80), WHITE), AQUA), "w"); house(22, 9, 35, 21, 1, P, LEMON, WHITE, "s", ("gelato", 3, wine, ((.95, .60, .68), WHITE), (1, .7, .8)), "")
    house(9, 21, 21, 38, 3, P, CREAM, WHITE, "w", ("bodega", 0, moss, ((.95, .80, .36), WHITE), GOLD), "e"); house(9, 38, 21, 56, 2, P, SEA, WHITE, "w", ("records", 2, plum, None, (1, .5, .85)), "ne"); house(21, 44, 35, 56, 3, P, BLUSH, WHITE, "n", ("laundry", 1, navy, None, (.62, .82, 1)), "s")
    # Art Walk: a lane with no cars in it
    house(-27, 9, -9, 24, 3, P, PEACH, WHITE, "s", ("deli", 0, moss, ((.20, .52, .40), WHITE), GOLD), "ew"); house(-27, 24, -9, 40, 2, "brick_white", (1.05, .92, .95), WHITE, "w", ("moth", 2, plum, None, VIOLET), "e"); house(-27, 40, -9, 56, 4, P, SKY, WHITE, "n", ("kicks", 3, ink, None, (.9, .8, 1)), "ew")
    house(-51, 9, -33, 24, 2, P, SEA, WHITE, "s", ("barber", 0, wine, None, (1, .9, .8)), "ew"); house(-51, 24, -33, 40, 4, P, BLUSH, WHITE, "e", ("arcade", 2, plum, None, (.6, .6, 1)), "w"); house(-51, 40, -33, 56, 3, "brick_white", (1, .96, .88), WHITE, "n", ("pizza", 3, wine, None, GOLD), "ew")
    # the far sides of the ring
    pal = [SKY, BLUSH, CREAM, SEA, LILAC, PEACH, LEMON]; sh = [("pawn", 2, moss, None, GOLD), None, ("noodle", 3, wine, ((.78, .18, .16), (.95, .85, .6)), CORAL), None, ("florist", 0, moss, ((.86, .5, .62), WHITE), (1, .7, .8)), None, ("laundry", 1, navy, None, (.62, .82, 1))]
    x = -69.
    for i, w in enumerate((18, 15, 20, 16, 19, 15, 18, 13)):
        house(x, 74, x + w, 88, [3, 2, 4, 2, 3, 5, 2, 4][i], P, pal[i % 7], WHITE, "s", sh[i % 7], "w" if i == 0 else "e" if i == 7 else ""); house(x, -88, x + w, -74, [2, 4, 3, 5, 2, 3, 4, 3][i], P, pal[(i + 3) % 7], WHITE, "n", sh[(i + 2) % 7], "w" if i == 0 else "e" if i == 7 else ""); x += w


# ---- streets --------------------------------------------------------------------------------------------------
def streets():
    for x in (-60, 0, 60): road(x - HW, -70, x + HW, 70, 1.4)
    for y in (-65, 0, 65):
        for a, b in ((-55, -5), (5, 55)): road(a, y - HW, b, y + HW, 1.4)
    warm = (1.06, .96, .95)
    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        x0, x1 = sorted((sx * 5, sx * 55)); y0, y1 = sorted((sy * 5, sy * 60)); a, b = sorted((sy * 5, sy * 9)); pave(x0, a, x1, b, "s" if sy > 0 else "n", col=warm); a, b = sorted((sy * 56, sy * 60)); pave(x0, a, x1, b, "n" if sy > 0 else "s", col=warm)
        a, b = sorted((sy * 9, sy * 56)); pave(x0, a, x0 + (4 if sx > 0 else 4), b, col=warm); pave(x1 - (6 if sx > 0 else 4), a, x1, b, col=warm)
        K.quad("concrete", (x0, y1, 0), S_ * (y1 - y0), Z * CURB, col=WHITE, seg=3); K.quad("concrete", (x1, y0, 0), N * (y1 - y0), Z * CURB, col=WHITE, seg=3)
    pave(-65, 70, 65, 74, "s", col=warm); pave(-65, -74, 65, -70, "n", col=warm); pave(-69, -74, -65, 74, "e", col=warm); pave(65, -90, 70, 90, "w", col=(1.05, .92, .90))
    yel, paint = (.95, .78, .36), (.92, .90, .88); m = lambda x, y, w, d, c: K.quad("plain", (x - w / 2, y - d / 2, .012), (w, 0, 0), (0, d, 0), col=c, seg=4)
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
    for y in np.arange(-66, 67, 13.2): globe(66.2, y)
    for y in (-60, -46, -33, -13.5, 13.5, 33, 46, 60): globe(54.3, y, (1, .72, .60), 260)
    for x in (-50, -36, -20, 20, 36, 48): globe(x, 5.9 if int(x) % 4 else -5.9); globe(x + 4, 59.4 if int(x) % 4 else 70.6); globe(x - 3, -59.4 if int(x) % 4 else -70.6)
    for y in (-50, -34, -18, 18, 34, 50): globe(5.7, y + 3); globe(-65.7, y); globe(-5.7, y - 4)
    for y in np.arange(-70, 71, 9.4): palm(72.6 + r.uniform(-.5, .5), y, r.uniform(7.5, 11), lean=r.uniform(-.7, .7))
    for y in (-52, -38.5, -30, 11, 26, 39, 53): palm(53.8, y, r.uniform(6.5, 8.5), lean=0)
    for x in (13, 28, 42, -13, -44): palm(x, 6.0, r.uniform(6, 8)); palm(x + 5, -6.0, r.uniform(6, 8))
    for x in (-52, -30, -8, 14, 34): palm(x, 72.2, 7.5); palm(x + 6, -72.2, 7.5)
    for y in (-58, -40, -22, 15, 30, 48): palm(-66.6, y, r.uniform(7, 9)); palm(6.4, y + 4, 7)


# ---- the beach ------------------------------------------------------------------------------------------------
def sand_z(x, y): return .12 + .05 * np.sin(x * .8 + y * .35) * np.sin(y * .22 + 1) * np.clip((x - 83) / 4, 0, 1) - np.clip(x - 108, 0, 99) ** 1.12 * .082


def umbrella(x, y, c, z=None):
    z = sand_z(x, y) if z is None else z; K.tube("wood", (x, y, z), (x, y, z + 2.35), .03, n=6, col=WHITE); k = 10
    for i in range(k):
        a, b = i / k * 6.283, (i + 1) / k * 6.283; q = lambda t: a_([x + np.cos(t) * 1.4, y + np.sin(t) * 1.4, z + 1.95]); col = c if i % 2 else WHITE
        K.add("plain", [(x, y, z + 2.42), q(a), q(b)], np.zeros((3, 2)), [(0, 1, 2)], col); K.add("plain", [(x, y, z + 2.40), q(b), q(a)], np.zeros((3, 2)), [(0, 1, 2)], a_(col) * .75); K.quad("plain", q(a) - Z * .16, q(b) - q(a), Z * .16, col=col)


def lounger(x, y, yaw, c, z=None):
    z = sand_z(x, y) if z is None else z; q, s = np.cos(yaw), np.sin(yaw); P = lambda a, b, h: a_([x + a * q - b * s, y + a * s + b * q, z + h]); u, w = P(1, 0, 0) - P(0, 0, 0), P(0, 1, 0) - P(0, 0, 0)
    K.box("plain", P(.15, 0, .26), (1.35, .62, .10), yaw, c, bottom=True); K.quad("plain", P(-.50, -.31, .34), w * .62 * -1 + w * 1.24 if False else w * .62, u * -.52 + Z * .52, col=c); K.quad("plain", P(-.50, .31, .33), -w * .62, u * -.52 + Z * .52, col=a_(c) * .8)
    for a in (-.4, .7):
        for b in (-.27, .27): K.box("wood", P(a, b, 0), (.05, .05, .28), yaw, WHITE, top=False)


def beach():
    K.quad("grass", (70, -90, CURB), (8, 0, 0), (0, 180, 0), seg=1.8, col=(1.15, 1.35, 1.0)); PLAN["park"].append((70, -90, 78, 90))
    K.quad("wood", (78, -90, CURB + .02), (4.2, 0, 0), (0, 180, 0), seg=1.5, col=(1.05, .92, .84)); K.quad("wood", (82.2, -90, -.3), (0, 180, 0), (0, 0, .47), col=(.7, .6, .55), seg=4)
    for y in (-55, -30, -4, 22, 50): K.quad("concrete", (70, y - 1.6, CURB + .012), (8, 0, 0), (0, 3.2, 0), col=(1.15, 1.02, .98), seg=1.6)
    for y0, y1 in ((-89, -57.5), (-52.5, -32.5), (-27.5, -6.5), (-1.5, 19.5), (24.5, 47.5), (52.5, 89)):              # a low wall of old coral rock
        K.box("concrete", (70.3, (y0 + y1) / 2, CURB), (.45, y1 - y0, .55), col=(1.0, .90, .82), seg=2); [leaves((r.uniform(71.2, 77), r.uniform(y0, y1), CURB + .1), a_([.5, .5, .4]), 5, .6, (.9, 1, .8)) for _ in range(int((y1 - y0) / 5))]
    xs = np.concatenate([np.arange(82.2, 108, 1.7), np.arange(108, 128, 1.25)]); ys = np.linspace(-92, 92, 100); X, Y = np.meshgrid(xs, ys, indexing="ij"); Zz = sand_z(X, Y); i, j = np.meshgrid(np.arange(len(xs) - 1), np.arange(99), indexing="ij"); a = (i * 100 + j).ravel(); b = a + 100
    wet = np.clip((X + 1.2 * np.sin(Y * .21) + .6 * np.sin(Y * .53) - 112.2) / 2.4, 0, 1).ravel()[:, None]; col = lin((1.0, .95, .84)) * (1 - wet) + lin((.56, .47, .45)) * wet
    K.add("sand", np.stack([X.ravel(), Y.ravel(), Zz.ravel()], 1), np.stack([X.ravel() / 3, Y.ravel() / 3], 1), np.concatenate([np.stack([a, b, b + 1], 1), np.stack([a, b + 1, a + 1], 1)]), col)
    PLAN["water"].append((116, -140, 200, 140)); PLAN["sand"].append((82.2, -90, 116, 90))
    K.quad("col", (119.5, 92, -2), S_ * 184, Z * 5)                                                                                               # as far as his shoes go
    for s in (-1, 1): K.quad("col", (66, s * 90, -1), (60, 0, 0), Z * 5); [rounded(x, s * (90.5 + r.uniform(-.8, .8)), sand_z(x, 0) - .3 if x > 82 else 0, 1, [(0, .9, 1.0, 1.0, .8), (.6, 1.1, 1.0, .9, .8), (1.1, .6, .5, .6, .9)], r.uniform(0, 3), "concrete", (.72, .62, .62), 7) for x in np.arange(66, 124, 1.9)]
    # towers for whoever watches the water
    for x, y, c1, c2 in ((100, -34, BLUSH, AQUA), (101, 30, LEMON, CORAL), (100, 74, SEA, PINK), (100, -78, SKY, GOLD)):
        z = float(sand_z(x, y)); [K.tube("wood", (x + a * 1.35, y + b * 1.35, z - .3), (x + a * 1.35, y + b * 1.35, z + 1.7), .09, n=6, col=WHITE) for a in (-1, 1) for b in (-1, 1)]; K.box("wood", (x - .2, y, z + 1.7), (5.2, 4.6, .14), col=WHITE, bottom=True, seg=1.4)
        for i in range(6): K.box("plain", (x - .3, y, z + 1.84 + i * .36), (2.3, 2.3, .36), col=c1 if i % 2 else WHITE, top=False)
        K.box("plain", (x - .3, y, z + 4.0), (3.0, 3.0, .16), col=a_(c1) * .8, bottom=True); K.box("plain", (x - .3, y, z + 4.16), (1.7, 1.7, .3), col=c1); K.quad("glow", (x + .87, y - .55, z + 2.3), N * 1.1, Z * .9, (0, 0, 1, 1), (.95, .62, .34)); K.tube("metal", (x - .3, y, z + 4.4), (x - .3, y, z + 6.2), .03, n=5, col=WHITE); K.quad("plain", (x - .3, y, z + 5.6), (0, .9, 0), Z * .55, col=(.95, .2, .16)); K.quad("plain", (x - .31, y + .9, z + 5.6), (0, -.9, 0), Z * .55, col=(.95, .2, .16))
        for s in (-1, 1): bar((x + 2.35, y + s * 2.25, z + 1.84), (x + 2.35, y + s * 2.25, z + 2.8), .035, WHITE, 5); bar((x - 2.75, y + s * 2.25, z + 2.8), (x + 2.35, y + s * 2.25, z + 2.8), .03, WHITE, 5); bar((x - 2.75, y + s * 2.25, z + 1.84), (x - 2.75, y + s * 2.25, z + 2.8), .035, WHITE, 5)
        bar((x + 2.35, y - 2.25, z + 2.8), (x + 2.35, y + 2.25, z + 2.8), .03, WHITE, 5); K.quad("wood", (x - 2.8, y - .7, z + 1.84), (0, 1.4, 0), (-3.8, 0, -1.8), col=WHITE, seg=1.5); K.quad("wood", (x - 2.8, y + .7, z + 1.80), (0, -1.4, 0), (-3.8, 0, -1.8), col=(.6, .55, .55), seg=3); strip((x - 1.8, y - 1.52, z + 4.08), (x + 1.2, y - 1.52, z + 4.08), c2, .05); strip((x - 1.8, y + 1.52, z + 4.08), (x + 1.2, y + 1.52, z + 4.08), c2, .05); strip((x - 1.82, y - 1.5, z + 4.08), (x - 1.82, y + 1.5, z + 4.08), c2, .05); K.light((x + 1.6, y, z + 3.6), c2, 190, .5)
    cols = [CORAL, AQUA, GOLD, PINK, MINT]
    for i, (x, y) in enumerate([(x, y) for y in (-60, -52, -20, -13, 10, 17, 41, 58) for x in (92, 97.5, 103.5)]): c = cols[i % 5]; x, y = x + r.uniform(-.9, .9), y + r.uniform(-1, 1); umbrella(x, y, c); lounger(x + .4, y - 1.2, r.uniform(-.15, .15), WHITE); lounger(x + .4, y + 1.2, r.uniform(-.15, .15), a_(c) * .5 + .5); K.box("plain", (x + 1.6, y + r.uniform(-.4, .4), float(sand_z(x, y))), (.42, .28, .30), r.uniform(0, 3), c)
    for s in (-1, 1): K.tube("wood", (97, -2 + s * 4.6, 0), (97, -2 + s * 4.6, 2.7), .06, n=7, col=WHITE)                                          # a net
    for h in (1.55, 2.0, 2.45): K.line("plain", [(97, -6.6, h), (97, -2, h - .06), (97, 2.6, h)], .014, 3, WHITE)
    for i in range(19): K.line("plain", [(97, -6.3 + i * .48, 1.52), (97, -6.3 + i * .48, 2.44)], .006, 3, WHITE)
    for i, c in enumerate(cols): x, y = 84.6, 4.6 + i * .75; rounded(x, y, 0, 1, [(.0, .03, .03, .16, .9), (.5, .035, .035, .27, .9), (1.3, .035, .035, .28, .9), (1.9, .03, .03, .18, .9), (2.2, .01, .01, .03, .9)], .08 * (i % 3), "plain", c, 10)
    # the bar under the palm leaves
    x, y = 88., 24.; z = .14; K.box("wood", (x, y, z), (4.6, 4.6, .12), col=(.9, .7, .56), seg=1.5)
    for a, b, w, d in ((0, -1.9, 4.2, .5), (0, 1.9, 4.2, .5), (1.9, 0, .5, 3.4)): K.box("wood", (x + a, y + b, z + .1), (w, d, 1.0), col=(.72, .48, .34)); K.box("wood", (x + a, y + b, z + 1.1), (w + .2, d + .2, .07), col=(1, .82, .62), bottom=True); strip((x + a - (w / 2 if w > d else d / 2 + .02), y + b - (d / 2 + .11 if w > d else w and d / 2), z + 1.06), (x + a + (w / 2 if w > d else -d / 2 - .02 + d + .24), y + b - (d / 2 + .11 if w > d else -d / 2), z + 1.06), AQUA, .025) if w > d else None
    for a in (-2.1, 2.1):
        for b in (-2.1, 2.1): K.tube("wood", (x + a, y + b, z), (x + a, y + b, z + 2.7), .08, n=7, col=(.7, .52, .40))
    for i in range(40): q = i / 40 * 6.283; d, s = a_([np.cos(q), np.sin(q), 0]), a_([-np.sin(q), np.cos(q), 0]); K.quad("frond", a_([x, y, z + 4.3]) + s * .3, d * 3.9 - Z * 1.95, s * -.6, (0, 0, 1, 1), (1.25, .95, .62), seg=2)
    for i in range(16): K.tube("plain", (x - .9 + (i % 8) * .24, y - .1 + (i // 8) * .2, z + .9), (x - .9 + (i % 8) * .24, y - .1 + (i // 8) * .2, z + 1.2), .045, .03, n=6, col=cols[i % 5])
    K.box("wood", (x - .1, y, z + .1), (2.2, .6, .8), col=(.6, .4, .3)); K.light((x, y, z + 2.5), GOLD, 260, .4); K.light((x + 3.2, y, z + 2), CORAL, 120, .4); bulbs((x - 2.6, y - 2.4, 2.9), (x - 2.6, y + 2.4, 2.9), .3, (WARM, PINK), 9, 0)
    for a, b in ((-1, -2.7), (.6, -2.7), (-1, 2.7), (.8, 2.7), (2.8, -.8), (2.8, .8)): K.tube("wood", (x + a, y + b, z), (x + a, y + b, z + .72), .05, n=6, col=(.6, .44, .34)); K.tube("plain", (x + a, y + b, z + .72), (x + a, y + b, z + .79), .19, n=12, col=CORAL)
    # a fire to sit round
    x, y = 99., 48.5; z = float(sand_z(x, y))
    for i in range(9): q = i / 9 * 6.283; rounded(x + np.cos(q) * .72, y + np.sin(q) * .72, z - .05, 1, [(0, .17, .17, .15, .9), (.16, .15, .15, .14, .9), (.24, .06, .06, .06, 1)], q, "concrete", (.7, .62, .62), 7)
    for i in range(5): q = i * 1.257; K.tube("wood", (x + np.cos(q) * .45, y + np.sin(q) * .45, z), (x - np.cos(q) * .05, y - np.sin(q) * .05, z + .55), .07, .05, n=6, col=(.45, .26, .20)); K.tube("glow", (x + np.cos(q) * .16, y + np.sin(q) * .16, z + .1), (x + np.cos(q + .5) * .05, y + np.sin(q + .5) * .05, z + r.uniform(.7, 1.15)), .15, .01, n=6, col=(2.3, .95, .22))
    K.light((x, y, z + 1.2), (1, .55, .24), 520, .4)
    for q in (.5, 2.1, 3.7, 5.2): d, s = a_([np.cos(q), np.sin(q), 0]), a_([-np.sin(q), np.cos(q), 0]); c = a_([x, y, z + .2]) + d * 2.3; K.tube("wood", c - s * .95, c + s * .95, .22, n=9, col=(.62, .46, .38)); K.tube("wood", c + s * .95, c - s * .95, .22, n=9, col=(.8, .64, .5))


# ---- where they live now --------------------------------------------------------------------------------------
def wing(o, hu, w, tint, neon):
    """Motel rooms on two floors along a walkway: a door, a window with somebody's telly on, a door."""
    o, hu = a_(o, float), a_(hu, float); n = np.cross(hu, Z); yaw = np.arctan2(hu[1], hu[0]); k = int(w / 4.2); b = w / k; H = 3.1
    K.quad("plaster", o, hu * w, Z * 6.6, col=tint, seg=1.3)
    K.box("concrete", o + hu * w / 2 + n * .9 + Z * (H - .16), (w, 1.8, .18), yaw, WHITE, bottom=True, seg=1.4); K.box("concrete", o + hu * w / 2 + n * 1.0 + Z * 6.45, (w, 2.0, .20), yaw, WHITE, bottom=True, seg=1.4); strip(o + n * 1.82 + Z * (H - .07), o + n * 1.82 + hu * w + Z * (H - .07), neon, .05); strip(o + n * 2.02 + Z * 6.55, o + n * 2.02 + hu * w + Z * 6.55, (1, .5, .7), .05)
    for f in range(2):
        z = CURB if f == 0 else H + .02
        for i in range(k):
            p = o + hu * (i * b) + Z * z; c = [CORAL, (.20, .62, .66), (.95, .72, .32)][(i + f) % 3]; K.box("wood", p + hu * .85 + n * .04, (1.0, .10, 2.15), yaw, c); K.tube("metal", p + hu * 1.24 + n * .11 + Z * 1.0, p + hu * 1.24 + n * .16 + Z * 1.0, .04, n=7, col=(.9, .8, .5)); K.box("glow", p + hu * 1.55 + n * .06 + Z * 1.9, (.12, .10, .18), yaw, a_(WARM) * 1.2, bottom=True)
            j = int(r.integers(0, 16)); e = .004; K.quad("windows", p + hu * 1.95 + n * .03 + Z * .85, hu * 1.7, Z * 1.25, (j % 4 * .25 + e, j // 4 * .25 + e, j % 4 * .25 + .25 - e, j // 4 * .25 + .25 - e), np.full(3, .9)); K.box("concrete", p + hu * 2.8 + n * .08 + Z * .74, (1.9, .18, .11), yaw, WHITE, bottom=True); K.box("concrete", p + hu * 2.8 + n * .06 + Z * 2.1, (1.9, .14, .11), yaw, WHITE, bottom=True)
        for i in range(k + 1): p = o + hu * min(max(i * b, .06), w - .06) + n * 1.74; K.tube("metal", p + Z * (CURB if f == 0 else H), p + Z * (H - .1 if f == 0 else 6.5), .045, n=6, col=WHITE)
    for h in (.35, .7, 1.0): K.tube("metal", o + n * 1.74 + Z * (H + h), o + n * 1.74 + hu * w + Z * (H + h), .02, n=4, col=WHITE, cap=False)
    for i in range(k): K.light(o + hu * (i * b + 2.1) + n * 1.0 + Z * 2.6, WARM, 60, .3) if i % 2 == 0 else None


def motel():
    P = "plaster"; aq = (.62, .86, .88); PLAN["blocks"] += [(9, -21, 35, -9), (9, -56, 35, -48)]; PLAN["pool"].append((15, -39, 28, -30))
    for x0, y0, x1, y1, front, s in ((9, -21, 22, -9, "n", ("conch", 3, (.46, .16, .16), (CORAL, WHITE), CORAL)), (22, -21, 35, -9, "n", ("florist", 0, (.12, .30, .26), None, (1, .7, .8)))): o, hu, w = face(front, x0, y0, x1, y1); K.shop(a_(o, float), hu, w, GF, *s[:3], awning=s[3], glow=s[4]); K.quad(P, a_(o) + Z * GF, hu * w, Z * 2.4, col=aq, seg=2)
    K.quad(P, (9, -9, 0), S_ * 12, Z * 6.6, col=aq, seg=2); K.quad(P, (9, -48, 0), S_ * 8, Z * 6.6, col=aq, seg=2); K.quad(P, (9, -56, 0), E * 26, Z * 6.6, col=aq, seg=2); K.glass((9, -56, 0), E, 26, 3.0, 1, FH, WHITE, .5)
    wing((9, -21, 0), E, 26, aq, AQUA); wing((35, -48, 0), W, 26, aq, AQUA)
    K.roof(9, -21, 35, -9, 6.6, P, aq, h=.5); K.roof(9, -56, 35, -48, 6.6, P, aq, h=.5)
    # the yard and its pool
    g = (1.10, .98, .94); K.quad("sidewalk", (9, -48, CURB), (26, 0, 0), (0, 9, 0), col=g, seg=1.4); K.quad("sidewalk", (9, -30, CURB), (26, 0, 0), (0, 9, 0), col=g, seg=1.4); K.quad("sidewalk", (9, -39, CURB), (6, 0, 0), (0, 9, 0), col=g, seg=1.4); K.quad("sidewalk", (28, -39, CURB), (7, 0, 0), (0, 9, 0), col=g, seg=1.4)
    pool(15, -39, 28, -30)
    for i, (x, c) in enumerate(((16.6, CORAL), (18.6, AQUA), (23.4, GOLD), (25.4, PINK))): lounger(x, -28.3, 1.57, a_(c) * .55 + .45, CURB); lounger(x, -40.7, -1.57, WHITE, CURB) if i != 2 else None
    umbrella(17.6, -28.1, AQUA, CURB); umbrella(24.4, -28.1, CORAL, CURB); umbrella(17.6, -40.9, PINK, CURB)
    for x, y in ((10.2, -27.5), (10.2, -41), (33.6, -46.6), (33.4, -28.6), (13.6, -34.5), (29.6, -40.8)): palm(x, y, r.uniform(6.5, 9.5))
    hedge(9.1, -39, 9.7, -28.6); hedge(9.1, -47.8, 9.7, -45.4); hedge(34.2, -47.6, 34.9, -28.4, 1.5); painted("faces", (34.93, -46, 2.0), N * 17, Z * 4.4) if False else None
    # Dre's office: four poles, striped cloth, a cooler
    x, y = 31.0, -24.6; [K.tube("wood", (x + a, y + b, CURB), (x + a, y + b, 2.7), .07, n=7, col=WHITE) for a in (-2, 2) for b in (-1.9, 1.9)]
    for i in range(8): q = x - 2.1 + i * .525; c = (CORAL if i % 2 else WHITE); K.quad("plain", (q, y - 2.0, 2.7), (.525, 0, 0), (0, 2.0, .7), col=c); K.quad("plain", (q + .525, y + 2.0, 2.7), (-.525, 0, 0), (0, -2.0, .7), col=c); K.quad("plain", (q + .525, y - 2.0, 2.68), (-.525, 0, 0), (0, 2.0, .7), col=a_(c) * .7); K.quad("plain", (q, y + 2.0, 2.68), (.525, 0, 0), (0, -2.0, .7), col=a_(c) * .7); K.quad("plain", (q, y - 2.0, 2.45), (.525, 0, 0), Z * .25, col=c); K.quad("plain", (q + .525, y + 2.0, 2.45), (-.525, 0, 0), Z * .25, col=c)
    K.box("wood", (30.4, -25.0, CURB), (1.5, .8, .36), col=(.95, .72, .52)); K.box("wood", (30.4, -25.0, CURB + .36), (1.7, .95, .07), col=(1.1, .85, .64), bottom=True); K.box("plain", (32.4, -24.2, CURB), (.8, .45, .45), .2, (.20, .55, .75)); K.box("plain", (32.4, -24.2, CURB + .45), (.82, .47, .08), .2, WHITE); K.light((x, y, 2.4), WARM, 170, .3); lounger(32.3, -26.0, 1.57, (.95, .85, .6), CURB)
    bulbs((x - 2, y - 1.9, 2.8), (17.6, -28.6, 3.4), .5, (WARM, PINK, TEAL), 17, 90); bulbs((10.2, -27.5, 5.2), (28.6, -29.4, 4.8), .9, (WARM, AQUA), 19, 90); bulbs((10.4, -41, 5.2), (29.6, -40.8, 5.0), .9, (WARM, PINK), 19, 90)
    # the sign
    x, y = 8.2, -43.2; [K.box("metal", (x, y + s * 2.6, CURB), (.22, .22, 5.6), col=WHITE) for s in (-1, 1)]; K.box("plain", (x, y, 4.0), (.34, 6.8, 1.45), col=(.10, .12, .26), bottom=True)
    for s in (-1, 1): K.sign("seahorse", (x + s * .18, y - s * 3.3, 4.08), N * 6.6 * s, Z * 1.24, 1.5)
    K.box("plain", (x, y, 5.45), (.30, 2.2, 3.5), col=(.10, .08, .20)); [K.sign("horse", (x + s * .16, y - s * 1.0, 5.5), N * 2.0 * s, Z * 3.4, 1.7) for s in (-1, 1)]; K.light((x - 1.6, y, 5.0), AQUA, 330, .8); K.light((x + 1.6, y, 5.0), PINK, 260, .8)
    for x in (12.5, 17, 21.5, 26): K.quad("plain", (x, -47.9, CURB + .012), (.1, 0, 0), (0, 4.4, 0), col=WHITE, seg=4)
    K.box("metal", (33.9, -22.2, CURB), (.8, .7, 1.75), col=(.85, .25, .30)); K.quad("glow", (33.55, -22.58, .55), E * .68, Z * 1.2, (0, 0, 1, 1), (1.1, .5, .5)); K.light((33.6, -23.4, 1.5), CORAL, 60, .3)


def pool(x0, y0, x1, y1):
    """A hole with tiled sides; the water on top belongs to the game."""
    w, d = x1 - x0, y1 - y0; t = (.62, .90, .94); K.quad("concrete", (x0, y0, -1.0), (w, 0, 0), (0, d, 0), col=t, seg=1.3)
    for o, u in (((x0, y1, -1), E * w), ((x1, y0, -1), W * w), ((x0, y0, -1), N * d), ((x1, y1, -1), S_ * d)): o = a_(o, float); K.quad("concrete", o, u, Z * (1 + CURB), col=t, seg=1.3); K.quad("col", o, u, Z * 4); K.quad("col", o + u, -u, Z * 4)
    for (cx, cy, a, b) in ((x0 + w / 2, y0 - .15, w + .6, .3), (x0 + w / 2, y1 + .15, w + .6, .3), (x0 - .15, y0 + d / 2, .3, d), (x1 + .15, y0 + d / 2, .3, d)): K.box("concrete", (cx, cy, CURB - .02), (a, b, .07), col=WHITE)
    for x in (x0 + w * .25, x0 + w * .75): K.light((x, y0 + d / 2, -.35), (.25, .85, 1), 300, .7)


# ---- a lane, a park, the bay ----------------------------------------------------------------------------------
def art_walk():
    K.quad("sidewalk", (-33, 9, CURB), (6, 0, 0), (0, 47, 0), col=(1.12, .94, .98), seg=1.2)
    for i, y in enumerate(np.arange(12, 55, 4.2)): bulbs((-33, y, 5.4), (-27, y + 1.2, 5.2), .5, (WARM, PINK, AQUA) if i % 2 else (WARM,), 9, 70 if i % 2 else 0)
    painted("faces", (-32.95, 10.5, .8), N * 12.5, Z * 5.2, .8); K.light((-30.6, 14, 5.6), WARM, 170, .4); K.light((-30.6, 20, 5.6), WARM, 170, .4)
    for i, y in enumerate((42, 44.2, 46.4, 48.6)): painted(f"art{i}", (-32.95, y, 1.0), N * 1.3, Z * 1.95)
    for i, y in enumerate((11.5, 15.2, 19)): table(-28.4, y, [(.95, .5, .5), (.4, .8, .8), (.95, .8, .5)][i])
    for y in (25.4, 38.6, 41.2, 54.6): planter(-27.6 if y < 40 else -32.4, y, .9, (.9, .5, .5))
    board(-29.0, 23.3, 1.2, "poster0"); board(-31.6, 38.4, 1.9, "poster3"); rack(-31.6, 52.8, [(.95, .4, .5), (.3, .8, .8), (.95, .8, .3)], 1.57)
    for y in (24.4, 39.6): K.tube("metal", (-27.1, y, 2.9), (-26.9, y, 2.9), .3, n=14, col=VIOLET)


def park():
    x0, x1, y0, y1 = -51, -9, -56, -9; PLAN["park"].append((x0, y0, x1, y1)); K.quad("grass", (x0, y0, CURB), (x1 - x0, 0, 0), (0, y1 - y0, 0), seg=1.5, col=(1.15, 1.35, 1.0)); g = (1.15, 1.0, .96); pth = lambda x, y, w, d: K.quad("concrete", (x, y, CURB + .015), (w, 0, 0), (0, d, 0), col=g, seg=1.5)
    pth(-31.6, -56, 3.2, 47); pth(-51, -34.1, 42, 3.2); K.tube("concrete", (-30, -32.5, CURB), (-30, -32.5, CURB + .02), 7.2, n=36, col=g)
    for rr, z0, z1, c in ((3.1, CURB, .62, WHITE), (2.6, .4, .64, (.16, .50, .56)), (.6, .5, 1.5, WHITE), (1.2, 1.45, 1.62, WHITE)): K.tube("concrete" if c is WHITE else "plain", (-30, -32.5, z0), (-30, -32.5, z1), rr, n=28, col=c)
    for i in range(9): q = i * .698; K.line("glow", [(-30 + np.cos(q) * (1.1 + .55 * k), -32.5 + np.sin(q) * (1.1 + .55 * k), 1.6 - 1.0 * k * k) for k in np.linspace(0, 1, 4)], .03, 4, (.4, .85, .95))
    K.light((-30, -32.5, 2.6), AQUA, 150, .8)
    for x, y in ((-44, -20), (-17, -21), (-43, -46), (-15.5, -44)): banyan(x, y)
    for x, y in ((-49, -11), (-38, -12), (-24, -11.5), (-11, -12), (-10.6, -31), (-49.5, -30), (-11, -54), (-49, -54), (-22, -53), (-39, -53)): palm(x, y, r.uniform(7, 10))
    for x, y in ((-33.2, -15), (-26.8, -20), (-33.2, -26), (-40, -31.4), (-20, -31.4), (-20, -36), (-40, -36), (-33.2, -52)): globe(x, y, (1, .80, .56), 300)
    for x, y, q in ((-34.6, -20, 1.57), (-25.4, -15, -1.57), (-36, -30.6, 3.14), (-24, -30.6, 3.14), (-24, -36.4, 0), (-36, -36.4, 0)): bench(x, y, q)
    # a shell to play in
    cx, cy = -30., -51.; K.box("concrete", (cx, cy, CURB), (11, 5.6, .55), col=WHITE, seg=1.4); [K.box("concrete", (cx, cy + 3.0 + i * .35, CURB), (4, .4, .37 - i * .18), col=WHITE) for i in range(2)]
    for i in range(6):
        R_, y = 5.3 - i * .52, cy + 2.2 - i * .85; t = np.linspace(0, np.pi, 17); arc = lambda q, yy: np.stack([cx + np.cos(t) * q, np.full(17, yy), .7 + np.sin(t) * q * .92], 1); a, b = arc(R_, y), arc(R_ - .52, y - .85); v = np.concatenate([a, b]); f = [s for j in range(16) for s in ((j, j + 17, j + 18), (j, j + 18, j + 1))]
        K.add("plaster", v, v[:, :1] * [1, 1] / 2, f, a_([BLUSH, WHITE][i % 2])); [strip(a[j], a[j + 1], [PINK, AQUA][i % 2], .045) for j in range(16)] if i % 2 == 0 else None
    K.quad("plaster", (cx + 2.4, cy - 2.95, .7), W * 4.8, Z * 2.3, col=BLUSH); K.light((cx, cy + 1.2, 3.4), PINK, 260, .6); K.light((cx, cy - .6, 2.6), WARM, 150, .4)
    for x, y in ((-14, -13.5), (-17.4, -14.6), (-46, -13.6)):                                             # dominoes, and four opinions
        K.tube("concrete", (x, y, CURB), (x, y, CURB + .7), .16, n=10, col=WHITE); K.box("concrete", (x, y, CURB + .7), (1.0, 1.0, .08), col=WHITE, bottom=True); [K.box("plain", (x + r.uniform(-.35, .35), y + r.uniform(-.35, .35), CURB + .78), (.09, .045, .02), r.uniform(0, 3), WHITE) for _ in range(9)]
        for a, b in ((-.95, 0), (.95, 0), (0, -.95), (0, .95)): K.tube("concrete", (x + a, y + b, CURB), (x + a, y + b, CURB + .44), .19, .22, n=10, col=(.95, .75, .72))
    cart(-24.6, -11.6, 0)


def banyan(x, y):
    """Mostly roots."""
    for i in range(9): q = i * .698; R_ = r.uniform(.5, 1.1); K.tube("wood", (x + np.cos(q) * R_, y + np.sin(q) * R_, CURB - .05), (x + np.cos(q) * .25, y + np.sin(q) * .25, 3.6), r.uniform(.14, .26), .16, n=6, col=(.62, .54, .50), rows=3)
    for i in range(7):
        q = i * .9; e = a_([x + np.cos(q) * r.uniform(2.6, 3.8), y + np.sin(q) * r.uniform(2.6, 3.8), r.uniform(4.6, 5.8)]); K.tube("wood", (x, y, 3.3), e, .2, .07, n=6, col=(.62, .54, .50), rows=2)
        for k in range(2): p = a_([x, y, 3.3]) + (e - a_([x, y, 3.3])) * (.5 + k * .35); K.tube("wood", p, (p[0], p[1], CURB if k == 0 and i % 2 else r.uniform(1.8, 3)), .035, .03, n=4, col=(.6, .52, .48), cap=False)
        leaves(e + Z * .3, a_([1.9, 1.9, 1.1]), 13, 1.7, (.72, .86, .62))
    leaves((x, y, 6.2), a_([2.4, 2.4, 1.4]), 24, 1.9, (.78, .92, .66))


def boat(x, y, yaw, c, sail=False):
    q, s = np.cos(yaw), np.sin(yaw); P = lambda a, b, h: a_([x + a * q - b * s, y + a * s + b * q, h]); L = 5.2 if sail else 4.2
    rounded(x, y, -.7, 1, [(0, L * .72, L * .7, .55, .75), (.5, L * .95, L * .8, 1.2, .7), (1.05, L * 1.1, L * .82, 1.35, .62)], yaw, "plain", WHITE, 22); rounded(x, y, .36, 1, [(0, L * 1.1, L * .82, 1.36, .62), (.14, L * 1.12, L * .82, 1.38, .62)], yaw, "plain", c, 22); rounded(*P(-.4, 0, 0)[:2], .5, 1, [(0, L * .8, L * .4, 1.1, .5), (.01, L * .8, L * .4, 1.1, .5)], yaw, "wood", (.9, .72, .56), 18)
    if sail:
        K.tube("metal", P(.6, 0, .4), P(.6, 0, 9.4), .07, .04, n=7, col=WHITE); K.tube("metal", P(.6, 0, 1.6), P(-3.2, 0, 1.6), .05, n=6, col=WHITE); K.tube("plain", P(.4, 0, 1.75), P(-3.1, 0, 1.75), .15, n=8, col=c); [K.line("metal", [P(.6, 0, 9.3), P(*e)], .012, 3, WHITE) for e in ((L * 1.05, 0, .5), (-L * .8, 0, .5), (.4, 1.2, .5), (.4, -1.2, .5))]; K.box("plain", P(.9, 0, .5), (2.6, 1.6, .5), yaw, WHITE)
    else: K.box("plain", P(.2, 0, .5), (.9, 1.5, .55), yaw, WHITE); K.quad("windows", P(.66, -.75, 1.02), P(0, 1.5, 0) - P(0, 0, 0), P(-.35, 0, .5) - P(0, 0, 0), (.01, .76, .24, .99), np.full(3, .8)); [K.box("plain", P(a, b, .5), (.5, .55, .5), yaw, c) for a in (-.8, -1.8) for b in (-.45, .45)]; K.box("plain", P(-L * .84, 0, .3), (.5, .6, .8), yaw, (.12, .12, .16))


def marina():
    K.quad("wood", (-76, -74, CURB), (7, 0, 0), (0, 148, 0), col=(1.02, .90, .84), seg=1.5); K.quad("concrete", (-76, 74, -3), S_ * 148, Z * (3 + CURB), col=(.85, .8, .82), seg=4); K.box("concrete", (-75.8, 0, CURB), (.5, 148, .10), col=WHITE, seg=3); PLAN["water"].append((-200, -140, -76, 140))
    side = lambda p, q: (K.quad("col", p, a_(q) - p, Z * 3), K.quad("col", q, a_(p) - q, Z * 3)); e = lambda *v: a_(v, float)
    def dock(y, x1, w=2.6):
        K.quad("wood", (x1, y - w / 2, CURB), (-76 - x1, 0, 0), (0, w, 0), col=(.98, .86, .78), seg=1.4); K.quad("wood", (x1, y - w / 2, -.3), E * (-76 - x1), Z * .45, col=(.6, .5, .46), seg=3); K.quad("wood", (-76, y + w / 2, -.3), W * (-76 - x1), Z * .45, col=(.6, .5, .46), seg=3); K.quad("wood", (x1, y + w / 2, -.3), S_ * w, Z * .45, col=(.6, .5, .46), seg=3)
        for x in np.arange(x1 + .3, -76, 5.5): [K.tube("wood", (x, y + s * (w / 2 + .1), -2), (x, y + s * (w / 2 + .1), 1.15), .13, n=7, col=(.72, .60, .54)) for s in (-1, 1)]; K.box("glow", (x, y - w / 2 + .12, CURB + .02), (.16, .1, .1), col=a_(AQUA) * 1.2)
        side(e(-76, y - w / 2, -.2), e(x1, y - w / 2, -.2)); side(e(-76, y + w / 2, -.2), e(x1, y + w / 2, -.2)); side(e(x1, y - w / 2, -.2), e(x1, y + w / 2, -.2)); PLAN["roads"].append((x1, y - w / 2, -76, y + w / 2))
        for x in (-84, -97): K.light((x, y, 1.6), AQUA if x > -90 else WARM, 90, .4)
    ys = [-66, -50, -37.5, 37.5, 50, 66]
    for y in ys: dock(y, -103)
    cuts = [-74] + sorted([v for y in ys for v in (y - 1.3, y + 1.3)] + [-2.2, 2.2]) + [74]
    for a, b in zip(cuts[::2], cuts[1::2]):
        side(e(-75.9, a, -.2), e(-75.9, b, -.2))
        for y in np.arange(a + .6, b, 2.7): K.box("metal", (-75.6, y, CURB + .1), (.1, .1, .95), col=WHITE)
        for h in (.55, 1.08): K.tube("metal", (-75.6, a + .3, CURB + h), (-75.6, b - .3, CURB + h), .032, n=5, col=WHITE, cap=False)
    c = [CORAL, AQUA, GOLD, (.2, .3, .5), MINT, PINK]
    for i, y in enumerate(ys):
        for k, x in enumerate((-83, -94)): boat(x, y + 3.2 + .3 * k, 3.14, c[(i * 2 + k) % 6], (i + k) % 3 == 0); boat(x - 2, y - 3.4, 0, c[(i + k * 3 + 1) % 6], (i + k) % 3 == 1)
    for s in (-1, 1): K.box("metal", (-69.6, s * 4.6, CURB), (.4, .4, 4.6), col=WHITE)
    K.box("plain", (-69.6, 0, 4.4), (.4, 9.8, 1.9), col=(.08, .12, .24), bottom=True); K.sign("marina", (-69.38, -4.5, 4.5), N * 9, Z * 1.69, 1.1); K.sign("marina", (-69.82, 4.5, 4.5), S_ * 9, Z * 1.69, 1.1); K.light((-68, 0, 4.0), AQUA, 260, .6)
    for y in (-60, -44, -28, -13, 13, 28, 44, 60): globe(-73.8, y); bench(-74.4, y + 6, 1.57)


def yacht():
    """The Mirage: sixty metres of somebody else's money. Aft deck, saloon, galley, study, and a sun deck on top."""
    st = np.array([-29, -27, -20, -8, -1.4, 1.4, 6, 14, 20, 25, 29, 32.]); hw = np.array([5.3, 5.8, 6.1, 6.2, 6.2, 6.2, 6.2, 6.05, 5.4, 3.8, 1.8, .15]); lo = hw * np.array([.86, .88, .9, .92, .92, .92, .9, .82, .68, .5, .35, .2]); up_ = YZ + 1.0 + np.array([0, 0, 0, 0, 0, 0, .05, .2, .5, .8, 1.1, 1.3]); n_ = len(st) - 1; white, navy = (.88, .87, .90), (.10, .13, .26); PLAN["boat"] = [(YX - 6.2, -29, YX + 6.2, 26)]
    rows = lambda s: [np.stack([YX + s * lo, st, np.full(n_ + 1, -1.2)], 1), np.stack([YX + s * (lo * .3 + hw * .7), st, np.full(n_ + 1, -.1)], 1), np.stack([YX + s * (lo * .1 + hw * .9), st, np.full(n_ + 1, .55)], 1), np.stack([YX + s * hw, st, up_], 1)]
    for s in (-1, 1):
        q = rows(s)
        for k, c in enumerate((navy, white, white)):
            for i in range(n_): cut = lambda p: p if not (s > 0 and i == 4 and k == 2) else a_([p[0], p[1], min(p[2], YZ)]); pts = [q[k][i], q[k][i + 1], cut(q[k + 1][i + 1]), cut(q[k + 1][i])]; pts = pts if s > 0 else pts[::-1]; K.add("plain", pts, np.zeros((4, 2)), [(0, 1, 2), (0, 2, 3)], c)
        for i in range(n_):
            if s > 0 and i == 4: continue                                                                 # the gangway comes in here
            inn = [a_([YX + s * (hw[j] - .12), st[j], z]) for j, z in ((i, YZ), (i + 1, YZ), (i + 1, up_[i + 1]), (i, up_[i]))]; K.add("plain", inn[::-1] if s > 0 else inn, np.zeros((4, 2)), [(0, 1, 2), (0, 2, 3)], white); p, w = q[3][i], q[3][i + 1]; K.add("wood", [p + Z * .02, w + Z * .02, w - a_([s * .2, 0, -.02]), p - a_([s * .2, 0, -.02])][::1 if s < 0 else -1][::-1], np.zeros((4, 2)), [(0, 1, 2), (0, 2, 3)], (1.1, .8, .6)); K.quad("col", a_([YX + s * hw[i], st[i], 0]), a_([s * (hw[i + 1] - hw[i]), st[i + 1] - st[i], 0]), Z * 4.0)
        strip((YX + s * 5.75, -29, .5), (YX + s * 6.22, -8, .5), AQUA, .05); strip((YX + s * 6.22, -8, .5), (YX + s * 6.2, 8, .5), AQUA, .05)
        for y in np.arange(-24, 12, 4): K.tube("glow", (YX + s * 6.0, y, .1), (YX + s * 6.18, y, .1), .19, n=12, col=(1.0, .72, .42))
    K.quad("plain", (YX - 5.3, -29, -1.2), E * 10.6, Z * (YZ + 2.2), col=white); K.quad("col", (YX - 5.3, -28.9, 0), E * 10.6, Z * 4); K.quad("plain", (YX + 5.3, -28.85, YZ), W * 10.6, Z, col=white)
    for i in range(n_): K.add("wood", [(YX - hw[i] + .1, st[i], YZ), (YX + hw[i] - .1, st[i], YZ), (YX + hw[i + 1] - .1, st[i + 1], YZ), (YX - hw[i + 1] + .1, st[i + 1], YZ)], a_([[-hw[i], st[i]], [hw[i], st[i]], [hw[i + 1], st[i + 1]], [-hw[i + 1], st[i + 1]]]) / 2, [(0, 1, 2), (0, 2, 3)], (1.05, .90, .78)) if i not in (1, 2, 3, 4, 5) else K.quad("wood", (YX - min(hw[i], hw[i + 1]) - .0, st[i], YZ), (2 * min(hw[i], hw[i + 1]), 0, 0), (0, st[i + 1] - st[i], 0), col=(1.05, .90, .78), seg=1.2)
    # gangway: up from the red carpet
    K.quad("wood", (-84.0, -1.3, YZ + .01), (3.4, 0, -(YZ - CURB)), (0, 2.6, 0), col=(1.05, .9, .78), seg=1.2); K.quad("wood", (-80.6, -1.3, CURB - .06), (-3.4, 0, YZ - CURB), (0, 2.6, 0), col=(.5, .42, .4)); K.quad("wood", (-80.7, -2.2, CURB), (4.8, 0, 0), (0, 4.4, 0), col=(.98, .86, .78), seg=1.3); K.quad("plain", (-80.6, -1.0, CURB + .012), (11.4, 0, 0), (0, 2.0, 0), col=(.78, .30, .34), seg=1.0)
    for s in (-1, 1):
        for h in (.5, 1.0): K.tube("metal", (-84.0, s * 1.3, YZ + h), (-80.6, s * 1.3, CURB + h), .03, n=5, col=WHITE, cap=False)
        K.quad("col", (-84, s * 1.35, 0), (3.4, 0, 0), Z * 4); K.quad("col", (-80.6, s * 1.35, 0), (-3.4, 0, 0), Z * 4); K.quad("col", (-80.7, s * 2.2, -.2), (4.8, 0, 0), Z * 3); K.quad("col", (-80.7, min(s * 1.3, s * 2.2), -.2), (0, .9, 0), Z * 3)
        for i in range(4): x = -78 + i * 2.1; K.tube("metal", (x, s * 1.5, CURB), (x, s * 1.5, 1.1), .04, n=6, col=(.95, .78, .4)); K.line("plain", [(x + 2.1 * q, s * 1.5, 1.05 - .5 * q * (1 - q) * 2) for q in np.linspace(0, 1, 5)], .03, 5, (.62, .06, .14)) if i < 3 else None
    # the house on it: x is measured from the middle of the boat
    X = lambda x: YX + x; w4, y0, y1, H = 4.3, -11., 18., 3.1; wall = ("plaster", (.97, .95, .95)); inside = ("plaster", (.86, .80, .84)); rosew = (.62, .32, .26)
    part_(("y", X(w4), y0, y1), H, [(8.2, 9.4, 0, 2.2)], wall, inside); part_(("y", X(-w4), y1, y0), H, [], wall, inside); part_(("x", y0, X(-w4), X(w4)), H, [(X(-1.7), X(1.7), 0, 2.5)], wall, inside); part_(("x", y1, X(w4), X(-w4)), H, [], wall, inside)
    part_(("x", 5.0, X(-w4), X(w4)), H, [(X(-2.0), X(-.6), 0, 2.3), (X(2.2), X(3.4), 0, 2.2)], inside, inside); part_(("y", X(1.3), 5.0, y1), H, [(12.4, 13.6, 0, 2.2)], ("plaster", (.88, .90, .92)), ("plaster", (.40, .30, .42)))
    K.quad("wood", (X(-w4), 5, YZ + .012), (5.6, 0, 0), (0, 13, 0), col=(.75, .45, .36), seg=1.2); K.quad("plain", (X(1.3), 5, YZ + .012), (3, 0, 0), (0, 13, 0), col=(.60, .66, .70), seg=1.2); K.quad("plain", (X(-w4), y0, YZ + .012), (8.6, 0, 0), (0, 16, 0), col=(.62, .44, .56), seg=.9); K.quad("plaster", (X(-w4), y1, YZ + H - .02), (8.6, 0, 0), (0, -29, 0), col=(.95, .90, .90), seg=1.2)
    for s, o, hu in ((1, (X(w4), y0, 0), N), (-1, (X(-w4), y1, 0), S_)):                                 # long dark windows
        n = np.cross(hu, Z)
        for a, b in ((1.0, 15), (22.5 if s > 0 else 14.6, 28)) if s > 0 else ((1.0, 11.5), (14, 28)):
            K.quad("plain", a_(o, float) + hu * a + n * .14 + Z * (YZ + .95), hu * (b - a), Z * 1.35, col=(.05, .06, .11)); k = int((b - a) / 2.6)
            for i in range(k): j = int(r.integers(0, 12)); e = .004; K.quad("windows", a_(o, float) + hu * (a + (i + .12) * (b - a) / k) + n * .15 + Z * (YZ + 1.05), hu * (b - a) / k * .76, Z * 1.15, (j % 4 * .25 + e, j // 4 * .25 + e, j % 4 * .25 + .25 - e, j // 4 * .25 + .25 - e), np.full(3, .95))
    # saloon
    K.box("wood", (X(-3.3), -3.5, YZ), (.7, 5.0, 1.05), col=rosew); K.box("plain", (X(-3.3), -3.5, YZ + 1.05), (.85, 5.2, .07), col=(.95, .9, .92), bottom=True); strip((X(-2.93), -6, YZ + .95), (X(-2.93), -1, YZ + .95), PINK, .03); K.box("plain", (X(-4.12), -3.5, YZ + 1.3), (.2, 4.6, 1.3), col=(.90, .45, .62), bottom=True)
    for i in range(18): K.tube("plain", (X(-4.0), -5.6 + (i % 9) * .52, YZ + (1.35 if i < 9 else 1.95)), (X(-4.0), -5.6 + (i % 9) * .52, YZ + (1.7 if i < 9 else 2.3)), .06, .03, n=6, col=[AQUA, GOLD, CORAL, MINT][i % 4])
    for y in (-7.5, 1.6): sofa(X(3.4), y, 1.57, (.94, .90, .90)); K.tube("plain", (X(1.9), y, YZ), (X(1.9), y, YZ + .42), .45, n=18, col=(.95, .85, .5)); potted(X(3.8), y - 2.0, YZ, .8)
    for x in (-1.6, 1.6): K.tube("glow", (X(x), -3, YZ + H - .5), (X(x), -3, YZ + H - .08), .34, .30, n=16, col=(1.3, 1.0, .7)); K.light((X(x), -3, YZ + 2.3), (1, .84, .68), 95, .4)
    K.light((X(-1.5), -8.8, YZ + 2.3), (1, .62, .74), 70, .4); K.light((X(0), 2.4, YZ + 2.3), (1, .84, .68), 80, .4)
    for y, i in ((-5.6, 0), (-2.8, 1), (-.4, 3)): K.box("wood", (X(4.17), y, YZ + .95), (.10, 1.5, 1.5), col=GOLD, bottom=True); painted(f"art{i}", (X(4.11), y + .65, YZ + 1.05), S_ * 1.3, Z * 1.3)
    # study: a desk, a wall of masks, a glass stand with nothing holding it
    K.box("wood", (X(-1.5), 14.6, YZ), (2.6, 1.1, .76), col=rosew); K.box("plain", (X(-1.5), 14.6, YZ + .76), (2.8, 1.3, .05), col=(.10, .09, .13), bottom=True); K.box("wood", (X(-1.5), 16.0, YZ), (.8, .7, 1.3), col=(.92, .9, .9)); K.quad("plain", (X(-3.9), 11, YZ + .02), (4.8, 0, 0), (0, 5.8, 0), col=(.80, .78, .84), seg=1)
    for i in range(9):                                                                                   # nine white faces that belong to nobody
        y, z = 7.2 + (i % 3) * 1.25, YZ + 1.0 + (i // 3) * .62; K.tube("plain", (X(-4.18), y, z), (X(-4.14), y, z), .30, n=14, col=(.16, .12, .20)); mask(X(-4.10), y, z - .20)
    K.light((X(-2.6), 8.5, YZ + 2.4), (.90, .92, 1), 60, .3); K.light((X(-1.4), 13.6, YZ + 2.4), (1, .84, .66), 80, .3); K.tube("plain", (X(-1.6), 9.6, YZ), (X(-1.6), 9.6, YZ + .95), .34, .30, n=18, col=(.95, .94, .97)); K.light((X(-1.6), 9.6, YZ + 2.7), (.85, .92, 1), 60, .2)
    # galley
    K.box("plain", (X(3.9), 14.2, YZ), (.7, 6.6, .92), col=(.70, .74, .80)); K.box("metal", (X(3.9), 14.2, YZ + .92), (.75, 6.7, .05), col=(1, 1, 1), bottom=True); K.box("metal", (X(2.3), 17.4, YZ), (1.4, .8, 2.0), col=(.80, .82, .88)); K.light((X(2.6), 9, YZ + 2.5), (.85, .95, 1), 60, .3); K.light((X(2.6), 14.5, YZ + 2.5), (.85, .95, 1), 60, .3)
    for i in range(7): K.tube("metal", (X(3.85), 11.6 + i * .8, YZ + .97), (X(3.85), 11.6 + i * .8, YZ + 1.12), .16, .19, n=10, col=(.85, .85, .9))
    # aft deck
    K.tube("plain", (X(0), -23.2, YZ), (X(0), -23.2, YZ + .62), 1.9, n=28, col=WHITE); K.tube("glow", (X(0), -23.2, YZ + .5), (X(0), -23.2, YZ + .64), 1.62, n=28, col=(.22, .80, .92)); K.light((X(0), -23.2, YZ + 1.4), AQUA, 200, .8)
    for s in (-1, 1): sofa(X(s * 4.4), -23.4, s * 1.57, (.95, .93, .94)); sofa(X(s * 4.4), -18.8, s * 1.57, (.95, .93, .94)); K.tube("plain", (X(s * 3.1), -21, YZ), (X(s * 3.1), -21, YZ + .45), .4, n=16, col=(.95, .8, .45)); potted(X(s * 4.9), -27.4, YZ, .9)
    for s in (-1, 1):                                                                                    # stairs either side of the saloon doors
        for i in range(12): K.box("wood", (X(s * 3.3), -16.4 + i * .45, YZ + i * .265), (1.5, .47, .265), col=(1.05, .9, .78), seg=2)
        K.quad("col", (X(s * 3.3 - .75), -16.6, YZ + .02), (1.5, 0, 0), (0, 5.55, H + .02), seg=9)
        for q in (-.78, .78): K.tube("metal", (X(s * 3.3 + q), -16.4, YZ + 1.0), (X(s * 3.3 + q), -11.2, YZ + H + 1.0), .03, n=5, col=WHITE, cap=False); [K.tube("metal", (X(s * 3.3 + q), -16.4 + i * 1.3, YZ + i * .77), (X(s * 3.3 + q), -16.4 + i * 1.3, YZ + i * .77 + 1.0), .02, n=5, col=WHITE) for i in range(5)]
        K.quad("plain", (X(s * 3.3 - .75 * s), -16.4, YZ), (0, 5.3, 0), (0, 0, .02), col=WHITE)
    # sun deck
    t = YZ + H; K.box("plain", (YX, 3.5, t), (9.6, 29.6, .16), col=white, bottom=True, seg=1.6, top=False); K.quad("wood", (X(-4.8), -11.3, t + .16), (9.6, 0, 0), (0, 29.6, 0), col=(1.05, .9, .78), seg=1.3); rim = [((X(-2.4), -11.2), (X(2.4), -11.2)), ((X(4.75), -11.2), (X(4.75), 18.2)), ((X(4.75), 18.2), (X(-4.75), 18.2)), ((X(-4.75), 18.2), (X(-4.75), -11.2))]
    for p, q in rim:
        p, q = a_([*p, t + .16]), a_([*q, t + .16]); L = np.linalg.norm(q - p); K.quad("col", p, q - p, Z * 3); K.quad("col", q, p - q, Z * 3); [K.tube("metal", p + (q - p) * i / int(L / 1.8), p + (q - p) * i / int(L / 1.8) + Z, .025, n=5, col=WHITE) for i in range(int(L / 1.8) + 1)]; [K.tube("metal", p + Z * h, q + Z * h, .025, n=5, col=WHITE, cap=False) for h in (.5, 1.0)]; strip(p - Z * .08, q - Z * .08, PINK, .05)
    b = t + .16; K.box("plain", (YX, 12.6, b), (6.4, 8.6, 2.5), col=white, seg=1.6); K.box("plain", (YX, 12.4, b + 2.5), (7.4, 10, .2), col=white, bottom=True, seg=2); K.quad("windows", (X(-2.9), 8.27, b + 1.1), E * 5.8, Z * 1.0, (.01, .51, .49, .74), np.full(3, .9)); [K.quad("plain", (X(s * 3.22), 8.6 if s > 0 else 16.6, b + 1.0), N * 8 * s, Z * 1.0, col=(.06, .07, .12)) for s in (-1, 1)]
    for s in (-1, 1): K.tube("plain", (X(s * 2.6), 10, b + 2.6), (X(s * 1.7), 11.4, b + 5.4), .24, .18, n=8, col=white)
    K.box("plain", (YX, 11.4, b + 5.3), (4.2, 1.1, .3), col=white, bottom=True); K.tube("plain", (X(-.9), 11.4, b + 5.6), (X(-.9), 11.4, b + 6.4), .5, .3, n=14, col=white); K.box("plain", (X(1.0), 11.4, b + 5.7), (1.8, .2, .18), .3, white, bottom=True); K.box("glow", (YX, 11.4, b + 7.0), (.16, .16, .22), col=(1.6, .3, .3)); K.tube("metal", (YX, 11.4, b + 5.6), (YX, 11.4, b + 7.0), .04, n=5, col=white)
    sofa(X(-3.6), -5, -1.57, (.95, .78, .80)); sofa(X(3.6), -5, 1.57, (.95, .78, .80)); sofa(X(-3.6), 2, -1.57, (.95, .78, .80)); sofa(X(3.6), 2, 1.57, (.95, .78, .80))
    for i in range(16): K.quad("glow", (X(-2 + (i % 4)), -4 + (i // 4), b + .012), (.94, 0, 0), (0, .94, 0), (0, 0, 1, 1), a_([PINK, AQUA, VIOLET, GOLD][(i + i // 4) % 4]) * .8)      # somebody asked for a dance floor
    K.box("plain", (YX, 6.45, b), (2.1, .66, 1.02), col=(.16, .14, .24)); K.box("plain", (YX, 6.45, b + 1.02), (2.2, .74, .05), col=(.9, .86, .9)); [K.tube("plain", (X(q), 6.5, b + 1.07), (X(q), 6.5, b + 1.10), .23, n=20, col=(.08, .08, .11)) for q in (-.62, .62)]      # the music
    for i in range(7): K.box("glow", (X(-.84 + i * .28), 6.10, b + .14), (.17, .02, [.34, .58, .46, .72, .50, .62, .30][i]), col=a_([PINK, AQUA, VIOLET][i % 3]) * 1.2)
    for q in (-2.25, 2.25): K.box("plain", (X(q), 6.7, b), (.86, .72, 1.75), col=(.12, .11, .16)); [K.tube("plain", (X(q), 6.35, b + h), (X(q), 6.31, b + h), r, n=18, col=(.30, .28, .36)) for h, r in ((.5, .30), (1.25, .24))]
    K.light((YX, -2, b + 2.8), (1, .62, .72), 130, .8); K.light((YX, 5.5, b + 2.4), AQUA, 120, .6)
    for s in (-1, 1): bulbs((X(s * 2.6), 10.4, b + 4.4), (X(s * 5.0), -28.5, YZ + 3.2), 1.2, (WARM, PINK, AQUA), 31, 120); K.tube("metal", (X(s * 5.0), -28.5, YZ), (X(s * 5.0), -28.5, YZ + 3.3), .04, n=6, col=WHITE)
    lounger(X(-2), 22.5, 1.57, WHITE, YZ); lounger(X(1.2), 22.5, 1.57, WHITE, YZ); K.light((YX, 22, YZ + 2.2), WARM, 120, .4)
    # her name across the stern, in light
    g = dict(M=[[(0, 0), (0, 1), (.4, .4), (.8, 1), (.8, 0)]], I=[[(.2, 0), (.2, 1)]], R=[[(0, 0), (0, 1), (.6, .95), (.6, .55), (0, .5), (.65, 0)]], A=[[(0, 0), (.4, 1), (.8, 0)], [(.16, .36), (.64, .36)]], G=[[(.7, .85), (.35, 1), (0, .7), (0, .25), (.35, 0), (.7, .2), (.7, .48), (.4, .48)]], E=[[(.6, 1), (0, 1), (0, 0), (.6, 0)], [(0, .5), (.5, .5)]]); x = -2.9
    for c in "MIRAGE":
        for l in g[c]: K.line("glow", [(X(x + u * .9), -29.06, .35 + v * .9) for u, v in l], .035, 5, a_(PINK) * 1.5)
        x += .75 if c == "I" else 1.08
    K.light((YX, -30.4, .9), PINK, 170, .5)


def part_(where, h, holes, m1, m2):
    """town.part, on the boat, whichever way round the wall is given."""
    from town import part
    ax, at, a, b = where
    if a > b: a, b = b, a; m1, m2 = m2, m1
    part(ax, at, a, b, h, holes, .2, m1 if ax == "x" else m1, m2, YZ)


def mask(x, y, z):
    v, f = [], []; n, m = 7, 6
    for i in range(n):
        for j in range(m): a, b = (i / (n - 1) - .5) * 2.6, (j / (m - 1) - .5) * 2.8; v.append((x + .10 * np.cos(a) * np.cos(b) - .02 + (.035 if i == 3 and j in (2, 3) else 0), y + .125 * np.sin(a) * (1 - .12 * (b < 0) * -b), z + .20 + .18 * np.sin(b)))
    for i in range(n - 1):
        for j in range(m - 1): q = i * m + j; f += [(q, q + m, q + m + 1), (q, q + m + 1, q + 1)]
    K.add("plain", v, np.zeros((len(v), 2)), f, (.95, .94, .96))
    for s in (-1, 1): K.quad("plain", (x + .092, y + s * .05 - .026, z + .235), N * .052, Z * .022, col=(.05, .04, .08))


def sofa(x, y, yaw, c):
    q, s = np.cos(yaw), np.sin(yaw); z = YZ if abs(y) > 11 or abs(x - YX) < 4.2 and y > -9 and False else YZ
    if (x, y) and abs(y - (-5)) < .1 or abs(y - 2) < .1: z = YZ + 3.1 + .16
    P = lambda a, b: (x + a * q - b * s, y + a * s + b * q, z); K.box("plain", P(0, 0), (2.4, .85, .30), yaw, a_(c) * .8); K.box("plain", (*P(0, -.05)[:2], z + .30), (2.3, .75, .16), yaw, c); K.box("plain", (*P(0, .36)[:2], z + .30), (2.4, .2, .55), yaw, c)
    for a in (-1.1, 1.1): K.box("plain", (*P(a, 0)[:2], z + .28), (.2, .85, .34), yaw, c)
    for a, k in ((-.6, PINK), (.55, AQUA)): K.box("plain", (*P(a, .16)[:2], z + .46), (.42, .16, .36), yaw + .2 * a, a_(k) * .55 + .4)


# ---- back yards, and what is far away -------------------------------------------------------------------------
def yards():
    K.quad("asphalt", (21, 21, CURB), (14, 0, 0), (0, 23, 0), tile=5, col=(1.5, 1.4, 1.45), seg=1.4); K.quad("asphalt", (35, 24, CURB), (14, 0, 0), (0, 3, 0), tile=5, col=(1.5, 1.4, 1.45), seg=1.4); K.quad("asphalt", (35, -27, CURB), (14, 0, 0), (0, 3, 0), tile=5, col=(1.5, 1.4, 1.45), seg=1.4)
    for x, y, n, c in ((21.05, 30, (1, 0), WARM), (34.95, 33, (-1, 0), PINK), (28, 43.95, (0, -1), AQUA), (42, 26.95, (0, -1), CORAL), (42, -24.05, (0, -1), PINK), (28, 21.05, (0, 1), WARM)): wall_lamp(x, y, n, a_(c) * .5 + .5, 100)
    dumpster(23, 25, 1.57, (.18, .42, .40)); dumpster(23, 41, 1.57, (.55, .25, .30)); dumpster(38, 26.2, 0, (.2, .3, .5)); dumpster(46, -26.2, 0, (.18, .42, .40))
    for i, (x, y) in enumerate(((33.6, 23), (34.2, 24.1), (33.8, 23.4), (30, 42.6), (31, 42.8))): K.box("wood", (x, y, CURB + (.8 if i == 2 else 0)), (.85, .85, .8), .15 * i, (.95, .78, .62))
    for i in range(4): K.quad("plain", (24 + i * 3, 29, CURB + .012), (.1, 0, 0), (0, 4.8, 0), col=WHITE, seg=4)
    bulbs((21, 36, 5.0), (35, 34, 5.0), .8, (WARM, PINK), 15, 60)
    for i, (y, c) in enumerate(((12.5, 0), (16, 1), (20, 2), (29.5, 1), (33.5, 2), (38, 0), (43.5, 0), (48, 1), (52.5, 2), (-12, 1), (-29.5, 0), (-34, 2), (-38.5, 1), (-45, 2), (-50, 0))): table(51.0, y, [(.95, .55, .6), (.4, .8, .85), (.95, .82, .5)][c]); umbrella(51.0, y, [PINK, AQUA, GOLD][c], CURB) if i % 2 == 0 else None
    # the Flamingo's front step, where the keys change hands
    K.quad("plain", (49.0, -18.2, CURB + .014), (6, 0, 0), (0, 3.4, 0), col=(.82, .56, .62), seg=.9); K.box("wood", (52.6, -13.6, CURB), (.9, .55, 1.15), col=(.95, .62, .66)); K.box("plain", (52.6, -13.6, CURB + 1.15), (1.05, .7, .06), col=WHITE, bottom=True); K.box("plain", (52.6, -13.35, CURB + 1.2), (.9, .08, .7), col=(.3, .1, .2)); [K.box("metal", (52.25 + (i % 5) * .17, -13.4, CURB + 1.32 + (i // 5) * .26), (.05, .03, .13), col=(1, .85, .4)) for i in range(10)]; umbrella(52.6, -13.6, PINK, CURB + .3); K.light((52.0, -17.5, 3.6), (1, .74, .70), 170, .6)
    for s in (-1, 1): potted(50.2, -16.5 + s * 2.6, CURB, 1.3); K.tube("metal", (54.4, -16.5 + s * 2.2, CURB), (54.4, -16.5 + s * 2.2, 1.1), .045, n=7, col=(1, .84, .5))


def far():
    def tower(x, y, w, l, h, k):
        o = r.random(2); T = 230; k = a_(k)
        for f, (p, u, wd, t) in enumerate((((x, y, -1), E, w, (.95, .62, .72)), ((x + w, y, -1), N, l, (.55, .52, .82)), ((x + w, y + l, -1), W, w, (.80, .55, .78)), ((x, y + l, -1), S_, l, (1.9, .95, .62)))): K.quad("towers", p, u * wd, Z * h, (o[0] + f * .13, o[1] - h / T * 2, o[0] + f * .13 + wd / T, o[1]), k * t)
        K.quad("towers", (x, y, h - 1), (w, 0, 0), (0, l, 0), (0, 0, .001, .001), k * .7)
        if h > 60: K.box("glow", (x + w / 2, y + l / 2, h), (1.0, 1.0, 1.4), col=(1.4, .25, .3)); [K.quad("glow", (x + w * .5 - .3, y - .06, h * .2), E * .6, Z * h * .75, (0, 0, 1, 1), a_([PINK, AQUA, GOLD, VIOLET][int(r.integers(0, 4))]) * .9)] if r.random() < .4 else None
    dusk = lambda: a_([1.5, 1.15, 1.4]) * r.uniform(1.0, 1.5)
    for i in range(95): d = r.uniform(0, 1); y = r.normal(0, 105); tower(-300 - d * 130, y, r.uniform(14, 26), r.uniform(14, 26), r.uniform(26, 60) + max(0, 105 - abs(y) * .7) * r.uniform(.3, 1), dusk())             # downtown, over the bay
    for s in (-1, 1):
        for i in range(34): x, y = r.uniform(-66, 74), s * r.uniform(112, 300); tower(x, y if s > 0 else y - 20, r.uniform(13, 22), r.uniform(13, 22), r.uniform(16, 40) + (r.uniform(10, 60) if x > 20 else 0), dusk())
        K.quad("grass", (-76, 88 if s > 0 else -330, -.2), (158, 0, 0), (0, 242, 0), col=(.5, .5, .55), seg=60); K.quad("sand", (82, 90 if s > 0 else -330, .05), (28, 0, 0), (0, 240, 0), col=(.95, .85, .8), seg=30); K.quad("sand", (110, 90 if s > 0 else -330, .05), (14, 0, -1.4), (0, 240, 0), col=(.7, .6, .6), seg=30)
    for x in np.arange(-80, -300, -11): K.box("concrete", (x, 150, -2), (1.2, 5, 9 + 5 * np.sin((x + 80) / -220 * np.pi)), col=(.9, .8, .85), seg=9)          # the causeway
    for x in np.arange(-80, -300, -11): z = 7 + 5 * np.sin((x + 80) / -220 * np.pi); z2 = 7 + 5 * np.sin((x + 69) / -220 * np.pi); K.quad("concrete", (x, 146, z), (11, 0, z2 - z), Z * 1.2, col=(1, .9, .95), seg=9); K.box("glow", (x, 146.5, z + 5), (.7, .7, .4), col=a_(GOLD) * 1.3); K.box("metal", (x, 146.5, z + 1), (.2, .2, 4), col=WHITE, seg=5)
    # a cruise ship, leaving
    x, y = 470., 150.; K.box("plain", (x, y, -1), (16, 110, 11), .5, (.30, .20, .36), seg=40)
    for k in range(5): K.box("plain", (x, y, 10 + k * 3.2), (14 - k, 92 - k * 9, 3.2), .5, (.62, .46, .60), seg=40); [K.box("glow", (x + np.sin(.5) * 0 - np.cos(.5) * (7.2 - k * .5) - np.sin(.5) * q, y - np.sin(.5) * (7.2 - k * .5) + np.cos(.5) * q, 11 + k * 3.2), (.3, 1.7, 1.2), .5, a_(GOLD) * .9) for q in np.arange(-40 + k * 4, 41 - k * 4, 3.4)]
    K.box("plain", (x, y, 26), (5, 9, 8), .5, (.55, .16, .24), seg=20)


if __name__ == "__main__":
    PLAN.update(sand=[], pool=[], boat=[]); streets(); shops(); beach(); motel(); art_walk(); park(); marina(); yacht(); yards(); far()
    write(sys.argv[1], sys.argv[2], mood=[.36, .36, .80, 1.0, .50, .56, 1.75, 3.2, 1, .47, .24, -.93, -.22, .17], far=(0, 0, 152), zones=dict(yacht=(-97, -83.5, -31, 33, -9, 99)), grid=(-110, -92, 34, 36, 7, 6))
