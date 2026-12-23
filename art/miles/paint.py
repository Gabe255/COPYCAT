"""Colour of every part as a function of position, so preview and final textures share one design. sRGB 0..255."""
import numpy as np
from sdf import *

PURPLE, CREAM, BLACK, SKIN = (np.array(c, float) for c in ((70, 34, 98), (226, 208, 176), (30, 26, 33), (128, 76, 53)))


def cols(v):
    return [v[:, i] for i in range(3)]


def lay(c, m, new):
    m = np.clip(m, 0, 1)[:, None]
    return c * (1 - m) + np.asarray(new, float) * m


def edge(d, w=.12):
    """1 inside (d > 0), soft over w cm."""
    return step(-w, w, d)


def star(u, v, r):
    """Miles's mark: a tilted four-point star."""
    c, s = np.cos(.22), np.sin(.22)
    u, v = u * c - v * s, u * s + v * c
    return r - (np.abs(u) ** .58 + np.abs(v * .82) ** .58) ** (1 / .58)


def jacket(v):
    from outfit import arm, section, TORSO, SLEEVE, opening
    p = cols(v); x, y, z = p
    t, r, a = arm(p)
    on_sleeve = (r - SLEEVE(t)[0]) - section(p, TORSO) < 0
    on_sleeve &= np.abs(x) > 16
    body = np.tile(PURPLE, (len(v), 1))
    body = lay(body, edge(120.4 - z), BLACK)
    band = np.minimum(z - 120.4, 131.4 - z)
    body = lay(body, edge(band), CREAM)
    body = lay(body, edge(.22 - np.abs(band - .5)) * (np.abs(x) > 1), CREAM * .8)                 # stitching
    body = lay(body, edge(.55 - np.abs(np.abs(y - 1.0) - 1.5)) * (z > 146) * 0, CREAM)
    body = lay(body, edge(1.35 - np.abs(y - 1.0)) * (z > 145), CREAM)                             # shoulder stripe
    o = np.abs(x) - opening(z)
    front = (y < 0) & (np.abs(x) < 13)
    body = lay(body, edge(1.0 - o) * front, (150, 142, 158))                                      # zip tape
    body = lay(body, edge(.32 - np.abs(o - .55)) * front * (np.cos(z * 9) > -.2), (205, 203, 212))
    body = lay(body, edge(star(x - 11.2, z - 140.5, 2.7)) * (y < 0), (112, 74, 146))              # tone-on-tone chest star
    sl = np.tile(PURPLE, (len(v), 1))
    sweep = step(.95, 1.62, t)
    mid, half = -1.05 * sweep, 1.35 + 2.5 * sweep                                                # stripe widens into a swoosh at the forearm
    s = half - np.abs((a - mid) * 8.6)
    sl = lay(sl, edge(s + .5), BLACK)
    sl = lay(sl, edge(s), CREAM)
    sl = lay(sl, edge(.35 - np.abs((a - mid + .02) * 8.6 - half * .35)) * step(1.15, 1.3, t), BLACK)
    sl = lay(sl, edge(star((a + .72) * 9, (t - .42) * -27, 3.5)) * (x > 0), CREAM)
    sl = lay(sl, edge((t - 1.80) * 25), BLACK)
    c = np.where(on_sleeve[:, None], sl, body)
    return lay(c, edge(109.4 - z) * (np.abs(x) < 22) * ~on_sleeve, BLACK * .85)


def denim(p):
    from outfit import noise
    x, y, z = p
    c = np.tile(np.array([54, 58, 72.]), (len(x), 1))
    fade = step(4, -11, y) * np.exp(-((z - 62) / 26) ** 2) * (.45 + .55 * noise(p, .12, 6.0))
    c = lay(c, fade * .62, (132, 124, 116))
    return lay(c, .30 * noise(p, .31, 7.0), (88, 92, 104))


def jeans(v):
    from outfit import leg_coords
    p = cols(v); x, y, z = p
    u, w_, w, h = leg_coords(p)
    c = denim(p)
    tan = (150, 116, 78)
    dash = np.cos(z * 7) > -.35
    c = lay(c, edge(.13 - np.abs(np.abs(w_ - .6) - .55), .06) * (u > 0) * dash, tan)              # side seams
    c = lay(c, edge(.13 - np.abs(x - 3.0), .06) * (y < 0) * (z > 88) * dash, tan)
    fp = np.abs(np.hypot(np.abs(x) - 17.5, (z - 104) * .95) - 9.2)                                 # front pocket curve
    c = lay(c, edge(.16 - np.abs(fp - .4), .06) * (y < -2), tan)
    bx, bz = np.abs(np.abs(x) - 8.2), z - 91                                                      # back pockets
    bp = np.maximum(bx - 5.0, np.abs(bz) - 6.2 + .35 * bx)
    c = lay(c, edge(.14 - np.abs(np.abs(bp) - .35), .06) * (y > 4) * (np.abs(bz) < 9), tan)
    return c


def pocket(v):
    p = cols(v); x, y, z = p
    c = denim(p)
    e = np.maximum(np.abs(y - 1.0) - 6.6, np.maximum(63.2 - z, z - 81.5))
    c = lay(c, edge(.14 - np.abs(e), .06), (150, 116, 78))
    return lay(c, edge(.14 - np.abs(z - 78.2), .06), (150, 116, 78))


def shoe(v):
    from limbs import shoe_frame, shoe_zones, OUT, LEN
    v = v.copy(); v[:, 0] = np.abs(v[:, 0])
    p = cols(v); u, f, z = shoe_frame(p)
    fc = np.clip(f, 0, LEN)
    Z = shoe_zones(u, fc, z)
    c = np.tile(CREAM, (len(v), 1))
    k = np.abs(u - OUT(fc)[1]) / OUT(fc)[0]
    c = lay(c, edge(Z["guard"]), PURPLE)
    c = lay(c, edge(Z["heel"]), PURPLE)
    c = lay(c, edge(Z["stay"]), PURPLE)
    c = lay(c, edge(z - 12.6 + .2 * (f - 6)) * (f < 13.8), PURPLE)
    c = lay(c, edge(Z["strap"]) * (f < 14), PURPLE * .55)
    side = (k > .7) & (z > 4.5)
    c = lay(c, edge(star((f - 13.6), z - 8.4, 3.0)) * side, BLACK)
    c = lay(c, edge(4.6 - z), CREAM * 1.04)
    c = lay(c, edge(.14 - np.abs(z - 3.05), .06), CREAM * .72)
    return lay(c, edge(.55 - z), CREAM * .8)


def hand(v):
    from limbs import nail_mask
    w = v.copy(); w[:, 0] = np.abs(w[:, 0])
    return lay(np.tile(SKIN, (len(v), 1)), nail_mask(cols(w)).astype(float), (186, 128, 104))


PAINT = dict(jacket=jacket, jeans=jeans, pocket=pocket, shoe=shoe, hand=hand)
