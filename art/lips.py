"""How wide every mouth opens, thirty times a second, read off the recordings: lips.py [voice folder]. Run it after voice.py. Needs soundfile, numpy."""
import glob, json, os, sys
import numpy as np, soundfile as sf

D = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)) + "/../game/assets/voice"; out = {}
for f in sorted(glob.glob(D + "/*.ogg")):
    a, sr = sf.read(f); n = sr // 30; a = a if a.ndim == 1 else a.mean(1); a = np.pad(a, (0, -len(a) % n)).reshape(-1, n); v = np.sqrt((a ** 2).mean(1)); v = np.clip(v / max(np.percentile(v, 92), 1e-4), 0, 1) ** .8
    out[os.path.basename(f)[:-4]] = "".join(str(int(round(x * 9))) for x in v)
json.dump(out, open(D + "/lips.json", "w"), separators=(",", ":")); print(len(out), "mouths,", os.path.getsize(D + "/lips.json") // 1024, "KB")
