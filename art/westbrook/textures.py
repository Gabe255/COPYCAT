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
    "mural": (0, 1024, 1024, 512), "billboard": (1024, 1024, 1024, 512), "be": (0, 1920, 1024, 128), "poster0": (0, 1536, 256, 384), "poster1": (256, 1536, 256, 384), "poster2": (512, 1536, 256, 384), "poster3": (768, 1536, 256, 384),
    "shop0": (1024, 1536, 512, 256), "shop1": (1536, 1536, 512, 256), "shop2": (1024, 1792, 512, 256), "shop3": (1536, 1792, 512, 256)}


ART = {"faces": (0, 0, 1536, 640), "plan": (0, 640, 1024, 384), "art0": (1536, 0, 256, 384), "art1": (1792, 0, 256, 384), "art2": (1536, 384, 256, 384), "art3": (1792, 384, 256, 384)}      # painted things that need light to be seen
VICE = {  # Miami's sheet, 2048 x 1024
    "azul": (0, 0, 1024, 192), "paloma": (1024, 0, 1024, 192), "coraline": (0, 192, 1024, 192), "flamingo": (1024, 192, 1024, 192), "tide": (0, 384, 1024, 192), "seahorse": (1024, 384, 1024, 192),
    "conch": (0, 576, 768, 144), "surf": (768, 576, 768, 144), "gelato": (0, 720, 768, 144), "bodega": (768, 720, 768, 144), "moth": (0, 864, 768, 144), "marina": (768, 864, 768, 144),
    "bird": (1536, 576, 256, 448), "horse": (1792, 576, 256, 448)}
LOT = {  # Los Angeles, 2048 x 1024
    "halfmoon": (0, 0, 1024, 192), "palisade": (1024, 0, 1024, 192), "moonbeam": (0, 192, 1024, 192), "comet": (1024, 192, 1024, 192), "vintage": (0, 384, 768, 144), "golden": (768, 384, 768, 144), "juice": (0, 528, 768, 144), "tacos": (768, 528, 768, 144),
    "faux": (0, 672, 768, 144), "dozen": (768, 672, 768, 144), "regret": (0, 816, 768, 144), "showing2": (768, 816, 768, 208), "stage4": (1536, 384, 256, 256), "stage9": (1792, 384, 256, 256), "mirr": (1536, 640, 512, 128), "moon": (1536, 768, 128, 128), "rex": (1664, 768, 192, 256), "two": (1856, 768, 192, 256), "live": (1536, 896, 128, 64), "quiet": (1536, 960, 128, 64), "wardrobe": (0, 960, 768, 64)}
NORTH = {  # north of the tracks, 2048 x 1024
    "library": (0, 0, 1024, 192), "market": (1024, 0, 1024, 192), "rec": (0, 192, 1024, 192), "coffee": (1024, 192, 1024, 192), "books": (0, 384, 1024, 192), "bakery": (1024, 384, 1024, 192), "token2": (0, 576, 1024, 192), "corner": (1024, 576, 1024, 192),
    "linden": (0, 768, 304, 72), "heron": (304, 768, 304, 72), "fern": (608, 768, 304, 72), "parksign": (0, 840, 608, 96), "tools": (1024, 768, 1024, 192), "bus": (608, 840, 304, 96), "menu0": (912, 768, 112, 168)}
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
    board("be", (0, 0, 0), lambda im, d, w, h: put(im, "be somebody else", "script", (40, 8, w - 80, h - 18), (255, 90, 170), 6))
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


def art():
    sheet = Image.new("RGB", (2048, 1024), (90, 80, 90)); q = np.random.default_rng(12)
    def board(name, bg, draw):
        x, y, w, h = ART[name]; im = Image.new("RGB", (w * 2, h * 2), bg); draw(im, ImageDraw.Draw(im), w * 2, h * 2); sheet.paste(im.resize((w, h), Image.LANCZOS), (x, y))
    ink, cream = (34, 20, 48), (248, 234, 208)
    def head(d, cx, cy, s, skin, hair, coat, look, k):
        """A face in two flat tones; look = which way it faces, k = haircut."""
        shade = tuple(int(c * .74) for c in skin)
        d.polygon([(cx - s * 1.25, cy + s * 2.1), (cx - s * .95, cy + s * 1.18), (cx - s * .3, cy + s * .95), (cx + s * .3, cy + s * .95), (cx + s * .95, cy + s * 1.18), (cx + s * 1.25, cy + s * 2.1)], fill=coat)
        d.polygon([(cx - s * .30, cy + s * .5), (cx + s * .30, cy + s * .5), (cx + s * .34, cy + s * 1.05), (cx, cy + s * 1.3), (cx - s * .34, cy + s * 1.05)], fill=shade)
        if k in (1, 3): d.rounded_rectangle((cx - s * .98, cy - s * .95, cx + s * .98, cy + s * (1.15 if k == 1 else .75)), int(s * .8), fill=hair)
        f = [(cx - s * .72, cy - s * .55), (cx + s * .72, cy - s * .55), (cx + s * .74, cy + s * .15), (cx + s * .46, cy + s * .68), (cx + s * .16, cy + s * .90), (cx - s * .16, cy + s * .90), (cx - s * .46, cy + s * .68), (cx - s * .74, cy + s * .15)]
        d.polygon(f, fill=skin); d.polygon([(x, y) for x, y in f if (x - cx) * look >= 0] + [(cx - look * s * .05, cy + s * .8), (cx + look * s * .16, cy + s * .1), (cx + look * s * .06, cy - s * .5)], fill=shade) if look else None
        if k == 0: [d.ellipse((cx + np.cos(a) * s * .72 - s * .34, cy - s * .52 + np.sin(a) * s * .5 - s * .34, cx + np.cos(a) * s * .72 + s * .34, cy - s * .52 + np.sin(a) * s * .5 + s * .34), fill=hair) for a in np.linspace(np.pi, 2 * np.pi, 9)]
        elif k == 2: d.pieslice((cx - s * .86, cy - s * 1.22, cx + s * .86, cy + s * .30), 180, 360, fill=hair); d.rounded_rectangle((cx - s * .92, cy - s * .60, cx + s * .92, cy - s * .32), int(s * .12), fill=tuple(int(c * .7) for c in hair))
        else: d.pieslice((cx - s * .90, cy - s * 1.15, cx + s * .90, cy + s * .35), 180, 360, fill=hair); d.polygon([(cx - s * .8, cy - s * .5), (cx + s * .1, cy - s * .5), (cx - s * .7, cy - s * .05)], fill=hair)
        for e in (-1, 1):
            x = cx + e * s * .34; d.polygon([(x - s * .20, cy - s * .02), (x, cy - s * .13), (x + s * .20, cy - s * .02), (x, cy + s * .07)], fill=cream); d.ellipse((x - s * .08 + look * s * .05, cy - s * .10, x + s * .08 + look * s * .05, cy + s * .06), fill=ink)
            d.line([(x - s * .22, cy - s * .24 - e * s * .02), (x + s * .22, cy - s * .24 + e * s * .02)], fill=hair if k != 2 else ink, width=int(s * .09))
        d.line([(cx + look * s * .06, cy), (cx + look * s * .14, cy + s * .30), (cx - look * s * .02, cy + s * .33)], fill=tuple(int(c * .55) for c in skin), width=int(s * .05)); d.arc((cx - s * .22, cy + s * .36, cx + s * .22, cy + s * .62), 20, 160, fill=(120, 40, 50), width=int(s * .07))
    def faces(im, d, w, h):
        y, x = np.mgrid[0:h, 0:w] / h; a = np.zeros((h, w, 3)); a[:] = (52, 30, 92)
        for k, c in enumerate(((94, 44, 140), (206, 70, 110), (246, 150, 80), (40, 160, 160))): a[y + .18 * np.sin(x * 2.1 + k) + .05 * np.sin(x * 6 + k * 2) > .30 + k * .20] = c
        im.paste(Image.fromarray(a.astype(np.uint8))); d = ImageDraw.Draw(im)
        for r_ in range(9, 0, -1): d.ellipse((w * .5 - r_ * 92, h * .42 - r_ * 92, w * .5 + r_ * 92, h * .42 + r_ * 92), fill=(250, 206, 110) if r_ % 2 else (240, 120, 96))
        for cx, s, skin, hair, coat, look, k in ((.10, 200, (206, 146, 108), (70, 36, 28), (40, 110, 120), 1, 1), (.90, 200, (236, 190, 150), (226, 170, 70), (120, 40, 70), -1, 3), (.29, 236, (122, 74, 52), (26, 18, 30), (214, 60, 60), 1, 3), (.71, 236, (150, 98, 70), (28, 60, 74), (60, 60, 130), -1, 2)):
            head(d, cx * w, h * .52, s, skin, hair, coat, look, k)
        s = 300; cx, cy = w * .5, h * .50; m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon([(0, 0), (cx + 40, 0), (cx - 40, h), (0, h)], fill=255); b = im.copy()      # the middle one is two people at once
        head(ImageDraw.Draw(im), cx, cy, s, (112, 68, 48), (20, 14, 26), (112, 58, 190), 0, 0); head(ImageDraw.Draw(b), cx, cy, s, (232, 182, 146), (200, 70, 50), (30, 150, 146), 0, 3); im.paste(b, (0, 0), m); d = ImageDraw.Draw(im)
        d.line([(cx + 40, 0), (cx - 40, h)], fill=cream, width=12)
        for o, f in ((10, ink), (0, cream)): put(im, "EVERYBODY HAS A FACE", "marker", (w * .14 + o, h * .80 + o, w * .72, h * .17), f)
        g = np.asarray(im, float) * (.80 + .28 * cloud(1024, seed=8, start=6)[np.arange(h) % 1024][:, np.arange(w) % 1024])[..., None]; im.paste(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)))
    board("faces", ink, faces)
    def plan(im, d, w, h):
        g = np.array((176, 124, 78.)) * (.78 + .4 * q.random((h // 4, w // 4)))[..., None]; im.paste(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).resize((w, h))); d = ImageDraw.Draw(im); pins = []
        def paper(cx, cy, pw, ph, turn, draw, bg=(238, 230, 212)):
            t = Image.new("RGBA", (pw, ph), bg + (255,)); draw(t, ImageDraw.Draw(t), pw, ph); t = t.rotate(turn, expand=True, resample=Image.BICUBIC); sh = Image.new("RGBA", t.size, (30, 14, 10, 130)); sh.putalpha(t.split()[3].point(lambda v: v // 2))
            im.paste(sh, (int(cx - t.width / 2 + 10), int(cy - t.height / 2 + 12)), sh); im.paste(t, (int(cx - t.width / 2), int(cy - t.height / 2)), t); pins.append((cx, cy - ph * .42))
        def floor(t, d, w, h):
            b = (60, 90, 150)
            for r_ in ((.06, .08, .94, .92), (.06, .08, .55, .92), (.55, .08, .94, .34), (.55, .34, .78, .66), (.78, .34, .94, .66), (.55, .66, .94, .92)): d.rectangle([r_[0] * w, r_[1] * h, r_[2] * w, r_[3] * h], outline=b, width=6)
            d.line([(w * .02, h * .5), (w * .3, h * .5), (w * .5, h * .78), (w * .68, h * .78), (w * .68, h * .55)], fill=(210, 40, 40), width=9); d.line([(w * .62, h * .43), (w * .74, h * .57)], fill=(210, 40, 40), width=10); d.line([(w * .74, h * .43), (w * .62, h * .57)], fill=(210, 40, 40), width=10)
        paper(w * .5, h * .5, 720, 500, 1.5, floor, (222, 232, 244))
        for cx, cy, a, args in ((.12, .30, 5, ((206, 146, 108), (70, 36, 28), (50, 50, 60), 0, 1)), (.27, .70, -6, ((236, 190, 150), (90, 60, 40), (40, 40, 52), 1, 2)), (.76, .28, -4, ((150, 98, 70), (28, 24, 34), (46, 46, 60), -1, 0)), (.90, .68, 6, ((224, 176, 140), (150, 150, 160), (120, 40, 60), 0, 3))):
            paper(cx * w, cy * h, 240, 290, a, lambda t, d, w_, h_, g=args: (d.rectangle((16, 16, w_ - 17, h_ - 60), fill=(120, 150, 160)), head(d, w_ / 2, h_ * .36, 62, *g), d.rectangle((0, h_ - 58, w_, h_), fill=(244, 240, 230)), d.line([(40, h_ - 30), (w_ - 40, h_ - 30)], fill=(60, 60, 80), width=5)))
        for cx, cy, a, t_, c in ((.10, .76, -5, "WHO IS HE?", (250, 226, 110)), (.30, .20, 4, "3 GUARDS", (250, 226, 110)), (.74, .78, -3, "BACK DOOR", (150, 226, 214)), (.93, .20, 5, "THE CAT", (246, 160, 170))): paper(cx * w, cy * h, 210, 130, a, lambda t, d, w_, h_, s_=t_: put(t.convert("RGB"), s_, "marker", (10, 10, 10, 10), ink) if False else d.text((w_ / 2, h_ / 2), s_, font=font("marker", 31), fill=ink, anchor="mm"), c)
        for a, b in ((1, 0), (2, 0), (3, 0), (4, 0), (1, 5), (3, 8), (4, 8), (2, 6)): d.line([pins[a], pins[b]], fill=(206, 30, 40), width=7)
        for x, y in pins: d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(230, 60, 60)); d.ellipse((x - 7, y - 9, x - 1, y - 3), fill=(255, 190, 180))
    board("plan", ink, plan)
    P = [("NIGHT LAPS", "RING ROAD, NO REFUNDS", (24, 36, 74), (255, 120, 90)), ("VESPER GT", "GOES. STOPS, MOSTLY.", (190, 52, 44), (250, 234, 204)), ("THE LONG CON", "A FILM IN FOUR FACES", (232, 176, 70), (44, 24, 52)), ("EAT NOODLES", "THINK LATER", (30, 118, 110), (252, 226, 150))]
    for i, (t, s, bg, fg) in enumerate(P):
        def go(im, d, w, h):
            put(im, t, "bungee", (30, 40, w - 60, 90), fg); put(im, s, "bebas", (36, h - 90, w - 72, 50), fg); cy = h * .52
            if i == 0: [d.arc((w * .5 - r_, cy - r_ * .8, w * .5 + r_, cy + r_ * .8), 200 - r_ * .1, 520, fill=fg, width=16) for r_ in (90, 140, 190)]
            elif i == 1: d.polygon([(50, cy + 40), (70, cy - 10), (190, cy - 30), (250, cy - 90), (360, cy - 90), (420, cy - 26), (468, cy - 6), (470, cy + 40)], fill=fg); [d.ellipse((x - 42, cy, x + 42, cy + 84), fill=ink) for x in (140, 384)]; [d.ellipse((x - 20, cy + 22, x + 20, cy + 62), fill=fg) for x in (140, 384)]
            elif i == 2: [d.pieslice((w * .5 - 150 + k * 18, cy - 170, w * .5 + 60 + k * 30, cy + 170), 90, 270, fill=(fg, (200, 70, 70), (40, 130, 130), (250, 240, 214))[k]) for k in range(4)]
            else: d.pieslice((90, cy - 150, w - 90, cy + 170), 0, 180, fill=fg); [d.arc((130 + k * 40, cy - 90, 230 + k * 40, cy + 30), 180, 360, fill=fg, width=10) for k in range(4)]; d.line([(w * .62, cy - 20), (w * .86, cy - 190)], fill=fg, width=12); d.line([(w * .70, cy - 20), (w * .92, cy - 180)], fill=fg, width=12)
        board(f"art{i}", bg, go)
    sheet.save(OUT + "art.png", optimize=True)


def vice():
    """Neon script and deco capitals for Miami, and its two animals."""
    sheet = Image.new("RGB", (2048, 1024), (16, 12, 24)); pink, aqua, gold, mint, coral = (255, 70, 160), (60, 225, 240), (255, 190, 90), (120, 255, 190), (255, 120, 90)
    def board(name, bg, text, k, fill, line, sub=None, glow=6):
        x, y, w, h = VICE[name]; im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im)
        for i in range(3): d.rounded_rectangle((8 + i * 9, 8 + i * 9, w - 9 - i * 9, h - 9 - i * 9), 26 - i * 7, outline=tuple(int(c * (1 - i * .3)) for c in line), width=3)
        put(im, text, k, (56, 34, w - 112, h - (94 if sub else 68)), fill, glow)
        if sub: put(im, sub, "bebas", (70, h - 58, w - 140, 28), line)
        sheet.paste(im, (x, y))
    board("azul", (10, 28, 52), "AZUL", "monoton", aqua, aqua, "HOTEL . OCEAN VIEW . MOSTLY"); board("paloma", (48, 14, 40), "Paloma", "script", pink, gold); board("coraline", (52, 24, 22), "CORALINE", "monoton", coral, gold, "SINCE FOREVER")
    board("flamingo", (44, 10, 40), "FLAMINGO", "monoton", pink, aqua, "HOTEL . BAR . VALET"); board("tide", (8, 38, 40), "the Tide", "script", mint, mint); board("seahorse", (12, 20, 46), "Seahorse Motel", "script", aqua, pink, "POOL . COLOR TV . NO QUESTIONS")
    board("conch", (50, 22, 20), "CONCH SHACK", "bungee", gold, coral); board("surf", (10, 34, 52), "Big Drip Surf", "marker", aqua, gold); board("gelato", (46, 20, 44), "Nonna's Gelato", "script", (255, 210, 225), mint)
    board("bodega", (14, 36, 26), "BODEGA OCHO", "bungee", (255, 235, 130), mint); board("moth", (22, 8, 36), "NIGHT MOTH", "monoton", (190, 110, 255), pink); board("marina", (10, 24, 46), "BAYSIDE MARINA", "bebas", (230, 245, 255), aqua)
    def animal(name, col, strokes, w_=11):
        x, y, w, h = VICE[name]; im = Image.new("RGB", (w, h), (16, 12, 24)); a = np.zeros((h, w, 3)); core = Image.new("RGB", (w, h)); d = ImageDraw.Draw(core)
        for c, p in strokes:
            t = np.linspace(0, 1, 90)[:, None]; p = np.array(p, float); n = len(p); k = np.clip((t * (n - 1)).astype(int), 0, n - 2); f = t * (n - 1) - k; q = lambda i: p[np.clip(k[:, 0] + i, 0, n - 1)]
            c0, c1, c2, c3 = q(-1), q(0), q(1), q(2); s = .5 * ((2 * c1) + (-c0 + c2) * f + (2 * c0 - 5 * c1 + 4 * c2 - c3) * f ** 2 + (-c0 + 3 * c1 - 3 * c2 + c3) * f ** 3); d.line([tuple(v) for v in s], fill=c or col, width=w_, joint="curve")
        for r_, s in ((7, 1.3), (22, 1.1)): a += np.asarray(core.filter(ImageFilter.GaussianBlur(r_)), float) * s
        a += np.asarray(im, float) + np.asarray(core, float) * .8; sheet.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (x, y))
    animal("bird", pink, [(None, [(92, 92), (70, 70), (92, 46), (122, 56), (124, 92), (100, 140), (96, 186), (130, 214), (190, 210), (226, 172), (196, 176), (160, 160), (120, 186), (112, 240), (150, 268), (200, 246), (226, 172)]),
        (gold, [(74, 72), (50, 84), (46, 108)]), (None, [(148, 266), (150, 340), (148, 420), (118, 424)]), (None, [(170, 262), (184, 306), (152, 344)])])
    animal("horse", aqua, [(None, [(54, 118), (96, 96), (112, 56), (150, 44), (184, 74), (182, 124), (156, 160), (184, 208), (186, 268), (152, 320), (114, 350), (108, 394), (146, 410), (164, 380), (142, 364)]),
        (None, [(54, 118), (72, 134), (112, 130), (120, 170), (104, 226), (118, 290), (114, 350)]), (pink, [(186, 206), (224, 220), (216, 256), (188, 262)]), (gold, [(112, 56), (120, 24), (140, 46), (158, 22), (168, 56)])])
    sheet.save(OUT + "vice.png", optimize=True)
    # sand with ripples and footprints' worth of lumps; a palm leaf, which is mostly gaps
    c = cloud(seed=40, start=5); y, x = np.mgrid[0:S, 0:S] / S; w = .5 + .5 * np.sin((y * 14 + cloud(seed=41, start=2) * 2.4) * 6.283)
    save("sand", tint((214, 190, 158), (.82 + .16 * c + .05 * w * cloud(seed=42, start=3)) * (1 + .16 * (cloud(seed=43, start=128, octaves=2) - .5))))
    save("grass", tint((92, 130, 70), (.66 + .30 * cloud(seed=44, start=6)) * (.72 + .56 * cloud(seed=45, start=64, octaves=3))))
    im = Image.new("RGBA", (512, 128), (70, 120, 70, 0)); d = ImageDraw.Draw(im); d.line((0, 64, 505, 64), fill=(128, 142, 84, 255), width=5)
    for i in range(62):
        x_ = 10 + i * 8; l = 60 * np.sin(min(1, (i + 5) / 22) * 1.57) * (1 - (i / 64) ** 3) * R.uniform(.88, 1.0); g_ = R.uniform(.72, 1.1)
        for s in (-1, 1): d.polygon([(x_ - 3, 64), (x_ + 4, 64), (x_ + 26, 64 + s * l)], fill=(int(84 * g_), int(142 * g_), int(84 * g_), 255))
    im.save(OUT + "frond.png", optimize=True)


def moon_face(d, cx, cy, q, col, back):
    d.ellipse((cx - q, cy - q, cx + q, cy + q), fill=col); d.ellipse((cx - q * .35, cy - q * 1.05, cx + q * 1.45, cy + q * .75), fill=back)


def north():
    """What it says over the doors north of the tracks."""
    sheet = Image.new("RGB", (2048, 1024), (18, 16, 24))
    def board(name, bg, text, k, fill, line, sub=None, glow=5):
        x, y, w, h = NORTH[name]; im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, w - 9, h - 9), 18, outline=line, width=5)
        put(im, text, k, (50, 26, w - 100, h - (78 if sub else 52)), fill, glow)
        if sub: put(im, sub, "bebas", (60, h - 50, w - 120, 28), line)
        sheet.paste(im, (x, y))
    board("library", (30, 38, 52), "WESTBROOK LIBRARY", "bebas", (255, 238, 200), (214, 190, 140), "OPEN LATE  .  WHISPER ANYWAY", 3); board("market", (58, 26, 20), "MARKET HALL", "bungee", (255, 200, 110), (255, 150, 90), "FRUIT  .  FLOWERS  .  THINGS IN JARS")
    board("rec", (20, 40, 66), "WESTBROOK REC", "bungee", (150, 220, 255), (255, 200, 90), "HOOPS  .  CHESS  .  NO DUNKING ON KIDS"); board("coffee", (44, 28, 22), "Second Wind Coffee", "script", (255, 222, 170), (220, 150, 90))
    board("books", (24, 44, 38), "Paper Moth Books", "script", (240, 236, 200), (150, 210, 170)); board("bakery", (92, 44, 52), "Crumb Service", "script", (255, 226, 214), (255, 180, 170))
    board("token2", (16, 14, 40), "NEXT TO LAST TOKEN", "monoton", (255, 120, 210), (90, 246, 236), None, 6); board("corner", (22, 50, 44), "CORNER LOT GROCERY", "bungee", (255, 220, 120), (130, 220, 170), "MILK  .  EGGS  .  GOSSIP")
    board("tools", (70, 46, 14), "RIGHTY TIGHTY TOOLS", "bebas", (255, 214, 90), (255, 240, 200), None, 3)
    for n, t in (("linden", "LINDEN ST"), ("heron", "HERON ST"), ("fern", "FERN ST"), ("parksign", "LINDEN PARK"), ("bus", "BUS")):
        x, y, w, h = NORTH[n]; im = Image.new("RGB", (w, h), (24, 60, 110) if n == "bus" else (24, 96, 72)); d = ImageDraw.Draw(im); d.rectangle((4, 4, w - 5, h - 5), outline=(230, 236, 230), width=3); put(im, t, "bebas", (22, 12, w - 44, h - 24), (240, 244, 240)); sheet.paste(im, (x, y))
    x, y, w, h = NORTH["menu0"]; im = Image.new("RGB", (w, h), (34, 38, 40)); d = ImageDraw.Draw(im); put(im, "TODAY", "marker", (12, 10, w - 24, 30), (250, 240, 220))
    for i, t in enumerate(("hot", "hotter", "iced", "ask")): put(im, t, "marker", (16, 50 + i * 27, w - 32, 22), ((255, 200, 120), (240, 240, 230))[i % 2])
    sheet.paste(im, (x, y)); sheet.save(OUT + "north.png", optimize=True)


def lot():
    """Los Angeles: neon and painted boards, and what the drive-in is showing."""
    sheet = Image.new("RGB", (2048, 1024), (16, 12, 20)); cream, red, teal, gold, pink = (255, 240, 212), (235, 70, 56), (70, 214, 205), (255, 196, 84), (255, 120, 150)
    def board(name, bg, text, k, fill, line, sub=None, glow=5, face=False):
        x, y, w, h = LOT[name]; im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im)
        for i in range(2): d.rounded_rectangle((7 + i * 8, 7 + i * 8, w - 8 - i * 8, h - 8 - i * 8), 22 - i * 6, outline=tuple(int(c * (1 - i * .4)) for c in line), width=3)
        l = h * .86 if face else 0
        if face: moon_face(d, h * .52, h * .5, h * .30, gold, bg)
        put(im, text, k, (int(50 + l), 26, int(w - 96 - l), h - (78 if sub else 52)), fill, glow)
        if sub: put(im, sub, "bebas", (int(70 + l), h - 52, int(w - 140 - l), 26), line)
        sheet.paste(im, (x, y))
    board("halfmoon", (24, 20, 40), "HALFMOON", "bungee", cream, gold, "PICTURES . SINCE THE FIRST TALKIE", face=True); board("palisade", (60, 14, 26), "PALISADE", "monoton", gold, red); board("moonbeam", (14, 26, 58), "Moonbeam Drive-In", "script", cream, teal, "TWO PICTURES . ONE CAR . NO TALKING", face=True)
    board("comet", (12, 60, 66), "COMET DINER", "bungee", cream, red, "PIE UNTIL FOUR"); board("vintage", (66, 38, 16), "Second Take", "marker", gold, cream, "WORN ONCE . BY SOMEBODY"); board("golden", (70, 30, 12), "Golden Hour Records", "script", gold, cream)
    board("juice", (230, 120, 40), "SUNNY SIDE", "bungee", cream, (255, 225, 120), "JUICE . EGGS . OPINIONS", 2); board("tacos", (150, 30, 50), "TACOS LA LUNA", "bungee", gold, teal); board("faux", (12, 12, 16), "MAISON FAUX", "bebas", cream, gold, "COUTURE, ALLEGEDLY", 3)
    board("dozen", (240, 130, 160), "Big Dozen", "script", (120, 30, 62), cream, "THIRTEEN, BECAUSE WE LIKE YOU", 0); board("regret", (18, 18, 22), "INK & REGRET", "bungee", red, cream)
    x, y, w, h = LOT["showing2"]; im = Image.new("RGB", (w, h), (252, 246, 226)); d = ImageDraw.Draw(im)
    for i in range(5): d.line((0, 40 * i + 14, w, 40 * i + 14), fill=(222, 210, 186), width=2)
    put(im, "REX VALENTINE   REX VALENTINE", "bebas", (24, 18, w - 48, 56), (30, 24, 30)); put(im, "TWO OF ME", "bebas", (24, 84, w - 230, 104), (205, 40, 40)); put(im, "HE HATES", "bebas", (w - 190, 88, 166, 44), (30, 24, 30)); put(im, "HIS CO-STAR", "bebas", (w - 190, 140, 166, 40), (30, 24, 30)); sheet.paste(im, (x, y))
    for n, c in (("4", red), ("9", (28, 28, 34))):
        x, y, w, h = LOT["stage" + n]; im = Image.new("RGB", (w, h), (238, 226, 200)); d = ImageDraw.Draw(im); put(im, "STAGE", "bebas", (30, 14, w - 60, 46), (40, 34, 44)); put(im, n, "bungee", (40, 62, w - 80, h - 80), c); sheet.paste(im, (x, y))
    x, y, w, h = LOT["mirr"]; im = Image.new("RGB", (w, h), (8, 9, 12)); put(im, "M I R R", "bebas", (60, 18, w - 120, 58), (238, 244, 255), 4); up = im.crop((0, 18, w, 76)).transpose(Image.FLIP_TOP_BOTTOM); im.paste(Image.blend(Image.new("RGB", up.size, (8, 9, 12)), up, .32), (0, 78)); d = ImageDraw.Draw(im); d.line((60, 77, w - 60, 77), fill=(150, 200, 255), width=2); sheet.paste(im, (x, y))
    x, y, w, h = LOT["moon"]; im = Image.new("RGB", (w * 4, h * 4), (150, 112, 108)); d = ImageDraw.Draw(im); g = (244, 206, 130); d.rectangle((14, 14, 497, 497), outline=g, width=12); d.ellipse((126, 70, 386, 330), fill=(92, 62, 70), outline=g, width=12); d.pieslice((126, 70, 386, 330), 90, 270, fill=g); [d.ellipse((a - 12, 372, a + 12, 396), fill=g) for a in (206, 256, 306)]; d.rectangle((120, 426, 392, 446), fill=g); sheet.paste(im.resize((w, h), Image.LANCZOS), (x, y))
    for n, bg, t, b in (("rex", (228, 92, 48), "REX", "HE'S BACK. AGAIN."), ("two", (30, 70, 96), "TWO OF ME", "ONE STAR. TWO STARS.")):
        x, y, w, h = LOT[n]; im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im)
        for k in range(12): a = k / 12 * 6.283; d.polygon([(96, 130), (96 + 200 * np.cos(a), 130 + 200 * np.sin(a)), (96 + 200 * np.cos(a + .26), 130 + 200 * np.sin(a + .26))], fill=tuple(min(255, int(c * 1.18)) for c in bg))
        for cx in ((96,) if n == "rex" else (62, 130)): d.ellipse((cx - 24, 84, cx + 24, 144), fill=(236, 186, 150)); d.pieslice((cx - 29, 66, cx + 29, 128), 180, 360, fill=(60, 34, 26)); d.rounded_rectangle((cx - 18, 104, cx - 2, 116), 4, fill=(24, 20, 28)); d.rounded_rectangle((cx + 2, 104, cx + 18, 116), 4, fill=(24, 20, 28)); d.arc((cx - 10, 118, cx + 10, 134), 20, 160, fill=(120, 40, 40), width=3); d.polygon([(cx - 40, 210), (cx - 26, 150), (cx + 26, 150), (cx + 40, 210)], fill=(250, 246, 236)); d.polygon([(cx - 9, 150), (cx + 9, 150), (cx, 176)], fill=(200, 40, 50))
        put(im, t, "bungee", (12, 10, w - 24, 46), (255, 244, 220)); put(im, b, "bebas", (16, 222, w - 32, 24), (255, 244, 220)); sheet.paste(im, (x, y))
    for n, t, c in (("live", "ROLLING", red), ("quiet", "QUIET", gold)): x, y, w, h = LOT[n]; im = Image.new("RGB", (w, h), (24, 12, 14)); put(im, t, "bebas", (8, 8, w - 16, h - 16), c, 4); sheet.paste(im, (x, y))
    x, y, w, h = LOT["wardrobe"]; im = Image.new("RGB", (w, h), (30, 60, 56)); put(im, "WARDROBE", "bebas", (40, 8, w - 80, h - 16), cream, 2); sheet.paste(im, (x, y)); sheet.save(OUT + "lot.png", optimize=True)
    # four shots from two pictures, twice as wide as they are high
    big = Image.new("L", (2048, 1024)); W, H = 1024, 512; g = np.random.default_rng(5)
    def sky(a, b): return Image.fromarray(np.tile(np.linspace(a, b, H)[:, None], (1, W)).astype(np.uint8))
    def head(d, cx, cy, q, turn, tone, hat=False):
        p = [(-.55, 1.6), (-.62, .5), (-.50, -.5), (-.1, -.95), (.38, -.86), (.62, -.42), (.60, -.20), (.86, .12), (.66, .22), (.70, .38), (.62, .48), (.64, .66), (.38, .88), (.16, .84), (.22, 1.6)]; d.polygon([(cx + u * q * turn, cy + v * q) for u, v in p], fill=tone)
        if hat: d.polygon([(cx + u * q * turn, cy + v * q) for u, v in [(-.95, -.52), (1.05, -.62), (1.0, -.50), (.60, -.44), (-.90, -.38)]], fill=tone); d.polygon([(cx + u * q * turn, cy + v * q) for u, v in [(-.56, -.5), (-.44, -1.2), (.1, -1.10), (.46, -1.22), (.56, -.56)]], fill=tone)
    im = sky(40, 120); d = ImageDraw.Draw(im); d.ellipse((372, 60, 652, 340), fill=236); [d.ellipse((x_, y_, x_ + s_, y_ + s_), fill=212) for x_, y_, s_ in ((430, 120, 46), (540, 210, 60), (560, 110, 26))]; head(d, 270, 300, 170, 1, 14, True); head(d, 754, 300, 170, -1, 14, True); big.paste(im, (0, 0))      # the same man, twice, and not pleased about it
    im = sky(18, 90); d = ImageDraw.Draw(im); [d.point((int(g.integers(0, W)), int(g.integers(0, 300))), fill=230) for _ in range(260)]; d.polygon([(0, 512), (0, 400), (180, 330), (300, 396), (520, 360), (760, 410), (900, 350), (1024, 390), (1024, 512)], fill=30); d.polygon([(470, 170), (600, 170), (800, 512), (270, 512)], fill=150); d.ellipse((380, 118, 690, 196), fill=205); d.ellipse((460, 74, 610, 156), fill=240); [d.ellipse((x_, 148, x_ + 22, 166), fill=255) for x_ in range(410, 660, 42)]; d.rectangle((520, 380, 550, 470), fill=8); d.ellipse((521, 352, 549, 384), fill=8); big.paste(im, (1024, 0))      # something over the desert, and somebody under it
    im = sky(26, 26); d = ImageDraw.Draw(im); d.polygon([(0, 150), (1024, 90), (1024, 400), (0, 360)], fill=150)
    for cx in (300, 724): d.polygon([(cx - 150, 250), (cx - 60, 176), (cx + 60, 176), (cx + 150, 250), (cx + 60, 312), (cx - 60, 312)], fill=245); d.ellipse((cx - 66, 178, cx + 66, 310), fill=70); d.ellipse((cx - 30, 212, cx + 30, 272), fill=6); d.ellipse((cx - 34, 200, cx - 8, 226), fill=255); d.line((cx - 170, 170 if cx > 500 else 120, cx + 170, 120 if cx > 500 else 170), fill=20, width=34)
    big.paste(im, (0, 512))                                                                            # eyes
    im = sky(70, 40); d = ImageDraw.Draw(im)
    for k in range(18): a = k / 18 * 6.283; d.polygon([(512, 300), (512 + 900 * np.cos(a), 300 + 900 * np.sin(a)), (512 + 900 * np.cos(a + .17), 300 + 900 * np.sin(a + .17))], fill=90)
    t = Image.new("RGB", (W, H)); put(t, "INTERMISSION", "bungee", (120, 30, 784, 110), (255, 255, 255)); im = Image.fromarray(np.maximum(np.asarray(im), np.asarray(t.convert("L")))); d = ImageDraw.Draw(im)
    d.polygon([(330, 250), (490, 250), (470, 450), (350, 450)], fill=245); [d.polygon([(338 + i * 38, 250), (356 + i * 38, 250), (362 + i * 30, 450), (348 + i * 30, 450)], fill=120) for i in range(4)]; [d.ellipse((322 + (i * 37) % 150, 196 + (i * 23) % 46, 368 + (i * 37) % 150, 242 + (i * 23) % 46), fill=250 - (i % 3) * 20) for i in range(11)]
    d.polygon([(560, 240), (690, 240), (668, 450), (582, 450)], fill=170); d.rectangle((548, 226, 702, 244), fill=240); d.line((640, 226, 664, 150), fill=240, width=10)
    for cx in (410, 625): [d.ellipse((cx + s * 26 - 12, 320, cx + s * 26 + 12, 352), fill=10) for s in (-1, 1)]; d.arc((cx - 26, 344, cx + 26, 390), 15, 165, fill=10, width=7); [d.line((cx + s * 30, 450, cx + s * 52, 492), fill=245, width=11) for s in (-1, 1)]
    big.paste(im, (1024, 512)); big.save(OUT + "reel.png", optimize=True)


def skyline():
    """Far towers with lit windows, tiles sideways."""
    n = (1024, 512); im = np.zeros((n[1], n[0], 3)); im[:] = (22, 20, 38)
    r = np.random.default_rng(9)
    lit = r.random((64, 128)); hue = r.integers(0, 4, (64, 128)); c = np.array([(255, 200, 130), (255, 226, 180), (150, 190, 255), (210, 150, 255)], float)
    for j in range(64):
        for i in range(128):
            if lit[j, i] < .34: im[j * 8 + 2:j * 8 + 6, i * 8 + 2:i * 8 + 6] = c[hue[j, i]] * r.uniform(.35, 1)
    save("towers", im)


def lobby():
    """What you see through a hotel's front windows: brass, palms, a desk, a lift, people waiting to be somebody."""
    W, H = 2048, 512; im = Image.new("RGB", (W * 2, H * 2), (246, 196, 150)); d = ImageDraw.Draw(im); q = np.random.default_rng(77); P = lambda *v: [(int(a * 2), int(b * 2)) for a, b in zip(v[::2], v[1::2])]; R = lambda a, b, c, e, f: d.rectangle(P(a, b, c, e), fill=f); E = lambda a, b, c, e, f: d.ellipse(P(a, b, c, e), fill=f)
    wall, dark, gold, teal, pink, cream = (240, 178, 140), (92, 40, 58), (255, 206, 110), (38, 122, 128), (232, 98, 128), (255, 236, 208)
    for i in range(0, W, 64): R(i, 0, i + 32, 380, tuple(int(c * .95) for c in wall))
    R(0, 0, W, 26, cream); R(0, 26, W, 34, gold); R(0, 372, W, H, (214, 176, 168)); R(0, 372, W, 384, dark)
    for _ in range(900): x, y = q.uniform(0, W), q.uniform(388, H); s = q.uniform(1, 3.4); E(x, y, x + s * 2, y + s, [(160, 90, 100), cream, teal, (190, 140, 130)][int(q.integers(0, 4))])
    for x in range(120, W, 256):                                              # sunbursts of brass with a lamp in each
        for k in range(9): a = np.pi + k * np.pi / 8; d.line(P(x, 120, x + np.cos(a) * 58, 120 + np.sin(a) * 58), fill=gold, width=8)
        E(x - 24, 96, x + 24, 132, (255, 246, 214))
    for x in (330, 1370):                                                     # the desk, keys behind it
        R(x - 120, 150, x + 120, 290, dark)
        for i in range(8):
            for j in range(4): a, b = x - 110 + i * 28, 158 + j * 32; R(a, b, a + 22, b + 24, (58, 24, 40)); (q.random() < .7) and R(a + 9, b + 5, a + 13, b + 18, gold)
        R(x - 170, 296, x + 170, 400, teal); R(x - 180, 286, x + 180, 300, cream); [R(x - 160 + i * 34, 306, x - 156 + i * 34, 396, gold) for i in range(10)]; E(x + 96, 238, x + 150, 268, (255, 240, 190)); R(x + 121, 264, x + 126, 290, gold)
    for x in (760, 1800):                                                     # the lift
        R(x - 72, 120, x + 72, 380, gold); R(x - 60, 134, x - 2, 380, (196, 150, 96)); R(x + 2, 134, x + 60, 380, (180, 136, 88)); d.pieslice(P(x - 40, 60, x + 40, 140), 180, 360, fill=dark); d.line(P(x, 100, x + 22, 74), fill=gold, width=7)
    for x, c in ((560, pink), (1010, teal), (1590, pink)): d.rounded_rectangle(P(x - 90, 300, x + 90, 372), 30, fill=c); d.rounded_rectangle(P(x - 104, 340, x + 104, 398), 24, fill=tuple(int(v * .82) for v in c)); [R(x + a, 396, x + a + 7, 410, dark) for a in (-90, 82)]
    for x in (186, 648, 900, 1130, 1500, 1690, 1960):                         # palms in pots
        R(x - 20, 352, x + 20, 402, dark)
        for k in range(9):
            a = np.pi * (1.02 + .12 * k); L = q.uniform(74, 118); pts = [(x, 350)] + [(x + np.cos(a) * L * t, 350 + np.sin(a) * L * t * 1.25 + 74 * t * t * abs(np.cos(a))) for t in (.3, .6, 1)]; d.line([(int(u * 2), int(v * 2)) for u, v in pts], fill=(40, int(q.uniform(96, 142)), 78), width=22, joint="curve")
    for x, c in ((470, (60, 60, 110)), (980, (240, 240, 240)), (1230, (190, 60, 90)), (1290, (40, 90, 100)), (1880, (230, 190, 90))):           # guests
        k = q.uniform(.94, 1.06); skin = [(92, 54, 44), (214, 160, 124), (140, 88, 64)][int(q.integers(0, 3))]; d.rounded_rectangle(P(x - 21, 404 - 128 * k, x + 21, 404 - 50), 20, fill=c); R(x - 17, 350, x - 2, 408, (44, 34, 56)); R(x + 2, 350, x + 17, 408, (44, 34, 56)); E(x - 14, 404 - 162 * k, x + 14, 404 - 128 * k, skin); d.pieslice(P(x - 16, 404 - 166 * k, x + 16, 404 - 134 * k), 180, 360, fill=(36, 22, 30))
    save("lobby", np.asarray(im.resize((W, H), Image.LANCZOS)))


def rooms(src):
    """The eight little shops rooms.py photographed, two by four."""
    sheet = Image.new("RGB", (2048, 2048))
    for i in range(8): sheet.paste(Image.open(f"{src}/room{i}.png").convert("RGB"), (i % 2 * 1024, i // 2 * 512))
    sheet.save(OUT + "rooms.png", optimize=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    surfaces(); windows(); signs(); marks(); art(); vice(); north(); lot(); lobby(); skyline()
