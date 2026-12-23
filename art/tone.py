"""Moves a voice up or down without changing how long it takes, so nobody sounds like anybody else: Kai lighter, Dre deeper, Miles in between.
voice.py uses it on every new line. Needs praat-parselmouth."""
import numpy as np, parselmouth
from parselmouth.praat import call

TONE = dict(kai=(1.21, 1.075, 1.05), dre=(.85, .945, 1.0))          # how high, how big the throat, how lively


def tone(a, sr, who):
    if who not in TONE: return a
    high, throat, lively = TONE[who]; s = parselmouth.Sound(a.astype(float), sr); p = s.to_pitch(None, 70, 400).selected_array["frequency"]; p = p[p > 0]
    if len(p) < 8: return a
    b = call(s, "Change gender", 70, 400, throat, float(np.median(p)) * high, lively, 1.0).values[0]; b = np.pad(b, (0, max(0, len(a) - len(b))))[:len(a)]
    return (b * np.sqrt((a ** 2).mean() / max((b ** 2).mean(), 1e-9))).astype(np.float32)
