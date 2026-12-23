"""The murmur of a full rooftop: sixteen made-up voices chatting over each other until no word survives. Usage: crowd.py <folder with kokoro.onnx, voices.bin> <output folder>   needs kokoro-onnx, soundfile, scipy"""
import sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from scipy.signal import butter, sosfilt

K = Kokoro(sys.argv[1] + "/kokoro.onnx", sys.argv[1] + "/voices.bin"); SR = 24000; N = SR * 20; rng = np.random.default_rng(4); out = np.zeros(N)
TALK = ["No way, he did not say that to her! In front of everybody?", "Ha ha ha! Stop, stop, I can't breathe!", "So I told him, buddy, that is not my car. It has never been my car.", "This is my song! Come on, come on, let's go!", "Where did you get those shoes? I need those shoes.", "Another round? Yeah, another round, get one for her too!",
        "I haven't seen you since the summer, how have you been?", "Okay, but who actually lives here? Nobody knows, right?"]
VOICES = ["am_adam", "am_echo", "am_eric", "am_fenrir", "am_liam", "am_michael", "am_onyx", "am_puck", "af_alloy", "af_bella", "af_jessica", "af_kore", "af_nova", "af_river", "af_sarah", "af_sky"]
for i, v in enumerate(VOICES):
    x = np.concatenate([np.r_[K.create(TALK[(i + k * 3) % 8], voice=v, speed=float(rng.uniform(1.0, 1.25)), lang="en-us")[0], np.zeros(int(SR * rng.uniform(.2, 1.6)))] for k in range(4)]); g = rng.uniform(.35, 1.0); far = sosfilt(butter(1, 900 + 2600 * g, fs=SR, output="sos"), x)
    np.add.at(out, (int(rng.uniform(0, N)) + np.arange(len(far))) % N, far * g)                    # wraps round, so the loop has no seam
room = rng.normal(size=int(SR * .5)) * np.exp(-np.arange(int(SR * .5)) / SR * 9); wet = np.fft.irfft(np.fft.rfft(out) * np.fft.rfft(np.r_[room, np.zeros(N - len(room))]), N)
out = out / out.std() + .8 * wet / wet.std(); sf.write(sys.argv[2] + "/crowd.ogg", (out / np.abs(out).max() * .8).astype("f4"), SR, format="OGG", subtype="VORBIS"); print("crowd", len(out) / SR, "s")
