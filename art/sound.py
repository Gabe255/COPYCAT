"""Every sound in the game, made from scratch. Usage: sound.py <output folder> [only these...]"""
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


clap = lambda: sum(np.concatenate([np.zeros(int(SR * d)), flt(rng.normal(size=int(SR * .22)), (900, 4200), "band") * np.exp(-T(.22) * (60 if d < .02 else 16)), np.zeros(int(SR * (.03 - d)))])[:int(SR * .22)] for d in (0, .011, .022))


def hey():                             # a whole roof shouting one syllable
    t = T(.42); x = np.zeros(len(t))
    for k in range(14): f = rng.uniform(140, 330) * (1 + .10 * np.sin(np.pi * t / .42) - .22 * t); ph = np.cumsum(f) / SR + rng.random(); x += np.roll(2 * (ph % 1) - 1, int(rng.uniform(0, .035) * SR))
    return (flt(x, (420, 780), "band") + .7 * flt(x, (1700, 2500), "band") + .1 * flt(rng.normal(size=len(t)), (2000, 6000), "band")) * np.minimum(t * 40, 1) * np.exp(-np.maximum(t - .16, 0) * 11) * .3


def party():
    p = []; riff = (0, 0, 12, 0, 7, 0, 10, 12)
    for b, (root, ch) in enumerate(CHORDS):
        o = b * 4; p += [(o + k, kick(), .74) for k in range(4)] + [(o + 3.5, kick(), .36)] * (b % 2) + [(o + k, clap(), .50) for k in (1, 3)] + [(o + k + .5, hat(.075), .11) for k in range(4)] + [(o + k * .25, hat(.018), .05) for k in range(16)]
        p += [(o + k * .5 + (0 if k % 2 else .02), bass(root + riff[(k + b) % 8] % 13, BEAT * .40, .7), .27) for k in range(8) if k != 6]
        for k in (.5, 1.25, 2.5, 3.25): p += [(o + k, keys(m, BEAT * .26, 3.0), .085) for m in ch]
        if b >= 4: p += [(o + k * .5, keys(ch[(3, 1, 2, 0, 3, 2, 1, 3)[k]] + 12, BEAT * .5, 2.2), .060) for k in range(8)]
        if b % 4 == 3: p += [(o + 3 + k * .25, snare(), .12 + .05 * k) for k in range(4)]
        if b in (1, 3, 5, 7): p += [(o + 2, hey(), .55), (o + 3, hey(), .62)]
    return np.tanh(flt(song(p), 11000) * 1.15)


def seq(notes, gap, s, g=.3): x = np.zeros(int(SR * (gap * len(notes) + s))); [x.__setitem__(slice(int(i * gap * SR), int(i * gap * SR) + int(SR * s)), x[int(i * gap * SR):int(i * gap * SR) + int(SR * s)] + keys(m, s, 1.8)[:int(SR * s)] * g) for i, m in enumerate(notes)]; return x


def shift():
    t = T(.62); n = rng.normal(size=len(t)); f = 260 * 2 ** (np.sin(np.pi * t / .62) * 2.6); ph = np.cumsum(f) / SR * 2 * np.pi
    return (np.sin(ph) * .22 + np.sin(ph * 1.503) * .18 + flt(n, (1200, 5000), "band") * .5 * (np.sin(2 * np.pi * 26 * t) > 0)) * np.sin(np.pi * t / .62) ** .7


def whistle(): t = T(.75); return (np.sin(2 * np.pi * (2350 + 130 * np.sign(np.sin(2 * np.pi * 27 * t))) * t) * .5 + flt(rng.normal(size=len(t)), (2000, 3200), "band") * .5) * np.minimum(np.minimum(t * 60, (.75 - t) * 14), 1) * (1 - .85 * ((t > .26) & (t < .33)))
def step(): t = T(.12); return flt(rng.normal(size=len(t)), 1100) * np.exp(-t * 48) * 1.6 + np.sin(2 * np.pi * 85 * t) * np.exp(-t * 40) * .5
def take(): t = T(.18); return np.concatenate([flt(rng.normal(size=len(t)), (500, 2600), "band") * np.sin(np.pi * t / .18) * .8, seq((76, 83), .07, .3)])
def cash(): x = seq((79, 84, 88, 91), .075, .5); x[:3000] += snare()[:3000] * .3; return x
def caught(): x = seq((57, 56, 52, 45), .17, .8, .4); x[:len(kick())] += kick() * .8; return x


saw = lambda f, t: 2 * ((f * t) % 1) - 1
noise = lambda s: rng.normal(size=int(SR * s))


def looped(x, over=.12):              # blend the end into the start so it can go round for ever
    n = int(SR * over); k = np.linspace(0, 1, n); y = x[:-n].copy(); y[:n] = x[:n] * np.sqrt(k) + x[-n:] * np.sqrt(1 - k); return y


def engine():                          # idling; the game raises the pitch as it revs
    t = T(1.0); f = 44; fire = sum(np.sin(2 * np.pi * f * k * t + k * k) / k ** .8 for k in range(1, 15)); lope = 1 + .16 * np.sin(2 * np.pi * f / 4 * t) + .08 * np.sin(2 * np.pi * f / 2 * t + 1)
    return np.tanh(flt(fire * lope, 1500) * .8) + .05 * np.tile(flt(noise(1.0), (200, 1800), "band"), 1)


def skid(): x = noise(1.4); t = T(1.4); return looped((flt(x, (820, 1250), "band", 3) * 1.6 + flt(x, (1500, 2300), "band", 2) * .7) * (1 + .3 * np.sin(2 * np.pi * 21 * t)), .3)
def chopper(): t = T(2.48); n_ = 28; beat = (t * n_ / 2.4) % 1; x = flt(noise(2.48), (60, 520), "band") * np.exp(-beat * 5.5) * 3.4 + .55 * np.sin(2 * np.pi * 46 * beat * 2.4 / n_) * np.exp(-beat * 6) + flt(noise(2.48), (900, 2600), "band") * (.10 + .22 * np.exp(-beat * 9)); return looped(x, .08)
def siren(): t = T(4.0); f = 760 + 420 * np.sin(2 * np.pi * t / 4.0 - np.pi / 2) ; ph = np.cumsum(f) / SR; return flt(np.tanh((np.sin(2 * np.pi * ph) + .4 * np.sin(4 * np.pi * ph)) * 1.8), 3200)
def rain(): x = noise(4.4); return looped(flt(x, (900, 7000), "band", 1) * .5 + flt(noise(4.4), 420) * .5, .4)
def horn(): t = T(.55); return flt(sum(np.tanh(2 * np.sin(2 * np.pi * f * t)) for f in (392, 494)), 3400) * np.minimum(np.minimum(t * 60, (.55 - t) * 25), 1)
def crash(): t = T(.9); return flt(noise(.9), 2600) * np.exp(-t * 9) * 1.6 + np.sin(2 * np.pi * 62 * t) * np.exp(-t * 12) * 1.4 + sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (7 + f / 300)) * .16 for f in (410, 673, 1130, 1790)) + flt(noise(.9), 5000, "high") * np.exp(-((t - .16) / .09) ** 2) * .35
def dead(): t = T(1.6); return flt(noise(1.6), (200, 2600), "band") * np.exp(-t * 2.2) * (.6 + .4 * np.sin(2 * np.pi * 13 * t)) + saw(60 * np.exp(-t * 1.6), t) * np.exp(-t * 2.4) * .4


def shot(): t = T(.75); return flt(noise(.75), 6500) * np.exp(-t * 34) * 2.2 + np.sin(2 * np.pi * (150 * np.exp(-t * 22) + 52) * t) * np.exp(-t * 15) * 1.6 + flt(noise(.75), 900) * np.exp(-t * 7) * .5
def boom(): t = T(1.1); return flt(noise(1.1), 4200) * np.exp(-t * 19) * 2.4 + np.sin(2 * np.pi * (120 * np.exp(-t * 16) + 40) * t) * np.exp(-t * 8) * 2.0 + flt(noise(1.1), 700) * np.exp(-t * 4.5) * .7 + np.concatenate([np.zeros(int(SR * .5)), flt(noise(.6), (1200, 3800), "band") * (np.exp(-T(.6) * 60) + .8 * np.exp(-np.abs(T(.6) - .16) * 80))])[:len(t)] * .5
def zap(): t = T(.5); return (np.sign(np.sin(2 * np.pi * 62 * t)) * flt(noise(.5), (1500, 8000), "band") * .9 + np.sin(2 * np.pi * (1900 - 2600 * t) * t) * .3) * np.exp(-t * 6)
def empty(): t = T(.09); return flt(noise(.09), (1800, 6000), "band") * np.exp(-t * 90)
def reload(): x = np.zeros(int(SR * .5)); [x.__setitem__(slice(int(a * SR), int(a * SR) + int(.09 * SR)), empty()[:int(.09 * SR)] * g) for a, g in ((0, .7), (.17, 1), (.24, .6), (.4, .9))]; return x
def thud(): t = T(.3); return np.sin(2 * np.pi * (110 * np.exp(-t * 14) + 45) * t) * np.exp(-t * 14) * 1.3 + flt(noise(.3), 1300) * np.exp(-t * 28)
def door(): t = T(.32); return flt(noise(.32), 900) * np.exp(-t * 26) * 1.5 + np.sin(2 * np.pi * 78 * t) * np.exp(-t * 20) + flt(noise(.32), (1500, 4000), "band") * np.exp(-np.abs(t - .05) * 70) * .5
def glass(): t = T(.9); return sum(np.sin(2 * np.pi * f * t) * np.exp(-np.maximum(t - d, 0) * r) * (t > d) for f, d, r in zip(rng.uniform(2200, 7800, 22), rng.uniform(0, .35, 22), rng.uniform(9, 30, 22))) * .3 + flt(noise(.9), 3500, "high") * np.exp(-t * 16)
def alarm(): t = T(2.5); return looped(np.sign(np.sin(2 * np.pi * np.where((t * 4) % 2 < 1, 880, 1175) * t)) * .5 + .5 * np.sin(2 * np.pi * 587 * t), .02)
def sticker(): return seq((88, 91, 95), .06, .35)
def win(): x = seq((60, 64, 67, 72, 76, 79), .09, 1.6, .35); x[:len(kick())] += kick() * .8; return x
def tick(): t = T(.07); return np.sin(2 * np.pi * 1250 * t) * np.exp(-t * 60)
def train(): t = T(2.5); x = flt(noise(2.5), 340) * 1.2; [x.__setitem__(slice(int(a * SR), int(a * SR) + len(thud())), x[int(a * SR):int(a * SR) + len(thud())] + thud() * .9) for a in (.1, .28, 1.35, 1.53)]; return looped(x, .1)
def panic():                           # a street full of people drawing breath and running
    t = T(1.3); x = np.zeros(len(t))
    for k in range(11): f = rng.uniform(330, 760) * (1 + .25 * np.sin(np.pi * np.clip((t - .1) / 1.0, 0, 1))); ph = np.cumsum(f) / SR + rng.random(); x += np.roll(np.tanh(2 * np.sin(2 * np.pi * ph)), int(rng.uniform(0, .25) * SR)) * np.minimum(t * 12, 1) * np.exp(-np.maximum(t - .5, 0) * 4)
    return flt(x, (700, 3200), "band") + .5 * flt(x, (900, 1500), "band")


def blips():                           # a room full of machines that all want your quarter
    x = np.zeros(int(SR * 10.4)); r = np.random.default_rng(3)
    for m, gap, kind in ((72, .11, 1), (60, .17, 0), (79, .13, 1), (67, .21, 0)):
        at = r.uniform(0, 1)
        while at < 9.6:
            for n in m + r.choice([0, 3, 5, 7, 10, 12], r.integers(4, 11)):
                t = T(gap * .9); f = 440 * 2 ** ((n - 69) / 12); y = np.sign(np.sin(2 * np.pi * f * t)) * .5 if kind else 2 * np.abs(2 * ((f * t) % 1) - 1) - 1; i = int(at * SR); at += gap
                if i + len(t) < len(x): x[i:i + len(t)] += y * np.exp(-t * 9) * .3
            at += r.uniform(.5, 2.2)
        if kind: i = int(r.uniform(1, 8) * SR); t = T(.6); x[i:i + len(t)] += np.sign(np.sin(2 * np.pi * (900 - 1100 * t) * t)) * np.exp(-t * 4) * .16
    return looped(flt(x, 2600), .3)


def drive():                           # windows down, nowhere to be
    p = []; lead = {0: 76, 1.5: 79, 2.5: 81, 3: 79}; lick = {0: 83, .75: 84, 1.5: 81, 2.75: 79}
    for b, (root, ch) in enumerate(CHORDS):
        o = b * 4; p += [(o + k, kick(), .66) for k in (0, 1.75, 2.5)] + [(o + k, snare(), .30) for k in (1, 3)] + [(o + k, clap(), .22) for k in (1, 3)] + [(o + k * .25 + (.03 if k % 2 else 0), hat(.02 if k % 4 != 2 else .08), .07) for k in range(16)]
        for k, n in ((0, 0), (.75, 0), (1.25, 12), (1.75, 0), (2.5, 7), (3.25, 10), (3.5, 12)): p.append((o + k, bass(root + n, BEAT * .42, .9), .30))
        for k in (.5, 1.5, 2.5, 3.5): p += [(o + k, keys(m, BEAT * .3, 2.4), .075) for m in ch]
        for m in ch: t = T(BEAT * 4.2); p.append((o, flt(sum(saw(hz(m) * d, t) for d in (.994, 1, 1.006)), 1500) * np.minimum(t * 2, 1) * np.minimum((BEAT * 4.2 - t) * 6, 1), .020))
        for k, m in (lead if b % 2 == 0 else lick).items(): t = T(BEAT * .7); p.append((o + k, flt(np.sign(np.sin(2 * np.pi * hz(m) * (t + .0006 * np.sin(2 * np.pi * 5.5 * t)))), 2600) * env(t, .01, .28), .050))
    return np.tanh(flt(song(p), 10500) * 1.1)


def heist():                           # tiptoe: plucked strings, a clock, and a bass that knows something
    p = []
    for b, (root, ch) in enumerate(CHORDS):
        o = b * 4; p += [(o + k, bass(root + n, BEAT * .5, .3), .26) for k, n in ((0, 0), (1.5, 7), (2, 12), (3, 10), (3.5, 8))] + [(o + k * .5, tick(), .05 if k % 2 else .09) for k in range(8)] + [(o + 3, snare(), .07), (o, kick(), .26), (o + 2, kick(), .18)]
        for k, i in ((.5, 0), (1, 2), (1.25, 1), (2.5, 3), (2.75, 2), (3.5, 0)): t = T(.4); f = hz(ch[i] + 12); p.append((o + k, (np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t) + .25 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 15), .11))
        if b % 4 == 3: p += [(o + 2 + k * .25, keys(83 + k, BEAT * .3, 1.5), .05) for k in range(8)]
    return flt(song(p), 7500)


def coast():                           # Miami with the sun gone down: a slow bass, a clave, and a guitar that lives two doors away
    p = []; clave = (0, .75, 1.5, 2.5, 3.0); tune = {0: 76, 1: 79, 1.75: 81, 2.5: 79, 3.25: 76}; answer = {.5: 83, 1.25: 81, 2: 79, 3: 74}
    def pluck(m, s, g=1.0): t = T(s); f = hz(m); return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (3 + 2.2 * k)) / k for k in (1, 2, 3, 4)) * g * np.minimum((s - t) * 30, 1)
    for b, (root, ch) in enumerate(CHORDS):
        o = b * 4; p += [(o + k, bass(root + n, BEAT * .8, .25), .28) for k, n in ((0, 0), (1.5, 7), (2, 12), (3, 7))] + [(o, kick(), .5), (o + 2, kick(), .42), (o + 3.5, kick(), .22)] + [(o + 2, clap(), .16)]
        p += [(o + k, tick(), .13) for k in clave] + [(o + k * .25, hat(.02 if k % 4 != 3 else .05), .04) for k in range(16)]
        for k in (.5, 1.25, 2.5, 3.25): p += [(o + k + i * .015, pluck(m, BEAT * .7), .055) for i, m in enumerate(ch)]
        for m in ch: t = T(BEAT * 4.2); p.append((o, flt(sum(saw(hz(m) * d, t) for d in (.995, 1, 1.005)), 1100) * np.minimum(t * 1.5, 1) * np.minimum((BEAT * 4.2 - t) * 5, 1), .018))
        for k, m in (tune if b % 2 == 0 else answer).items(): p += [(o + k, pluck(m, BEAT * 1.6), .085), (o + k + .75, pluck(m, BEAT * 1.2), .028)] if b % 4 != 3 else []
    return np.tanh(flt(song(p), 8500) * 1.05)


def sunset():                          # Los Angeles with the roof down: a fat slow bass, claps, warm chords, and a whistle sliding about on top
    p = []; tune = [{0: 88, 1: 86, 1.5: 83, 2.5: 81}, {0: 83, 2: 86, 3: 84}, {.5: 88, 1.5: 91, 2: 90, 3: 86}, {0: 84, 1.5: 83}]
    def slide(notes, s):                 # one long note that never lets go
        t = T(s * BEAT); m = np.interp(t / BEAT, *zip(*[q for k in sorted(notes) for q in ((k + (.16 if k else 0), notes[k]), (max([j for j in notes if j > k], default=9) , notes[k]))])); m = m + .16 * np.sin(2 * np.pi * 5.4 * t) * np.minimum(t * 1.2, 1); w = np.sin(2 * np.pi * np.cumsum(hz(m)) / SR); return (w + .22 * np.sin(4 * np.pi * np.cumsum(hz(m)) / SR)) * np.minimum(t * 12, 1) * np.minimum((s * BEAT - t) * 5, 1)
    for b, (root, ch) in enumerate(CHORDS):
        o = b * 4; p += [(o + k, bass(root + n, BEAT * g, .55), .34) for k, n, g in ((0, 0, .9), (1.5, 0, .4), (2.25, 12, .3), (2.75, 7, .5), (3.5, 10, .4))] + [(o, kick(), .62), (o + 1.75, kick(), .34), (o + 2.5, kick(), .5)] + [(o + k, clap(), .26) for k in (1, 3)]
        p += [(o + k * .5 + (.06 if k % 2 else 0), hat(.03 if k % 4 != 3 else .09), .06) for k in range(8)]
        for k, s in ((0, 1.4), (1.66, .5), (2.66, 1.1)): p += [(o + k + i * .012, keys(m, BEAT * s, 1.0), .085) for i, m in enumerate(ch)]
        for m in ch: t = T(BEAT * 4.2); p.append((o, flt(sum(saw(hz(m + 12) * d, t) for d in (.996, 1.004)), 900) * np.minimum(t * 1.2, 1) * np.minimum((BEAT * 4.2 - t) * 5, 1), .012))
        if b % 8 >= 2: p.append((o, slide(tune[b % 4], 3.7), .050))
    return np.tanh(flt(song(p), 8800) * 1.1)


def gala():                            # what rich people dance to: brushed drums, a walking bass, somebody very good at the piano
    p = []; walk = (0, 4, 7, 9, 12, 9, 7, 4)
    for b, (root, ch) in enumerate(CHORDS):
        o = b * 4; p += [(o + k, bass(root + walk[(k + 4 * (b % 2)) % 8], BEAT * .8, .15), .30) for k in range(4)] + [(o + k, kick(), .46) for k in range(4)] + [(o + k + .5, hat(.06), .09) for k in range(4)] + [(o + k, clap(), .17) for k in (1, 3)] + [(o + k + .66, hat(.02), .05) for k in range(4)]
        for k in (0, 1.66, 3): p += [(o + k + i * .01, keys(m, BEAT * .8, 1.4), .075) for i, m in enumerate(ch)]
        run = [ch[(b + i * (1 if b % 2 else 3)) % 4] + 12 + (12 if i % 5 == 4 else 0) for i in range(6)]; p += [(o + 1 + i * .5 + (.16 if i % 2 else 0), keys(m, BEAT * .7, 1.8), .070) for i, m in enumerate(run)] if b % 4 != 0 else []
    return np.tanh(flt(song(p), 9500) * 1.05)


def squeak():                          # a rubber duck, trodden on
    t = T(.34); f = 1150 + 750 * np.sin(np.pi * np.minimum(t / .16, 1)) - 500 * np.maximum(t - .18, 0) / .16; p = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(p) + .45 * np.sin(2 * p) + .25 * np.sin(3 * p)) * np.minimum(t * 60, 1) * np.maximum(1 - t / .34, 0) ** .6 * np.where((t > .15) & (t < .185), .1, 1)


def creak():                           # an old floorboard letting go, one tooth at a time
    t = T(.62); r = np.random.default_rng(5); tick_ = np.zeros(len(t)); at = 0
    while at < len(t) - 900: tick_[at] = r.uniform(.5, 1); at += int(SR / (55 + 90 * (at / len(t)) + r.uniform(-9, 9)))
    k = T(.02); ring = sum(np.sin(2 * np.pi * q * k) * np.exp(-k * d) for q, d in ((420, 170), (880, 240), (1390, 320))); return np.convolve(tick_, ring)[:len(t)] * np.sin(np.pi * t / .62) ** .7


def meow():
    t = T(.75); f = np.interp(t, (0, .12, .35, .75), (520, 760, 700, 430)); p = 2 * np.pi * np.cumsum(f * (1 + .012 * np.sin(2 * np.pi * 7 * t))) / SR; o = np.interp(t, (0, .15, .4, .75), (.25, 1, .8, .2))
    return (np.sin(p) + o * .8 * np.sin(2 * p) + o * .55 * np.sin(3 * p) + o * o * .3 * np.sin(4 * p)) * np.minimum(t * 18, 1) * np.minimum((.75 - t) * 6, 1)


def snore():
    t = T(1.5); n = np.random.default_rng(3).normal(size=len(t)); buzz = np.maximum(np.sin(2 * np.pi * np.cumsum(38 + 6 * np.sin(t * 3)) / SR), 0) ** 6; return flt(n, 700) * (.25 + buzz) * np.sin(np.pi * np.minimum(t / 1.1, 1)) ** 1.3 * (t < 1.1)


def buzz(): t = T(.75); return np.sign(np.sin(2 * np.pi * 172 * t)) * flt(noise(.75), 900) * .3 * ((t % .4) < .22) + np.sin(2 * np.pi * 172 * t) * .5 * ((t % .4) < .22)   # a phone on a table
LOUD = dict(buzz=buzz, squeak=squeak, creak=creak, meow=meow, snore=snore, sunset=sunset, coast=coast, gala=gala, drive=drive, heist=heist, engine=engine, skid=skid, siren=siren, chopper=chopper, blips=blips, rain=rain, horn=horn, crash=crash, dead=dead, shot=shot, boom=boom, zap=zap, empty=empty, reload=reload, thud=thud, door=door, glass=glass, alarm=alarm, sticker=sticker, win=win, tick=tick, train=train, panic=panic)
SOUNDS = LOUD | dict(night=night, party=party, chase=chase, shift=shift, whistle=whistle, step=step, take=take, cash=cash, caught=caught, clear=lambda: seq((64, 69, 71, 76), .11, .7))
REAL = "engine skid siren horn crash shot boom door cash step thud zap crowd".split()      # recorded.py makes these now
for name, f in SOUNDS.items():
    if len(sys.argv) > 2 and name not in sys.argv[2:]: continue
    if len(sys.argv) == 2 and name in REAL: continue
    x = f(); x = x / np.abs(x).max() * .85
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "libvorbis", "-q:a", "3", f"{sys.argv[1]}/{name}.ogg"], input=x.astype("f4").tobytes(), check=True); print(name, round(len(x) / SR, 2), "s")
