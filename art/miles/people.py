"""Everybody else: a police officer and a man on Miles's base, a woman on the woman's base, each with several looks.
Usage: people.py <officer|guy|lady|suit|blazer|shore|sun|vincent|rex|mom|dad> <output folder>   (suit and blazer: the Lantern House, Elena, and a stranger; shore and sun: Miami; rex, and the last few of the rest: Los Angeles)"""
import sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import build, hair, head, limbs, outfit, paint, woman
from sdf import *

WHO, OUT = sys.argv[1], sys.argv[2]
to_head, lay, edge = build.to_head, paint.lay, paint.edge
MOM, DAD = WHO == "mom", WHO == "dad"; COP, LADY, SUIT, BLAZER = WHO == "officer", WHO in ("lady", "blazer", "sun", "mom"), WHO in ("suit", "vincent", "rex", "dad"), WHO in ("blazer", "mom"); TRIM = COP or SUIT
SHORE, SUN, BOSS = WHO == "shore", WHO == "sun", WHO in ("vincent", "rex"); REX = WHO == "rex"; SLEEVE_ENDS, SHORTS_END = (.71, 50.4) if SHORE else (.24, 60.4)      # where the cloth stops and the arm, or the leg, begins
NAVY, SKY, INK, SILVER = (np.array(c, float) for c in ((30, 38, 74), (120, 160, 206), (20, 20, 28), (204, 208, 220)))

# ---- shapes -------------------------------------------------------------------------------------------------------------
if TRIM or SHORE:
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
if SHORE or SUN:
    k, e = (1.0, SHORTS_END) if SHORE else (.80, SHORTS_END); LG = outfit.LEG if SUN else None
    outfit.SLEEVE = rows([(-.5, 8.0), (0, 8.3), (.45, 8.2), (.69, 8.3), (.73, 5.0), (1.0, 4.7), (1.25, 4.9), (1.6, 4.1), (1.85, 3.6), (2.05, 3.5)] if SHORE else [(-.5, 5.4), (0, 5.6), (.22, 5.2), (.27, 4.5), (.6, 4.2), (1.0, 3.9), (1.25, 4.0), (1.6, 3.5), (1.85, 3.2), (2.05, 3.1)])
    bare = [(15.5, 14.2, 2.2, 4.3 * k, 5.0 * k), (22, 14.1, 2.0, 4.6 * k, 5.4 * k), (33, 13.5, 1.9, 6.0 * k, 7.0 * k), (41, 13.0, 1.4, 5.9 * k, 6.7 * k), (48, 12.4, .4, 6.0 * k, 6.7 * k)] + ([] if SHORE else [(56, 11.7, .4, 6.9 * k, 7.8 * k)])
    outfit.LEG = rows(bare + [(e - .9, 12.2 - .06 * (e - 50), .3, (6.4 if SHORE else 7.6) * k, (7.0 if SHORE else 8.4) * k), (e + .9, 12.1 - .06 * (e - 50), .3, 9.2 if SHORE else 8.6, 10.6 if SHORE else 10.2), (68, 10.8, .3, 9.6 if SHORE else 9.4, 11.4), (80, 10.0, .7, 10.2, 12.2), (90, 8.9, .8, 9.9, 12.5), (98, 8.2, .6, 9.3, 12.2), (104, 7.8, .4, 8.8, 11.6)])
    outfit.FOLD = .10
build.MARKS = dict(mole=0.0, jaw=1.6 if COP else .6)
JAW, NECK = (.10, .06) if COP else (-.05, -.05) if BOSS else (.04, .02) if SUIT else (.06, .03) if SHORE else (-.05, -.08)


def slim(p):
    """Reshapes Miles's head: jaw and neck wider or narrower, eyes and nose untouched."""
    x, y, z = p; k = 1 + JAW * step(-2.5, -9, z); n = step(-11.5, -14.5, z); k = k * (1 - n) + (1 + NECK) * n
    return [x / k, np.where(n > 0, 2 + (y - 2) / (1 + (k - 1) * n), y), z]


face = (lambda p: woman.head(to_head(p)) * build.HS) if LADY else lambda p: head.head(slim(to_head(p))) * .92
sc = lambda f: (lambda p: f(to_head(p)) * build.HS)


def top(p):
    d = outfit.jacket_form(p)
    if WHO in ("guy", "lady"): d = d - .22 * step(110.2, 109.6, p[2]) * (np.abs(p[0]) < 22) * np.cos(np.arctan2(p[0], -p[1]) * 40) * .6
    if LADY: d = smin(d, woman.bust(p, .9), 3.0)
    d = smax(d, (p[2] + .52 * np.abs(p[0]) - (159.6 if TRIM or SHORE else 158.2)) * .88, 3.0)          # shoulders slope down from the neck
    d = smax(d, -ellipsoid(p, (0, -.4, 161.5), (9.8, 11.0, 11.5) if LADY else (8.4, 9.4, 8.0)), .6)
    if COP:                                                    # pocket flaps and shoulder straps stand out a little
        ax, y, z = np.abs(p[0]), p[1], p[2]
        for m in (np.minimum(np.minimum(4.3 - np.abs(ax - 9.6), 1.9 - np.abs(z - 136.2 + .10 * np.abs(ax - 9.6))), -y), np.minimum(np.minimum(2.1 - np.abs(y - .8), ax - 9.5), np.minimum(18.5 - ax, z - 146))): d = d - .32 * step(-.1, .1, m)
        return smax(d, 101 - z, .3)
    if SUIT or SHORE or SUN: return smax(d, (99.0 if SHORE else 100.5) - p[2], .3)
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


def longer(p):
    """The bob, let down to the shoulders and pushed back off the face."""
    x, y, z = p; a = np.arctan2(x, y); wave = .30 * np.cos(a * 13 + .55 * np.sin(z * .42) + z * .10) + .12 * np.cos(a * 41)
    d = ellipsoid(p, (0, 1.2, 3.2), (9.0, 10.5, 9.7)); low = np.maximum((np.sqrt((x / (8.9 + .14 * np.maximum(-z, 0))) ** 2 + ((y - 2.2) / (9.6 + .03 * np.maximum(-z, 0))) ** 2 + 1e-6) - 1) * 8.9, z - 3.4)
    d = smax(smin(d, low, .6) + wave * .6, -15.6 - z + .7 * np.cos(a * 7), 1.6)
    gap = np.maximum(np.maximum(np.abs(x - .8) - 6.9 + .16 * np.maximum(z - 2, 0), y + 1.0), z - 7.4 + .16 * (x + 2.5) ** 2 * .5)
    return smax(smax(d, -gap, .7), -(ellipsoid(p, (0, .8, 0), (7.6, 9.0, 10.5))), .3)


def swept(p):
    """Silver, combed straight back off a high forehead, not one hair out of place."""
    x, y, z = p; q = [x, y, np.minimum(z, 8.0)]; up = step(3.0, 9.0, z); comb = np.abs(np.sin(x * .95 + .14 * np.sin(y * .5) + .4)) ** .5 - .6
    d = smin(np.maximum(hair.loft(q) - .28, z - 8.0), ellipsoid(p, (0, .7, 4.6), (8.15, 9.7, 8.0 + .10 * np.clip(-y, 0, 6))), 1.2)
    d = d - .42 * comb * step(1.0, 5.0, z) - .25 * up * step(6, -7, y)
    return smax(d, (.45 - .74 * y - .05 * x * x * step(2, -4, y) - z) * .80, .5)


def short(p):
    if DAD: x, y, z = p; return smax(hair.cap(p) - .30 - .16 * np.cos(np.arctan2(x, y) * 23) * np.cos(z * 2.2), np.where(y < 3, 2.6 - z - .66 * y + .035 * x * x * step(1, -4, y), -9.), .5)      # it has been backing away for years
    return hair.cap(p) - .30 - .10 * np.cos(np.arctan2(p[0], p[1]) * 30)


def wrap(p):
    """Mom's headwrap: cloth wound round and up, tied in a big knot over the forehead, and a gold hoop in each ear."""
    x, y, z = p; ax = np.abs(x); a = np.arctan2(x, -y); t = z + .37 * y
    d = ellipsoid(p, (0, 2.0, 5.4), (8.9, 10.9, 10.0)); d = d - .30 * np.abs(np.sin(t * .62 + .55 * np.sin(a * 1.5) + .25 * ax)) ** .6
    d = smax(d, 2.3 - t, .6); d = smax(d, -(ellipsoid(p, (0, .8, 0), (7.6, 9.0, 10.5))), .3)
    bow = [ellipsoid(p, c, q) for c, q in (((0, -6.4, 14.2), (2.3, 2.2, 2.5)), ((-3.6, -5.4, 16.0), (3.4, 2.0, 2.3)), ((3.7, -5.3, 15.6), (3.4, 2.0, 2.2)), ((0.7, -4.2, 17.3), (2.5, 2.2, 2.6)))]; k = bow[0]
    for b in bow[1:]: k = smin(k, b, .5)
    k = k - .16 * np.sin(x * 1.9 + z * .8)
    hoop = np.sqrt((np.sqrt((y - 1.0) ** 2 + (z + 5.6) ** 2 + 1e-6) - 2.0) ** 2 + (ax - 8.45) ** 2 + 1e-6) - .30
    return np.minimum(smin(d, k, .8), hoop)


def specs(p):
    x, y, z = p; ax = np.abs(x); s = -9.35 + .062 * ax * ax; e = ((np.abs(ax - 3.40) / 2.75) ** 3.0 + (np.abs(z - .10) / 2.15) ** 3.0 + 1e-6) ** (1 / 3.0) * 2.4 - 2.4
    rim = np.maximum(np.abs(e) - .20, np.abs(y - s) - .24); bridge = np.maximum(np.maximum(ax - .9, np.abs(z - .9) - .22), np.abs(y - s) - .22)
    arm = np.maximum(np.maximum(np.abs(z - 1.2 + .03 * (y + 6)) - .24, np.abs(ax - 7.55 - .10 * np.clip(y + 6, 0, 9) * .9) - .16), np.abs(y + 2.6) - 5.2); return np.minimum(np.minimum(rim, bridge), arm)


def tash(p):
    x, y, z = p; ax = np.abs(x); c = -4.75 - .10 * ax - .055 * ax * ax
    return np.maximum(np.maximum(np.abs(z - c) - .62 * (1 - (ax / 4.1) ** 2.4).clip(0) ** .6, ax - 4.0), np.abs(y + 9.0 - .085 * ax * ax) - .75) * .8


def shades(p):
    """He has not been seen without them since the second picture."""
    x, y, z = p; ax = np.abs(x); s = -9.15 + .062 * ax * ax; lens = np.maximum(np.maximum(((np.abs(ax - 3.45) / 3.0) ** 3.2 + (np.abs(z - .25 + .10 * (ax - 3.4)) / 2.05) ** 3.2) ** (1 / 3.2) * 2.4 - 2.4, np.abs(y - s) - .20), -9)
    bridge = np.maximum(np.maximum(ax - 1.2, np.abs(z - 1.1) - .30), np.abs(y - s) - .20); arm = np.maximum(np.maximum(np.abs(z - 1.35 + .03 * (y + 6)) - .34, np.abs(ax - 7.55 - .10 * np.clip(y + 6, 0, 9) * .9) - .16), np.abs(y + 1.6) - 4.6); return np.minimum(np.minimum(lens, bridge), arm)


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
                 ((236, 194, 164), (178, 132, 74), (126, 26, 52), (232, 180, 84), (38, 32, 42), "vest", (240, 234, 226)), ((232, 196, 172), (206, 208, 216), (196, 202, 214), (120, 128, 146), (178, 184, 198), "coat", (244, 246, 250)),
                 ((150, 98, 70), (30, 24, 24), (206, 212, 224), (120, 128, 146), (178, 184, 198), "coat", (62, 66, 82)),                    # measures people for MIRR
                 ((186, 128, 92), (30, 24, 26), (204, 42, 50), (240, 190, 90), (30, 28, 38), "vest", (246, 240, 230))]                            # parks the cars at the Flamingo
LOOKS["blazer"] = [((222, 178, 150), (212, 212, 224), (240, 230, 208), (226, 176, 82), (232, 222, 200), "coat", (52, 44, 60)), ((140, 90, 64), (34, 22, 26), (126, 26, 52), (232, 180, 84), (38, 32, 42), "vest", (240, 234, 226)),
                   ((230, 184, 156), (150, 66, 40), (126, 26, 52), (232, 180, 84), (38, 32, 42), "vest", (240, 234, 226)), ((206, 150, 116), (26, 22, 28), (34, 44, 84), (128, 30, 56), (226, 216, 198), "coat", (128, 30, 56))]
LOOKS["vincent"] = [((214, 170, 140), (188, 188, 200), (238, 236, 232), (150, 128, 196), (232, 230, 226), "coat", (28, 26, 36), (246, 246, 250))]      # the man in white: he keeps his gloves on
LOOKS["rex"] = [((206, 146, 106), (62, 34, 26), (22, 92, 92), (236, 180, 84), (28, 26, 36), "coat", (246, 236, 220))]      # famous from the front
LOOKS["mom"] = [((134, 86, 62), (92, 82, 88), (214, 150, 52), (246, 238, 222), (86, 54, 116), "coat", (246, 238, 222))]      # mustard cardigan; the purple runs in the family
LOOKS["dad"] = [((112, 72, 54), (150, 146, 148), (112, 78, 52), (196, 150, 92), (66, 66, 78), "vest", (222, 228, 236))]
LOOKS["guy"] += [((116, 74, 54), (28, 22, 24), (40, 40, 48), (246, 130, 50), (62, 66, 80), "crew"), ((226, 180, 150), (176, 84, 44), (52, 54, 62), (70, 200, 196), (96, 88, 78), "crew"), ((180, 128, 94), (40, 28, 26), (34, 36, 44), (250, 206, 80), (50, 54, 70), "crew")]
LOOKS["lady"] += [((150, 100, 72), (28, 20, 24), (40, 40, 48), (246, 130, 50), (70, 74, 90), "crew"), ((234, 190, 162), (52, 34, 34), (52, 54, 62), (70, 200, 196), (54, 56, 70), "crew")]
LOOKS["suit"] += [((150, 102, 74), (150, 146, 146), (178, 146, 96), (112, 72, 44), (74, 62, 54), "vest", (244, 236, 218)), ((220, 170, 138), (74, 48, 34), (178, 146, 96), (112, 72, 44), (74, 62, 54), "vest", (244, 236, 218))]                    # keep people off the lot at Halfmoon
LOOKS["blazer"] += [((226, 176, 146), (168, 54, 34), (222, 158, 52), (40, 34, 44), (40, 36, 46), "coat", (34, 30, 40)), ((104, 66, 50), (22, 18, 22), (206, 212, 224), (120, 128, 146), (178, 184, 198), "coat", (246, 248, 252))]           # she is directing; she measures
LOOKS["shore"] = [((170, 114, 80), (32, 24, 24), (36, 150, 160), (255, 128, 112), (222, 208, 180), "print", (255, 238, 200)), ((226, 178, 146), (150, 100, 56), (246, 226, 196), (236, 96, 108), (92, 116, 146), "print", (60, 150, 130)), ((94, 60, 46), (20, 18, 20), (250, 176, 64), (196, 48, 92), (66, 62, 84), "print", (255, 240, 214)),
                  ((146, 94, 66), (30, 24, 24), (46, 52, 112), (255, 150, 176), (206, 198, 188), "print", (110, 220, 210)), ((214, 160, 124), (64, 42, 32), (240, 132, 150), (255, 240, 220), (70, 92, 110), "print", (96, 60, 130)), ((120, 78, 58), (150, 148, 152), (112, 178, 122), (255, 216, 110), (232, 224, 208), "print", (250, 246, 236)),
                  ((82, 52, 40), (18, 16, 18), (244, 240, 232), (30, 150, 190), (40, 60, 96), "print", (250, 150, 70)), ((236, 194, 164), (206, 160, 88), (92, 196, 214), (250, 250, 240), (232, 140, 90), "print", (30, 96, 130)), ((186, 132, 98), (44, 30, 26), (214, 66, 72), (255, 224, 150), (236, 228, 214), "print", (60, 40, 60))]
LOOKS["sun"] = [((196, 140, 104), (52, 32, 28), (255, 146, 120), (255, 240, 214), (236, 228, 214), "print", (90, 170, 150)), ((110, 70, 52), (22, 18, 22), (250, 220, 96), (232, 90, 120), (240, 236, 226), "print", (70, 170, 120)), ((232, 188, 160), (222, 178, 104), (64, 190, 196), (250, 246, 236), (218, 206, 196), "print", (255, 150, 130)),
                ((90, 56, 44), (120, 50, 40), (255, 120, 170), (255, 236, 200), (74, 66, 104), "print", (120, 230, 214)), ((176, 120, 86), (28, 22, 28), (246, 244, 238), (40, 160, 170), (120, 170, 196), "print", (250, 140, 110)), ((210, 160, 128), (60, 36, 36), (170, 130, 220), (255, 214, 120), (236, 224, 216), "print", (250, 246, 255)),
                ((78, 48, 38), (16, 14, 18), (60, 170, 130), (255, 214, 150), (250, 240, 226), "print", (255, 120, 120)), ((238, 198, 172), (170, 70, 44), (52, 70, 130), (255, 180, 190), (226, 216, 206), "print", (250, 236, 214)), ((150, 100, 72), (40, 26, 26), (240, 92, 84), (255, 230, 190), (60, 66, 96), "print", (70, 60, 90))]
LOOKS = LOOKS[WHO]
FONT = [f for f in __import__("os").listdir("../westbrook/fonts") if f.endswith(".ttf")]; FONT = next((f for f in FONT if "Bungee" in f or "Anton" in f or "Oswald" in f or "Black" in f), FONT[0])
BACK = words("POLICE" if COP else "CREW", 400, 110, 100)


def blooms(u, v, cloth, ink, leaf):
    """Five-petalled flowers and their leaves, scattered so no two sit the same way."""
    i, j = np.floor(u / 7.4), np.floor(v / 7.4); h = lambda k: np.modf(np.abs(np.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5))[0]
    a, b = u - (i + .34 + .32 * h(0)) * 7.4, v - (j + .34 + .32 * h(1)) * 7.4; r, t = np.hypot(a, b), np.arctan2(b, a) + h(2) * 6.28
    c = np.tile(cloth, (len(u), 1)); c = lay(c, edge(1.0 * (1.05 + .9 * np.cos(2 * t + 1.1)) * 1.5 - r), leaf); return lay(lay(c, edge(1.55 * (1 + .28 * np.cos(5 * t)) - r), ink), edge(.42 - r), leaf)


def lived(q, c):
    """Forty years of laughing at her own jokes: a line either side of the mouth, a few at the corners of the eyes, one across the brow."""
    x, z = np.abs(q[:, 0]), q[:, 2]; front = q[:, 1] < -2; k = np.zeros(len(q)); near = lambda d, w: np.exp(-(d / w) ** 2)
    k += .30 * near(x - (2.15 + .30 * (-3.0 - z) + .03 * (z + 5) ** 2), .22) * step(-7.0, -6.0, z) * step(-2.7, -3.6, z)
    for m in (-.55, 0., .55): k += .22 * near((z - .2) - m * (x - 5.9) - m * .5, .15) * step(6.0, 6.4, x) * step(7.9, 7.0, x)
    k += .14 * near(z - 6.0 + .02 * x * x, .16) * step(4.2, 3.0, x); return c * (1 - k * front)[:, None]


def look(skin, locks, cloth=None, trim=None, legs=None, cut=None, shirt=None, gloves=None):
    skin, locks = np.array(skin, float), np.array(locks, float)
    def go(name, p):
        x, y, z = p.T; ax = np.abs(x); base = name.rstrip("L") if name in ("handL", "shoeL") else name; flat = lambda c: np.tile(np.asarray(c, float), (len(p), 1))
        if base == "head":
            q = (p - build.HO) / build.HS
            if LADY and MOM: return lived(q, woman.face_paint(q, skin, lip=skin * .55 + np.array([58, 12, 16.]), hairy=step(.9, 1.8, q[:, 2] + .37 * q[:, 1]), locks=locks * .8))
            if LADY: return woman.face_paint(q, skin, lip=skin * .45 + np.array([70, 14, 18.]), hairy=step(.9, .3, bob(q.T)), locks=locks * .8)
            w = np.stack(slim(q.T), 1); c = build.colour("head", w * build.HS + build.HO) / paint.SKIN; c = np.clip(c, 0, 1.35); c = c ** (1.0 if skin.sum() < 330 else .82) * skin
            c = lived(q, c) if DAD else c; return lay(c, step(.02, -.2, swept(w.T) if BOSS else short(w.T) + .3 if DAD else hair.cap(w.T)), locks * .8)
        if base == "figure": return woman.neck_shade(flat(skin), (p - build.HO) / build.HS, skin)
        if base == "hand": return paint.hand(p) * 0 + np.array(gloves, float) if gloves else paint.hand(p) * (skin / paint.SKIN)
        if base == "hair":
            q = (p - build.HO) / build.HS
            if MOM:
                a, b, c_ = q.T; t = c_ + .37 * b; w = np.sin(t * .62 + .55 * np.sin(np.arctan2(a, -b) * 1.5) + .25 * np.abs(a)); c = flat((112, 62, 158)) * (.80 + .28 * np.abs(w) ** .6)[:, None]
                c = lay(c, edge(.16 - np.abs(np.abs(w) - .80), .08), (244, 232, 204)); c = lay(c, edge(.30 - np.hypot(np.modf(np.abs(a * .5 + 50))[0] - .5, np.modf(np.abs(t * .5 + 50))[0] - .5) * 1.6, .10), (238, 176, 66)); return lay(c, step(-3.0, -3.4, c_) * step(7.2, 7.8, np.abs(a)), (232, 178, 74))
            if BOSS: s = np.abs(np.sin(q[:, 0] * .95 + .14 * np.sin(q[:, 1] * .5) + .4)) ** .5; return locks * (.62 + .30 * s + .12 * step(2, 10, q[:, 2]))[:, None]
            a = np.arctan2(q[:, 0], q[:, 1]); s = .5 + .5 * np.cos(a * 47 + .8 * np.sin(q[:, 2] * .7)); return locks * (.78 + .34 * s + .10 * np.cos(a * 130))[:, None]
        if base == "shoe": return lay(flat(INK * 1.2), edge(3.0 - z), INK * .7) if TRIM or BLAZER else lay(lay(flat(trim), edge(limbs.shoe_zones(*limbs.shoe_frame([ax, y, z]))["guard"]), cloth), edge(4.4 - z), (232, 226, 214))
        if base == "belt": return lay(flat(INK), step(.1, .3, np.minimum(2.6 - ax, 2.0 - np.abs(z - 101.4))) * (y < -13.4), SILVER * .9)
        if base == "hat":
            q = (p - build.HO) / build.HS; a, b, c_ = q.T
            if not COP: return lay(flat(trim), step(.0, .4, 1.0 - np.abs(a)) * step(-.3, .3, 1.0 - np.abs(c_ - .16 * b - 4.6)) * (b < 0), cloth)
            zt = c_ - .09 * b; c = lay(flat(NAVY), edge(9.0 - zt), INK); c = lay(c, edge(np.minimum(zt - 6.3, 7.6 - zt)) * (b > -10.0), SKY * .8)
            c = lay(c, ((b < -8.2) & (zt < 5.9)).astype(float), INK * .8); c = lay(c, edge(np.minimum(1.5 - np.abs(a), 1.8 - np.abs(c_ - 9.7))) * (b < -9.6), NAVY * .8); s = shield(a, c_ - 9.75, 1.45) - 9 * (b > -9.6); c = lay(c, edge(s), SILVER); return lay(c, edge(paint.star(a, c_ - 9.75, 1.2) - 9 * (b > -9.6), .08), (238, 196, 90))
        if base == "jeans":
            if SHORE or SUN: c = flat(np.array(legs, float)); c = lay(c, edge(.16 - ax, .06) * (y < 0), c * .8); c = lay(c, edge(.25 - np.abs(z - SHORTS_END - 3.4), .08), c * .82); return lay(c, edge(SHORTS_END - z), skin)
            if COP: c = flat(NAVY * .82); u, w_, _, _ = outfit.leg_coords(p.T); return lay(c, edge(.95 - np.abs(w_ - .6)) * (u > 0), SKY * .75)
            if cut and cut != "print": c = flat(np.array(legs, float)); u, w_, _, _ = outfit.leg_coords(p.T); c = lay(c, edge(.5 - np.abs(w_ - .6)) * (u > 0), np.array(trim, float) * .9); return lay(c, edge(.16 - ax, .06) * (y < 0), c * .8)
            return outfit_denim(p) / np.array([54, 58, 72.]) * np.array(legs, float)
        if base == "collar": return flat(NAVY * .9 if COP else np.array(cloth, float) * .88 if SHORE else np.array(shirt, float))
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
        if cut == "print":
            c = np.where(sl[:, None], blooms(a * 8 + 40, t * 27, body, tr, np.array(shirt, float)), blooms(x + 60 * (y > 0), z, body, tr, np.array(shirt, float))); c = lay(c, edge(.7 - ax) * (y < 0) * ~sl, body * .8)
            for h in range(104, 140, 8): c = lay(c, edge(.5 - np.hypot(ax, z - h)) * (y < 0) * ~sl * SHORE, (250, 246, 236))
            c = lay(c, edge((t - SLEEVE_ENDS + .045) * 25) * sl, body * .8); c = lay(c, edge((t - SLEEVE_ENDS) * 25) * sl, skin)
            return lay(c, edge(((.30 * (z - 139) - ax) if SHORE else 8.6 - np.hypot(ax * .92, z - 154.5))) * (y < 2) * ~sl, skin * .97)
        if cut:                                                  # a coat with lapels, or a waistcoat over shirt sleeves
            white = np.array(shirt, float); front = (y < 1) & ~sl; vee = .175 * (z - 117.5) - ax; lap = np.minimum(vee + 3.0 - .09 * (z - 117.5), z - 118.5)
            if cut == "vest": c = np.where(sl[:, None] | ((z > 146) & (ax > 9))[:, None], white, c); c = lay(c, edge(.5 - np.abs(vee)) * front * (z > 117), tr)
            else: c = lay(c, edge(lap) * front, body * .80); c = lay(c, edge(.14 - np.abs(lap), .06) * front, tr); c = lay(c, edge((t - 1.62) * 25) * sl, body * .8); c = lay(c, edge(.3 - np.abs(t - 1.62) * 25) * sl, tr)
            c = lay(c, edge(vee) * front * (z > 117), white)
            if REX: c = lay(c, edge(.15 * (z - 134) - ax) * front * (z > 134), skin)
            if DAD: c = lay(c, edge(.7 * np.abs(np.sin(x * .55)) + .4 - np.abs((z - 104) % 9.0 - 4.5)) * (~sl & (np.abs(x) < 18) & (z < 146))[:, ] * (vee < -.6), tr)
            tie = np.minimum(1.35 + .035 * (z - 130) * -1 - ax, z - 118); knot = np.minimum(1.0 + .55 * ax - np.abs(z - 151.2), 3.2 - ax)
            if not BLAZER and not REX: c = lay(c, edge(knot if cut == "vest" else tie) * front * (z > 118), body * .7 if cut == "vest" else tr * .9)
            for h in (114.0, 109.0, 104.4): c = lay(c, edge(.55 - np.hypot(ax, z - h)) * front, tr)
            c = lay(c, edge(.12 - np.abs(ax), .06) * front * (z < 117.5), body * .6)
            if cut == "coat" and not MOM: c = lay(c, edge(np.minimum(2.1 - np.abs(x - 8.8), 1.0 - np.abs(z - 134.4 - .25 * (x - 8.8)))) * front, tr if BLAZER else white * .9)
            c = lay(c, edge(np.minimum(3.0 - np.abs(ax - 9.4), .45 - np.abs(z - 109.6))) * front, body * .66)
            return lay(c, edge((t - 1.86) * 25) * sl, white if cut == "coat" else tr)
        if cut == "crew":                                        # a pass on a ribbon, and what they are, on the back
            strap = np.minimum(.55 - np.abs(ax - .20 * (z - 124)), z - 124) - 9 * (y > 0); c = lay(c, edge(strap) * ~sl, tr); card = np.minimum(2.7 - ax, 3.7 - np.abs(z - 121)) - 9 * (y > 0); c = lay(c, edge(card) * ~sl, (240, 238, 232)); c = lay(c, edge(np.minimum(1.5 - ax, 1.6 - np.abs(z - 121.6)) - 9 * (y > 0)) * ~sl, tr * .8)
            i, j = ((13.5 - x) / 27 * 400).astype(int), ((139 - z) / 7.6 * 110).astype(int); ok = (y > 4) & ~sl & (i >= 0) & (i < 400) & (j >= 0) & (j < 110); c = lay(c, np.where(ok, BACK[j.clip(0, 109), i.clip(0, 399)], 0), (236, 232, 222)); return lay(c, edge((t - 1.82) * 25) * sl, body * .7)
        if LADY: c = lay(c, edge(.18 - np.abs((z - 104) % 7.4 - 3.7), .08) * ~sl, body * .62); c = lay(c, edge(.18 - np.abs((t * 27) % 7.4 - 3.7), .08) * sl, body * .62); c = lay(c, edge(.8 - ax) * (y < 0) * ~sl, tr)
        else: c = lay(c, edge(np.minimum(z - 126, 136 - z)) * ~sl, tr); c = lay(c, edge(np.minimum(z - 130, 132 - z)) * ~sl, body * .55); c = lay(c, edge(np.minimum((t - .52) * 26, (.90 - t) * 26)) * sl, tr); c = lay(c, edge(np.minimum((t - .68) * 26, (.75 - t) * 26)) * sl, body * .55)
        c = lay(c, edge(110 - z) * ~sl, body * .7); return lay(c, edge((t - 1.82) * 25) * sl, body * .7)
    return go


outfit_denim = lambda p: paint.jeans(p) if not COP else None


def main():
    t0 = time.time()
    P = dict(jacket=(4600, top, 1.15, 0), collar=(900, collar, .9, 0), jeans=(3200, outfit.jeans, .85, 0), head=(6400, face, 1.9, 0), hair=(2600 if MOM else 1900 if SUN or BOSS else 1700 if LADY else 900, sc(wrap if MOM else longer if SUN else bob if LADY else swept if BOSS else short), .7, 0),
             handL=(1000, limbs.hand, 1.0, 1), shoeL=(1100, (lambda p: limbs.shoe(p, False)) if TRIM or BLAZER else limbs.shoe, .8, 1))
    B = dict(jacket=(-51, 51, -18, 19, 93, 161, .55), collar=(-14, 14, -15, 14, 145, 161, .3), jeans=(-30, 30, -18, 19, 14.5, 105.5, .6), hair=(-12.5, 12.5, -13, 17, 147 if SUN or MOM else 152, 192 if MOM else 186, .3), hat=(-13, 13, -19, 16, 172, 188, .3), belt=(-23, 23, -18, 18, 94, 115, .35))
    if WHO in ("guy", "officer"): P["hat"] = (1500, sc(policehat if COP else beanie), 1.0, 0)
    if COP: P["belt"] = (1500, belt, .7, 0)
    if LADY: del P["collar"]; P["figure"] = (900, woman.figure, .8, 0); B["figure"] = (-16, 16, -13, 13, 107, 160, .5)
    if WHO == "guy": del P["collar"]; P["hood"] = (1500, outfit.hood, .8, 0); B["hood"] = (-19, 19, -17, 21, 139, 169, .45)
    tip = limbs.W0 + limbs.L * 21; lo, hi = np.minimum(limbs.WR, tip) - 6.5, np.maximum(limbs.WR, tip) + 5.5
    B.update(handL=(lo[0] - 1, hi[0], lo[1] - 3, hi[1], lo[2], hi[2], .25), shoeL=(5, 25, -24, 14, -.6, 20.5, .35), head=(-9.8, 9.8, -14.5, 12, 151, 184, .22))
    DARK = np.array((58, 44, 46) if BLAZER else LOOKS[0][1], float); small = dict(brow=((lambda p: woman.brow([p[0], p[1], p[2] - .95 * step(4.8, 1.0, np.abs(p[0])) + .25])) if MOM else woman.brow if LADY else (lambda p: head.brow([p[0], p[1], p[2] + .16 * step(5.6, 1.2, np.abs(p[0]))]) + .05) if BOSS else head.brow, -6.9, 6.9, -10.5, -3, .9, 4.4, .16, 420, 1.0), lash=(woman.lash if LADY else head.lash, -7.4, 7.4, -8.4, -3.6, -1.2, 2.6, .09, 600, .35))
    if REX: small["shades"] = (shades, -9.6, 9.6, -10.6, 3.6, -2.6, 3.2, .13, 1500, .14)
    if DAD: small["specs"] = (specs, -9.6, 9.6, -10.8, 3.6, -3.0, 3.2, .13, 1500, .30)
    if COP or DAD: small["tash"] = (tash, -4.4, 4.4, -11, -6.8, -7, -3.8, .16, 500, 1.0 if COP else 1.5)
    d = {}
    def carve(k):
        if k == "head" and LADY:                                                 # fine around the features only
            h = .19; xs = spaced(0, 10.6, h * 1.6, (0, 6.6, h)); xs = np.r_[-xs[:0:-1], xs]; v, f = mesh(woman.head, xs, spaced(-12, 11, h * 1.8, (-11, -6.6, h)), spaced(-19, 13, h * 1.7, (-7.8, 1.6, h * .75))); return k, (woman.close_mouth(v) * build.HS + build.HO, f)
        *b, h = B[k]; return k, mesh(P[k][1], *(np.arange(b[i], b[i + 1] + h, h, np.float32) for i in (0, 2, 4)))
    with ThreadPoolExecutor(2) as ex:
        for k, (v, f) in ex.map(carve, P): d[k + "_v"], d[k + "_f"] = v, f; print(k, len(f), end=" ")
    def extras(add, smooth):
        for k, (fn, *b, h, n, tone) in small.items():
            v, f = mesh(fn, *(np.arange(b[i], b[i + 1] + h, h, np.float32) for i in (0, 2, 4))); v, f = build.thin(v * build.HS + build.HO, f, n); add("dark", k, v, f, smooth(v, f), None, (DARK * tone * .85 / 255) ** 2.2)
    build.make(d, P, {f"_{i}": look(*l) for i, l in enumerate(LOOKS)}, extras, OUT + WHO, 1024); print(WHO, round(time.time() - t0), "s")


main()
