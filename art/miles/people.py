"""The people of Westbrook: a police officer and a man on Miles's base, a woman on the woman's base, each with several looks.
Usage: people.py <officer|guy|lady|suit|blazer> <output folder>   (suit and blazer: the Lantern House, Elena, and a stranger)"""
import sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import build, hair, head, limbs, outfit, paint, woman
from sdf import *

WHO, OUT = sys.argv[1], sys.argv[2]
to_head, lay, edge = build.to_head, paint.lay, paint.edge
COP, LADY, SUIT, BLAZER = WHO == "officer", WHO in ("lady", "blazer"), WHO == "suit", WHO == "blazer"; TRIM = COP or SUIT
NAVY, SKY, INK, SILVER = (np.array(c, float) for c in ((30, 38, 74), (120, 160, 206), (20, 20, 28), (204, 208, 220)))

# ---- shapes -------------------------------------------------------------------------------------------------------------
if TRIM:
    outfit.TORSO = rows([(100, 15.6, -12.2, 11.8, 2.4), (105, 16.6, -14.4, 12.2, 2.4), (112, 17.6, -15.6, 12.6, 2.4), (121, 18.4, -14.8, 13.2, 2.5), (131, 19.0, -13.4, 13.6, 2.5), (140, 19.4, -12.2, 13.2, 2.4),
                         (146, 19.0, -11.0, 12.2, 2.3), (150, 16.6, -9.8, 10.8, 2.2), (154, 12.2, -8.4, 9.2, 2.1), (158, 7.6, -6.8, 7.8, 2.0)])
    outfit.SLEEVE = rows([(-.5, 7.9), (0, 8.2), (.45, 7.6), (.85, 6.9), (1.1, 6.6), (1.45, 6.0), (1.8, 5.4), (2.05, 5.1)])
elif LADY:
    outfit.TORSO = rows([(100, 15.6, -10.4, 12.2, 2.3), (106, 14.9, -10.0, 11.8, 2.3), (112, 13.8, -9.4, 10.8, 2.25), (118, 12.9, -9.0, 9.9, 2.2), (124, 12.8, -9.2, 9.7, 2.2), (130, 13.9, -9.9, 10.2, 2.25), (137, 15.6, -10.4, 11.0, 2.3), (143, 16.6, -9.9, 11.0, 2.3), (147, 15.8, -8.8, 10.2, 2.2),
                         (150.5, 13.0, -7.4, 9.2, 2.1), (154, 9.2, -6.0, 8.2, 2.0), (158, 6.2, -4.8, 7.2, 2.0)])
    outfit.SLEEVE = rows([(-.5, 6.3), (0, 6.7), (.45, 6.2), (.85, 5.7), (1.1, 5.6), (1.45, 5.3), (1.8, 4.7), (2.05, 4.5)])
    outfit.HIPS = rows([(74, 9.0, -6.0, 6.5, 2.2), (80, 15.4, -10.2, 12.2, 2.4), (86, 17.0, -10.8, 13.6, 2.4), (92, 16.8, -10.6, 13.6, 2.3), (97, 15.6, -10.0, 12.2, 2.3), (101, 14.0, -9.4, 10.8, 2.3), (105, 13.4, -9.0, 10.2, 2.3)])
    build.IRIS = .82; head.EYE, head.EYE_R, head.EYE_W, head.BALL = woman.EYE, woman.EYE_R, woman.EYE_W, woman.BALL
if TRIM or LADY:
    k = 1.0 if TRIM else .86
    outfit.LEG = rows([(z, cx, cy, w * q, h * q) for (z, cx, cy, w, h), q in zip([(15.5, 14.3, 2.0, 7.2, 8.4), (22, 14.2, 1.5, 7.8, 9.0), (30, 13.9, 1.0, 8.2, 9.5), (46, 12.8, .4, 8.5, 9.9), (56, 11.9, .1, 8.9, 10.4), (68, 10.8, .3, 9.4, 11.2),
                       (80, 10.0, .7, 10.2, 12.2), (90, 8.9, .8, 9.9, 12.5), (98, 8.2, .6, 9.3, 12.2), (104, 7.8, .4, 8.8, 11.6)], [k] * 5 + [(k + 1) / 2, .97, 1, 1, 1])])
    outfit.FOLD = .35
build.MARKS = dict(mole=0.0, jaw=1.6 if COP else .6)
JAW, NECK = (.10, .06) if COP else (.04, .02) if SUIT else (-.05, -.08)


def slim(p):
    """Reshapes Miles's head: jaw and neck wider or narrower, eyes and nose untouched."""
    x, y, z = p; k = 1 + JAW * step(-2.5, -9, z); n = step(-11.5, -14.5, z); k = k * (1 - n) + (1 + NECK) * n
    return [x / k, np.where(n > 0, 2 + (y - 2) / (1 + (k - 1) * n), y), z]


face = (lambda p: woman.head(to_head(p)) * build.HS) if LADY else lambda p: head.head(slim(to_head(p))) * .92
sc = lambda f: (lambda p: f(to_head(p)) * build.HS)


def top(p):
    d = outfit.jacket_form(p)
    if not TRIM and not BLAZER: d = d - .22 * step(110.2, 109.6, p[2]) * (np.abs(p[0]) < 22) * np.cos(np.arctan2(p[0], -p[1]) * 40) * .6
    if LADY: d = smin(d, woman.bust(p, .9), 3.0)
    d = smax(d, (p[2] + .52 * np.abs(p[0]) - (159.6 if TRIM else 158.2)) * .88, 3.0)          # shoulders slope down from the neck
    d = smax(d, -ellipsoid(p, (0, -.4, 161.5), (9.8, 11.0, 11.5) if LADY else (8.4, 9.4, 8.0)), .6)
    if COP:                                                    # pocket flaps and shoulder straps stand out a little
        ax, y, z = np.abs(p[0]), p[1], p[2]
        for m in (np.minimum(np.minimum(4.3 - np.abs(ax - 9.6), 1.9 - np.abs(z - 136.2 + .10 * np.abs(ax - 9.6))), -y), np.minimum(np.minimum(2.1 - np.abs(y - .8), ax - 9.5), np.minimum(18.5 - ax, z - 146))): d = d - .32 * step(-.1, .1, m)
        return smax(d, 101 - z, .3)
    if SUIT: return smax(d, 100.5 - p[2], .3)
    return smax(d, np.where(np.abs(p[0]) < 24, 104.5 - p[2], -9), .3)


def collar(p):
    x, y, z = p
    a = np.abs(np.arctan2(x, -y)); r = np.sqrt((x / 8.3) ** 2 + ((y - .4) / 8.8) ** 2 + 1e-6); lean = (z - 156) * .16
    d = np.abs((r - 1) * 8.4 + lean) - .60
    d = smax(d, np.maximum(150.5 - z, z - 157.4 - .9 * step(1.2, 2.6, a) + 2.6 * step(.5, .12, a)), .4)
    wing = np.maximum(np.abs((r - 1) * 8.4 - 1.0 + (z - 154) * .34) - .42, np.maximum(150.4 - z + 3.4 * step(.25, .9, np.abs(a - .35)), z - 156.6))      # folded points at the front
    return smin(d, np.maximum(wing, np.maximum(a - 1.9, .16 - a)), .3)


def belt(p):
    x, y, z = p; B = rows([(98, 17.5, -13.0, 13.2, 2.4), (106, 17.3, -13.6, 13.0, 2.4)])
    d = np.maximum(outfit.section(p, B), np.abs(z - 102.4) - 2.4)
    for bx, by, s in ((-14.6, -8.5, (2.4, 2.2, 3.4)), (14.8, -8.0, (2.6, 2.2, 3.0)), (-18.6, 1.5, (1.8, 3.0, 5.2)), (18.4, 2.5, (1.7, 2.4, 3.6)), (9.5, 13.4, (3.0, 1.8, 2.8)), (0, -14.0, (2.6, .9, 2.0))): d = np.minimum(d, box(p, (bx, by, 101.4), s, .6))
    d = np.minimum(d, capsule(p, (-19.4, 1.5, 106), (-19.4, 1.5, 113.5), .35))                 # radio aerial
    return d


def policehat(p):
    x, y, z = p; zt = z - .09 * y; pw = lambda w, h, c: (np.abs(x / w) ** 2.2 + np.abs((y - c) / h) ** 2.2 + 1e-6) ** (1 / 2.2) - 1
    band = np.maximum(pw(8.05, 9.7, .6) * 8.0, np.abs(zt - 7.0) - 2.1)
    T = rows([(8.2, 8.0, 9.7), (9.4, 9.6, 11.0), (10.6, 10.7, 11.9), (11.8, 10.3, 11.5), (13.0, 7.6, 8.8), (14.0, 2.0, 3.0)]); w, h = T(np.clip(zt + .10 * np.maximum(-y - 3, 0) * 0, 8.2, 14.0)); crown = np.maximum((np.sqrt((x / w) ** 2 + ((y - .5) / h) ** 2 + 1e-6) - 1) * np.minimum(w, h) * .8, np.maximum(8.3 - zt, zt - 13.4))
    crown = crown - .12 * np.exp(-((zt - 10.7) / .16) ** 2)
    peak = np.sqrt((x / 7.7) ** 2 + ((y + 6.6) / 7.4) ** 2 + 1e-6); s = 5.35 + .30 * (y + 8) - .035 * x * x
    visor = np.maximum(np.maximum((peak - 1) * 7, np.abs(z - s) * .9 - .26), y + 5.5)
    badge = box(p, (0, -10.4, 9.7), (1.5, .5, 1.7), .5)
    return np.minimum(np.minimum(smin(band, crown, .4), visor), badge)


def beanie(p):
    x, y, z = p; zt = z - .16 * y; a = np.arctan2(x, y); d = ellipsoid(p, (0, 1.0, 5.2), (8.5, 10.2, 9.0)) - .14 * np.cos(a * 34) * step(12.5, 9, z)
    roll = np.maximum(np.abs((np.sqrt((x / 8.5) ** 2 + ((y - 1) / 10.2) ** 2 + 1e-6) - 1) * 8.6 - .35) - .75, np.abs(zt - 4.6) - 1.9) - .10 * np.cos(a * 34)
    return smin(smax(d, 3.2 - zt, .3), roll, .3)


def bob(p):
    x, y, z = p; a = np.arctan2(x, y); wave = .22 * np.cos(a * 19 + .35 * np.sin(z * .5)) + .10 * np.cos(a * 47)
    d = ellipsoid(p, (0, 1.0, 3.4), (8.9, 10.4, 9.5)); low = np.maximum((np.sqrt((x / (8.9 + .10 * np.maximum(-z, 0))) ** 2 + ((y - 1.4) / 10.0) ** 2 + 1e-6) - 1) * 8.9, z - 3.4)
    d = smax(smin(d, low, .6) + wave * .6, -9.8 - z + .25 * np.cos(a * 11), .9)
    gap = np.maximum(np.maximum(np.abs(x) - 6.7 + .10 * np.maximum(z, 0), y + 1.5), z - 5.0 + .30 * (x + 2.0) * step(-6, 6, x))
    d = smax(d, -gap, .7)
    return smax(d, -(ellipsoid(p, (0, .8, 0), (7.6, 9.0, 10.5))), .3)


def short(p):
    return hair.cap(p) - .30 - .10 * np.cos(np.arctan2(p[0], p[1]) * 30)


def tash(p):
    x, y, z = p; ax = np.abs(x); c = -4.75 - .10 * ax - .055 * ax * ax
    return np.maximum(np.maximum(np.abs(z - c) - .62 * (1 - (ax / 4.1) ** 2.4).clip(0) ** .6, ax - 4.0), np.abs(y + 9.0 - .085 * ax * ax) - .75) * .8


# ---- paint --------------------------------------------------------------------------------------------------------------
def words(text, w, h, size):
    im = Image.new("L", (w, h)); ImageDraw.Draw(im).text((w / 2, h / 2), text, fill=255, font=ImageFont.truetype("../westbrook/fonts/" + FONT, size), anchor="mm"); return np.asarray(im, float) / 255


def shield(u, v, r):
    return np.minimum(r - np.abs(u) - np.maximum(-v, 0) * .55 * (np.abs(u) + .6) / r, np.minimum(r * 1.05 - v - .25 * np.abs(u), v + r * 1.35))


LOOKS = dict(officer=[((196, 140, 108), (84, 74, 70)), ((116, 72, 52), (34, 28, 30)), ((222, 172, 140), (150, 92, 54))],                    # skin, hair
             guy=[((150, 98, 68), (30, 24, 26), (196, 92, 44), (238, 214, 170), (58, 62, 78)), ((224, 178, 148), (92, 62, 42), (62, 116, 112), (232, 226, 210), (66, 60, 58)), ((104, 66, 50), (24, 20, 22), (182, 178, 176), (64, 84, 140), (40, 44, 58)),
                  ((186, 132, 98), (44, 30, 26), (122, 44, 60), (230, 206, 176), (46, 48, 56)), ((92, 58, 44), (20, 18, 20), (238, 190, 70), (40, 40, 52), (70, 74, 92)), ((210, 158, 124), (120, 80, 48), (54, 64, 84), (212, 120, 80), (88, 78, 66)),
                  ((122, 78, 56), (26, 22, 24), (34, 34, 42), (208, 60, 66), (120, 110, 100)), ((236, 194, 164), (178, 132, 74), (206, 208, 214), (58, 110, 186), (52, 58, 84)), ((82, 52, 40), (18, 16, 18), (112, 60, 168), (244, 206, 92), (34, 34, 42)),
                  ((170, 118, 84), (36, 26, 24), (230, 112, 120), (250, 238, 226), (72, 84, 112)), ((200, 150, 112), (60, 40, 30), (40, 120, 176), (236, 236, 236), (150, 136, 112)), ((112, 72, 54), (28, 22, 24), (86, 120, 70), (30, 34, 34), (98, 78, 58))],
             lady=[((140, 90, 64), (34, 22, 26), (190, 58, 74), (236, 196, 92), (44, 48, 66)), ((230, 184, 156), (150, 66, 40), (66, 96, 62), (232, 220, 200), (92, 100, 122)), ((196, 146, 112), (26, 24, 32), (232, 186, 74), (92, 60, 128), (34, 32, 44)),
                   ((88, 54, 42), (18, 16, 20), (120, 196, 190), (250, 238, 214), (58, 58, 86)), ((214, 162, 128), (96, 58, 38), (150, 110, 190), (244, 228, 238), (120, 116, 122)), ((170, 114, 82), (52, 30, 30), (244, 240, 230), (206, 70, 60), (40, 42, 50)),
                   ((104, 66, 50), (24, 18, 22), (222, 84, 148), (250, 220, 236), (46, 46, 60)), ((238, 198, 172), (206, 160, 88), (52, 60, 110), (236, 214, 130), (180, 176, 172)), ((150, 100, 72), (112, 36, 52), (32, 32, 40), (92, 216, 206), (66, 72, 104)),
                   ((78, 48, 38), (16, 14, 18), (240, 128, 60), (255, 236, 206), (52, 46, 56)), ((206, 156, 124), (40, 30, 44), (164, 34, 52), (232, 226, 220), (28, 30, 40)), ((184, 130, 98), (74, 46, 96), (182, 214, 120), (60, 66, 60), (90, 98, 126))])
LOOKS["suit"] = [((104, 66, 50), (24, 20, 22), (46, 43, 58), (232, 180, 84), (34, 32, 44), "coat", (26, 25, 32)), ((224, 178, 148), (96, 66, 44), (46, 43, 58), (232, 180, 84), (34, 32, 44), "coat", (26, 25, 32)),
                 ((170, 118, 84), (30, 24, 24), (46, 43, 58), (232, 180, 84), (34, 32, 44), "coat", (26, 25, 32)), ((92, 58, 44), (20, 18, 20), (126, 26, 52), (232, 180, 84), (38, 32, 42), "vest", (240, 234, 226)),
                 ((236, 194, 164), (178, 132, 74), (126, 26, 52), (232, 180, 84), (38, 32, 42), "vest", (240, 234, 226)), ((232, 196, 172), (206, 208, 216), (196, 202, 214), (120, 128, 146), (178, 184, 198), "coat", (244, 246, 250))]
LOOKS["blazer"] = [((222, 178, 150), (212, 212, 224), (240, 230, 208), (226, 176, 82), (232, 222, 200), "coat", (52, 44, 60)), ((140, 90, 64), (34, 22, 26), (126, 26, 52), (232, 180, 84), (38, 32, 42), "vest", (240, 234, 226)),
                   ((230, 184, 156), (150, 66, 40), (126, 26, 52), (232, 180, 84), (38, 32, 42), "vest", (240, 234, 226)), ((206, 150, 116), (26, 22, 28), (34, 44, 84), (128, 30, 56), (226, 216, 198), "coat", (128, 30, 56))]
LOOKS = LOOKS[WHO]
FONT = [f for f in __import__("os").listdir("../westbrook/fonts") if f.endswith(".ttf")]; FONT = next((f for f in FONT if "Bungee" in f or "Anton" in f or "Oswald" in f or "Black" in f), FONT[0])
BACK = words("POLICE", 400, 110, 100) if COP else None


def look(skin, locks, cloth=None, trim=None, legs=None, cut=None, shirt=None):
    skin, locks = np.array(skin, float), np.array(locks, float)
    def go(name, p):
        x, y, z = p.T; ax = np.abs(x); base = name.rstrip("L") if name in ("handL", "shoeL") else name; flat = lambda c: np.tile(np.asarray(c, float), (len(p), 1))
        if base == "head":
            q = (p - build.HO) / build.HS
            if LADY: return woman.face_paint(q, skin, lip=skin * .45 + np.array([70, 14, 18.]), hairy=step(.9, .3, bob(q.T)), locks=locks * .8)
            w = np.stack(slim(q.T), 1); c = build.colour("head", w * build.HS + build.HO) / paint.SKIN; c = np.clip(c, 0, 1.35); c = c ** (1.0 if skin.sum() < 330 else .82) * skin
            return lay(c, step(.35, .10, hair.cap(w.T)), locks * .8)
        if base == "figure": return woman.neck_shade(flat(skin), (p - build.HO) / build.HS, skin)
        if base == "hand": return paint.hand(p) * (skin / paint.SKIN)
        if base == "hair":
            q = (p - build.HO) / build.HS; a = np.arctan2(q[:, 0], q[:, 1]); s = .5 + .5 * np.cos(a * 47 + .8 * np.sin(q[:, 2] * .7)); return locks * (.78 + .34 * s + .10 * np.cos(a * 130))[:, None]
        if base == "shoe": return lay(flat(INK * 1.2), edge(3.0 - z), INK * .7) if TRIM or BLAZER else lay(lay(flat(trim), edge(limbs.shoe_zones(*limbs.shoe_frame([ax, y, z]))["guard"]), cloth), edge(4.4 - z), (232, 226, 214))
        if base == "belt": return lay(flat(INK), step(.1, .3, np.minimum(2.6 - ax, 2.0 - np.abs(z - 101.4))) * (y < -13.4), SILVER * .9)
        if base == "hat":
            q = (p - build.HO) / build.HS; a, b, c_ = q.T
            if not COP: return lay(flat(trim), step(.0, .4, 1.0 - np.abs(a)) * step(-.3, .3, 1.0 - np.abs(c_ - .16 * b - 4.6)) * (b < 0), cloth)
            zt = c_ - .09 * b; c = lay(flat(NAVY), edge(9.0 - zt), INK); c = lay(c, edge(np.minimum(zt - 6.3, 7.6 - zt)) * (b > -10.0), SKY * .8)
            c = lay(c, ((b < -8.2) & (zt < 5.9)).astype(float), INK * .8); c = lay(c, edge(np.minimum(1.5 - np.abs(a), 1.8 - np.abs(c_ - 9.7))) * (b < -9.6), NAVY * .8); s = shield(a, c_ - 9.75, 1.45) - 9 * (b > -9.6); c = lay(c, edge(s), SILVER); return lay(c, edge(paint.star(a, c_ - 9.75, 1.2) - 9 * (b > -9.6), .08), (238, 196, 90))
        if base == "jeans":
            if COP: c = flat(NAVY * .82); u, w_, _, _ = outfit.leg_coords(p.T); return lay(c, edge(.95 - np.abs(w_ - .6)) * (u > 0), SKY * .75)
            if cut: c = flat(np.array(legs, float)); u, w_, _, _ = outfit.leg_coords(p.T); c = lay(c, edge(.5 - np.abs(w_ - .6)) * (u > 0), np.array(trim, float) * .9); return lay(c, edge(.16 - ax, .06) * (y < 0), c * .8)
            return outfit_denim(p) / np.array([54, 58, 72.]) * np.array(legs, float)
        if base == "collar": return flat(NAVY * .9 if COP else np.array(shirt, float))
        if base == "hood": return flat(np.array(cloth, float) * .92)
        t, r, a = outfit.arm(p.T); sl = ((r - outfit.SLEEVE(t)[0]) < outfit.section(p.T, outfit.TORSO)) & (ax > 15)
        if COP:
            c = flat(NAVY); front = (y < 0) & ~sl
            c = lay(c, edge(1.9 - np.abs(x) - .5 * step(150, 146, z) * 0 - .09 * (z - 118).clip(-20, 30) * -.0 - .5) * front * (z > 116), INK)                                    # tie
            c = lay(c, edge(.16 - np.abs(ax - 2.3), .06) * front, NAVY * .6)
            c = lay(c, edge(.45 - np.hypot(ax - 9.6, z - 135.4)) * front, SILVER); c = lay(c, edge(.14 - np.abs(np.maximum(np.abs(ax - 9.6) - 4.3, np.abs(z - 132.6) - 5.4)), .06) * front, NAVY * .6)
            s = shield(x - 9.2, z - 142.4, 2.3) * front - 9 * ~front; c = lay(c, edge(s), SILVER); c = lay(c, edge(s - .55), SILVER * .72); c = lay(c, edge(paint.star(x - 9.2, z - 142.4, 1.5)) * front, (238, 208, 120))
            c = lay(c, edge(np.minimum(3.4 - np.abs(x + 9.4), .8 - np.abs(z - 140.6))) * front, SILVER)                                                                      # name plate
            s = shield((a + .15) * 7.6, (.36 - t) * 27, 3.4) - 9 * ~sl; c = lay(c, edge(s), SKY); c = lay(c, edge(s - .5), NAVY * .8); c = lay(c, edge(paint.star((a + .15) * 7.6, (.36 - t) * 27, 2.0)) * sl, SILVER)
            i, j = ((15.5 - x) / 31 * 400).astype(int), ((140 - z) / 8.5 * 110).astype(int); ok = (y > 4) & ~sl & (i >= 0) & (i < 400) & (j >= 0) & (j < 110)
            c = lay(c, np.where(ok, BACK[j.clip(0, 109), i.clip(0, 399)], 0), (226, 230, 238)); return lay(c, edge((t - 1.84) * 25) * sl, NAVY * .7)
        body, tr = np.array(cloth, float), np.array(trim, float); c = flat(body)
        if cut:                                                  # a coat with lapels, or a waistcoat over shirt sleeves
            white = np.array(shirt, float); front = (y < 1) & ~sl; vee = .175 * (z - 117.5) - ax; lap = np.minimum(vee + 3.0 - .09 * (z - 117.5), z - 118.5)
            if cut == "vest": c = np.where(sl[:, None] | ((z > 146) & (ax > 9))[:, None], white, c); c = lay(c, edge(.5 - np.abs(vee)) * front * (z > 117), tr)
            else: c = lay(c, edge(lap) * front, body * .80); c = lay(c, edge(.14 - np.abs(lap), .06) * front, tr); c = lay(c, edge((t - 1.62) * 25) * sl, body * .8); c = lay(c, edge(.3 - np.abs(t - 1.62) * 25) * sl, tr)
            c = lay(c, edge(vee) * front * (z > 117), white)
            tie = np.minimum(1.35 + .035 * (z - 130) * -1 - ax, z - 118); knot = np.minimum(1.0 + .55 * ax - np.abs(z - 151.2), 3.2 - ax)
            if not BLAZER: c = lay(c, edge(knot if cut == "vest" else tie) * front * (z > 118), body * .7 if cut == "vest" else tr * .9)
            for h in (114.0, 109.0, 104.4): c = lay(c, edge(.55 - np.hypot(ax, z - h)) * front, tr)
            c = lay(c, edge(.12 - np.abs(ax), .06) * front * (z < 117.5), body * .6)
            if cut == "coat": c = lay(c, edge(np.minimum(2.1 - np.abs(x - 8.8), 1.0 - np.abs(z - 134.4 - .25 * (x - 8.8)))) * front, tr if BLAZER else white * .9)
            c = lay(c, edge(np.minimum(3.0 - np.abs(ax - 9.4), .45 - np.abs(z - 109.6))) * front, body * .66)
            return lay(c, edge((t - 1.86) * 25) * sl, white if cut == "coat" else tr)
        if LADY: c = lay(c, edge(.18 - np.abs((z - 104) % 7.4 - 3.7), .08) * ~sl, body * .62); c = lay(c, edge(.18 - np.abs((t * 27) % 7.4 - 3.7), .08) * sl, body * .62); c = lay(c, edge(.8 - ax) * (y < 0) * ~sl, tr)
        else: c = lay(c, edge(np.minimum(z - 126, 136 - z)) * ~sl, tr); c = lay(c, edge(np.minimum(z - 130, 132 - z)) * ~sl, body * .55); c = lay(c, edge(np.minimum((t - .52) * 26, (.90 - t) * 26)) * sl, tr); c = lay(c, edge(np.minimum((t - .68) * 26, (.75 - t) * 26)) * sl, body * .55)
        c = lay(c, edge(110 - z) * ~sl, body * .7); return lay(c, edge((t - 1.82) * 25) * sl, body * .7)
    return go


outfit_denim = lambda p: paint.jeans(p) if not COP else None


def main():
    t0 = time.time()
    P = dict(jacket=(4600, top, 1.15, 0), collar=(900, collar, .9, 0), jeans=(3200, outfit.jeans, .85, 0), head=(6400, face, 1.9, 0), hair=(1700 if LADY else 900, sc(bob if LADY else short), .7, 0),
             handL=(1000, limbs.hand, 1.0, 1), shoeL=(1100, (lambda p: limbs.shoe(p, False)) if TRIM or BLAZER else limbs.shoe, .8, 1))
    B = dict(jacket=(-51, 51, -18, 19, 93, 161, .55), collar=(-14, 14, -15, 14, 145, 161, .3), jeans=(-30, 30, -18, 19, 14.5, 105.5, .6), hair=(-11.5, 11.5, -13, 16, 152, 186, .3), hat=(-13, 13, -19, 16, 172, 188, .3), belt=(-23, 23, -18, 18, 94, 115, .35))
    if not LADY and not SUIT: P["hat"] = (1500, sc(policehat if COP else beanie), 1.0, 0)
    if COP: P["belt"] = (1500, belt, .7, 0)
    if LADY: del P["collar"]; P["figure"] = (900, woman.figure, .8, 0); B["figure"] = (-16, 16, -13, 13, 107, 160, .5)
    if WHO == "guy": del P["collar"]; P["hood"] = (1500, outfit.hood, .8, 0); B["hood"] = (-19, 19, -17, 21, 139, 169, .45)
    tip = limbs.W0 + limbs.L * 21; lo, hi = np.minimum(limbs.WR, tip) - 6.5, np.maximum(limbs.WR, tip) + 5.5
    B.update(handL=(lo[0] - 1, hi[0], lo[1] - 3, hi[1], lo[2], hi[2], .25), shoeL=(5, 25, -24, 14, -.6, 20.5, .35), head=(-9.8, 9.8, -14.5, 12, 151, 184, .22))
    small = dict(brow=(woman.brow if LADY else head.brow, -6.9, 6.9, -10.5, -3, .9, 4.4, .16, 420, 1.0), lash=(woman.lash if LADY else head.lash, -7.4, 7.4, -8.4, -3.6, -1.2, 2.6, .09, 600, .35))
    if COP: small["tash"] = (tash, -4.4, 4.4, -11, -6.8, -7, -3.8, .16, 500, 1.0)
    d = {}
    def carve(k):
        if k == "head" and LADY:                                                 # fine around the features only
            h = .19; xs = spaced(0, 10.6, h * 1.6, (0, 6.6, h)); xs = np.r_[-xs[:0:-1], xs]; v, f = mesh(woman.head, xs, spaced(-12, 11, h * 1.8, (-11, -6.6, h)), spaced(-19, 13, h * 1.7, (-7.8, 1.6, h * .75))); return k, (woman.close_mouth(v) * build.HS + build.HO, f)
        *b, h = B[k]; return k, mesh(P[k][1], *(np.arange(b[i], b[i + 1] + h, h, np.float32) for i in (0, 2, 4)))
    with ThreadPoolExecutor(2) as ex:
        for k, (v, f) in ex.map(carve, P): d[k + "_v"], d[k + "_f"] = v, f; print(k, len(f), end=" ")
    def extras(add, smooth):
        for k, (fn, *b, h, n, tone) in small.items():
            v, f = mesh(fn, *(np.arange(b[i], b[i + 1] + h, h, np.float32) for i in (0, 2, 4))); v, f = build.thin(v * build.HS + build.HO, f, n); add("dark", k, v, f, smooth(v, f), None, (np.array(LOOKS[0][1], float) * tone * .85 / 255) ** 2.2)
    build.make(d, P, {f"_{i}": look(*l) for i, l in enumerate(LOOKS)}, extras, OUT + WHO, 1024); print(WHO, round(time.time() - t0), "s")


main()
