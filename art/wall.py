"""Dre's wall: cork, a floor plan of the jeweler, photos, string. Usage: wall.py -> game/assets/ui/wall.png"""
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

G = os.path.dirname(os.path.abspath(__file__)) + "/../game/assets/"; W, H = 1216, 768; random.seed(4); rs = np.random.RandomState(4)
font = lambda n, s: ImageFont.truetype(G + "fonts/" + n, s)
MARK, HAND = [next(f for f in sorted(os.listdir(G + "fonts")) if k in f.lower() and f.endswith("ttf")) for k in ("marker", "hand")]

# cork: crumbs at three sizes
n = sum(np.asarray(Image.fromarray((rs.rand(H // k + 1, W // k + 1) * 255).astype("u1")).resize((W, H), Image.BICUBIC)).astype(float) * a for k, a in ((2, .35), (5, .35), (60, .3)))
n = (n - n.mean()) / n.std(); board = Image.fromarray(np.clip(np.stack([150 + 17 * n, 104 + 15 * n, 66 + 12 * n], -1), 0, 255).astype("u1")); d = ImageDraw.Draw(board)
for i in range(900): x, y = random.random() * W, random.random() * H; r = random.random() * 3 + 1; d.ellipse([x, y, x + r * 1.7, y + r], fill=random.choice([(92, 58, 34), (186, 140, 92), (70, 44, 28)]))


def pin_up(im, at, turn=0.0, pin=(214, 40, 48)):
    """Paper on cork: a soft shadow, a little crooked, a pin through the top."""
    im = im.convert("RGBA").rotate(turn, Image.BICUBIC, expand=True); s = Image.new("RGBA", (im.width + 40, im.height + 40)); s.paste((20, 8, 4, 150), (24, 28), im.getchannel("A")); s = s.filter(ImageFilter.GaussianBlur(8))
    board.paste(s, (at[0] - 20, at[1] - 20), s); board.paste(im, at, im); x, y = at[0] + im.width // 2, at[1] + 12
    if pin: d.ellipse([x - 7, y - 3, x + 12, y + 14], fill=(40, 18, 10)); d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=pin); d.ellipse([x - 5, y - 6, x - 0, y - 1], fill=(255, 200, 200)); return x, y


def photo(im, words, big=170):
    p = Image.new("RGB", (big + 24, big + 62), (244, 240, 230)); p.paste(im.convert("RGB").resize((big, big), Image.LANCZOS), (12, 12)); ImageDraw.Draw(p).text(((big + 24) / 2, big + 36), words, (40, 30, 60), font(HAND, 34), "mm"); return p


def head(who, back):
    a = Image.open(G + f"ui/{who}.png").convert("RGBA"); b = a.getbbox(); a = a.crop(b); w = min(a.width, int(a.height * .70)); y = int(a.height * .04); a = a.crop(((a.width - w) // 2, y, (a.width + w) // 2, y + w)); o = Image.new("RGB", a.size, back); o.paste(a, (0, 0), a); return o


def gem(w, h):
    o = Image.new("RGB", (w * 2, h * 2), (34, 22, 58)); q = ImageDraw.Draw(o); c = (w, h * .98); r = w * .62; top = [(c[0] + r * x, c[1] - r * y) for x, y in ((-.62, .62), (.62, .62), (1, .22), (-1, .22))]; low = (c[0], c[1] + r * .85); y = c[1] - r * .22
    q.polygon([top[0], top[1], top[2], low, top[3]], fill=(255, 92, 176)); xs = [-1, -.45, .1, .5, 1]
    for i in range(4): q.polygon([(c[0] + r * xs[i], y), (c[0] + r * xs[i + 1], y), low], fill=[(226, 60, 150), (255, 140, 206), (255, 176, 224), (240, 84, 170)][i])
    for i, f in enumerate([(255, 170, 220), (255, 214, 240), (255, 130, 200), (255, 196, 230)]): q.polygon([(c[0] + r * (-.62 + .31 * i), c[1] - r * .62), (c[0] + r * (-.31 + .31 * i), c[1] - r * .62), (c[0] + r * (xs[i] + xs[i + 1]) / 2, y)], fill=f)
    for x, yy, s in ((.62, -.74, .16), (-.8, -.45, .10), (.95, .30, .09)): X, Y = c[0] + r * x, c[1] + r * yy; q.polygon([(X, Y - r * s * 1.6), (X + r * s * .25, Y), (X, Y + r * s * 1.6), (X - r * s * .25, Y)], fill="white"); q.polygon([(X - r * s * 1.2, Y), (X, Y - r * s * .25), (X + r * s * 1.2, Y), (X, Y + r * s * .25)], fill="white")
    return o.resize((w, h), Image.LANCZOS)


# the plan: 52 dots to the metre, the front door at the bottom (menu.gd draws the way in on top of it)
m = json.load(open(G + "inside/gems.json")); K = 52; X, Y = 48 + 290, 716
plan = Image.new("RGB", (580, 620), (226, 233, 240)); board.paste((30, 16, 10), [54, 120, 634, 740]); board.paste(plan, (48, 112)); at = lambda x, y: (X + x * K, Y - 14 - y * K)
for i in range(0, 581, 26): d.line([48 + i, 112, 48 + i, 731], fill=(200, 213, 228)); d.line([48, min(731, 112 + i * 620 // 580), 627, min(731, 112 + i * 620 // 580)], fill=(200, 213, 228))
for i, (x, y, z, w, h, l) in enumerate(m["solid"]):
    a, b = at(x - w / 2, -z + l / 2), at(x + w / 2, -z - l / 2)
    if h > 1.3 and i != 21: d.rectangle([a[0] - 2, a[1] - 2, b[0] + 2, b[1] + 2], fill=(38, 34, 74))
    elif i not in (3, 9): d.rectangle([*a, *b], fill=(170, 184, 214), outline=(70, 70, 120), width=3)
for i, g in enumerate(m["marks"]["glass"]): c = at(*g[:2]); r = 15 if i < 4 else 24; d.polygon([(c[0], c[1] - r), (c[0] + r, c[1]), (c[0], c[1] + r), (c[0] - r, c[1])], fill=(255, 92, 176), outline=(120, 20, 80), width=3)
c = at(2.3, 7.7); d.rectangle([c[0] - 42, c[1] - 7, c[0] + 42, c[1] + 7], fill=(230, 170, 50), outline=(110, 70, 10), width=3)
for w, x, y in (("VAULT", 2.3, 9.0), ("OFFICE", -2.9, 9.0), ("IN", 0, .95)): d.text(at(x, y), w, (60, 54, 110), font(MARK, 30 if w != "IN" else 22), "mm")

a = pin_up(photo(gem(200, 200), "The Encore", 200), (690, 40), 4); b = pin_up(photo(head("jade_1", (120, 34, 40)), "driver", 132), (968, 34), -5); c = pin_up(photo(head("kai_3", (20, 96, 92)), "phones", 132), (1030, 276), 5); e = pin_up(photo(head("lex_2", (92, 54, 150)), "the FAKE", 132), (820, 348), -3)
note = Image.new("RGB", (200, 176), (255, 222, 92)); q = ImageDraw.Draw(note); [q.text((14, 12 + 38 * i), t, (60, 30, 20), font(HAND, 33)) for i, t in enumerate(("guard likes", "donuts.", "guard ALSO", "likes tackling"))]; f = pin_up(note, (664, 556), 5, (60, 120, 220))
note = Image.new("RGB", (252, 130), (150, 226, 160)); q = ImageDraw.Draw(note); [q.text((14, 10 + 38 * i), t, (20, 50, 30), font(HAND, 33)) for i, t in enumerate(("no blood. no mess.", "be home by 3", "(Jade's rule)"))]; pin_up(note, (920, 590), -4, (60, 120, 220))
for p, q_ in ((at(*m["marks"]["glass"][4][:2]), a), (a, b), (a, e), (b, c)):                    # red string, pulled tight
    for o, col in ((4, (60, 24, 14)), (0, (206, 30, 44))): d.line([p[0], p[1] + o, q_[0], q_[1] + o], fill=col, width=4)
d.text((W / 2 - 250, 58), "FINE THINGS", (250, 244, 232), font(MARK, 72), "mm", stroke_width=6, stroke_fill=(52, 26, 20))
board.convert("RGB").save(G + "ui/wall.png"); print(MARK, HAND, board.size)

# ---- and what the jeweler looks like from the street: a sign, and velvet in the windows ----
A = 2; o = Image.new("RGB", (1024 * A, 224 * A), (30, 10, 34)); q = ImageDraw.Draw(o)
for i in range(224 * A): t = i / 224 / A; q.line([0, i, 1024 * A, i], fill=(int(58 - 34 * t), int(12 - 4 * t), int(62 - 30 * t)))
q.rounded_rectangle([14 * A, 14 * A, 1010 * A, 210 * A], 26 * A, outline=(255, 196, 92), width=6 * A)
for i in range(40):
    for y in (14, 210): x = 36 + i * 24.4; q.ellipse([(x - 6) * A, (y - 6) * A, (x + 6) * A, (y + 6) * A], fill=(255, 244, 206))
glow = Image.new("RGB", o.size); g = ImageDraw.Draw(glow); g.text((580 * A, 106 * A), "Fine Things", (255, 120, 196), font(MARK, 132 * A), "mm"); o = Image.fromarray(np.clip(np.asarray(o).astype(int) + np.asarray(glow.filter(ImageFilter.GaussianBlur(16 * A))).astype(int), 0, 255).astype("u1")); q = ImageDraw.Draw(o); q.text((580 * A, 106 * A), "Fine Things", (255, 236, 248), font(MARK, 132 * A), "mm")
r = np.asarray(gem(150 * A, 150 * A)).astype(int); base = np.asarray(o).copy(); y0, x0 = 36 * A, 44 * A; m_ = (abs(r - np.array([34, 22, 58])).sum(-1) > 40)[..., None]; base[y0:y0 + 150 * A, x0:x0 + 150 * A] = np.where(m_, r, base[y0:y0 + 150 * A, x0:x0 + 150 * A]); Image.fromarray(base).resize((1024, 224), Image.LANCZOS).save(G + "ui/gems_sign.png")

w, h = 1024, 454; X, Y = np.meshgrid(np.arange(w), np.arange(h)); folds = .5 + .5 * np.sin(X * .075 + 1.4 * np.sin(X * .021) + .3 * np.sin(Y * .01)); lit = sum(np.exp(-((X - c) / (150 + Y * .25)) ** 2) for c in (180, 512, 844)) * np.exp(-Y / 520) + .22
v = np.stack([(96 + 88 * folds) * lit, (14 + 18 * folds) * lit, (42 + 40 * folds) * lit], -1); o = Image.fromarray(np.clip(v, 0, 255).astype("u1")).resize((w * A, h * A)); q = ImageDraw.Draw(o); P = lambda *a: [i * A for i in a]
q.rectangle(P(0, 372, w, h), fill=(44, 14, 30)); q.rectangle(P(0, 366, w, 376), fill=(226, 166, 72))
for k, c in enumerate((180, 512, 844)):                                                    # a bust with a necklace, and rings on little cones at its feet
    q.polygon(P(c - 92, 368, c - 78, 262, c - 26, 226, c - 22, 150, c + 22, 150, c + 26, 226, c + 78, 262, c + 92, 368), fill=(30, 22, 40)); q.polygon(P(c - 92, 368, c - 78, 262, c - 26, 226, c - 22, 150, c - 8, 150, c - 14, 230, c - 50, 280, c - 58, 368), fill=(74, 56, 92))
    for i in range(23): a = math.pi * (i / 22); x, y = c + 56 * math.cos(a), 236 + 74 * math.sin(a); s = 5 + 4 * math.sin(a); q.ellipse(P(x - s, y - s, x + s, y + s), fill=((255, 226, 140), (214, 240, 255), (255, 150, 206))[k]); q.ellipse(P(x - s * .5, y - s * .7, x + s * .1, y - s * .1), fill=(255, 255, 255))
    x, y = c, 326; q.polygon(P(x, y - 20, x + 17, y, x, y + 24, x - 17, y), fill=((255, 70, 90), (90, 190, 255), (255, 92, 176))[k]); q.polygon(P(x, y - 20, x + 6, y, x, y + 24, x - 17, y), fill=((255, 160, 160), (190, 232, 255), (255, 190, 226))[k])
    for i in (-1, 1): x = c + i * 128; q.polygon(P(x - 24, 368, x + 24, 368, x + 7, 318, x - 7, 318), fill=(210, 200, 214)); q.ellipse(P(x - 15, 306, x + 15, 326), outline=(255, 206, 96), width=5 * A); q.polygon(P(x, 294, x + 10, 305, x, 318, x - 10, 305), fill="white")
o.resize((w, h), Image.LANCZOS).save(G + "ui/gems_window.png")
