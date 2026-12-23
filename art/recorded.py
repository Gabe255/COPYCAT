"""Real recordings for the street: horns, engines, a siren, tyres, doors, shoes, fists. All public domain (CC0), from the Freesound
collection FSD50K; docs/credits.md lists every one. Usage: recorded.py <folder with <id>.wav clips> <output folder>"""
import subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly

SR = 44100
def clip(k, a=0.0, b=None):
    x, sr = sf.read(f"{sys.argv[1]}/{k}.wav"); x = x.mean(1) if x.ndim > 1 else x
    x = x if sr == SR else resample_poly(x, SR, sr); return x[int(a * SR):int(b * SR) if b else None]
flt = lambda x, f, kind="low": sosfilt(butter(2, f, kind, fs=SR, output="sos"), x)
def fade(x, i=.004, o=.05):
    n, m = int(i * SR), int(o * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x
def hits(x, n, long, gap=.12):                              # the n loudest knocks in a longer recording, each cut out cleanly
    e = np.convolve(np.abs(x), np.ones(400) / 400, "same"); out = []
    while len(out) < n and e.max() > 0:
        i = int(e.argmax()); s = max(i - int(.012 * SR), 0); out.append(fade(x[s:s + int(long * SR)], .002, long * .5)); e[max(0, i - int(gap * SR)):i + int(gap * SR)] = 0
    return out
def loop(x, f=.25):                                        # the tail melts into the start, so there is no seam
    n = int(f * SR); k = np.sqrt(np.linspace(0, 1, n)); y = x[:-n].copy(); y[:n] = x[:n] * k + x[-n:] * k[::-1]; return y
def level(x):                                              # an engine that breathes sounds like a loop; one that does not, like an engine
    e = np.sqrt(np.convolve(x ** 2, np.ones(8820) / 8820, "same")); return x / np.maximum(e, e.max() * .2)
def wail(k):                                               # exactly one trip up and down
    x = clip(k, 1.0, 16.0); w = x[::8]; n = len(w) // 1024; f = np.array([np.abs(np.fft.rfft(w[i * 1024:(i + 1) * 1024] * np.hanning(1024)))[60:].argmax() for i in range(n)], float); f -= f.mean()
    c = np.correlate(f, f, "full")[n - 1:]; lag = 10 + int(c[10:n * 2 // 3].argmax()); print("siren", round(lag * 8192 / SR, 2), "s"); return loop(level(x)[:lag * 8192 + int(.3 * SR)], .3)

squeal = clip("426021", .16, 1.30)
OUT = {"horn": fade(clip("331540", 4.21, 4.72), .006, .05), "horn2": fade(clip("331542", 4.45, 4.95), .006, .05), "siren": flt(wail("159753"), 4200), "engine": loop(level(clip("386793"))), "revs": loop(level(clip("385930"))),
    "skid": loop(level(flt(squeal, 500, "high"))), "crash": fade(clip("426021", 1.36, 3.2), .002, .6), "shot": fade(clip("392229", 0, 1.3), .001, .7), "boom": fade(clip("431825", .52, 1.45), .001, .5),
    "door": fade(clip("173009", .33, .75), .003, .15), "cash": fade(clip("209578", .06, 1.9), .003, .7), "bell": fade(clip("192761"), .003, .3), "zap": fade(clip("396240", 1.55, 2.2), .003, .15),
    "coin": fade(clip("423337"), .001, .1), "washer": loop(level(clip("386889", 1.0, 7.0)), .4), "crowd": loop(level(clip("335585", .5, 13.0)), .6)}
for i, x in enumerate(hits(flt(clip("219673"), 90, "high"), 4, .20)): OUT[f"step{i or ''}"] = x
for i, x in enumerate([hits(clip("348243"), 1, .30)[0], hits(clip("209490"), 1, .30)[0], hits(clip("209393"), 1, .28)[0], fade(clip("332668", .04), .002, .2)]): OUT[["thud", "thud1", "thud2", "fall"][i]] = x
for i, (k, a, b) in enumerate((("394103", .22, .40), ("394103", .42, .62), ("394103", .84, 1.05), ("402238", .22, .75))): OUT[f"whoosh{i or ''}"] = fade(clip(k, a, b), .02, .08)
for name, x in OUT.items():
    x = x / np.abs(x).max() * .85
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "libvorbis", "-q:a", "3", f"{sys.argv[2]}/{name}.ogg"], input=x.astype("f4").tobytes(), check=True); print(name, round(len(x) / SR, 2), "s")
