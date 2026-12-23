"""Kai's voice for every line in game.gd's KAI list. A made-up voice (two free Kokoro voices blended), performed by Chatterbox Turbo (MIT).
Usage: voice.py <folder with turbo/, asr/ and ref_kai.wav> <output folder> [takes] [line ids...]   needs chatterbox-tts, sherpa-onnx, soundfile, scipy"""
import difflib, os, re, sys, time
import numpy as np, sherpa_onnx, soundfile as sf, torch
from scipy.signal import butter, resample_poly, sosfilt

here = os.path.dirname(os.path.abspath(__file__)); BOX, OUT = sys.argv[1:3]; TAKES = int(sys.argv[3]) if len(sys.argv) > 3 else 3; ONLY = sys.argv[4:]
KAI = {k: t.replace("*", "") for k, t in re.findall(r'^\t"(\w+)": \["(.*?)", Hud\.', open(here + "/../game/world/game.gd").read(), re.M)}
from chatterbox.tts_turbo import ChatterboxTurboTTS

torch.set_num_threads(4); model = ChatterboxTurboTTS.from_local(BOX + "/turbo", "cpu"); model.prepare_conditionals(BOX + "/ref_kai.wav", exaggeration=0.0)
d = BOX + "/asr/sherpa-onnx-whisper-base.en/base.en-"; ears = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d + "encoder.int8.onnx", decoder=d + "decoder.int8.onnx", tokens=d + "tokens.txt", num_threads=2, tail_paddings=1500)
words = lambda t: re.sub(r"[^a-z' ]", " ", t.lower()).split(); band = lambda a, lo, hi, sr: sosfilt(butter(2, [lo, hi], "band", fs=sr, output="sos"), a)


def heard(a, sr):
    s = ears.create_stream(); s.accept_waveform(sr, np.concatenate([a, np.zeros(sr // 2, np.float32)])); ears.decode_stream(s); return s.result.text.strip()


os.makedirs(OUT, exist_ok=True)
for i, (name, line) in enumerate(KAI.items()):
    if ONLY and name not in ONLY: continue
    best = (-1,); t0 = time.time()
    for n in range(TAKES):
        torch.manual_seed(100 * n + i); a = model.generate(line, temperature=.9).squeeze().numpy().astype(np.float32); sr = model.sr
        on = np.where(abs(a) > .012)[0]; a = a[max(0, on[0] - 480):on[-1] + 1200]; text = heard(a, sr)
        right = difflib.SequenceMatcher(None, words(line), words(text)).ratio()
        if right > best[0] + .001: best = (right, a, text)                        # the take where every word is clear
    a = best[1]; a = a / np.sqrt((a[abs(a) > .02] ** 2).mean()) * .12
    a = np.tanh((a * .45 + band(a, 300, 4600, sr) * .75) * 1.5) * .62              # a good earpiece, not a bad phone
    sf.write(f"{OUT}/kai_{name}.ogg", a, sr, format="OGG", subtype="VORBIS"); print(name, f"{best[0]:.2f}", f"{len(a) / sr:.1f}s", f"took {time.time() - t0:.0f}s |", best[2], flush=True)
