"""The things people leave around: fire escapes, bikes, café tables, a food cart, strings of bulbs, the mural, and what makes the garage and the auction hall lived in."""
from block import *
from block import K, S_, r
from textures import ART

IRON, GILT = (.24, .22, .30), (.90, .70, .34)


def painted(name, o, u, v, seg=.7):
    x, y, w, h = ART[name]; e = 1.5
    K.quad("art", o, u, v, ((x + e) / 2048, (y + e) / 1024, (x + w - e) / 2048, (y + h - e) / 1024), seg=seg)


def bar(a, b, t=.022, col=IRON, n=3):
    K.tube("metal", a, b, t, n=n, col=col, cap=False)


def escape(o, hu, floors, z0=GF):
    """Iron balconies and ladders zigzagging down a front. o = left end at the wall, hu = along it."""
    o, hu = np.array(o, float), np.array(hu, float); n = np.cross(hu, Z); L, D = 4.2, 1.05
    for k in range(floors):
        b = o + Z * (z0 + k * FH + .10); K.box("metal", b + hu * L / 2 + n * (D / 2 + .03) - Z * .07, (L, D, .07), np.arctan2(hu[1], hu[0]), IRON, bottom=True, seg=2)
        for h in (.5, 1.0): bar(b + n * D + Z * h, b + n * D + hu * L + Z * h); bar(b + Z * h, b + n * D + Z * h); bar(b + hu * L + Z * h, b + hu * L + n * D + Z * h)
        for i in range(9): p = b + n * D + hu * L * i / 8; bar(p, p + Z * 1.0, .015)
        for t in (.15, L - .15): bar(b + hu * t - Z * .9, b + hu * t + n * (D - .1) - Z * .05, .03)
        if k < floors - 1:                                         # up to the next one, the other way each time
            a, c = (.5, L - .7) if k % 2 == 0 else (L - .5, .7); q, w = b + hu * a + n * .55, b + hu * c + n * .55 + Z * FH
            for s in (-.24, .24): bar(q + n * s, w + n * s, .03)
            for i in range(1, 9): m = q + (w - q) * i / 9; K.quad("metal", m - n * .24 - hu * .11, hu * .22, n * .48, col=(.34, .32, .40), seg=2); K.quad("metal", m + n * .24 - hu * .11 - Z * .02, hu * .22, -n * .48, col=(.2, .2, .26), seg=2)
    b = o + hu * (L - .5) + n * .8 + Z * z0
    for s in (-.2, .2): bar(b + hu * s, b + hu * s - Z * 1.7, .025)
    for i in range(5): bar(b - hu * .2 - Z * (.2 + i * .32), b + hu * .2 - Z * (.2 + i * .32), .018)


def bulbs(a, b, sag=.9, cols=(WARM,), n=13, power=150):
    a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 1, n); p = a + (b - a) * t[:, None] - Z * (sag * 4 * t * (1 - t))[:, None]; K.line("plain", p, .012, 3, (.06, .05, .08))
    for i in range(n - 1): m = (p[i] + p[i + 1]) / 2; K.tube("glow", m - Z * .19, m - Z * .03, .05, .035, n=5, col=np.array(cols[i % len(cols)]) * 1.5)
    if power: K.light(p[n // 2] - Z * .5, np.mean(cols, 0), power, .8)


def leaves(c, spread, count, size, green=(1, 1, 1)):
    for _ in range(count):
        d = r.normal(size=3); d[2] = abs(d[2]) * .8 + .1; d /= np.linalg.norm(d); p = np.asarray(c, float) + d * spread * r.uniform(.5, 1); u = np.cross(d, r.normal(size=3)); u /= np.linalg.norm(u); v = np.cross(d, u); s = size * r.uniform(.8, 1.25); u0, v0 = r.random(2) * .5
        K.quad("leaves", p - u * s / 2 - v * s / 2, u * s, v * s, (u0, v0, u0 + .5, v0 + .5), np.asarray(green) * (.8 + .35 * d[2]), seg=2)


def planter(x, y, w=.9, col=(.46, .28, .22)):
    K.box("concrete", (x, y, CURB), (w, .46, .5), col=col, seg=2); K.quad("plain", (x - w / 2 + .05, y - .18, CURB + .505), (w - .1, 0, 0), (0, .36, 0), col=(.12, .08, .07)); leaves((x, y, CURB + .55), np.array([w * .42, .22, .42]), 11, .5)


def potted(x, y, z, big=1.0):
    K.tube("concrete", (x, y, z), (x, y, z + .5 * big), .20 * big, .28 * big, n=12, col=(.30, .40, .42)); K.tube("wood", (x, y, z + .5 * big), (x, y, z + 1.0 * big), .03, n=5, col=(.4, .32, .28), cap=False); leaves((x, y, z + 1.0 * big), np.array([.5, .5, .75]) * big, 14, .62 * big, (.8, 1, .85))


def bike(x, y, yaw, col):
    c, s = np.cos(yaw), np.sin(yaw); P = lambda a, h, b=0.: np.array([x + a * c - b * s, y + a * s + b * c, CURB + h])
    for a in (-.52, .52): K.line("plain", [P(a + .33 * np.cos(q), .34 + .33 * np.sin(q)) for q in np.linspace(0, 6.283, 15)], .024, 4, (.07, .07, .09)); [K.line("metal", [P(a - .3 * np.cos(q), .34 - .3 * np.sin(q)), P(a + .3 * np.cos(q), .34 + .3 * np.sin(q))], .005, 3, (.7, .7, .75)) for q in (.3, 1.35, 2.4)]
    for a, b in (((-.52, .34), (-.10, .30)), ((-.10, .30), (.36, .78)), ((-.20, .80), (.36, .78)), ((-.10, .30), (-.22, .92)), ((-.52, .34), (-.20, .80)), ((.52, .34), (.34, .98))): K.tube("metal", P(*a), P(*b), .02, n=5, col=col, cap=False)
    K.tube("metal", P(.34, .98, -.26), P(.34, .98, .26), .016, n=5, col=(.7, .7, .74)); K.box("plain", P(-.23, .92), (.26, .13, .05), yaw, (.10, .08, .08), bottom=True)


def rack(x, y, colours, yaw=1.2):
    for i, c in enumerate(colours): bike(x + i * .75, y, yaw + r.uniform(-.08, .08), c); K.line("metal", [np.array([x + i * .75 + .3, y - .3, CURB]), np.array([x + i * .75 + .3, y - .3, CURB + .8]), np.array([x + i * .75 + .3, y + .3, CURB + .8]), np.array([x + i * .75 + .3, y + .3, CURB])], .025, 5, (.62, .64, .70))


def table(x, y, cloth=(.72, .18, .18)):
    K.tube("metal", (x, y, CURB), (x, y, CURB + .72), .03, n=6, col=IRON); K.tube("metal", (x, y, CURB), (x, y, CURB + .03), .24, n=12, col=IRON); K.tube("plain", (x, y, CURB + .72), (x, y, CURB + .75), .36, n=16, col=cloth); K.tube("glow", (x + .05, y, CURB + .75), (x + .05, y, CURB + .85), .035, n=6, col=(1.2, .7, .3)); K.tube("plain", (x - .13, y + .1, CURB + .75), (x - .13, y + .1, CURB + .84), .035, .045, n=7, col=(.92, .9, .86))
    for s in (-1, 1):
        q = x + s * .68; K.box("wood", (q, y, CURB + .44), (.40, .40, .04), col=(.62, .42, .32), bottom=True, seg=2); K.box("wood", (q + s * .18, y, CURB + .62), (.04, .40, .28), col=(.62, .42, .32), bottom=True, seg=2)
        for a in (-.17, .17):
            for b in (-.17, .17): bar((q + a, y + b, CURB), (q + a, y + b, CURB + .44), .016)
        for b in (-.17, .17): bar((q + s * .18, y + b, CURB + .44), (q + s * .18, y + b, CURB + .9), .016)


def board(x, y, yaw, poster):
    """The sandwich board outside a shop."""
    c, s = np.cos(yaw), np.sin(yaw); u, n = np.array([c, s, 0]), np.array([s, -c, 0])
    for k in (1, -1):
        o = np.array([x, y, CURB]) + n * k * .26 - u * k * .30; K.quad("wood", o - n * k * .012 + u * k * -.04, u * k * .68, Z * 1.0 - n * k * .24, col=(.40, .26, .22), seg=2); K.sign(poster, o + Z * .10 - n * k * .012, u * k * .60, Z * .84 - n * k * .20, .42)


def cart(x, y, yaw):
    """Fried things, at any hour."""
    c, s = np.cos(yaw), np.sin(yaw); P = lambda a, b, h: np.array([x + a * c - b * s, y + a * s + b * c, CURB + h]); u, n = P(1, 0, 0) - P(0, 0, 0), P(0, -1, 0) - P(0, 0, 0)
    K.box("metal", P(0, 0, .35), (1.9, .85, .75), yaw, (.72, .20, .16), bottom=True); K.box("metal", P(0, 0, 1.10), (2.0, .95, .05), yaw, (.86, .86, .9), bottom=True); K.sign("fish", P(-.85, -.43, .52), u * 1.7, Z * .48, .9)
    for a in (-.6, .6): [K.tube("plain", P(a, b, .30) - n * .03, P(a, b, .30) + n * .03, .30, n=14, col=(.07, .07, .09)) for b in (-.40, .40)]; K.tube("metal", P(a, -.44, .30), P(a, -.46, .30), .12, n=10, col=(.8, .8, .84))
    K.box("metal", P(-.45, .1, 1.15), (.8, .5, .28), yaw, (.80, .80, .84)); K.box("glow", P(-.45, -.155, 1.20), (.72, .02, .18), yaw, (1.2, .62, .2), bottom=True)
    for i in range(5): K.tube("plain", P(.15 + i * .15, .1, 1.15), P(.15 + i * .15, .1, 1.38), .04, .03, n=6, col=[(.85, .2, .15), (.95, .75, .2), (.3, .6, .3)][i % 3])
    K.tube("metal", P(.0, .25, 1.15), P(0, .25, 2.55), .025, n=6, col=(.8, .8, .84)); k = 12
    for i in range(k):
        a, b = i / k * 6.283, (i + 1) / k * 6.283; q = lambda t: P(np.cos(t) * 1.45, .25 + np.sin(t) * 1.45, 2.18); col = [(.90, .30, .22), (.96, .90, .80)][i % 2]; K.add("plain", [P(0, .25, 2.62), q(a), q(b)], np.zeros((3, 2)), [(0, 1, 2)], col); K.add("plain", [P(0, .25, 2.60), q(b), q(a)], np.zeros((3, 2)), [(0, 1, 2)], np.array(col) * .7); K.add("plain", [q(a), q(b), q(b) - Z * .16, q(a) - Z * .16], np.zeros((4, 2)), [(0, 2, 1), (0, 3, 2)], col)
    K.light(P(0, -.7, 1.95), (1, .70, .36), 190, .3); K.tube("glow", P(0, .05, 2.05), P(0, .05, 2.2), .07, n=6, col=(1.6, 1.0, .5))


def meters(xs, y):
    for x in xs: K.tube("metal", (x, y, CURB), (x, y, 1.15), .032, n=6, col=(.42, .42, .48)); K.box("metal", (x, y, 1.15), (.15, .11, .24), col=(.34, .38, .46)); K.box("glow", (x, y - np.sign(y) * .058, 1.27), (.08, .01, .05), col=(.3, 1, .5) if r.random() < .6 else (1, .25, .2), bottom=True)


def street():
    for x, w in ((43.0, "s"), (-49.5, "s"), (-20.5, "s"), (62.0, "s")): escape((x, MY, 0), E, dict([(43.0, 5), (-49.5, 5), (-20.5, 4), (62.0, 2)])[x])
    for x, k in ((-28.0, 5), (-43.0, 3), (62.0, 4)): escape((x, -MY, 0), W, k)
    for y, k in ((37.0, 5), (47.0, 3)): escape((-TX, y - 4, 0), N, k)
    for y, k in ((52.0, 5), (-29.0, 4)): escape((TX, y, 0), S_, k)
    escape((-TX, -50.0, 0), N, 5)
    for y, c in ((27.5, (WARM,)), (33.5, (PINK, WARM, TEAL)), (39.5, (WARM,)), (45.5, (TEAL, WARM, PINK))): bulbs((-TX, y, 7.6), (TX, y + r.uniform(-1, 1), 7.4), .9, c)
    for y, c in ((-29.0, (WARM,)), (-36.0, (VIOLET, WARM, PINK)), (-43.0, (WARM,))): bulbs((-TX, y, 7.4), (TX, y, 7.6), .9, c)
    for x in (-33.0, 47.0): bulbs((x, MY, 7.9), (x + 1.5, -MY, 7.8), 1.0, (WARM, PINK) if x < 0 else (TEAL, WARM), 17, 120)
    meters((18.5, 26.5, 34.5, 42.5, 50.0, 57.0, -17.0, -24.0, -32.5, -40.0, -48.5), 5.35); meters((26.0, 34.5, 45.0, 62.0, -17.5, -25.0, -33.0, -41.5, -57.0), -5.35)
    for x in (27.0, 37.0, 39.2, 50.8, -9.2, -23.0): planter(x, 8.55)
    for x in (-9.2, -24.0, 53.5, 68.5): planter(x, -8.55)
    rack(48.0, 6.1, ((.80, .28, .20), (.20, .52, .56), (.88, .70, .26))); rack(-55.5, -6.1, ((.44, .26, .62), (.24, .50, .34)))
    for x, y in ((-20.8, 7.4), (-12.3, 7.5)): table(x, y)
    table(-21.8, -7.4, (.32, .20, .46))
    board(20.0, 7.2, .15, "poster0"); board(-14.8, 6.7, -.2, "poster2"); board(-13.5, -7.0, 3.3, "poster2"); board(45.8, 7.4, .1, "poster3")
    cart(56.0, 6.75, .0); cart(-6.6, 58.0, 1.57); cart(94.0, -9.0, .7)
    painted("faces", (7.985, -9.5, .55), S_ * 15.0, Z * 6.25); K.light((4.0, -13.0, 5.6), (1, .84, .64), 230, .6); K.light((4.0, -21.0, 5.6), (1, .84, .64), 230, .6)
    for y in (-13.0, -21.0): bar((8, y, 7.3), (6.6, y, 7.6), .03); K.tube("metal", (6.6, y, 7.6), (6.2, y, 7.3), .10, .22, n=10, col=(.2, .2, .26)); K.tube("glow", (6.24, y, 7.33), (6.2, y, 7.3), .16, n=10, col=(1.2, 1, .7))


def garage_things():
    z = CURB; a0, a1, b0, b1 = 8.35, 27.65, -24.65, -9.35
    painted("plan", (a0 + .06, -24.2, 1.35), N * 4.2, Z * 1.575, .5)                                             # the job board, where Kai can glare at it
    for o, u, L in (((a0 + .05, -22.1, 1.27), 0, 4.36), ((a0 + .05, -22.1, 2.925), 0, 4.36)): K.box("wood", o, (.09, L, .08), col=(.42, .26, .20), bottom=True)
    for y in (-20.0, -24.2): K.box("wood", (a0 + .05, y, 1.27), (.09, .08, 1.73), col=(.42, .26, .20))
    K.light((a0 + 1.9, -22.1, 3.2), (1, .88, .70), 26, .4); K.box("metal", (a0 + .5, -22.1, 3.62), (.24, 1.6, .10), col=(.2, .2, .26), bottom=True); K.box("glow", (a0 + .5, -22.1, 3.60), (.16, 1.4, .02), col=(1.3, 1.1, .8), bottom=True)
    from textures import SIGNS
    x, y, w, h = SIGNS["be"]; K.box("plain", (a1 - .04, -16.8, 2.62), (.06, 3.7, .96), col=(.16, .07, .16), bottom=True); K.quad("neon", (a1 - .09, -14.0, 2.75), S_ * 5.6, Z * .70, (x / 2048, y / 2048, (x + w) / 2048, (y + h) / 2048), (1.35, 1.35, 1.35)); K.light((a1 - .9, -16.8, 3.0), PINK, 55, .7)
    for i, (y, zz) in enumerate(((-19.6, 1.2), (-21.1, 1.35))): painted(f"art{i * 2}", (a1 - .02, y, zz), S_ * 1.12, Z * 1.68, .5)
    for i, x in enumerate((17.6, 15.9)): painted(f"art{i * 2 + 1}", (x, b0 + .02, 2.7), W * 1.2, Z * 1.8, .5)
    for i, c in enumerate(((.20, .40, .44), (.20, .40, .44), (.72, .34, .20), (.20, .40, .44))):                   # lockers
        yy = -21.95 - i * .56; K.box("metal", (a1 - .28, yy, z), (.52, .54, 1.95), col=c, seg=.7); [K.box("plain", (a1 - .55, yy, z + 1.45 + k * .09), (.02, .30, .03), col=np.array(c) * .45, bottom=True) for k in range(3)]; K.box("metal", (a1 - .56, yy + .18, z + .95), (.03, .04, .14), col=(.85, .85, .9), bottom=True)
    for zz in (2.1, 2.75, 3.4): K.box("wood", (9.2 - .5, -11.6, zz), (.6, 3.4, .05), col=(.62, .46, .38), bottom=True)       # parts shelf by the roller door
    for i in range(20): h_ = r.uniform(.14, .42); K.box("plain" if i % 3 else "wood", (8.72, -13.1 + (i % 7) * .46 + r.uniform(-.05, .05), (2.15, 2.80, 3.45)[i // 7]), (r.uniform(.25, .42), r.uniform(.2, .36), h_), r.uniform(-.2, .2), [(.72, .22, .16), (.20, .36, .52), (.80, .62, .24), (.30, .32, .36), (.58, .44, .34)][i % 5])
    for x, c in ((26.9, (.20, .34, .54)), (26.2, (.66, .22, .18))): K.tube("metal", (x, -11.9, z), (x, -11.9, z + .88), .29, n=16, col=c, rows=2); [K.tube("metal", (x, -11.9, z + q), (x, -11.9, z + q + .03), .305, n=16, col=np.array(c) * .8, cap=False) for q in (.28, .58)]
    n = 26                                                                                                 # hazard tape round the lift
    for i in range(n):
        c = (.86, .64, .16) if i % 2 else (.10, .10, .12)
        for yy in (-18.6, -12.7): K.quad("plain", (12.0 + i * 4.0 / n, yy, z + .012), (4.0 / n, 0, 0), (0, .14, 0), col=c)
        for xx in (12.0, 15.86): K.quad("plain", (xx, -18.6 + i * 6.04 / n, z + .013), (.14, 0, 0), (0, 6.04 / n, 0), col=c)
    bulbs((a0 + .1, -10.2, 5.6), (a1 - .1, -13.4, 5.7), .5, (WARM,), 21, 60); bulbs((17.5, b0 + .1, 5.6), (a1 - .1, -13.6, 5.7), .5, (WARM, PINK), 15, 0)
    for x in (12.5, 20.5): K.tube("metal", (x, b0, 5.75), (x, b1, 5.75), .19, n=12, col=(.56, .56, .62), cap=False, rows=10)                    # ducts
    potted(27.1, -19.0, z, 1.05); potted(16.4, -24.0, z, .9)


def hall_things():
    from town import HX0, HX1, HY, HALL, LF
    a, c, h = HX0 + .35, HY - .35, HALL; pale = (.90, .82, .72)
    def pilaster(x, y, w, d):
        K.box("wood", (x, y, LF), (w + .10, d + .10, .30), col=pale, seg=1.4); K.box("plaster", (x, y, LF + .30), (w, d, h - .95), col=(.92, .86, .76), top=False, seg=.9); K.box("metal", (x, y, LF + h - .68), (w + .10, d + .10, .10), col=GILT, bottom=True); K.box("plaster", (x, y, LF + h - .58), (w + .16, d + .16, .58), col=(.95, .90, .82), top=False, bottom=True, seg=.9)
    for x in (110.0, 114.05, 118.25, 122.4):
        for s in (-1, 1): pilaster(x, s * (c - .11), .52, .22)
        K.box("wood", (x, 0, LF + h - .30), (.34, 2 * c, .30), col=(.50, .32, .28), bottom=True, top=False, seg=1.2)
    for y in (-10.6, -3.7, 3.7, 10.6): pilaster(a + .11, y, .22, .52)
    for y in (-8.4, -4.2, 4.2, 8.4): K.box("wood", (116.2, y, LF + h - .24), (124 - a, .26, .24), col=(.50, .32, .28), bottom=True, top=False, seg=1.2)
    for s in (-1, 1): K.quad("plain", (HX0 + .4, s * 1.06 - .05, LF + .016), (15.5, 0, 0), (0, .10, 0), col=(.86, .64, .26))
    for x, y in ((109.15, 11.85), (123.3, 11.9), (123.3, -11.9)): potted(x, y, LF, 1.25)
    for x, y in ((112, -8.2), (112, 8.2), (119, -9.2), (119, 5.6)): K.box("metal", (x, y - .458, LF + .62), (.42, .015, .14), col=GILT, bottom=True)


FUZZ = [(.95, .42, .52), (.42, .84, .82), (.98, .82, .40), (.66, .46, .88), (.94, .92, .88), (.98, .58, .30)]


def prize(x, y, z, s, c, yaw=0.):
    """A stuffed something with ears."""
    c = np.asarray(c); w, q = np.cos(yaw), np.sin(yaw); P = lambda a, b: (x + a * w - b * q, y + a * q + b * w)
    rounded(x, y, z, 1, [(0, .30 * s, .30 * s, .34 * s, 1), (.22 * s, .34 * s, .34 * s, .38 * s, 1), (.46 * s, .22 * s, .22 * s, .26 * s, 1)], yaw, "plain", c, 8)
    rounded(x, y, z + .42 * s, 1, [(0, .20 * s, .20 * s, .24 * s, 1), (.16 * s, .33 * s, .31 * s, .37 * s, 1), (.38 * s, .30 * s, .28 * s, .34 * s, 1), (.54 * s, .10 * s, .10 * s, .14 * s, 1)], yaw, "plain", c, 9)
    for k in (-1, 1): a = P(0, k * .24 * s); K.tube("plain", (*a, z + .80 * s), (a[0], a[1], z + 1.06 * s), .12 * s, .05 * s, n=6, col=c * .8); e = P(.31 * s, k * .13 * s); K.tube("plain", (*e, z + .66 * s), (*P(.36 * s, k * .13 * s), z + .66 * s), .045 * s, n=5, col=(.08, .06, .10))
    K.tube("plain", (*P(.28 * s, 0), z + .52 * s), (*P(.40 * s, 0), z + .52 * s), .12 * s, .09 * s, n=7, col=np.minimum(c * 1.25, 1))


def pier():
    for x, y, s, c in ((-6.6, -88, 1, (.80, .24, .26)), (6.6, -88, -1, (.22, .48, .62)), (-6.6, -96, 1, (.86, .60, .20)), (6.6, -96, -1, (.42, .24, .56))):
        t = 0. if s > 0 else np.pi; food = (x < 0) == (y > -90)
        for h in (1.35, 1.95): K.box("wood", (x - s * .52, y, CURB + h), (.30, 3.8, .04), col=(.9, .82, .72), bottom=True, seg=2)
        if food:
            for i in range(14): q = y - 1.7 + (i % 7) * .56; K.tube("plain", (x - s * .52, q, CURB + (1.39 if i < 7 else 1.99)), (x - s * .52, q, CURB + (1.39 if i < 7 else 1.99) + .26), .08, .10, n=8, col=[(.94, .9, .84), (.9, .3, .26)][i % 2])
            K.box("metal", (x, y + .9, CURB + 1.0), (.9, 1.3, .30), col=(.82, .82, .88)); K.box("glow", (x + s * .46, y + .9, CURB + 1.04), (.02, 1.15, .18), col=(1.3, .7, .25), bottom=True)
            for i in range(6): q = y - 1.6 + i * .28; K.box("plain", (x + s * .3, q, CURB + 1.0), (.18, .16, .05), col=(.94, .9, .84)); K.tube("wood", (x + s * .3, q, CURB + 1.05), (x + s * .3, q, CURB + 1.36), .035, n=6, col=(1, .72, .36))
        else:
            for i in range(10): prize(x - s * .50, y - 1.6 + (i % 5) * .8, CURB + (1.39 if i < 5 else 1.99), .46, FUZZ[(i * 2 + int(abs(y))) % 6], t)
            for i in range(4): prize(x + s * .1, y - 1.5 + i * 1.0, CURB + 1.0, .62, FUZZ[(i + int(abs(y))) % 6], t + r.uniform(-.4, .4))
        for i in range(9): q = y - 1.9 + i * .475; K.tube("glow", (x + s * 1.27, q, 2.36), (x + s * 1.27, q, 2.44), .05, n=5, col=[(1.4, 1.0, .5), (1.4, .5, .6)][i % 2])
    for y in (-84.6, -92.0, -99.6):
        for x in (-8.7, 8.7): K.tube("metal", (x, y, CURB), (x, y, 4.9), .05, n=6, col=(.30, .34, .44))
        bulbs((-8.7, y, 4.85), (0, y - .6, 4.5), .55, (WARM, PINK, TEAL), 11, 0); bulbs((0, y - .6, 4.5), (8.7, y, 4.85), .55, (WARM, TEAL, PINK), 11, 70)
    for x, y in ((-8.0, -92), (8.0, -92), (-8.0, -106), (8.0, -115.5)):
        for k in range(3): K.box("wood", (x - np.sign(x) * (k * .15 - .15), y, .55), (.12, 1.7, .05), bottom=True)
        for k in (-.7, .7): K.box("metal", (x, y + k, CURB), (.42, .07, .40), col=(.3, .3, .4))
    for i, (x, y) in enumerate(((8.0, -106.2), (7.3, -106.9), (8.1, -107.2), (7.8, -106.6))): K.tube("wood", (x, y, CURB + (.85 if i == 3 else 0)), (x, y, CURB + .42 + (.85 if i == 3 else 0)), .24, .31, n=12, col=(.76, .52, .40), cap=False); K.tube("wood", (x, y, CURB + .42 + (.85 if i == 3 else 0)), (x, y, CURB + .85 + (.85 if i == 3 else 0)), .31, .24, n=12, col=(.76, .52, .40)); [K.tube("metal", (x, y, CURB + q + (.85 if i == 3 else 0)), (x, y, CURB + q + .05 + (.85 if i == 3 else 0)), .315 if .3 < q < .6 else .28, n=12, col=(.5, .5, .56), cap=False) for q in (.12, .40, .68)]
    for x, y, a in ((-8.3, -114, np.pi), (3.0, -123.2, -1.57)):                                          # a coin telescope
        K.tube("metal", (x, y, CURB), (x, y, 1.35), .07, .05, n=8, col=(.34, .46, .56)); d = np.array([np.cos(a), np.sin(a), .08]); K.tube("metal", np.array([x, y, 1.5]) - d * .25, np.array([x, y, 1.5]) + d * .35, .12, .14, n=10, col=(.78, .30, .24)); K.box("metal", (x, y, 1.33), (.2, .2, .12), col=(.5, .5, .56), bottom=True)
    for q in (-90, -104, -118): K.line("plain", [(9.02, q + .3 * np.cos(a), 1.0 + .3 * np.sin(a)) for a in np.linspace(0, 6.283, 13)], .06, 5, (.94, .40, .26))


def lots():
    """Behind the buildings: washing, back doors, pipes, a fire in a barrel."""
    cloth = [(.90, .30, .28), (.94, .92, .86), (.30, .50, .74), (.92, .74, .32), (.44, .70, .60), (.60, .40, .74), (.90, .62, .66)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            f = lambda x, y, z=0.: np.array([sx * x, sy * y, z])
            for x, z in ((29.5, 8.6), (33.0, 11.4), (47.8, 9.4)):
                a, b = f(x, 25, z), f(x + r.uniform(-1, 1), 42, z + r.uniform(-.8, .8)); t = np.linspace(0, 1, 9); p = a + (b - a) * t[:, None] - Z * (1.6 * t * (1 - t))[:, None]; K.line("plain", p, .012, 3, (.5, .5, .55)); u = (b - a) / np.linalg.norm(b - a)
                for i in range(9):
                    if r.random() < .22: continue
                    q = .08 + i * .095; o = a + (b - a) * q - Z * (1.6 * q * (1 - q)); w, h = r.uniform(.5, 1.0), r.uniform(.6, 1.15); c = cloth[int(r.integers(0, 7))]; sway = np.array([sx * r.uniform(-.12, .12), 0, 0])
                    K.quad("plain", o + sway - Z * h, u * w, Z * h - sway, col=c, seg=1.5); K.quad("plain", o + sway - Z * h + u * w, -u * w, Z * h - sway, col=np.array(c) * .85, seg=1.5)
            for x, y, n, c in ((30, 25, 1, (.30, .46, .44)), (44, 25, 1, (.60, .24, .20)), (61, 25, 1, (.34, .34, .50)), (30.5, 42, -1, (.62, .50, .28)), (57.5, 42, -1, (.28, .40, .56))):
                o = f(x, y); m = n * sy; K.box("metal", o + np.array([0, m * .03, CURB]), (1.05, .10, 2.15), col=c); K.box("concrete", o + np.array([0, m * .06, CURB + 2.15]), (1.3, .2, .16), col=(.7, .66, .64), bottom=True); K.box("concrete", o + np.array([0, m * .45, CURB]), (1.5, .9, .14), col=(.66, .62, .62)); K.tube("metal", o + np.array([.38, m * .12, CURB + 1.0]), o + np.array([.38, m * .12, CURB + 1.2]), .02, n=5, col=(.85, .85, .9))
                K.box("plain", o + np.array([0, m * .45, CURB + 2.55]), (1.6, .9, .06), col=np.array(c) * .8, bottom=True); K.box("glow", o + np.array([0, m * .30, CURB + 2.48]), (.3, .12, .05), col=WARM, bottom=True)
            for x, y, d in ((24.0, 27.0, (1, 0)), (24.0, 40.8, (1, 0)), (38.8, 25.0, (0, 1)), (51.6, 25.0, (0, 1)), (55.9, 33.0, (-1, 0)), (46.4, 42.0, (0, -1))):
                o = f(x, y) + np.array([d[0] * sx, d[1] * sy, 0]) * .12; K.tube("metal", o + Z * CURB, o + Z * 9.5, .07, n=6, col=(.50, .40, .36), cap=False, rows=6); [K.box("metal", o + Z * h, (.2, .2, .07), col=(.36, .30, .30), bottom=True) for h in (1.4, 4.2, 7.2)]
            for i, y in enumerate((29.2, 30.6, 32.0)):                                                     # pasted up on the back of Tenth Ave
                if sx < 0: painted(f"art{(i + (sy > 0)) % 4}", f(24.05, y + .55 * sy, 1.0 + .06 * i), S_ * 1.1, Z * 1.65)
                else: painted(f"art{(i + (sy > 0)) % 4}", f(24.05, y + (.55 if sy < 0 else -.55), 1.0 + .06 * i), N * 1.1, Z * 1.65)
            for k in range(5): K.box("wood", (*f(41.5, 40.9)[:2], CURB + k * .15), (1.2, 1.0, .11), .04 * k, (.82, .66, .50), bottom=True, seg=2)
            p = f(46.5, 35.8); K.tube("metal", (*p[:2], CURB), (*p[:2], CURB + .86), .29, .30, n=14, col=(.52, .30, .22), rows=2, cap=False); K.tube("glow", (*p[:2], CURB + .70), (*p[:2], CURB + .74), .27, n=12, col=(2.0, .72, .18)); [K.tube("glow", (p[0] + r.uniform(-.12, .12), p[1] + r.uniform(-.12, .12), CURB + .74), (p[0] + r.uniform(-.1, .1), p[1] + r.uniform(-.1, .1), CURB + r.uniform(1.0, 1.35)), .09, .01, n=5, col=(2.2, 1.0, .25)) for _ in range(6)]; K.light((*p[:2], CURB + 1.5), (1, .52, .20), 210, .3)
            for q in ((45.3, 35.2), (47.6, 36.8), (45.6, 37.0)): K.box("wood", (*f(*q)[:2], CURB), (.55, .4, .42), r.uniform(0, 3), (.86, .70, .54), seg=2)
            bulbs(f(24, 34.5, 6.2), f(40.5, 42, 6.4), .8, (WARM,), 15, 80)


def dress():
    street(); garage_things(); hall_things(); pier(); lots()
