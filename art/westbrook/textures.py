"""Westbrook's surfaces, windows and signs, all generated here. Writes PNGs to game/assets/westbrook."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "../../game/assets/westbrook/")
R = np.random.default_rng(5)
S = 512


def cloud(n=S, octaves=5, start=4, seed=0):
    """Tiling soft noise, 0..1."""
    r = np.random.default_rng(seed)
    a = np.zeros((n, n)); w = 1.0; t = 0
    for o in range(octaves):
        k = start * 2 ** o
        if k > n: break
        g = np.tile(r.random((k, k)), (3, 3)).astype(np.float32)
        im = Image.fromarray(g).resize((n * 3, n * 3), Image.BICUBIC)
        a += np.asarray(im)[n:2 * n, n:2 * n] * w; t += w; w *= .55
    a /= t
    return np.clip((a - a.min()) / (a.max() - a.min()), 0, 1)


def save(name, a):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(OUT + name + ".png", optimize=True)


def tint(base, v):
    return np.array(base, float)[None, None] * v[..., None]


def relief(h, k=1.2):
    """Light from the top left baked in softly, so flat walls show their joints."""
    return 1 + np.clip((h - np.roll(np.roll(h, 1, 0), 1, 1)) * k, -.35, .35)


def brick(name, cols, mortar, seed):
    rows, per = 16, 8                      # 2 m tile: 12.5 cm courses, 25 cm bricks
    r = np.random.default_rng(seed)
    y, x = np.mgrid[0:S, 0:S]
    row = y * rows // S
    xs = (x + (row % 2) * S // per // 2) % S
    col = xs * per // S
    fy, fx = (y * rows / S) % 1, (xs * per / S) % 1
    gap = np.minimum(np.minimum(fy, 1 - fy) * (S / rows), np.minimum(fx, 1 - fx) * (S / per))
    m = np.clip((gap - 1.2) / 1.4, 0, 1)
    pick = r.integers(0, len(cols), (rows, per))[row, col]
    v = (r.normal(1, .08, (rows, per))[row, col]) * (.82 + .3 * cloud(seed=seed, start=16))
    face = np.array(cols, float)[pick] * v[..., None]
    h = m * (.8 + .2 * cloud(seed=seed + 1, start=32))
    a = face * m[..., None] + np.array(mortar, float) * (1 - m[..., None])
    save(name, a * relief(h, .45)[..., None] * (.86 + .22 * cloud(seed=seed + 2, start=2))[..., None])


def surfaces():
    brick("brick_red", [(132, 62, 48), (148, 74, 55), (118, 54, 44), (140, 66, 58)], (96, 84, 78), 1)
    brick("brick_tan", [(176, 142, 104), (188, 154, 116), (164, 130, 96)], (128, 116, 102), 2)
    brick("brick_plum", [(98, 66, 88), (110, 74, 98), (88, 58, 80)], (78, 68, 80), 3)
    brick("brick_white", [(196, 190, 182), (206, 201, 194), (184, 178, 172)], (150, 146, 142), 4)
    c, d = cloud(seed=10), cloud(seed=11, start=64, octaves=3)
    save("plaster", tint((178, 170, 160), .86 + .16 * c + .06 * d))
    crack = np.abs(cloud(seed=12, start=3) - .5)
    asphalt = .72 + .22 * cloud(seed=13, start=2) + .30 * (cloud(seed=14, start=128, octaves=2) - .5)
    save("asphalt", tint((62, 62, 70), asphalt * (1 - .35 * np.clip(1 - crack / .006, 0, 1))))
    y, x = np.mgrid[0:S, 0:S] / S * 2                                   # sidewalk: 1 m slabs, 2 m tile
    g = np.minimum(np.minimum(x % 1, 1 - x % 1), np.minimum(y % 1, 1 - y % 1))
    slab = R.normal(1, .05, (2, 2))[(y % 2).astype(int), (x % 2).astype(int)]
    a = slab * (.84 + .2 * cloud(seed=15, start=3)) * (1 + .12 * (cloud(seed=16, start=128, octaves=2) - .5))
    a *= .45 + .55 * np.clip((g - .006) / .012, 0, 1)
    gum = np.ones((S, S))
    for _ in range(26):
        cx, cy, rr = R.random() * 2, R.random() * 2, R.uniform(.012, .026)
        gum[np.hypot(x - cx, y - cy) < rr] = .78
    save("sidewalk", tint((150, 146, 146), a * gum))
    save("concrete", tint((142, 138, 140), (.8 + .22 * c + .1 * (d - .5))))
    save("roof", tint((74, 70, 80), (.78 + .25 * cloud(seed=17, start=3) + .25 * (cloud(seed=18, start=128, octaves=2) - .5)) * (.8 + .2 * np.clip(np.abs((x % 1) - .5) * 60, 0, 1))))
    save("metal", tint((158, 158, 166), .84 + .12 * cloud(seed=19, start=4) + .05 * R.random((S, 1))))
    w = .5 + .5 * np.cos(x * np.pi * 8)
    save("shutter", tint((150, 150, 160), (.62 + .42 * w.T ** .6) * (.92 + .1 * c)))
    planks = R.normal(1, .1, 8)[(x * 4).astype(int) % 8]
    grain = np.asarray(Image.fromarray(R.random((S // 32, S)).astype(np.float32)).resize((S, S), Image.BICUBIC))
    e = np.clip(np.minimum((x * 4) % 1, 1 - (x * 4) % 1) / .04, 0, 1)
    save("wood", tint((150, 104, 66), planks * (.78 + .3 * grain) * (.55 + .45 * e)))
    save("plain", np.full((8, 8, 3), 255))
    # leaves and chain-link carry transparency
    im = Image.new("RGBA", (S, S), (60, 84, 60, 0)); dr = ImageDraw.Draw(im)
    for _ in range(620):
        cx, cy = R.random(2) * S; an = R.random() * 6.28; l = R.uniform(18, 34); g_ = R.uniform(.55, 1.15)
        p = [(cx + l * np.cos(an), cy + l * np.sin(an)), (cx + l * .42 * np.cos(an + 1.57), cy + l * .42 * np.sin(an + 1.57)), (cx - l * .7 * np.cos(an), cy - l * .7 * np.sin(an)), (cx + l * .42 * np.cos(an - 1.57), cy + l * .42 * np.sin(an - 1.57))]
        for ox in (-S, 0, S):
            dr.polygon([(q[0] + ox, q[1]) for q in p], fill=(int(88 * g_), int(132 * g_), int(72 * g_), 255))
    im.save(OUT + "leaves.png", optimize=True)
    im = Image.new("RGBA", (256, 256), (150, 154, 166, 0)); dr = ImageDraw.Draw(im)
    for k in range(-256, 512, 32):
        dr.line((k, 0, k + 256, 256), fill=(150, 154, 166, 255), width=4); dr.line((k + 256, 0, k, 256), fill=(150, 154, 166, 255), width=4)
    im.save(OUT + "fence.png")


# ---- windows: a 4 x 4 sheet of rooms seen from outside. Rows 0-2 lit, row 3 dark.
def windows():
    n = 256
    sheet = Image.new("RGB", (n * 4, n * 4))
    warm = [(255, 190, 110), (255, 164, 88), (250, 206, 140), (168, 206, 255), (214, 150, 255), (255, 176, 120), (120, 220, 214), (255, 196, 120), (255, 180, 98), (255, 150, 150), (252, 214, 156), (190, 170, 255)]
    for i in range(16):
        r = np.random.default_rng(40 + i)
        lit = i < 12
        base = np.array(warm[i] if lit else (26, 30, 48), float)
        y, x = np.mgrid[0:n, 0:n] / n
        glow = np.exp(-(((x - r.uniform(.25, .75)) / .5) ** 2 + ((y - .25) / .6) ** 2))
        a = base[None, None] * ((.42 + .58 * glow) if lit else (.7 + .5 * (1 - y)))[..., None]
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
        dark = tuple(int(v * .30) for v in base)
        k = i % 6
        if lit:
            d.rectangle((0, n * .80, n, n), fill=dark + (150,))
            if k in (0, 3):                                             # plant and shelf
                for q in range(9):
                    an = r.uniform(-1.2, 1.2); d.line((60, 200, 60 + 80 * np.sin(an), 200 - 80 * np.cos(an)), fill=dark + (255,), width=9)
                d.rectangle((42, 196, 78, 236), fill=dark + (255,)); d.rectangle((150, 60, 236, 68), fill=dark + (255,))
                for q in range(6): d.rectangle((154 + q * 13, 60 - r.integers(18, 34), 164 + q * 13, 60), fill=tuple(r.integers(60, 190, 3)) + (255,))
            if k in (1, 4):                                             # someone's silhouette
                cx = r.integers(80, 180); d.ellipse((cx - 22, 92, cx + 22, 142), fill=dark + (235,)); d.rounded_rectangle((cx - 46, 140, cx + 46, 270), 34, fill=dark + (235,))
            if k in (2, 5):                                             # lamp and picture
                d.polygon([(168, 110), (212, 110), (226, 152), (154, 152)], fill=(255, 240, 205, 255)); d.line((190, 152, 190, 250), fill=dark + (255,), width=6)
                d.rectangle((40, 60, 110, 118), outline=dark + (255,), width=7, fill=tuple(int(v) for v in base * .6) + (255,))
        if i % 3 != 1:                                                  # curtains or blinds
            if i % 2:
                for q in range(0, int(n * r.uniform(.3, .8)), 13): d.rectangle((0, q, n, q + 8), fill=tuple(int(v * .78) for v in base) + (235,))
            else:
                for side in (0, 1):
                    for q in range(6):
                        xx = q * 12 if side == 0 else n - 12 - q * 12
                        d.rectangle((xx, 0, xx + 12, n), fill=tuple(int(v * (.62 + .14 * (q % 2))) for v in base) + (255,))
        sheet.paste(im, ((i % 4) * n, (i // 4) * n))
    sheet.save(OUT + "windows.png", optimize=True)


# ---- signs: one 2048 sheet; layout is shared with the map builder
F = dict(bungee="Bungee-Regular.ttf", bebas="BebasNeue-Regular.ttf", marker="PermanentMarker-Regular.ttf", monoton="Monoton-Regular.ttf", script="Pacifico-Regular.ttf")
SIGNS = {  # name: (x, y, w, h) in pixels
    "deli": (0, 0, 1024, 192), "laundry": (1024, 0, 1024, 192), "records": (0, 192, 1024, 192), "pizza": (1024, 192, 1024, 192),
    "kicks": (0, 384, 1024, 192), "garage": (1024, 384, 1024, 192), "barber": (0, 576, 1024, 192), "arcade": (1024, 576, 1024, 192),
    "westbrook": (0, 768, 1024, 256), "open": (1024, 768, 256, 128), "atm": (1280, 768, 256, 128), "street1": (1536, 768, 512, 96), "street2": (1536, 864, 512, 96), "slice": (1024, 896, 256, 128), "late": (1280, 896, 256, 128),
    "mural": (0, 1024, 1024, 512), "billboard": (1024, 1024, 1024, 512), "poster0": (0, 1536, 256, 384), "poster1": (256, 1536, 256, 384), "poster2": (512, 1536, 256, 384), "poster3": (768, 1536, 256, 384),
    "shop0": (1024, 1536, 512, 256), "shop1": (1536, 1536, 512, 256), "shop2": (1024, 1792, 512, 256), "shop3": (1536, 1792, 512, 256)}


MARKS = {  # second sheet, 2048 x 1024
    "lantern": (0, 0, 1024, 192), "cinema": (1024, 0, 1024, 192), "showing": (0, 192, 1024, 128), "noodle": (1024, 192, 1024, 192), "pawn": (0, 320, 1024, 192), "diner": (1024, 384, 1024, 192), "pier": (0, 512, 1024, 192), "florist": (1024, 576, 1024, 192),
    "hotel": (0, 704, 160, 320), "banner": (160, 704, 192, 320), "paint0": (352, 704, 192, 256), "paint1": (544, 704, 192, 256), "paint2": (736, 704, 192, 256), "paint3": (928, 768, 256, 192), "staff": (1184, 768, 256, 96), "exit": (1184, 864, 256, 96),
    "station": (1440, 768, 608, 96), "garnet": (1440, 864, 304, 72), "dock": (1744, 864, 304, 72), "fish": (1440, 936, 304, 88), "win": (1744, 936, 304, 88)}


def font(k, size):
    return ImageFont.truetype(os.path.join(HERE, "fonts", F[k]), size)


def fit(d, text, k, w, h):
    s = h
    while s > 8:
        b = d.textbbox((0, 0), text, font=font(k, s))
        if b[2] - b[0] <= w and b[3] - b[1] <= h: break
        s -= 4
    return font(k, s), b


def put(im, text, k, box, fill, glow=0):
    x, y, w, h = box
    d = ImageDraw.Draw(im)
    f, b = fit(d, text, k, w, h)
    at = (x + (w - b[2] + b[0]) / 2 - b[0], y + (h - b[3] + b[1]) / 2 - b[1])
    if glow:
        g = Image.new("RGB", im.size); ImageDraw.Draw(g).text(at, text, font=f, fill=fill)
        a = np.asarray(im, float)
        for r_, s in ((glow, .9), (glow * 3, .7)): a = a + np.asarray(g.filter(ImageFilter.GaussianBlur(r_)), float) * s
        im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
        fill = tuple(int(v * .35 + 255 * .65) for v in fill)
    ImageDraw.Draw(im).text(at, text, font=f, fill=fill)


def star(d, cx, cy, r, fill):
    p = []
    for i in range(8):
        a = i * np.pi / 4 + .22; q = r if i % 2 == 0 else r * .30
        p.append((cx + q * np.sin(a), cy - q * np.cos(a)))
    d.polygon(p, fill=fill)


def signs():
    sheet = Image.new("RGB", (2048, 2048), (20, 18, 26))
    def board(name, bg, draw):
        x, y, w, h = SIGNS[name]; im = Image.new("RGB", (w, h), bg); draw(im, ImageDraw.Draw(im), w, h); sheet.paste(im, (x, y))
    def simple(name, bg, text, k, fill, line, sub=None, glow=5):
        def go(im, d, w, h):
            d.rounded_rectangle((8, 8, w - 9, h - 9), 18, outline=line, width=5)
            put(im, text, k, (50, 26, w - 100, h - (78 if sub else 52)), fill, glow)
            if sub: put(im, sub, "bebas", (60, h - 50, w - 120, 28), line)
        board(name, bg, go)
    simple("deli", (24, 58, 48), "UP LATE DELI", "bungee", (255, 214, 92), (120, 220, 170), "COLD DRINKS  .  HOT SANDWICHES  .  ALL NIGHT")
    simple("laundry", (28, 40, 88), "Loose Change Laundry", "script", (130, 226, 255), (120, 160, 255))
    simple("records", (52, 22, 60), "LOW CEILING RECORDS", "bungee", (255, 120, 210), (190, 120, 255))
    simple("pizza", (122, 26, 30), "Big Tilt Pizza", "script", (255, 236, 200), (255, 190, 90))
    simple("kicks", (20, 18, 28), "FOURTH STAR KICKS", "bebas", (240, 232, 214), (150, 96, 220))
    simple("barber", (30, 30, 36), "CLEAN SLATE CUTS", "bebas", (255, 246, 230), (230, 70, 70))
    simple("arcade", (18, 14, 40), "LAST   TOKEN", "monoton", (90, 246, 236), (255, 80, 190), glow=7)
    simple("garage", (44, 40, 38), "DRE'S GARAGE", "bungee", (255, 160, 72), (214, 204, 186), "REPAIRS  .  RESTORATIONS  .  NO DUMB QUESTIONS")
    board("westbrook", (0, 0, 0), lambda im, d, w, h: put(im, "Westbrook", "script", (60, 20, w - 120, h - 40), (196, 110, 255), 8))
    board("open", (10, 8, 14), lambda im, d, w, h: put(im, "OPEN", "bungee", (24, 24, w - 48, h - 48), (255, 70, 90), 5))
    board("atm", (12, 40, 80), lambda im, d, w, h: put(im, "CASH", "bebas", (24, 14, w - 48, h - 28), (240, 250, 255), 3))
    board("slice", (10, 8, 14), lambda im, d, w, h: put(im, "SLICES", "bungee", (18, 24, w - 36, h - 48), (255, 190, 70), 5))
    board("late", (10, 8, 14), lambda im, d, w, h: put(im, "24 HRS", "bungee", (18, 24, w - 36, h - 48), (110, 255, 170), 5))
    for n, t in (("street1", "MARLOW ST"), ("street2", "TENTH AVE")):
        board(n, (24, 96, 72), lambda im, d, w, h: (d.rectangle((4, 4, w - 5, h - 5), outline=(230, 236, 230), width=3), put(im, t, "bebas", (30, 14, w - 60, h - 28), (240, 244, 240))))
    def mural(im, d, w, h):
        y, x = np.mgrid[0:h, 0:w] / h
        a = np.zeros((h, w, 3)); a[:] = (74, 38, 108)
        for k, c in enumerate(((112, 58, 160), (232, 108, 96), (250, 180, 92), (64, 190, 186))):
            wave = .22 + k * .19 + .09 * np.sin(x * 3.2 + k * 1.3) + .04 * np.sin(x * 7 + k)
            a[y > wave] = c
        im.paste(Image.fromarray(a.astype(np.uint8))); d = ImageDraw.Draw(im)
        star(d, 170, 250, 150, (244, 232, 208)); star(d, 170, 250, 104, (74, 38, 108))
        for o, f in ((9, (30, 20, 44)), (0, (250, 242, 224))):
            put(im, "WESTBROOK", "marker", (310 + o, 90 + o, 670, 190), f); put(im, "IS HOME", "marker", (430 + o, 290 + o, 420, 130), f)
    board("mural", (0, 0, 0), mural)
    def bill(im, d, w, h):
        a = np.linspace(0, 1, h)[:, None, None] * np.array([90, 30, 40.]) + np.array([40, 24, 84.]); im.paste(Image.fromarray(np.tile(a, (1, w, 1)).astype(np.uint8))); d = ImageDraw.Draw(im)
        for r_ in range(6): d.ellipse((690 - r_ * 46, 256 - r_ * 46, 690 + r_ * 46, 256 + r_ * 46), outline=(255, 130 + r_ * 18, 160), width=5)
        star(d, 690, 256, 120, (255, 226, 170))
        put(im, "FIZZLE", "bungee", (50, 120, 460, 150), (255, 226, 120), 4); put(im, "the soda that argues back", "script", (56, 290, 450, 60), (240, 230, 255))
    board("billboard", (0, 0, 0), bill)
    P = [("ROOF PARTY", "FRIDAY", (120, 50, 170), (255, 210, 90)), ("LOST CAT", "answers to Kevin", (232, 224, 204), (40, 36, 44)), ("OPEN MIC", "bring earplugs", (220, 84, 70), (250, 240, 220)), ("3 ON 3", "TENTH AVE COURT", (30, 120, 124), (255, 236, 190))]
    for i, (t, s, bg, fg) in enumerate(P):
        def go(im, d, w, h):
            put(im, t, "bungee", (18, 30, w - 36, 80), fg); put(im, s, "bebas", (22, h - 74, w - 44, 44), fg)
            if i == 1: d.ellipse((66, 150, 190, 274), fill=fg); d.polygon([(72, 180), (76, 120), (118, 156)], fill=fg); d.polygon([(184, 180), (180, 120), (138, 156)], fill=fg); [d.ellipse((q, 192, q + 20, 216), fill=bg) for q in (98, 140)]
            else: star(d, w // 2, 210, 78, fg)
        board(f"poster{i}", bg, go)
    def shop(i):                                                    # what you see through each shop window
        pal = [((255, 206, 130), (90, 60, 40)), ((190, 220, 255), (60, 80, 120)), ((230, 150, 255), (70, 40, 90)), ((255, 178, 110), (110, 50, 40))][i]
        def go(im, d, w, h):
            y, x = np.mgrid[0:h, 0:w] / h
            g = .45 + .55 * np.exp(-((y - .1) / .7) ** 2) * (.8 + .2 * np.cos(x * 9))
            im.paste(Image.fromarray(np.clip(np.array(pal[0], float) * g[..., None], 0, 255).astype(np.uint8))); d = ImageDraw.Draw(im)
            r = np.random.default_rng(70 + i)
            if i == 1:                                              # washing machines
                for q in range(6):
                    xx = 14 + q * 83; d.rounded_rectangle((xx, 110, xx + 74, 236), 8, fill=(226, 232, 240)); d.ellipse((xx + 12, 142, xx + 62, 192), fill=(70, 90, 130)); d.ellipse((xx + 20, 150, xx + 54, 184), fill=(130, 180, 220)); d.rectangle((xx + 8, 118, xx + 40, 128), fill=(90, 110, 160))
            else:
                for s_ in range(3):
                    yy = 84 + s_ * 58; d.rectangle((10, yy, w - 10, yy + 7), fill=pal[1]); xx = 16
                    while xx < w - 40:
                        ww = int(r.integers(12, 34)); hh = int(r.integers(22, 46)); c = tuple(int(v) for v in r.integers(70, 245, 3))
                        if i == 2: d.rectangle((xx, yy - 44, xx + 44, yy), fill=c); d.ellipse((xx + 10, yy - 34, xx + 34, yy - 10), fill=(24, 20, 30)); xx += 50
                        else: d.rounded_rectangle((xx, yy - hh, xx + ww, yy), 4, fill=c); xx += ww + 5
                d.rectangle((0, 222, w, h), fill=tuple(int(v * .7) for v in pal[1]))
            d.rectangle((0, 0, w, 10), fill=(255, 250, 236))
        board(f"shop{i}", (0, 0, 0), go)
    for i in range(4): shop(i)
    sheet.save(OUT + "signs.png", optimize=True)


def marks():
    sheet = Image.new("RGB", (2048, 1024), (20, 18, 26))
    def board(name, bg, draw):
        x, y, w, h = MARKS[name]; im = Image.new("RGB", (w, h), bg); draw(im, ImageDraw.Draw(im), w, h); sheet.paste(im, (x, y))
    def simple(name, bg, text, k, fill, line, sub=None, glow=5):
        def go(im, d, w, h):
            d.rounded_rectangle((6, 6, w - 7, h - 7), 14, outline=line, width=4); m = h // 7
            put(im, text, k, (m * 2, m, w - m * 4, h - m * 2 - (34 if sub else 0)), fill, glow)
            if sub: put(im, sub, "bebas", (60, h - 48, w - 120, 28), line)
        board(name, bg, go)
    simple("lantern", (34, 18, 20), "LANTERN HOUSE", "bebas", (255, 206, 120), (214, 150, 70), "AUCTIONS  .  CURIOSITIES  .  BY INVITATION, MOSTLY", 4)
    simple("cinema", (40, 14, 48), "THE BIG GLOW", "monoton", (255, 120, 210), (255, 206, 110), glow=7); simple("noodle", (60, 20, 22), "MIDNIGHT NOODLE", "bungee", (255, 226, 130), (255, 110, 90), "SLURP RESPONSIBLY")
    simple("pawn", (20, 44, 40), "SECOND CHANCE PAWN", "bebas", (240, 236, 200), (240, 190, 80), "NO QUESTIONS  .  SOME ANSWERS"); simple("diner", (18, 34, 58), "Night Shift Diner", "script", (150, 236, 255), (255, 110, 130))
    simple("pier", (22, 20, 52), "WESTBROOK PIER", "bungee", (255, 214, 100), (90, 226, 220), "RIDES  .  SNACKS  .  REGRETS"); simple("florist", (28, 50, 36), "Bloom & Gloom Flowers", "script", (255, 190, 214), (150, 220, 150))
    simple("staff", (60, 18, 22), "STAFF ONLY", "bebas", (255, 236, 214), (214, 150, 70), glow=0); simple("exit", (10, 40, 24), "WAY OUT", "bebas", (150, 255, 180), (60, 200, 110)); simple("station", (24, 96, 72), "CANAL ST STATION", "bebas", (240, 244, 240), (230, 236, 230), glow=0)
    for n, t in (("garnet", "CANAL ST"), ("dock", "DOCK ST")): simple(n, (24, 96, 72), t, "bebas", (240, 244, 240), (230, 236, 230), glow=0)
    simple("fish", (20, 60, 90), "FRIED THINGS", "bungee", (255, 236, 160), (255, 190, 90)); simple("win", (110, 30, 70), "EVERYBODY WINS", "bungee", (255, 236, 160), (255, 130, 180))
    board("showing", (246, 238, 214), lambda im, d, w, h: (d.rectangle((6, 6, w - 7, h - 7), outline=(180, 40, 60), width=4), put(im, "TONIGHT   HE'S RIGHT BEHIND YOU 3", "bebas", (40, 22, w - 80, h - 44), (40, 26, 40))))
    def down(im, d, w, h):
        d.rounded_rectangle((6, 6, w - 7, h - 7), 14, outline=(255, 90, 120), width=5)
        for i, c in enumerate("HOTEL"): put(im, c, "bungee", (30, 22 + i * 56, w - 60, 48), (255, 120, 140), 5)
    board("hotel", (30, 12, 28), down)
    def cat(im, d, cx, cy, q, body, eye):
        d.polygon([(cx - q, cy - q * .2), (cx - q * .92, cy - q * 1.35), (cx - q * .28, cy - q * .78)], fill=body); d.polygon([(cx + q, cy - q * .2), (cx + q * .92, cy - q * 1.35), (cx + q * .28, cy - q * .78)], fill=body)
        d.ellipse((cx - q, cy - q * .9, cx + q, cy + q * .85), fill=body)
        for e in (-1, 1): d.polygon([(cx + e * q * .72, cy - q * .22), (cx + e * q * .42, cy - q * .38), (cx + e * q * .16, cy - q * .02), (cx + e * q * .46, cy + q * .10)], fill=eye); d.ellipse((cx + e * q * .44 - 3, cy - q * .24, cx + e * q * .44 + 3, cy + q * .05), fill=body)
        d.polygon([(cx - 7, cy + q * .24), (cx + 7, cy + q * .24), (cx, cy + q * .36)], fill=eye)
    def banner(im, d, w, h):
        d.rectangle((8, 8, w - 9, h - 9), outline=(240, 190, 90), width=3); cat(im, d, w // 2, 124, 58, (246, 196, 92), (40, 14, 24)); put(im, "THE MIDNIGHT", "bebas", (18, 204, w - 36, 32), (250, 226, 180)); put(im, "CAT", "bebas", (18, 238, w - 36, 44), (250, 226, 180)); put(im, "LATE VIEWING", "bebas", (30, 288, w - 60, 18), (240, 190, 90))
    board("banner", (90, 20, 34), banner)
    def art(i):
        def go(im, d, w, h):
            q = np.random.default_rng(40 + i); pal = [((30, 40, 70), (230, 150, 80), (240, 220, 180), (160, 50, 60)), ((200, 180, 150), (40, 70, 80), (220, 90, 70), (250, 240, 220)), ((50, 26, 56), (240, 200, 90), (220, 100, 130), (90, 190, 180)), ((90, 150, 170), (240, 210, 160), (50, 60, 90), (230, 120, 80))][i]
            d.rectangle((0, 0, w, h), fill=pal[0])
            if i == 0: d.ellipse((w * .52, h * .12, w * .82, h * .34), fill=pal[2]); [d.polygon([(0, h * (.5 + k * .13)), (w * .4, h * (.42 + k * .14)), (w, h * (.55 + k * .12)), (w, h), (0, h)], fill=tuple(int(a * (1 - k * .28)) for a in pal[1])) for k in range(4)]
            elif i == 1:                                                    # a portrait with nobody's face
                d.polygon([(w * .12, h), (w * .28, h * .70), (w * .72, h * .70), (w * .88, h)], fill=pal[1]); d.rectangle((w * .42, h * .55, w * .58, h * .75), fill=pal[2]); d.ellipse((w * .27, h * .16, w * .73, h * .64), fill=pal[2]); d.pieslice((w * .22, h * .08, w * .78, h * .60), 180, 360, fill=pal[1])
            elif i == 2: [d.ellipse((x - s, y - s, x + s, y + s), fill=pal[1 + int(q.integers(0, 3))]) for x, y, s in zip(q.uniform(0, w, 26), q.uniform(0, h, 26), q.uniform(6, 34, 26))]
            else: d.rectangle((0, h * .58, w, h), fill=pal[2]); d.polygon([(w * .2, h * .58), (w * .5, h * .2), (w * .5, h * .58)], fill=pal[1]); d.polygon([(w * .53, h * .58), (w * .53, h * .28), (w * .78, h * .58)], fill=pal[3]); d.polygon([(w * .15, h * .62), (w * .85, h * .62), (w * .74, h * .76), (w * .26, h * .76)], fill=pal[1])
        board(f"paint{i}", (0, 0, 0), go)
    for i in range(4): art(i)
    sheet.save(OUT + "marks.png", optimize=True)


def skyline():
    """Far towers with lit windows, tiles sideways."""
    n = (1024, 512); im = np.zeros((n[1], n[0], 3)); im[:] = (22, 20, 38)
    r = np.random.default_rng(9)
    lit = r.random((64, 128)); hue = r.integers(0, 4, (64, 128)); c = np.array([(255, 200, 130), (255, 226, 180), (150, 190, 255), (210, 150, 255)], float)
    for j in range(64):
        for i in range(128):
            if lit[j, i] < .34: im[j * 8 + 2:j * 8 + 6, i * 8 + 2:i * 8 + 6] = c[hue[j, i]] * r.uniform(.35, 1)
    save("towers", im)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    surfaces(); windows(); signs(); marks(); skyline()
