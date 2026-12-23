"""A voice for every line in lines.gd. Made-up voices (free Kokoro voices blended), performed by Chatterbox Turbo (MIT).
Usage: voice.py <folder with turbo/, asr/ and ref_<who>.wav> <output folder> [takes] [line ids, or "missing"]   needs chatterbox-tts, sherpa-onnx, soundfile, scipy, praat-parselmouth"""
import difflib, os, re, sys, time
import numpy as np, sherpa_onnx, soundfile as sf, torch
from scipy.signal import butter, resample_poly, sosfilt

here = os.path.dirname(os.path.abspath(__file__)); BOX, OUT = sys.argv[1:3]; TAKES = int(sys.argv[3]) if len(sys.argv) > 3 else 3; ONLY = sys.argv[4:]
ALL = {k: (w, t.replace("*", "")) for k, w, t in re.findall(r'^\t"(\w+)": \["(\w+)", "(.*?)", ', open(here + "/../game/world/lines.gd").read(), re.M)}
if ONLY == ["missing"]: ONLY = [k for k, (w, _) in ALL.items() if not os.path.exists(f"{OUT}/{w}_{k}.ogg")] or [""]
REF = dict(guest="boss")                                                              # everybody else's sample is named after them
from chatterbox.tts_turbo import ChatterboxTurboTTS
from tone import tone

torch.set_num_threads(4); model = ChatterboxTurboTTS.from_local(BOX + "/turbo", "cpu"); last = ""
d = BOX + "/asr/sherpa-onnx-whisper-base.en/base.en-"; ears = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d + "encoder.int8.onnx", decoder=d + "decoder.int8.onnx", tokens=d + "tokens.txt", num_threads=2, tail_paddings=1500)
words = lambda t: re.sub(r"[^a-z' ]", " ", t.lower()).split(); band = lambda a, lo, hi, sr: sosfilt(butter(2, [lo, hi], "band", fs=sr, output="sos"), a)


def heard(a, sr):
    s = ears.create_stream(); s.accept_waveform(sr, np.concatenate([a, np.zeros(sr // 2, np.float32)])); ears.decode_stream(s); return s.result.text.strip()


os.makedirs(OUT, exist_ok=True)
for i, (name, (who, line)) in sorted(enumerate(ALL.items()), key=lambda v: v[1][1][0]):
    if ONLY and name not in ONLY: continue
    if who != last: last = who; model.prepare_conditionals(f"{BOX}/ref_{REF.get(who, who)}.wav", exaggeration=0.0)
    best = (-1,); t0 = time.time()
    for n in range(TAKES):
        torch.manual_seed(100 * n + i); a = model.generate(line, temperature=.9).squeeze().numpy().astype(np.float32); sr = model.sr
        on = np.where(abs(a) > .012)[0]; a = a[max(0, on[0] - 480):on[-1] + 1200]; text = heard(a, sr)
        right = difflib.SequenceMatcher(None, words(re.sub(r"\[.*?\]", "", line)), words(text)).ratio()   # a laugh is not a word
        if right > best[0] + .001: best = (right, a, text)                        # the take where every word is clear
    a = best[1]; a = a / np.sqrt((a[abs(a) > .02] ** 2).mean()) * .12
    a = tone(a, sr, who)
    if who == "guest": a = np.concatenate([a, np.zeros(sr // 2)]); wet = sum(np.r_[np.zeros(int(sr * d)), a[:-int(sr * d)]] * g for d, g in ((.031, .30), (.053, .24), (.089, .18), (.151, .12), (.233, .07))); a = np.tanh((a + band(wet, 200, 3000, sr)) * 1.2) * .7      # he is standing right there, in a large empty room
    else: a = np.tanh((a * .45 + band(a, 300, 4600, sr) * .75) * 1.5) * .62              # a good earpiece, not a bad phone
    sf.write(f"{OUT}/{who}_{name}.ogg", a, sr, format="OGG", subtype="VORBIS"); print(name, f"{best[0]:.2f}", f"{len(a) / sr:.1f}s", f"took {time.time() - t0:.0f}s |", best[2], flush=True)
