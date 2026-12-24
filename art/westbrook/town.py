"""The whole of Westbrook: the first block, a ring of streets to drive around it, back lots, the harbour and its pier, the train, Lantern House.
Writes the raw geometry for bake.py and the plan the minimap draws. Usage: town.py raw.npz map.json"""
import json, sys
from block import *
from block import K, S_, r

GOLD, RED = (1, .72, .30), (1, .30, .28)
RX, RY = 79.0, 65.0                     # middle of the ring roads
SIDE = dict(s=(E, 0), e=(N, 1), n=(W, 0), w=(S_, 1))


def road(x0, y0, x1, y1, seg=1.7):
    K.quad("asphalt", (x0, y0, 0), (x1 - x0, 0, 0), (0, y1 - y0, 0), tile=5, seg=seg); PLAN["roads"].append((x0, y0, x1, y1))


def pave(x0, y0, x1, y1, kerbs="", mat="sidewalk", seg=1.5, col=(1, 1, 1)):
    K.quad(mat, (x0, y0, CURB), (x1 - x0, 0, 0), (0, y1 - y0, 0), seg=seg, col=col)
    for k in kerbs:
        o, u = dict(s=((x0, y0, 0), E * (x1 - x0)), n=((x1, y1, 0), W * (x1 - x0)), e=((x1, y0, 0), N * (y1 - y0)), w=((x0, y1, 0), S_ * (y1 - y0)))[k]
        K.quad("concrete", o, u, (0, 0, CURB), col=(.82, .8, .78), seg=3)


def face(k, x0, y0, x1, y1):
    return dict(s=((x0, y0, 0), E, x1 - x0), e=((x1, y0, 0), N, y1 - y0), n=((x1, y1, 0), W, x1 - x0), w=((x0, y1, 0), S_, y1 - y0))[k]


def house(x0, y0, x1, y1, up, mat, tint, trim, front, shop=None, windows="", lit=.42):
    """A building with a shop or shutters on one side and windows laid on the others."""
    h = GF + up * FH; PLAN["blocks"].append((x0, y0, x1, y1))
    for k in "senw":
        o, hu, w = face(k, x0, y0, x1, y1); K.quad(mat, np.array(o, float) + Z * (GF if k == front else 0), hu * w, Z * (h - (GF if k == front else 0)), col=tint, seg=2.4)
        if k in front + windows:
            K.glass(o, hu, w, GF, up, FH, trim, lit); K.cornice(o, hu, w, h + .2, trim, False)
            K.box("concrete", np.array(o) + hu * w / 2 + np.cross(hu, Z) * .08 + Z * (GF - .14), (w, .22, .26), np.arctan2(hu[1], hu[0]), trim, seg=3)
    o, hu, w = face(front, x0, y0, x1, y1)
    if shop: name, view, frame, aw, gl = shop; K.shop(np.array(o, float), hu, w, GF, name, view, frame, awning=aw, glow=gl)
    else: K.shutter(o, hu, w, GF, (.34, .30, .42), [f"poster{int(i)}" for i in r.permutation(4)[:2]])
    K.roof(x0, y0, x1, y1, h, mat, tint)
    if up > 2: rooftop_bits(x0, y0, x1, y1, h, tank=up == 5)
    return h


def wall_lamp(x, y, n, col=SODIUM, power=170):
    n = np.array([*n, 0.]); K.box("metal", np.array([x, y, 3.3]) + n * .12, (.3, .3, .2), col=(.2, .2, .26), bottom=True); K.box("glow", np.array([x, y, 3.22]) + n * .16, (.2, .2, .08), col=col, bottom=True); K.light(np.array([x, y, 3.0]) + n * .6, col, power, .15)


def bench(x, y, yaw=0.):
    c, s = np.cos(yaw), np.sin(yaw)
    for k in range(3): K.box("wood", (x - s * (k * .15 - .15), y + c * (k * .15 - .15), .55), (1.7, .12, .05), yaw, bottom=True)
    for k in (-.7, .7): K.box("metal", (x + c * k, y + s * k, CURB), (.07, .42, .40), yaw, (.2, .2, .26))




def dumpster(x, y, yaw, col=(.16, .36, .30)):
    BINS.append([round(float(x), 2), round(-float(y), 2), round(float(yaw), 3)]); col = np.asarray(col) * 1.5; K.box("metal", (x, y, CURB + .10), (2.0, 1.1, 1.05), yaw, col); K.box("plain", (x, y, CURB + 1.15), (2.05, 1.15, .08), yaw, (.24, .24, .28)); c, s = np.cos(yaw), np.sin(yaw)
    for k in (-.62, 0, .62): [K.box("metal", (x + c * k - s * q, y + s * k + c * q, CURB + .12), (.07, .05, 1.0), yaw, col * .8) for q in (-.57, .57)]
    for k in (-1, 1): K.box("metal", (x + c * k * 1.04, y + s * k * 1.04, CURB + .8), (.10, .7, .12), yaw, col * .8, bottom=True); [K.tube("plain", (x + c * k * .8 - s * q, y + s * k * .8 + c * q, CURB), (x + c * k * .8 - s * q, y + s * k * .8 + c * q, CURB + .1), .06, n=6, col=(.12, .12, .14)) for q in (-.4, .4)]


def streets():
    road(-84, -70, -74, 70); road(74, -70, 84, 70); road(-74, 60, 74, 70); road(-74, -70, 74, -60)
    road(-74, -RM, 74, RM, 1.0); road(-RT, RM, RT, 60, 1.1); road(-RT, -60, RT, -RM, 1.1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            a, b = sorted((sx * RT, sx * 74)); lo, hi = sorted((sy * RM, sy * MY)); pave(a, lo, b, hi, "s" if sy > 0 else "n", seg=1.0)                                    # along Marlow
            a2, b2 = sorted((sx * RT, sx * TX)); lo2, hi2 = sorted((sy * MY, sy * 56)); pave(a2, lo2, b2, hi2, seg=1.1)                                                       # along Tenth
            lo3, hi3 = sorted((sy * 56, sy * 60)); pave(a, lo3, b, hi3, "n" if sy > 0 else "s")                                                                              # Canal and Dock
            a4, b4 = sorted((sx * 70, sx * 74)); pave(a4, lo2, b4, hi2)
            lo, hi = sorted((sy * RM, sy * 60)); K.quad("concrete", (b if sx > 0 else a, lo if sx > 0 else hi, 0), (0, (hi - lo) * sx, 0), (0, 0, CURB), col=(.82, .8, .78), seg=3)
            K.quad("concrete", (sx * RT, hi if sx > 0 else lo, 0), (0, (lo - hi) * sx, 0), (0, 0, CURB), col=(.82, .8, .78), seg=3)
            y0, y1 = sorted((sy * 25, sy * 56)); x0, x1 = sorted((sx * 24, sx * 70)); K.quad("asphalt", (x0, y0, CURB), (x1 - x0, 0, 0), (0, y1 - y0, 0), tile=5, seg=1.8, col=(1.5, 1.4, 1.45))    # back lots
    pave(-88, -70, -84, 70, "e"); pave(84, 26, 88, 70, "w"); pave(84, -70, 88, -26, "w"); pave(-88, -80, 102, -70, "n", col=(1, .95, .9)); pave(84, -26, 108, 26, "w", col=(1.05, .98, .92))
    markings(); yel, paint = (.92, .72, .26), (.86, .85, .80); m = lambda x, y, w, d, c: K.quad("plain", (x - w / 2, y - d / 2, .012), (w, 0, 0), (0, d, 0), col=c, seg=4)
    for y in np.arange(-56, 57, 5.5): m(-RX, y, .13, 2.6, yel); m(RX, y, .13, 2.6, yel)
    for x in np.arange(-69, 70, 5.5):
        if abs(x) > 6: m(x, RY, 2.6, .13, yel); m(x, -RY, 2.6, .13, yel)
    for x in (50, 55.5, 61, 66.5, -50, -55.5, -61, -66.5): m(x, 0, 2.6, .13, yel)
    for s in (-1, 1):
        for i in range(8): m(-RT + .5 + i, s * 58.2, .5, 2.4, paint)
        for i in range(10): m(s * 72.2, -RM + .5 + i, 2.4, .5, paint); m(86 * 0 + s * RX - 4.5 + i, 8.2, .5, 2.4, paint) if s > 0 else None


def homes():
    cream, stone, sand = (.92, .88, .80), (.74, .70, .72), (.86, .78, .66); ink, moss, wine, navy, plum = (.16, .14, .20), (.12, .26, .22), (.42, .10, .13), (.12, .17, .34), (.26, .12, .32)
    M = ["brick_red", "brick_tan", "brick_plum", "brick_white"]; T = [cream, stone, sand]; B = [0]
    def any_(x0, y0, x1, y1, up, f, shop=None, win=""): B[0] += 1; i = B[0]; return house(x0, y0, x1, y1, up, M[(i * 3 + i // 4) % 4], tuple(r.uniform(.88, 1.06, 3)), T[i % 3], f, shop, win)
    # inner blocks, looking out at the ring: two alleys cut each one open
    any_(24, 42, 35, 56, 3, "n", ("pawn", 2, moss, None, (1, .85, .5)), "s"); any_(35, 42, 46, 56, 5, "n", None, "s"); any_(51, 42, 60, 56, 2, "n", ("barber", 0, wine, None, (1, .9, .8)), "s"); any_(60, 42, 70, 56, 4, "n", None, "es")
    any_(-35, 42, -24, 56, 2, "n", ("noodle", 3, wine, ((.78, .18, .16), (.95, .85, .6)), (1, .6, .35)), "s"); any_(-46, 42, -35, 56, 4, "n", None, "s"); any_(-61, 42, -51, 56, 3, "n", ("florist", 0, moss, ((.86, .5, .62), (.95, .92, .88)), (1, .7, .8)), "s"); any_(-70, 42, -61, 56, 5, "n", None, "ws")
    any_(24, -56, 35, -42, 4, "s", ("diner", 1, navy, None, (.55, .85, 1)), "n"); any_(35, -56, 46, -42, 2, "s", ("fish", 3, navy, ((.2, .5, .7), (.95, .92, .85)), (1, .75, .4)) if False else None, "n"); any_(51, -56, 60, -42, 5, "s", None, "n"); any_(60, -56, 70, -42, 3, "s", ("records", 2, plum, None, (1, .5, .85)), "en")
    any_(-35, -56, -24, -42, 3, "s", ("deli", 0, moss, ((.20, .52, .40), (.92, .88, .76)), (1, .86, .55)), "n"); any_(-46, -56, -35, -42, 5, "s", None, "n"); any_(-61, -56, -51, -42, 2, "s", ("pizza", 3, wine, None, (1, .74, .4)), "n"); any_(-70, -56, -61, -42, 4, "s", None, "wn")
    any_(56, 29, 70, 42, 3, "e", ("laundry", 1, navy, None, (.62, .82, 1)), "w"); any_(-70, 29, -56, 42, 2, "w", None, "e"); any_(56, -42, 70, -29, 4, "e", None, "w"); any_(-70, -42, -56, -29, 3, "w", ("arcade", 2, plum, None, (.6, .6, 1)), "e")
    # windows for the ends of the first block's rows
    for x, k, up, up2 in ((70, "e", 2, 4), (-70, "w", 3, 4)):
        for y0, y1, u in ((9, 25, up), (-25, -9, up2)): o, hu, w = face(k, min(x, x), y0, max(x, x), y1); K.glass(o, hu, w, GF, u, FH, stone, .45)
    for x0, x1 in ((8, 24), (-24, -8)):
        for y, k, u in ((56, "n", 5 if x0 > 0 else 3), (-56, "s", 3 if x0 > 0 else 5)): o, hu, w = face(k, x0, y, x1, y); K.glass(o, hu, w, GF, u, FH, stone, .45); K.shutter(np.array(o, float) + np.cross(hu, Z) * .12, hu, w, GF - .1, (.34, .30, .42), ["poster0", "poster2"])
    # the far side of the ring
    x = -88
    for i, (w, up) in enumerate(((16, 4), (14, 2), (18, 5), (15, 3), (17, 4), (12, 2), (18, 5), (14, 3), (16, 4), (14, 2), (22, 5))):
        was = len(K.parts), len(K.lights), len(PLAN["blocks"])
        any_(x, 74, x + w, 88, up, "s", {1: ("pawn", 2, moss, None, (1, .85, .5)), 3: ("kicks", 3, ink, None, (.9, .8, 1)), 5: ("noodle", 3, wine, ((.78, .18, .16), (.95, .85, .6)), (1, .6, .35)), 7: ("barber", 0, wine, None, (1, .9, .8)), 9: ("diner", 1, navy, None, (.55, .85, 1))}.get(i)); x += w
        if i in (0, 5, 6, 10): del K.parts[was[0]:], K.lights[was[1]:], PLAN["blocks"][was[2]:]      # the avenues go on north here now. Rolled all the same: the rest of the row stays as it was
    for i, (y0, y1, up) in enumerate(((-80, -64, 3), (-64, -47, 5), (-47, -30, 2), (-30, -13, 4), (13, 29, 5), (29, 44, 3), (44, 59, 4))): any_(-102, y0, -88, y1, up, "e", {2: ("florist", 0, moss, ((.86, .5, .62), (.95, .92, .88)), (1, .7, .8)), 5: ("deli", 0, moss, None, (1, .86, .55))}.get(i))
    for i, (y0, y1, up) in enumerate(((-80, -62, 4), (-62, -40, 5), (40, 59, 4))): any_(88, y0, 102, y1, up, "w", {0: ("laundry", 1, navy, None, (.62, .82, 1))}.get(i))
    any_(88, 26, 108, 40, 5, "s", ("diner", 1, navy, None, (.55, .85, 1)), "we"); any_(88, -40, 108, -26, 4, "n", ("florist", 0, moss, ((.86, .5, .62), (.95, .92, .88)), (1, .7, .8)), "we")
    any_(108, 19, 152, 33, 3, "s", None, "w"); any_(108, -33, 152, -19, 3, "n", None, "w"); any_(152, -19, 164, 19, 4, "w")
    K.box("plain", (88 - .35, 27.5, 6.0), (.5, 1.5, 6.6), col=(.2, .1, .2), bottom=True); K.sign("hotel", (87.38, 27.5, 6.1), N * -.0 + S_ * 0 + np.array([-.0, 0, 0]) + np.array([0, -1.4, 0]) * 1, Z * 6.4, 1.3) if False else None
    for s in (-1, 1): K.sign("hotel", np.array([86.6, 26 + .0, 6.0]) + (0 if s < 0 else 0), E * 1.4, Z * 6.0, 1.3) if s < 0 else None
    # the picture house at the west end of Marlow St
    x0, x1, y0, y1, h = -104., -88., -13., 13., 13.5; PLAN["blocks"].append((x0, y0, x1, y1)); K.quad("brick_plum", (x1, y0, 0), N * 26, Z * h, col=(1.1, .9, 1.05), seg=2); K.quad("roof", (x0, y0, h), (16, 0, 0), (0, 26, 0), seg=4); K.cornice((x1, y0, 0), N, 26, h + .2, sand)
    K.box("plain", (x1 + 1.4, 0, 4.3), (2.8, 15, .3), col=(.3, .1, .3), bottom=True); K.box("plain", (x1 + 1.45, 0, 4.6), (2.9, 15.2, 2.9), col=(.24, .08, .26)); K.sign("cinema", (x1 + 2.93, -7.4, 4.75), N * 14.8, Z * 2.6, 1.5)
    K.sign("showing", (x1 + .1, -6.0, 8.2), N * 12, Z * 1.5, 1.1)
    for i in range(24): K.tube("glow", (x1 + .4 + (i % 4) * .7, -7 + (i // 4) * 2.8, 4.28), (x1 + .4 + (i % 4) * .7, -7 + (i // 4) * 2.8, 4.2), .11, .07, n=6, col=(1, .84, .5))
    for i in range(16): K.tube("glow", (x1 + 2.95, -7.4 + i * .987, 7.62), (x1 + 2.95, -7.4 + i * .987, 7.8), .09, n=6, col=(1, .8, .45)); K.tube("glow", (x1 + 2.95, -7.4 + i * .987, 4.45), (x1 + 2.95, -7.4 + i * .987, 4.6), .09, n=6, col=(1, .8, .45))
    for y in (-4.5, -1.5, 1.5, 4.5): K.quad("glow", (x1 + .04, y - 1.1, CURB), N * 2.2, Z * 2.6, (0, 0, 1, 1), (.62, .36, .16)); K.box("metal", (x1 + .1, y, CURB), (.08, .1, 2.6), col=(.8, .6, .3))
    for y, p in ((-9.6, "poster0"), (-8.4, "poster3"), (8.0, "banner"), (9.6, "poster2")): K.sign(p, (x1 + .05, y - .5, 1.1), N * 1.0, Z * 1.6, .8)
    for y in (-5, 0, 5): K.light((x1 + 1.6, y, 3.7), (1, .72, .5), 330, .5)
    K.light((x1 + 6, 0, 6.5), PINK, 420, 1.0)
    K.sign("banner", (87.95, 58, 6), S_ * 3.0, Z * 5.0, .7)


def back_lots():
    for sx in (-1, 1):
        for sy in (-1, 1):
            f = lambda x, y: (sx * x, sy * y)
            for x, y, n in ((24.05, 34, (1, 0)), (40, 41.9, (0, -1)), (55.9, 36, (-1, 0)), (34, 25.1, (0, 1)), (48.5, 55, (0, 0)), (63, 25.2, (0, 1))): p = f(x, y); wall_lamp(*p, (n[0] * sx, n[1] * sy), [SODIUM, TEAL, WARM, VIOLET][int(r.integers(0, 4))], 330)
            for x, y, a in ((26, 28, 1.57), (44, 40.9, 0), (53.4, 27, 1.5)): dumpster(*f(x, y), a, [(.16, .36, .30), (.40, .18, .16), (.18, .24, .42)][int(r.integers(0, 3))])
            for i in range(7): p = f(*[(28.5, 40.6), (29.6, 40.7), (29.0, 40.6), (37, 26), (38, 26.2), (54.8, 39), (54.8, 40)][i]); K.box("wood", (*p, CURB + (.8 if i == 2 else 0)), (.85, .85, .8), r.uniform(-.2, .2), (.8, .66, .5))
            for i in range(5): p = f(34 + i * 3.2, 33.4); K.quad("plain", (p[0] - .05, p[1] - 2.4, CURB + .012), (.1, 0, 0), (0, 4.8, 0), col=(.8, .8, .76), seg=4)
            for i in range(3): p = f(26.4, 38 + i * .9); rounded(*p, CURB, 1, [(0, .30, .32, .30, .8), (.25, .38, .36, .36, .9), (.48, .24, .22, .24, 1), (.60, .06, .07, .06, 1)], r.uniform(0, 3), "plain", (.10, .10, .14), 10)
    K.sign("mural", (24.03, 27.5, .9), N * 12, Z * 6, .5) if False else K.sign("mural", (-24.04, 40.5, .9), S_ * 12.5, Z * 6.2, .5)


def ring_things():
    for y in (18, 38): lamp(-6.6, y, 1, 0, (1, .74, .42), 430); lamp(6.6, -y - 6, -1, 0, (1, .74, .42), 430)
    for x in np.arange(-70, 71, 14.0): K.box("glow", (x, RY, 6.1), (.24, 2.4, .08), col=(.75, 1, .9), bottom=True) if abs(x) > 9 else None; K.light((x, RY, 5.6), (.75, 1, .9) if int(x / 14) % 2 else (1, .74, .5), 300, .5) if abs(x) > 9 else None
    for x in (-66, -48, -30, -12, 12, 30, 48, 66): lamp(x, RY + 5.6, 0, -1); lamp(x + 8, -(RY - 5.6), 0, -1) if x < 60 else None
    for y in (-52, -34, -16, 16, 34, 52): lamp(-RX - 5.6, y, 1, 0); lamp(RX - 5.6, y + 7, 1, 0)
    for x in (-60, -39, -21, 21, 40, 57): tree(x, 58.4) if abs(x) != 21 else None; tree(x + 3, 71.4)
    for y in (-48, -26, 24, 46): tree(-86.2, y); tree(72.4, y + 3)
    for x, y, u, n in ((9, 57.2, "garnet", 0), (-9, -57.2, "dock", 0), (71.5, 57.2, "garnet", 0), (71.5, -57.2, "dock", 0)):
        K.tube("metal", (x, y, CURB), (x, y, 3.6), .05, n=6, col=(.3, .32, .34)); K.sign(u, (x - .7, y - .03, 3.2), E * 1.4, Z * .33, .55); K.sign(u, (x + .7, y + .03, 3.2), W * 1.4, Z * .33, .55)
    # the train over Canal St
    iron = (.20, .30, .30); z = 6.3; a, b = -170., 200.
    for y in (60.8, 69.2):
        for x in np.arange(-98, 110, 14.0):
            if min(abs(x), abs(x + RX), abs(x - RX)) > 5.5: K.box("metal", (x, y, 0), (.5, .5, z), col=iron, seg=1.6); K.box("metal", (x, y, 0), (.8, .8, .5), col=iron)
        K.box("metal", ((a + b) / 2, y, z - .2), (b - a, .3, 1.5), col=iron, bottom=True, seg=2.4)
    for x in np.arange(-98, 110, 7.0): K.box("metal", (x, RY, z - .1), (.3, 8.4, .5), col=iron, bottom=True, seg=2.2)
    for y in (62.6, 65, 67.4): K.box("wood", ((a + b) / 2, y, z + .4), (b - a, 1.7, .12), col=(.5, .42, .40), bottom=True, seg=5)
    for y in (63.2, 64.6, 65.4, 66.8): K.box("metal", ((a + b) / 2, y, z + .52), (b - a, .1, .14), col=(.8, .8, .86), seg=8)
    K.sign("station", (17, 60.62, z + .15), E * 9, Z * 1.0, .9); K.sign("station", (-10, 69.38, z + .15), W * 9, Z * 1.0, .9)
    for x in (13, 25, -13, -25): K.quad("glow", (x - .5, 65.5, z - .12), (1.0, 0, 0), (0, -1.0, 0), (0, 0, 1, 1), (.8, .95, .9)); K.light((x, 65, z - .8), (.75, 1, .9), 260, .4)


def harbour():
    a, b, y = -102., 102., -80.; iron = (.20, .24, .32)
    def rail(p, q):
        p, q = np.array([*p, CURB]), np.array([*q, CURB]); L = np.linalg.norm(q - p); n = int(L / 2.4)
        for i in range(n + 1): c = p + (q - p) * i / n; K.box("metal", c, (.12, .12, 1.05), col=iron)
        for h in (.45, 1.05): K.tube("metal", p + Z * h, q + Z * h, .035, n=5, col=iron, cap=False)
        K.quad("col", p, q - p, Z * 3.2); K.quad("col", q, p - q, Z * 3.2)
    rail((a, y + .2), (-9, y + .2)); rail((9, y + .2), (b, y + .2)); rail((-9, y + .2), (-9, -124)); rail((-9, -124), (9, -124)); rail((9, -124), (9, y + .2))
    K.quad("concrete", (a, y, -3), E * (b - a), Z * (3 + CURB), col=(.6, .58, .62), seg=4)
    K.quad("wood", (-9.2, -124.2, CURB), (18.4, 0, 0), (0, 44.2, 0), col=(.82, .74, .70), seg=1.6)
    for s, o, u in (("s", (-9.2, -124.2, -1), E * 18.4), ("e", (9.2, -124.2, -1), N * 44.2), ("w", (-9.2, -80, -1), S_ * 44.2)): K.quad("wood", o, u, Z * (1 + CURB), col=(.5, .42, .4), seg=4)
    for x in (-8.6, 8.6):
        for q in np.arange(-123, -80, 7): K.tube("wood", (x, q, -4), (x, q, .1), .3, n=8, col=(.4, .33, .3), cap=False)
    PLAN["water"].append((-140, -200, 200, -80)); PLAN["paved"].append((-9, -124, 9, -80))
    for x in (-72, -54, -36, -18, 18, 36, 54, 72): lamp(x, -79.2, 0, 1, (.75, .95, 1), 430)
    for x in (-63, -45, -27, 27, 45, 63): bench(x, -78.6); tree(x + 5, -72.2)
    # the pier: an arch of bulbs, stalls, and room for the big wheel (which turns, so the game adds it)
    for x in (-7.5, 7.5): K.box("metal", (x, -81.5, CURB), (.6, .6, 6.2), col=(.56, .16, .24), seg=1.5)
    K.box("plain", (0, -81.5, 5.6), (16.4, .5, 2.6), col=(.12, .10, .24), bottom=True); K.sign("pier", (7.9, -81.23, 5.75), W * 15.8, Z * 2.3, 1.4); K.sign("pier", (-7.9, -81.77, 5.75), E * 15.8, Z * 2.3, 1.4)
    for i in range(33): K.tube("glow", (-8 + i * .5, -81.5, 8.2), (-8 + i * .5, -81.5, 8.36), .08, n=6, col=[(1, .8, .4), (.4, .95, .9)][i % 2])
    K.light((0, -80.2, 5.0), (1, .8, .5), 420, .8)
    for x, y, s, c, sg in ((-6.6, -88, 1, (.80, .24, .26), "fish"), (6.6, -88, -1, (.22, .48, .62), "win"), (-6.6, -96, 1, (.86, .60, .20), "win"), (6.6, -96, -1, (.42, .24, .56), "fish")):
        K.box("wood", (x, y, CURB), (1.6, 4.0, 1.0), col=np.array(c) * .9, top_mat="wood"); K.box("plain", (x - s * .7, y, CURB), (.12, 4.0, 2.6), col=np.array(c) * .6)
        for q in (-1.95, 1.95): K.box("wood", (x + s * .7, y + q, CURB), (.1, .1, 2.6), col=(.9, .86, .8))
        for i in range(8): K.quad("plain", (x + s * 1.3, y + (-2.0 + i * .5 + (0 if s > 0 else 0)), 2.45), N * .5, np.array([-s * 2.1, 0, .55]), col=c if i % 2 else (.94, .9, .82)); K.quad("plain", (x + s * 1.3, y + (-1.5 + i * .5), 2.44), S_ * .5, np.array([-s * 2.1, 0, .55]), col=np.array(c) * .5 if i % 2 else (.5, .48, .44))
        K.sign(sg, (x + s * .86, y - 1.3 * s, 2.05) if s > 0 else (x + s * .86, y + 1.3, 2.05), N * 2.6 * s, Z * .45, 1.2); K.light((x + s * .5, y, 2.2), WARM, 110, .3)
    for s in (-1, 1):
        K.box("metal", (s * 3.3, -112, CURB), (1.0, 7.0, .4), col=(.3, .2, .4))
        for q in (-1, 1): K.tube("metal", (s * 2.0, -112 + q * 6.0, CURB), (s * 1.6, -112, 15.2), .22, .16, n=8, col=(.62, .24, .42), rows=5)
    for x, y in ((-8, -102), (8, -102), (-8, -120), (8, -120)): K.tube("metal", (x, y, CURB), (x, y, 3.4), .06, n=6, col=iron); K.tube("glow", (x, y, 3.4), (x, y, 3.8), .2, .16, n=10, col=(1, .84, .6)); K.light((x * .9, y, 3.6), (1, .7, .55), 300, .3)
    K.light((0, -112, 5), PINK, 500, 2.0)


def fountain(cx, cy):
    t = lambda rr, z0, z1, c, mat="concrete": K.tube(mat, (cx, cy, z0), (cx, cy, z1), rr, n=32, col=c)
    t(4.6, CURB, .32, (.8, .76, .74)); t(3.9, CURB, .75, (.88, .84, .80)); t(3.5, .5, .77, (.10, .34, .38), "plain"); t(.9, .5, 1.6, (.86, .82, .78)); t(1.7, 1.55, 1.75, (.88, .84, .80)); t(.35, 1.7, 2.6, (.86, .82, .78)); t(.8, 2.55, 2.7, (.88, .84, .80))
    for i in range(10): a_ = i * .6283; K.line("glow", [(cx + np.cos(a_) * (1.7 + .5 * q), cy + np.sin(a_) * (1.7 + .5 * q), 1.7 - 1.0 * q * q) for q in np.linspace(0, 1, 4)], .035, 4, (.45, .75, .85))
    for i in range(6): a_ = i * 1.047; K.tube("glow", (cx + np.cos(a_) * 3.1, cy + np.sin(a_) * 3.1, .78), (cx + np.cos(a_) * 3.1, cy + np.sin(a_) * 3.1, .82), .14, n=8, col=(.7, .95, 1))
    K.light((cx, cy, 2.9), (.6, .9, 1), 70, .8)


def square():
    """In front of Lantern House: a fountain, clipped trees, lanterns, a red carpet."""
    PLAN["paved"].append((84, -26, 108, 26))
    fountain(94.0, 0)
    for x, y in ((87.5, -9), (87.5, 9), (101, -9.5), (101, 9.5), (87.5, -21), (87.5, 21), (101, -21), (101, 21)): lamp(x, y, .6 if x < 90 else -.6, 0, (1, .74, .42), 430)
    for x, y in ((91, 14), (97, 14), (91, -14), (97, -14), (91, 21), (97, 21), (91, -21), (97, -21)): K.box("concrete", (x, y, CURB), (2.0, 2.0, .45), col=(.8, .76, .74)); tree(x, y, 4.2)
    for x, y, a_ in ((94, 14, 0), (94, -14, 0), (94, 6.4, 0), (94, -6.4, 0)): bench(x, y, a_)
    K.quad("plain", (98.8, -1.3, CURB + .014), (9.6, 0, 0), (0, 2.6, 0), col=(.56, .08, .12), seg=.8)
    for s in (-1, 1):
        for i in range(4): x = 99.5 + i * 1.7; K.tube("metal", (x, s * 1.7, CURB), (x, s * 1.7, 1.1), .04, n=6, col=(.9, .7, .34)); K.tube("metal", (x, s * 1.7, CURB), (x, s * 1.7, .2), .16, n=10, col=(.9, .7, .34)); K.line("plain", [(x + 1.7 * q, s * 1.7, 1.05 - .6 * q * (1 - q) * 2) for q in np.linspace(0, 1, 5)], .03, 5, (.56, .08, .14)) if i < 3 else None


LF = CURB + .15                          # floor inside Lantern House
HX0, HX1, HY, HALL = 108., 138., 13., 7.0


def part(axis, at, a, b, h, holes=(), t=.24, m1=("plaster", (1, 1, 1)), m2=("plaster", (1, 1, 1)), z=LF):
    """An inside wall with a face on each side and openings (from, to, bottom, top). axis: the direction it runs."""
    u = E if axis == "x" else N; n = np.cross(u, Z); base = np.array([a, at, z]) if axis == "x" else np.array([at, a, z]); L = b - a
    H = [(p - a, lo, q - p, hi - lo) for p, q, lo, hi in holes]
    K.wall(m1[0], base + n * t / 2, u * L, h, m1[1], H, seg=1.4); K.wall(m2[0], base + u * L - n * t / 2, -u * L, h, m2[1], [(L - l - w, bb, w, k) for l, bb, w, k in H], seg=1.4)
    for l, bb, w, k in H: K.reveal("wood", base + u * l + n * t / 2 + Z * bb, u, w, k, t, (.6, .42, .34))


def lantern_house():
    x0, x1, Y, h = HX0, HX1, HY, HALL; top = 8.0 + 2 * FH; st, dk = (.96, .90, .82), (.20, .10, .10); PLAN["blocks"].append((x0, -Y, x1, Y)); PLAN["house"] = (x0, -Y, x1, Y)
    paper, wine = ("plaster", (.36, .52, .47)), ("plaster", (.44, .26, .34)); teal, white = ("plaster", (.50, .60, .58)), ("plaster", (.90, .88, .84))
    # outside
    K.wall("concrete", (x0, Y, 0), S_ * 2 * Y, top, st, [(Y - 2.0, 0, 4.0, 4.8)], seg=1.6)                                      # front, door on the axis of Marlow St
    K.reveal("concrete", np.array([x0, 2.0, 0]), S_, 4.0, 4.8, .35, (.9, .8, .7))
    K.wall("brick_tan", (x0, -Y, 0), E * (x1 - x0), top, (.9, .84, .8), [(20.0, .3, 1.3, 2.5)], seg=2); K.reveal("concrete", np.array([x0 + 20.0, -Y, .3]), E, 1.3, 2.5, .35, dk)      # fire door, south alley
    K.quad("brick_tan", (x1, Y, 0), W * (x1 - x0), Z * top, col=(.9, .84, .8), seg=2.4)
    K.wall("brick_tan", (x1, -Y, 0), N * 2 * Y, top, (.9, .84, .8), [(Y + 9.0, .3, 1.4, 2.5)], seg=2); K.reveal("concrete", np.array([x1, 9.0, .3]), N, 1.4, 2.5, .35, dk)              # back door, yard
    for o, hu, w in (((x0, Y, 0), S_, 2 * Y), ((x0, -Y, 0), E, x1 - x0), ((x1, Y, 0), W, x1 - x0)): K.glass(o, hu, w, 8.0, 2, FH, st, .35); K.cornice(o, hu, w, top + .2, st); K.box("concrete", np.array(o) + hu * w / 2 + np.cross(hu, Z) * .12 + Z * 7.7, (w, .34, .4), np.arctan2(hu[1], hu[0]), st, bottom=True, seg=3)
    K.quad("roof", (x0, -Y, top), (x1 - x0, 0, 0), (0, 2 * Y, 0), seg=4)
    K.box("concrete", (x0 - 1.7, 0, CURB), (3.4, 25, .15), col=st)                                                                 # step
    for y in (-10.6, -6.9, -3.1, 3.1, 6.9, 10.6): K.tube("concrete", (x0 - 2.5, y, LF), (x0 - 2.5, y, 6.5), .48, .40, n=18, col=st, rows=6); K.box("concrete", (x0 - 2.5, y, LF), (1.3, 1.3, .3), col=st); K.box("concrete", (x0 - 2.5, y, 6.4), (1.2, 1.2, .3), col=st, bottom=True)
    K.box("concrete", (x0 - 1.6, 0, 6.7), (3.2, 25, 1.1), col=st, bottom=True); K.sign("lantern", (x0 - 3.24, 6.4, 6.72 - .0), S_ * 12.8, Z * 1.06 * 1.0, 1.25) if False else (K.box("plain", (x0 - 3.05, 0, 7.8), (.3, 11.4, 2.2), col=(.13, .07, .08)), K.sign("lantern", (x0 - 3.22, 5.6, 7.86), S_ * 11.2, Z * 2.08, 1.35))
    for y in (-8.7, -5.0, 5.0, 8.7): K.quad("glow", (x0 - .04, y + .8, 1.4), S_ * 1.6, Z * 4.0, (0, 0, 1, 1), (.95, .56, .22)); [K.box("metal", (x0 - .08, y + d, 1.4), (.06, .06, 4.0), col=dk) for d in (-.8, 0, .8)]; [K.box("metal", (x0 - .08, y, 1.4 + k), (.06, 1.6, .06), col=dk) for k in (0, 1.3, 2.7, 3.96)]
    for y in (-11.9, 11.9): K.sign("banner", (x0 - .06, y + .8, 1.9), S_ * 1.6, Z * 2.7, .9)
    for y in (-2.7, 2.7): K.tube("metal", (x0 - 1.6, y, 6.6), (x0 - 1.6, y, 5.5), .02, n=4, col=dk, cap=False); K.tube("glow", (x0 - 1.6, y, 4.7), (x0 - 1.6, y, 5.4), .24, .30, n=8, col=(1, .62, .26)); K.box("metal", (x0 - 1.6, y, 5.4), (.7, .7, .1), col=dk, bottom=True); K.box("metal", (x0 - 1.6, y, 4.62), (.5, .5, .08), col=dk, bottom=True); K.light((x0 - 1.8, y, 4.3), (1, .66, .34), 210, .3)
    K.light((x0 - 5, 0, 5.0), (1, .74, .44), 420, .8)
    # floors and ceilings
    a, b, c = x0 + .35, x1 - .35, Y - .35
    for i in range(8):
        for j in range(13): K.quad("concrete", (a + i * 1.956, -c + j * 1.9462, LF), (1.956, 0, 0), (0, 1.9462, 0), col=(.92, .86, .80) if (i + j) % 2 else (.58, .42, .44), seg=1)
    K.quad("plain", (x0, -1.2, LF + .012), (16.0, 0, 0), (0, 2.4, 0), col=(.52, .08, .12), seg=.9); K.quad("concrete", (x0 - .01, -2, LF - .002), (.4, 0, 0), (0, 4, 0), col=(.9, .8, .7))
    K.quad("wood", (124, -c, LF), (b - 124, 0, 0), (0, c - 4, 0), col=(.90, .74, .64)); K.quad("concrete", (131.5, -4, LF), (b - 131.5, 0, 0), (0, 8, 0), col=(.6, .56, .56)); K.quad("concrete", (124, 4, LF), (b - 124, 0, 0), (0, c - 4, 0), col=(.72, .72, .74)); K.quad("concrete", (124, -4, LF), (7.5, 0, 0), (0, 8, 0), col=(.5, .32, .38))
    K.quad("plaster", (a, c, LF + h), (124 - a, 0, 0), (0, -2 * c, 0), col=(.88, .82, .76), seg=2); K.quad("plaster", (124, c, LF + 4.2), (b - 124, 0, 0), (0, -2 * c, 0), col=(.7, .66, .62), seg=2)
    # outer walls, inner face
    K.wall(paper[0], (a, -c, LF), N * 2 * c, h, paper[1], [(c - 2.0, 0, 4.0, 4.5)], seg=1.4); K.quad(*paper[:1], (124, -c, LF), W * (124 - a), Z * h, col=paper[1], seg=1.4); K.quad(paper[0], (a, c, LF), E * (124 - a), Z * h, col=paper[1], seg=1.4)
    K.wall(teal[0], (b, -c, LF), W * (b - 124), 4.2, teal[1], [(b - 129.3, 0, 1.3, 2.5)], seg=1.4); K.quad(white[0], (124, c, LF), E * (b - 124), Z * 4.2, col=white[1], seg=1.4)
    K.quad(teal[0], (b, -4, LF), S_ * (c - 4), Z * 4.2, col=teal[1], seg=1.4); K.quad(white[0], (b, 4, LF), S_ * 8, Z * 4.2, col=white[1], seg=1.4); K.wall(white[0], (b, c, LF), S_ * (c - 4), 4.2, white[1], [(c - 10.4, 0, 1.4, 2.5)], seg=1.4)
    # inside walls: hall | staff room, cat room, office
    part("y", 124, -c, c, h, [(8.0, 9.4, 0, 2.6), (-2.6, 2.6, .8, 4.2)], m1=("plaster", (.8, .76, .72)), m2=paper)
    part("x", 4, 124.12, b, 4.2, [(133.7, 135.1, 0, 2.6)], m1=wine, m2=white); part("x", -4, 124.12, b, 4.2, [(133.7, 135.1, 0, 2.6)], m1=teal, m2=wine)
    part("y", 131.5, -3.88, 3.88, 4.2, [(-.8, .8, 0, 2.7)], m1=white, m2=wine)
    K.quad("col", (124, 2.6, LF + .8), S_ * 5.2, Z * 3.4); K.quad("col", (124, -2.6, LF + .8), N * 5.2, Z * 3.4)                # glass in front of the cat
    for y in (-2.6, 0, 2.6): K.box("metal", (123.86, y, LF + .8), (.1, .1, 3.4), col=(.9, .7, .34))
    for z in (LF + .78, LF + 4.2): K.box("metal", (123.84, 0, z), (.16, 5.4, .1), col=(.9, .7, .34), bottom=True)
    # wood panelling and trim round the hall
    for o, u, L in (((a + .02, -c, LF), N, c - 2.0), ((a + .02, 2.0, LF), N, c - 2.0), ((124, -c + .02, LF), W, 124 - a), ((a, c - .02, LF), E, 124 - a), ((123.86, c, LF), S_, c - 9.4), ((123.86, 8, LF), S_, 5.4), ((123.86, -2.6, LF), S_, c - 2.6)):
        K.quad("wood", np.array(o, float) + np.cross(u, Z) * .03, u * L, Z * 1.05, col=(.62, .42, .38), seg=1.4); K.box("wood", np.array(o, float) + u * L / 2 + np.cross(u, Z) * .06 + Z * 1.05, (L, .12, .08), np.arctan2(u[1], u[0]), (.72, .5, .42), seg=2)
    # pictures
    def picture(name, o, u, w, hh, power=.75):
        n = np.cross(u, Z); m = np.asarray(o, float) + u * w / 2; K.box("wood", m + n * .05 - Z * .10, (w + .22, .1, hh + .22), np.arctan2(u[1], u[0]), (.92, .66, .30), bottom=True, seg=2); K.sign(name, np.asarray(o, float) + n * .115, u * w, Z * hh, power)
        K.box("metal", m + n * .35 + Z * (hh + .35), (.5, .12, .08), np.arctan2(u[1], u[0]), (.9, .7, .34), bottom=True); K.light(m + n * .75 + Z * (hh + .1), (1, .84, .62), 30, .1)
    for i, x in enumerate((111.2, 115.4, 119.6)): picture(f"paint{i}", (x + 1.5 if False else x, c, LF + 1.7), E, 1.5, 2.0); picture(f"paint{(i + 1) % 3}", (x + 1.5, -c, LF + 1.7), W, 1.5, 2.0)
    picture("paint3", (123.84, 6.9, LF + 1.8), S_, 2.4, 1.8); picture("paint3", (123.84, -4.5, LF + 1.8), S_, 2.4, 1.8); picture("paint1", (a + .02, -8.4, LF + 1.9), N, 1.5, 2.0); picture("paint2", (a + .02, 6.6, LF + 1.9), N, 1.5, 2.0)
    K.sign("staff", (123.85, 9.25, LF + 2.75), S_ * 1.1, Z * .42, .9); K.sign("exit", (b - .03, 10.2, LF + 2.7), S_ * 1.0, Z * .38, 1.1); K.sign("exit", (129.2, -c + .03, LF + 2.7), W * 1.0, Z * .38, 1.1)
    # chandeliers
    for y in (-6.5, 6.5, 0):
        m = np.array([115.5, y, LF + 5.2]); K.tube("metal", m, m + Z * 1.8, .02, n=4, col=dk, cap=False)
        for R, z in ((1.05, 0), (.6, .38)):
            for i in range(10 if R > 1 else 6): g = i * 6.283 / (10 if R > 1 else 6); q = m + np.array([np.cos(g) * R, np.sin(g) * R, z]); K.tube("glow", q, q + Z * .2, .05, .03, n=6, col=(1, .82, .5))
            K.line("metal", [m + np.array([np.cos(g) * R, np.sin(g) * R, z]) for g in np.linspace(0, 6.283, 17)], .03, 5, (.9, .7, .34))
        K.light(m - Z * .3, (1, .88, .72), 640, .7)
    # sculptures, benches, the auctioneer's stand
    for x, y, k in ((112, -8.2, 0), (112, 8.2, 1), (119, -9.2, 2), (119, 5.6, 3)):
        K.box("concrete", (x, y, LF), (.9, .9, 1.0), col=(.62, .54, .58)); z = LF + 1.0; g = (.92, .88, .82)
        if k == 0: K.tube("concrete", (x, y, z), (x, y, z + .14), .17, .10, n=18, col=(.5, .44, .46)); rounded(x, y, z + .14, 1, [(0, .11, .10, .13, .9), (.03, .13, .12, .19, .85), (.10, .15, .14, .255, .8), (.19, .15, .14, .265, .8), (.235, .13, .13, .24, .85), (.265, .105, .12, .18, .95), (.295, .085, .10, .125, 1), (.34, .065, .08, .085, 1), (.40, .06, .075, .075, 1)], 0, "plain", g, 24); b = np.load("bust.npz"); q = b["v"] * 1.5; K.add("plain", np.stack([x - q[:, 1], y + q[:, 0], z + .14 + .19 + q[:, 2] - q[:, 2].min()], 1), np.zeros((len(q), 2)), b["f"], g)
        elif k == 1: [K.tube("metal", (x + .3 * np.cos(q), y, z + .45 + .3 * np.sin(q)), (x + .3 * np.cos(q + .5), y + .06, z + .45 + .3 * np.sin(q + .5)), .07, n=8, col=(.86, .62, .30)) for q in np.arange(0, 6.2, .5)]
        elif k == 2: [K.box("plain", (x, y, z + i * .3), (.44 - i * .08, .44 - i * .08, .3), i * .5, [(.2, .5, .5), (.86, .4, .3), (.92, .76, .4)][i]) for i in range(3)]
        else: [K.tube("plain", (x + dx, y, z), (x + dx * .4, y, z + .9), .07, .03, n=7, col=(.14, .12, .18)) for dx in (-.2, .2)]; K.tube("plain", (x, y, z + .85), (x, y, z + 1.1), .13, .09, n=10, col=(.14, .12, .18))
    for x, y in ((115.5, -4.2), (115.5, 4.2)): rounded(x, y, LF, 1, [(.30, 1.0, 1.0, .34, .3), (.46, 1.0, 1.0, .36, .3), (.50, .9, .9, .3, .4)], 0, "plain", (.50, .12, .18), 18); [K.box("metal", (x + d, y, LF), (.06, .5, .3), col=(.9, .7, .34)) for d in (-.8, .8)]
    K.box("wood", (121.6, -7.0, LF), (.6, 1.0, 1.2), col=(.44, .24, .20)); K.box("wood", (121.5, -7.0, LF + 1.2), (.8, 1.2, .06), col=(.56, .32, .26), bottom=True)
    # the cat's room
    K.light((127.8, 0, LF + 3.7), (1, .84, .52), 330, .15); K.light((125.4, -2.4, LF + 3.4), (1, .62, .60), 90, .4); K.light((130.4, 2.4, LF + 3.4), (1, .62, .60), 90, .4)
    for y in (-3.1, 3.1): K.box("plain", (127.8, y, LF), (3.0, .3, 2.6), col=(.30, .16, .26)); K.box("glow", (127.8, y - np.sign(y) * .17, LF + 2.5), (3.0, .04, .05), col=(1, .62, .3))
    K.tube("plain", (127.8, 0, LF), (127.8, 0, LF + .05), 1.5, n=28, col=(.34, .14, .24)); K.tube("glow", (127.8, 0, LF + .012), (127.8, 0, LF + .035), 1.56, n=28, col=(.9, .5, .16), cap=False)
    # passage
    K.light((134.4, 0, LF + 3.4), (.8, .92, 1), 130, .4); K.box("glow", (134.4, 0, LF + 4.1), (.3, 2.4, .06), col=(.8, .92, 1), bottom=True); K.box("wood", (137.2, 0, LF), (.6, 2.2, .8), col=(.4, .24, .2)); K.box("plain", (137.2, .5, LF + .8), (.3, .3, .4), col=(.2, .4, .42))
    # staff room: counters, shelves, crates
    K.box("metal", (127.5, 5.0, LF), (5.0, .9, .95), col=(.7, .7, .74)); K.box("metal", (128.5, 8.6, LF), (3.4, 1.1, .92), col=(.74, .74, .78), top_mat="wood"); K.box("metal", (126, 12.2, LF), (3.2, .7, 2.0), col=(.5, .5, .56))
    for i in range(12): K.box("plain", (125.6 + i * .37, 5.0, LF + .95), (.24, .24, .2 + .2 * (i % 3)), .1 * i, [(.92, .9, .86), (.8, .3, .3), (.3, .5, .5)][i % 3])
    for i in range(6): K.tube("metal", (127.3 + (i % 3) * 1.0, 8.4 + (i // 3) * .42, LF + .92), (127.3 + (i % 3) * 1.0, 8.4 + (i // 3) * .42, LF + .95), .2, n=12, col=(.95, .95, 1))
    for i, (x, y) in enumerate(((132, 12), (133, 12.1), (132.5, 12), (136.8, 6.0), (136.8, 7.0))): K.box("wood", (x, y, LF + (.8 if i == 2 else 0)), (.85, .85, .8), .1 * i, (.86, .7, .54))
    for x, y in ((128.5, 8.6), (134.5, 9.5)): K.light((x, y, LF + 3.6), (.92, .96, 1), 230, .5); K.box("glow", (x, y, LF + 4.1), (1.6, .3, .06), col=(.92, .96, 1), bottom=True)
    # the office
    K.quad("plain", (127, -11, LF + .012), (6, 0, 0), (0, 5, 0), col=(.70, .34, .38)); K.quad("plain", (127.2, -10.8, LF + .016), (5.6, 0, 0), (0, 4.6, 0), col=(.80, .62, .36)); K.quad("plain", (127.4, -10.6, LF + .02), (5.2, 0, 0), (0, 4.2, 0), col=(.62, .30, .36))
    K.box("wood", (130.2, -8.6, LF), (2.6, 1.1, .78), col=(.76, .54, .44)); K.box("wood", (130.2, -8.6, LF + .78), (2.8, 1.3, .06), col=(.56, .32, .24), bottom=True); K.tube("metal", (131.2, -8.5, LF + .84), (131.2, -8.5, LF + 1.2), .03, n=6, col=(.9, .7, .34)); K.tube("glow", (131.2, -8.5, LF + 1.18), (131.2, -8.5, LF + 1.4), .2, .1, n=12, col=(.35, .8, .5)); K.light((131.2, -8.6, LF + 1.8), (1, .82, .5), 80, .2)
    for y in (-11.4, -9.6, -7.8): K.box("wood", (137.3, y, LF), (.5, 1.7, 2.6), col=(.66, .46, .38)); [K.box("plain", (137.02, y - .7 + k * .13, LF + .3 + q * .62), (.2, .1, .3 + .12 * ((k * q) % 3)), col=[(.7, .3, .26), (.24, .42, .44), (.86, .72, .46), (.3, .24, .4)][(k + q) % 4]) for q in range(4) for k in range(11)]
    rounded(126.0, -11.8, LF, 1, [(.1, 1.1, 1.1, .45, .25), (.42, 1.1, 1.1, .45, .25), (.48, 1.0, 1.0, .4, .3)], 0, "plain", (.32, .58, .58), 20); rounded(126.0, -12.2, LF, 1, [(.1, 1.1, 1.1, .16, .3), (.9, 1.1, 1.1, .16, .3), (.96, 1.0, 1.0, .1, .4)], 0, "plain", (.34, .62, .62), 20)
    picture("paint1", (b - .02 - 6.4 + 1.5, -4.14, LF + 1.5), E * -1 * -1, 1.2, 1.6) if False else None; K.light((130, -9.5, LF + 3.7), (1, .90, .74), 420, .5)
    # the yard behind and the two alleys
    pave(108, 13, 138, 19); pave(108, -19, 138, -13); K.quad("asphalt", (138, -19, CURB), (14, 0, 0), (0, 38, 0), tile=5, seg=1.6, col=(1.4, 1.3, 1.35))
    for x, y, n in ((115, 18.95, (0, -1)), (130, 18.95, (0, -1)), (115, -18.95, (0, 1)), (133, -18.95, (0, 1)), (138.05, 11.6, (1, 0)), (138.05, -6, (1, 0)), (151.95, 0, (-1, 0))): wall_lamp(x, y, n, SODIUM if x > 137 else (1, .66, .4), 200)
    dumpster(140, -16.5, 0); dumpster(149.5, 14, 1.57, (.40, .18, .16)); dumpster(126, 17.9, 0)
    for i, (x, y) in enumerate(((150, -10), (150.8, -9), (150.2, -9.4), (139.2, 4.6), (139.2, 5.6), (120, -17.8), (121, -17.9))): K.box("wood", (x, y, CURB + (.8 if i == 2 else 0)), (.85, .85, .8), .15 * i, (.8, .66, .5))
    K.box("metal", (138.2, 1.5, 1.0), (.3, .9, 1.3), col=(.34, .40, .42), bottom=True); K.box("glow", (138.37, 1.5, 1.9), (.03, .2, .2), col=(1, .3, .2), bottom=True); K.tube("metal", (138.12, 1.5, 2.3), (138.12, 1.5, 7.5), .05, n=6, col=(.4, .42, .44), cap=False)
    for x in (112, 118): K.box("plain", (x, 13.1, 1.2), (.1, .1, .1), col=dk)
    K.quad("plain", (127.9, -13.7, CURB + .013), (1.5, 0, 0), (0, .7, 0), col=(.3, .28, .3)); K.box("concrete", (128.65, -13.4, CURB), (1.6, .8, .15), col=(.7, .68, .7)); K.box("concrete", (138.4, 9.7, CURB), (.8, 1.7, .15), col=(.7, .68, .7))


def write(raw, plan, mood, far, zones, grid, **more):
    """raw.npz for bake.py and export.py, and the plan from above. mood: sky overhead, sky low down, how strong, sun strength, colour, towards it. zones: parts of the map that are pieces of their own."""
    mats = sorted({p[0] for p in K.parts}); V, UV, F, C, M = [], [], [], [], []; n = 0
    for m, v, u, f, c in K.parts: V.append(v); UV.append(u); F.append(f + n); C.append(c); M.append(np.full(len(f), mats.index(m))); n += len(v)
    np.savez(raw, v=np.concatenate(V), uv=np.concatenate(UV), f=np.concatenate(F), c=np.concatenate(C), m=np.concatenate(M), mats=np.array(mats), lights=np.array(K.lights), mood=np.array(mood, float), cut=json.dumps(dict(far=far, zones=zones, grid=grid, **more)))
    json.dump({k: v if k == "house" else [[round(q[0], 2), round(-q[3], 2), round(q[2] - q[0], 2), round(q[3] - q[1], 2)] for q in v] for k, v in PLAN.items()} | dict(bins=BINS), open(plan, "w"))
    print("verts", n, "tris", sum(len(f) for f in F), "lights", len(K.lights))


if __name__ == "__main__":
    streets(); buildings(); y0 = fire_escape(); garage(); court(); party((y0 + 6.0, y0 + 7.5)); street_things(); homes(); back_lots(); ring_things(); harbour(); square(); lantern_house(); far_city(); import dress; dress.dress(); import north; north.north()
    PLAN["blocks"] += [(8, 9, 70, 25), (-70, 9, -8, 25), (-70, -25, -8, -9), (52, -25, 70, -9), (8, 25, 24, 56), (-24, 25, -8, 56), (8, -56, 24, -25), (-24, -56, -8, -25)]
    write(sys.argv[1], sys.argv[2], mood=[.40, .38, .80, .40, .38, .80, .85, .7, .55, .62, 1, .505, -.481, .717], far=(28, -10, 166),
          zones=dict(roof=(5, 27, 8, 26, 17.3, 99), garage=(8.2, 27.8, -24.8, -9.3, -9, 6.7), house=(108.3, 137.7, -12.7, 12.7, -9, 7.4)), grid=(-104, -126, 34, 36, 8, 11), near=(-110, 180, 60, 262))
