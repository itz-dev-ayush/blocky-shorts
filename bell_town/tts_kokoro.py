"""Offline narration + word timings with Kokoro (stand-in for align.py when the Whisper model cannot be downloaded).
usage: python tts_kokoro.py <script.txt> <narration.wav> <words.json> [voice] [speed]
Each phrase (split at . ? ! , ; :) is spoken on its own, so its start/end are exact; the words inside a phrase share
its measured speech span in proportion to their length. Output format is the same as align.py."""
import sys, json, re
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

script, wav, out = sys.argv[1:4]
voice = sys.argv[4] if len(sys.argv) > 4 else "am_michael"
speed = float(sys.argv[5]) if len(sys.argv) > 5 else 1.12
KD = "/home/claude/story-shorts/assets/kokoro/"
k = Kokoro(KD + "kokoro-v1.0.int8.onnx", KD + "voices-v1.0.bin")
text = " ".join(open(script, encoding="utf-8").read().split())
phrases = re.findall(r"[^.?!,;:]+[.?!,;:]?", text)
GAP = {".": 0.34, "?": 0.38, "!": 0.34, ",": 0.14, ";": 0.18, ":": 0.18, "": 0.05}
SR = 24000
audio, words, t = [np.zeros(int(0.15 * SR), dtype=np.float32)], [], 0.15
for ph in phrases:
    ph = ph.strip()
    if not ph or not re.search(r"[A-Za-z0-9]", ph):
        continue
    p = ph[-1] if ph[-1] in ".?!,;:" else ""
    s, sr = k.create(ph, voice=voice, speed=speed, lang="en-us")
    s = s.astype(np.float32)
    env = np.abs(s) > 0.01
    idx = np.nonzero(env)[0]
    a, b = (idx[0], idx[-1] + 1) if len(idx) else (0, len(s))
    a = max(0, a - int(0.02 * sr)); b = min(len(s), b + int(0.03 * sr))
    s = s[a:b]
    ws = [w for w in ph.split() if re.search(r"[A-Za-z0-9]", w)]
    wt = np.array([len(re.sub(r"[^A-Za-z0-9]", "", w)) + 1.5 for w in ws], dtype=float)
    d = len(s) / sr
    acc = 0.0
    for w, x in zip(ws, wt):
        w0 = t + d * acc / wt.sum(); acc += x; w1 = t + d * acc / wt.sum()
        words.append({"w": w, "t": round(w0, 3), "end": round(w1, 3)})
    audio.append(s); t += d
    g = GAP[p]
    audio.append(np.zeros(int(g * sr), dtype=np.float32)); t += g
audio.append(np.zeros(int(0.35 * SR), dtype=np.float32))
y = np.concatenate(audio)
sf.write(wav, y, SR)
json.dump({"speech_end": round(words[-1]["end"], 3), "words": words}, open(out, "w", encoding="utf-8"), indent=1)
print(f"{len(words)} words, {len(y)/SR:.1f} s, speech ends {words[-1]['end']:.2f} s")
