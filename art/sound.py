"""Every sound in the game, made from scratch. Usage: sound.py <output folder>"""
import subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt

SR = 44100; rng = np.random.default_rng(7); T = lambda s: np.arange(int(SR * s)) / SR
flt = lambda x, f, kind="low", n=2: sosfilt(butter(n, f, kind, fs=SR, output="sos"), x)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
env = lambda t, a, d: np.minimum(t / a, 1) * np.exp(-np.maximum(t - a, 0) / d)


def keys(m, s, soft=1.0):            # a warm electric piano note
    t = T(s); f = hz(m); return (np.sin(2 * np.pi * f * t + 1.3 * soft * np.exp(-t * 5) * np.sin(2 * np.pi * f * 2 * t)) + .25 * np.sin(4 * np.pi * f * t) * np.exp(-t * 3)) * env(t, .008, s * .45) * np.minimum((s - t) * 30, 1)


def bass(m, s, bite=0.0):
    t = T(s); f = hz(m); return np.tanh((np.sin(2 * np.pi * f * t) + bite * flt(2 * ((f * t) % 1) - 1, 900)) * 1.6) * env(t, .006, s * .7) * np.minimum((s - t) * 60, 1)


kick = lambda: (lambda t: np.sin(2 * np.pi * (48 * t + 5.5 * (1 - np.exp(-t * 32)))) * np.exp(-t * 9))(T(.4))
snare = lambda: (lambda t: (flt(rng.normal(size=len(t)), (900, 7000), "band") * .8 + .5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30)) * np.exp(-t * 17))(T(.3))
hat = lambda d=.03: (lambda t: flt(rng.normal(size=len(t)), 7500, "high") * np.exp(-t / d))(T(.2))
BEAT = 60 / 96; BARS = 8; N = int(SR * BEAT * 4 * BARS)
CHORDS = [(45, (60, 64, 67, 71)), (41, (60, 64, 65, 69)), (50, (60, 62, 65, 69)), (40, (59, 62, 64, 68))] * 2


def song(parts):
    out = np.zeros(N)
    for at, x, g in parts:
        i = int(at * BEAT * SR) % N; idx = (i + np.arange(len(x))) % N; np.add.at(out, idx, x * g)      # tails wrap round, so the loop has no seam
    return out


def night():
    p = []
    for b, (root, ch) in enumerate(CHORDS):
        o = b * 4
        for i, m in enumerate(ch): p += [(o + i * .03, keys(m, BEAT * 2.6), .10), (o + 2.5 + i * .02, keys(m, BEAT * 1.2, .6), .06)]
        p += [(o, bass(root, BEAT * 1.6), .26), (o + 1.75, bass(root + 7, BEAT * .5), .18), (o + 2.5, bass(root, BEAT * 1.2), .24)]
        p += [(o, kick(), .5), (o + 2.25, kick(), .42), (o + 1, snare(), .16), (o + 3, snare(), .18)] + [(o + k * .5 + (.09 if k % 2 else 0), hat(), .05 if k % 2 else .035) for k in range(8)]
        if b % 2: p += [(o + 3 + k * .5, keys(ch[(k * 2 + b) % 4] + 12, BEAT * 1.4), .05) for k in range(2)]
    x = song(p); return flt(x, 6500) + .004 * flt(rng.normal(size=N), 1500)


def chase():
    p = []
    for b, (root, ch) in enumerate(CHORDS):
        o = b * 4
        for k in range(16): p.append((o + k * .25, bass(root - 0 + (12 if k % 8 in (3, 6) else 0), BEAT * .22, .8), .20))
        p += [(o + k, kick(), .62) for k in (0, .75, 2, 2.75)] + [(o + k, snare(), .34) for k in (1, 3)] + [(o + 3.75, snare(), .16)] + [(o + k * .25, hat(.02 if k % 4 != 2 else .07), .075) for k in range(16)]
        for k in (0, 1.5, 3): p += [(o + k, keys(m, BEAT * .4, 2.6), .07) for m in ch]
        p += [(o + k * .5, keys((ch[k % 4]) + 12, BEAT * .3, 2.0), .035) for k in range(8)]
    return flt(song(p), 9000)


def seq(notes, gap, s, g=.3): x = np.zeros(int(SR * (gap * len(notes) + s))); [x.__setitem__(slice(int(i * gap * SR), int(i * gap * SR) + int(SR * s)), x[int(i * gap * SR):int(i * gap * SR) + int(SR * s)] + keys(m, s, 1.8)[:int(SR * s)] * g) for i, m in enumerate(notes)]; return x


def shift():
    t = T(.62); n = rng.normal(size=len(t)); f = 260 * 2 ** (np.sin(np.pi * t / .62) * 2.6); ph = np.cumsum(f) / SR * 2 * np.pi
    return (np.sin(ph) * .22 + np.sin(ph * 1.503) * .18 + flt(n, (1200, 5000), "band") * .5 * (np.sin(2 * np.pi * 26 * t) > 0)) * np.sin(np.pi * t / .62) ** .7


def whistle(): t = T(.75); return (np.sin(2 * np.pi * (2350 + 130 * np.sign(np.sin(2 * np.pi * 27 * t))) * t) * .5 + flt(rng.normal(size=len(t)), (2000, 3200), "band") * .5) * np.minimum(np.minimum(t * 60, (.75 - t) * 14), 1) * (1 - .85 * ((t > .26) & (t < .33)))
def step(): t = T(.12); return flt(rng.normal(size=len(t)), 1100) * np.exp(-t * 48) * 1.6 + np.sin(2 * np.pi * 85 * t) * np.exp(-t * 40) * .5
def take(): t = T(.18); return np.concatenate([flt(rng.normal(size=len(t)), (500, 2600), "band") * np.sin(np.pi * t / .18) * .8, seq((76, 83), .07, .3)])
def cash(): x = seq((79, 84, 88, 91), .075, .5); x[:3000] += snare()[:3000] * .3; return x
def caught(): x = seq((57, 56, 52, 45), .17, .8, .4); x[:len(kick())] += kick() * .8; return x


SOUNDS = dict(night=night, chase=chase, shift=shift, whistle=whistle, step=step, take=take, cash=cash, caught=caught, clear=lambda: seq((64, 69, 71, 76), .11, .7))
for name, f in SOUNDS.items():
    x = f(); x = x / np.abs(x).max() * .85
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "libvorbis", "-q:a", "3", f"{sys.argv[1]}/{name}.ogg"], input=x.astype("f4").tobytes(), check=True); print(name, round(len(x) / SR, 2), "s")
