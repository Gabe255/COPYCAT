"""Street art for the shutters: ten original pieces on one sheet (2 across, 5 down), see-through where the metal shows. graffiti.py out.png"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
W, H, Q = 1024, 400, 2                                     # one piece, and how much bigger it is drawn
rnd = np.random.default_rng(11)
F = lambda n, s: ImageFont.truetype(f"fonts/{n}", int(s * Q))
fat = lambda m, k: m.filter(ImageFilter.GaussianBlur(k * Q * .62)).point(lambda v: 255 if v > 26 else 0) if k else m
move = lambda m, x, y: ImageChops.offset(m, int(x * Q), int(y * Q))


def lay(im, mask, col):
    im.paste(Image.new("RGBA", im.size, (*col, 255)), (0, 0), mask) if not isinstance(col, Image.Image) else im.paste(col, (0, 0), mask)


def fade(a, b, c=None):
    t = np.linspace(0, 1, H * Q)[:, None]; a, b = np.array(a, float), np.array(b, float); m = np.array(c, float) if c else (a + b) / 2
    row = np.where(t < .5, a + (m - a) * t * 2, m + (b - m) * (t * 2 - 1)); im = np.repeat(row[:, None, :], W * Q, 1); return Image.fromarray(np.dstack([im, np.full(im.shape[:2], 255)]).astype("uint8"), "RGBA")


def word(im, text, font, size, fill, line, back, halo, x=60, y=300, squash=.86, wave=16, tilt=7, spots=None):
    """Fat letters, each a little on top of the last, with a solid side, an outline, a halo and a shine."""
    f = F(font, size); masks = []; at = x * Q
    for i, c in enumerate(text):
        m = Image.new("L", im.size); w = f.getlength(c)
        if c == " ": at += w * .7; continue
        g = Image.new("L", (int(w * 1.7) + 40, int(size * Q * 1.9))); ImageDraw.Draw(g).text((int(w * .35) + 20, int(size * Q * .35)), c, 255, f)
        g = g.rotate(rnd.uniform(-tilt, tilt), Image.BICUBIC, True); m.paste(g, (int(at - w * .35 - 20), int(y * Q - size * Q * 1.35 + np.sin(i * 1.3) * wave * Q))); masks.append(fat(m, 4)); at += w * squash
    whole = masks[0].copy()
    for m in masks[1:]: whole = ImageChops.lighter(whole, m)
    out = fat(whole, 11); deep = out.copy()
    for k in range(2, 22, 2): deep = ImageChops.lighter(deep, move(out, k * .9, k * .8))
    mist = fat(deep, 16).filter(ImageFilter.GaussianBlur(9 * Q)).point(lambda v: v * 6 // 10); lay(im, mist, halo)
    lay(im, fat(deep, 9), halo); lay(im, deep, back); d = ImageDraw.Draw(im)
    for _ in range(9):                                     # paint runs
        px = int(rnd.uniform(x + 20, at / Q - 20)) * Q; col = np.asarray(deep)[:, min(px, im.size[0] - 1)]
        if col.any(): b = int(np.nonzero(col)[0].max()); L = int(rnd.uniform(14, 62) * Q); d.line([(px, b - 6), (px, b + L)], (*back, 255), int(rnd.uniform(3, 6) * Q)); d.ellipse([px - 4 * Q, b + L - 4 * Q, px + 4 * Q, b + L + 5 * Q], (*back, 255))
    for m in masks:
        lay(im, fat(m, 8), line); lay(im, m, fill)
        if spots:
            s = Image.new("L", im.size); e = ImageDraw.Draw(s)
            for _ in range(200): r = rnd.uniform(2, 9) * Q; a, b = rnd.uniform(0, W * Q), rnd.uniform(H * Q * .52, H * Q); e.ellipse([a - r, b - r, a + r, b + r], 255)
            lay(im, ImageChops.multiply(s, m), spots)
        thin = ImageChops.subtract(m, move(m, 7, 8)); thin = ImageChops.multiply(ImageChops.multiply(thin, move(m, -6, -7)), move(m, 3, 3)); lay(im, thin.filter(ImageFilter.GaussianBlur(1.2 * Q)), (255, 255, 255))
    return at / Q


def shape(im, pts, col, line=(18, 12, 26), w=9, round_=True):
    d = ImageDraw.Draw(im); p = [(a * Q, b * Q) for a, b in pts]; m = Image.new("L", im.size); ImageDraw.Draw(m).polygon(p, 255)
    if round_: m = m.filter(ImageFilter.GaussianBlur(9 * Q)).point(lambda v: 255 if v > 127 else 0)
    lay(im, fat(m, w), line); lay(im, m, col); return m


def ball(im, x, y, rx, ry, col, line=(18, 12, 26), w=8):
    d = ImageDraw.Draw(im); k = lambda e: [(x - rx - e) * Q, (y - ry - e) * Q, (x + rx + e) * Q, (y + ry + e) * Q]
    if w: d.ellipse(k(w), (*line, 255))
    d.ellipse(k(0), (*col, 255))


def eye(im, x, y, r, col=(250, 246, 236), look=(.25, .1), lid=0, skin=None):
    ball(im, x, y, r, r, col); ball(im, x + r * look[0], y + r * look[1], r * .48, r * .48, (18, 12, 26), w=0); ball(im, x + r * (look[0] - .16), y + r * (look[1] - .2), r * .15, r * .15, (255, 255, 255), w=0)
    if lid: ImageDraw.Draw(im).pieslice([(x - r) * Q, (y - r) * Q, (x + r) * Q, (y + r) * Q], 180 + lid, 360 + lid, (*skin, 255), (18, 12, 26, 255), 6 * Q)


def stroke(im, pts, col, w): p = [(a * Q, b * Q) for a, b in pts]; d = ImageDraw.Draw(im); d.line(p, (*col, 255), int(w * Q), "curve"); [d.ellipse([a - w * Q / 2, b - w * Q / 2, a + w * Q / 2, b + w * Q / 2], (*col, 255)) for a, b in (p[0], p[-1])]


def arc(cx, cy, rx, ry, a, b, n=24): return [(cx + rx * np.cos(np.radians(t)), cy + ry * np.sin(np.radians(t))) for t in np.linspace(a, b, n)]


def crown(im, x, y, s): shape(im, [(x - s, y), (x - s * 1.1, y - s * .95), (x - s * .45, y - s * .45), (x, y - s * 1.2), (x + s * .45, y - s * .45), (x + s * 1.1, y - s * .95), (x + s, y)], (255, 206, 58), w=7, round_=False)


def tag(im, text, x, y, size, col, turn=-5):
    f = F("PermanentMarker-Regular.ttf", size); g = Image.new("RGBA", (int(f.getlength(text)) + 40, int(size * Q * 1.7))); ImageDraw.Draw(g).text((20, 0), text, (*col, 255), f); g = g.rotate(-turn, Image.BICUBIC, True); im.alpha_composite(g, (int(x * Q), int(y * Q)))


INK = (18, 12, 26); BUN = "Bungee-Regular.ttf"; MRK = "PermanentMarker-Regular.ttf"


def pigeon(im):
    word(im, "KING", BUN, 190, fade((255, 226, 96), (244, 92, 60), (255, 160, 60)), INK, (92, 28, 120), (240, 236, 250), x=420, y=286)
    x, y = 210, 214; shape(im, [(x - 150, y + 120), (x - 176, y + 60), (x - 60, y - 20), (x + 60, y - 10), (x + 92, y + 70), (x + 30, y + 136), (x - 70, y + 140)], (126, 134, 176)); shape(im, [(x - 130, y + 104), (x - 60, y + 14), (x + 26, y + 40), (x + 6, y + 104)], (92, 98, 146), w=5)
    shape(im, [(x + 6, y + 14), (x + 4, y - 60), (x + 40, y - 110), (x + 96, y - 96), (x + 106, y - 40), (x + 88, y + 26)], (70, 168, 150)); ball(im, x + 60, y - 62, 58, 54, (108, 116, 164)); eye(im, x + 76, y - 70, 22, (255, 170, 60), (.2, 0))
    shape(im, [(x + 112, y - 62), (x + 164, y - 44), (x + 112, y - 34)], (246, 200, 90), w=6, round_=False); crown(im, x + 52, y - 116, 46)
    for k in (-20, 24): stroke(im, [(x + k, y + 140), (x + k, y + 172), (x + k + 26, y + 176)], (236, 110, 70), 9)
    tag(im, "of the ledge", 640, 300, 44, (250, 246, 236))


def cat(im):
    word(im, "MEOW", BUN, 176, fade((120, 246, 230), (40, 110, 220), (60, 200, 240)), INK, (20, 40, 110), (255, 120, 190), x=60, y=280, spots=(200, 255, 250))
    x, y = 850, 196; shape(im, [(x - 120, y - 40), (x - 124, y - 150), (x - 50, y - 100), (x + 50, y - 100), (x + 124, y - 150), (x + 120, y - 40), (x + 92, y + 80), (x, y + 112), (x - 92, y + 80)], (44, 34, 62))
    for s in (-1, 1):
        shape(im, [(x + s * 104, y - 122), (x + s * 98, y - 72), (x + s * 66, y - 90)], (255, 120, 170), w=0, round_=False); eye(im, x + s * 48, y - 16, 34, (190, 255, 90), (.1 * s, 0), 0)
        for k in (0, 1, 2): stroke(im, [(x + s * 60, y + 46 + k * 9), (x + s * 150, y + 26 + k * 24)], (240, 236, 250), 4)
    shape(im, [(x - 14, y + 28), (x + 14, y + 28), (x, y + 44)], (255, 120, 170), w=0, round_=False); stroke(im, arc(x - 18, y + 50, 18, 16, 0, 160), (240, 236, 250), 5); stroke(im, arc(x + 18, y + 50, 18, 16, 20, 180), (240, 236, 250), 5)


def faces(im):
    x = 200
    for k, (skin, hair) in enumerate((((112, 66, 44), (30, 18, 34)), ((246, 196, 160), (214, 74, 44)))):
        g = Image.new("RGBA", im.size); ball(g, x, 190, 128, 150, hair); ball(g, x, 214, 96, 122, skin); ball(g, x - 44, 196, 26, 20, (250, 246, 236), w=5); ball(g, x + 44, 196, 26, 20, (250, 246, 236), w=5)
        for s in (-44, 44): ball(g, x + s + 6, 198, 12, 13, (90, 40, 160) if k else (30, 90, 80), w=0); stroke(g, arc(x + s, 180, 34, 18, 200, 340), INK, 9)
        stroke(g, [(x + 2, 200), (x + 14, 240), (x - 4, 244)], INK, 6); stroke(g, arc(x, 262 if k else 270, 44, 30 if k else 18, 20, 160), INK, 8); half = Image.new("L", im.size); ImageDraw.Draw(half).rectangle([0, 0, x * Q, H * Q] if not k else [x * Q, 0, W * Q, H * Q], 255); im.paste(g, (0, 0), ImageChops.multiply(half, g.getchannel("A")))
    stroke(im, [(x, 24), (x - 10, 90), (x + 8, 150), (x - 8, 230), (x + 6, 300), (x, 372)], (255, 224, 90), 9)
    word(im, "BOTH", BUN, 196, fade((255, 128, 196), (120, 40, 210), (214, 70, 220)), INK, (40, 12, 90), (255, 232, 120), x=390, y=276)
    tag(im, "of me", 800, 306, 62, (255, 232, 120))


def sleep(im):
    word(im, "NO SLEEP", BUN, 142, fade((214, 255, 110), (30, 168, 120), (110, 220, 90)), INK, (14, 72, 70), (250, 250, 236), x=54, y=250, spots=(236, 255, 190))
    for i, s in enumerate((-1, 1)): eye(im, 500 + s * 66, 330, 44, look=(.0, .2), lid=1, skin=(120, 60, 160))
    tag(im, "tenth ave", 660, 296, 56, (250, 250, 236)); tag(im, "till tuesday", 40, 306, 46, (214, 255, 110), 3)


def fish(im):
    word(im, "FRESH", BUN, 172, fade((255, 244, 214), (255, 120, 90), (255, 190, 120)), INK, (176, 30, 60), (60, 210, 220), x=60, y=262)
    x, y = 842, 196; shape(im, [(x - 60, y), (x - 144, y - 70), (x - 128, y), (x - 144, y + 70)], (40, 160, 190)); shape(im, [(x - 90, y), (x - 20, y - 84), (x + 80, y - 74), (x + 140, y + 4), (x + 80, y + 78), (x - 20, y + 84)], (60, 210, 220))
    for a in range(3):
        for b in range(3 - a % 2): stroke(im, arc(x - 34 + a * 34, y - 34 + b * 36 + (a % 2) * 18, 18, 18, -80, 80, 10), (20, 110, 150), 6)
    eye(im, x + 82, y - 20, 28, look=(.2, .25)); stroke(im, arc(x + 118, y + 40, 26, 16, 180, 300), INK, 8); [ball(im, x + 120 + k * 14, y - 90 - k * 34, 10 - k * 2, 10 - k * 2, (220, 250, 255), w=5) for k in range(3)]


def copyt(im):
    word(im, "COPY", BUN, 186, fade((206, 160, 255), (96, 40, 220), (150, 90, 250)), INK, (30, 14, 80), (90, 240, 230), x=50, y=262)
    word(im, "THAT", BUN, 104, fade((255, 255, 255), (170, 240, 240)), INK, (30, 14, 80), (255, 120, 190), x=640, y=196, wave=8)
    for k, c in enumerate(((255, 120, 190), (255, 206, 58), (90, 240, 230))): ball(im, 706 + k * 92, 300, 38, 44, c); [ball(im, 706 + k * 92 + s * 14, 292, 6, 9, INK, w=0) for s in (-1, 1)]; stroke(im, arc(706 + k * 92, 306, 16, 12 if k != 1 else -10, 10, 170) if k != 1 else arc(706 + 92, 322, 16, 10, 190, 350), INK, 5)


def robot(im):
    word(im, "BEEP BOOP", BUN, 118, fade((255, 214, 90), (230, 80, 40), (250, 150, 50)), INK, (110, 26, 40), (230, 240, 255), x=300, y=232, squash=.86)
    x, y = 150, 200; shape(im, [(x - 104, y - 92), (x + 104, y - 92), (x + 104, y + 84), (x - 104, y + 84)], (160, 176, 206)); stroke(im, [(x, y - 104), (x, y - 142)], INK, 9); ball(im, x, y - 152, 16, 16, (255, 90, 90))
    for s in (-1, 1): eye(im, x + s * 46, y - 26, 32, (150, 255, 240), (0, 0)); shape(im, [(x + s * 112, y - 24), (x + s * 142, y - 24), (x + s * 142, y + 22), (x + s * 112, y + 22)], (110, 120, 160), round_=False)
    shape(im, [(x - 62, y + 26), (x + 62, y + 26), (x + 62, y + 60), (x - 62, y + 60)], (40, 34, 60), w=6, round_=False); [stroke(im, [(x + k, y + 28), (x + k, y + 58)], (160, 176, 206), 5) for k in (-36, -12, 12, 36)]
    tag(im, "(it's shy)", 640, 278, 56, (230, 240, 255))


def banana(im):
    x, y = 176, 200; p = arc(x + 40, y - 60, 170, 190, 40, 176) + arc(x + 60, y - 70, 110, 110, 176, 40)[1:]; shape(im, p, (255, 222, 70), w=10)
    shape(im, [(x + 128, y + 46), (x + 176, y + 20), (x + 188, y + 48), (x + 150, y + 74)], (110, 74, 30), w=7, round_=False)
    shape(im, [(x - 116, y - 6), (x + 6, y - 6), (x - 4, y + 38), (x - 46, y + 38), (x - 56, y + 14), (x - 66, y + 38), (x - 106, y + 38)], INK, w=3, round_=False); stroke(im, [(x - 98, y + 6), (x - 78, y + 26)], (120, 230, 255), 6); stroke(im, [(x - 34, y + 6), (x - 14, y + 26)], (120, 230, 255), 6); stroke(im, arc(x - 40, y + 56, 34, 24, 10, 150), INK, 8)
    word(im, "SMOOTH", BUN, 150, fade((255, 246, 170), (255, 120, 170), (255, 180, 150)), INK, (150, 24, 110), (90, 240, 200), x=360, y=262, squash=.82)


def late(im):
    word(im, "LATE AGAIN", MRK, 150, fade((255, 255, 255), (150, 200, 255), (210, 230, 255)), INK, (36, 60, 160), (255, 96, 110), x=50, y=250, squash=.9, wave=8, tilt=4)
    x, y = 900, 290; ball(im, x, y, 74, 74, (250, 246, 236)); stroke(im, [(x, y), (x, y - 48)], INK, 9); stroke(im, [(x, y), (x + 34, y + 16)], INK, 9); [stroke(im, [(x + 60 * np.cos(a), y + 60 * np.sin(a)), (x + 68 * np.cos(a), y + 68 * np.sin(a))], INK, 6) for a in np.radians(range(0, 360, 30))]
    tag(im, "sorry boss", 300, 306, 50, (255, 210, 120), 3)


def ghost(im):
    word(im, "BOO!", BUN, 200, fade((255, 170, 90), (255, 60, 120), (255, 110, 110)), INK, (80, 14, 80), (170, 255, 170), x=70, y=280)
    x, y = 800, 200; shape(im, arc(x, y - 30, 108, 120, 180, 360) + [(x + 108, y + 130), (x + 70, y + 96), (x + 36, y + 136), (x, y + 98), (x - 36, y + 136), (x - 70, y + 96), (x - 108, y + 130)], (240, 244, 255)); [ball(im, x + s * 38, y - 40, 18, 27, INK, w=0) for s in (-1, 1)]; ball(im, x, y + 24, 20, 26, INK, w=0); [ball(im, x + s * 72, y + 2, 17, 11, (255, 170, 200), w=0) for s in (-1, 1)]
    tag(im, "sorry", 890, 60, 44, (170, 255, 170), -8)


if __name__ == "__main__":
    sheet = Image.new("RGBA", (W * 2, H * 5)); all_ = [pigeon, cat, faces, sleep, fish, copyt, robot, banana, late, ghost]
    for i, f in enumerate(all_):
        im = Image.new("RGBA", (W * Q, H * Q)); f(im); a = np.asarray(im).astype(float)
        dust = np.asarray(Image.fromarray((rnd.random((H // 2, W // 2)) * 255).astype("uint8")).resize(im.size, Image.BICUBIC)).astype(float) / 255; a[..., 3] *= .90 + .10 * dust          # a coat of paint is never quite even
        im = Image.fromarray(a.clip(0, 255).astype("uint8"), "RGBA").resize((W - 16, H - 16), Image.LANCZOS); sheet.paste(im, (i % 2 * W + 8, i // 2 * H + 8))
    sheet.save(sys.argv[1]); print(sheet.size)
