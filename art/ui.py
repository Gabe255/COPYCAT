"""The torn paper, brush strokes and Kai's faces the HUD is built from, in the style of the character sheets. Usage: ui.py <output folder>"""
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, gaussian_filter, label, map_coordinates

OUT = sys.argv[1]; rng = np.random.default_rng(11); step = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1)
SHEET = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets/references/characters/kai-teal.png")).convert("RGB")


def noise(h, w, s):
    n = gaussian_filter(rng.normal(size=(h, w)), s, mode="wrap"); return n / np.abs(n).max()


def save(name, rgb, a): Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(a, 0, 1) * 255]).astype("u1")).save(f"{OUT}/{name}.png", optimize=True)


def torn(h, w, edge=7, wild=6.0):
    """How far inside the ragged outline each pixel is, and how far inside the printed part (the lighter rim shows between them)."""
    y, x = np.mgrid[0:h, 0:w].astype(float); d = np.minimum.reduce([x, w - 1 - x, y, h - 1 - y]) - edge
    d += noise(h, w, 14) * wild + noise(h, w, 4) * wild * .45 + noise(h, w, 1.2) * 1.6; return d, d - 4.5 + noise(h, w, 5) * 3.5 + noise(h, w, 1.0) * 1.5


def paper(name, h, w, tone, fibre, rough=9.0):
    o, i = torn(h, w); g = (noise(h, w, 1.0) * .5 + noise(h, w, 9) * .7 + noise(h, w, 30)) * rough; p = np.array(tone, float) + g[..., None]
    k = step(-.6, .9, i)[..., None]; save(name, np.array(fibre, float) * (1 + noise(h, w, 1.0)[..., None] * .06) * (1 - k) + p * k, step(-.6, .9, o))


def brush(name, h, w, dry):
    """One pull of a wide brush: ragged ends, bristle streaks where the paint runs out."""
    y, x = np.mgrid[0:h, 0:w].astype(float); v = y + 5 * np.sin(x / w * 2.6 + .4); lane = gaussian_filter(rng.normal(size=h), 1.3); lane /= np.abs(lane).max(); L = np.interp(v, np.arange(h), lane)
    side = np.minimum(v - 7, h - 8 - v) + noise(h, w, 6) * 5; ends = np.minimum(x - 16 - L * 13, w - 20 - x + L * 18) + noise(h, w, 3) * 5
    streak = map_coordinates(gaussian_filter(rng.normal(size=(h, w)), (.9, 38), mode="wrap"), [np.clip(v, 0, h - 1), x], order=1); streak /= np.abs(streak).max()
    run = step(.35, 1.0, x / w) * dry; a = np.minimum(step(-.8, 1.2, side), step(-.8, 1.2, ends)) * step(-.10, .12, streak + .62 - run)
    save(name, 236 + 19 * (streak * 2 + noise(h, w, 2) * .4)[..., None] * np.ones(3), a)


def panel(h=236, w=1080, slant=.16):
    """What Kai's words sit on: a dark slab cut at an angle, with a teal one peeking out from under it."""
    y, x = np.mgrid[0:h, 0:w].astype(float); layer = lambda dx, dy: step(-.8, 1.2, np.minimum.reduce([x - dx + (y - h / 2) * slant - 34, w - 34 - (x - dx) - (y - h / 2) * slant, y - 12 - dy, h - 26 - y + dy]) + noise(h, w, 5) * 4 + noise(h, w, 1.2) * 1.6)
    under, over = layer(9, 11) * .95, layer(0, 0); a = over + under * (1 - over); ink = np.array((17, 13, 25.)) + (noise(h, w, 9) * 5 + noise(h, w, 30) * 6)[..., None]
    save("panel", (ink * over[..., None] + np.array((22, 158, 148.)) * (under * (1 - over))[..., None]) / np.maximum(a, 1e-3)[..., None], a)


def faces():
    for k, (x0, x1) in enumerate(((17, 165), (162, 310), (305, 453), (446, 594), (589, 737), (726, 874))):       # his six expressions, lifted off the paper they are drawn on
        q = SHEET.crop([round(v * 1.024) for v in (x0, 748, x1, 962)]).resize((296, 428), Image.LANCZOS); a = np.asarray(q, float)[6:404]; h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(float)
        lo, hi = a.min(2), a.max(2); pale = (lo > 150) & (hi - lo < 48); names, _ = label(pale); rim = np.unique(np.r_[names[0], names[:int(h * .8), 0], names[:int(h * .8), -1]]); bg = np.isin(names, rim[rim > 0])
        near = binary_dilation(bg, iterations=4); m = np.where(bg, 0, np.where(near, step(170, 70, a.mean(2)), 1)); own, _ = label(m > .5); m = m * binary_dilation(own == np.bincount(own.ravel())[1:].argmax() + 1, iterations=2); a = np.where((near & ~bg)[..., None], np.minimum(a, 60), a)      # his ink outline stays, the paper goes
        cut = np.minimum.reduce([x - 6 + (y - h) * .16 + 30 * step(.62, .5, y / h) * 9, w - 8 - x + (y - h) * -.10 + 300 * step(.62, .5, y / h), h - 10 - y]) + noise(h, w, 5) * 5 + noise(h, w, 1.2) * 2
        save(f"kai_{k}", a, gaussian_filter(m, .7) * step(-.8, 1.2, cut))


paper("night", 160, 420, (21, 16, 29), (104, 72, 178), 7.0); paper("talk", 128, 256, (34, 25, 50), (142, 104, 226), 7.0); paper("shout", 128, 256, (255, 214, 74), (226, 132, 24))
brush("brush", 96, 420, .75); brush("wide", 190, 900, 1.0); panel(); faces()
