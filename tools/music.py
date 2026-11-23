"""Musik synth bebas lisensi + SFX (zap listrik & whoosh air) di tiap pergantian scene.
python tools/music.py <name> <duration_s>  -> video/audio_<name>.wav"""
import sys, json, pathlib, numpy as np, wave
R = pathlib.Path(__file__).resolve().parents[1]
name, D = sys.argv[1], float(sys.argv[2]); SR = 44100; N = int(SR * (D + .5))
rng = np.random.default_rng(42); t = np.arange(N) / SR
BPM = {"ad": 112, "showreel": 104, "usecase": 92, "profile": 88}.get(name, 96); beat = 60 / BPM
note = lambda m: 440 * 2 ** ((m - 69) / 12)
CH = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 52, 55, 60], [55, 59, 62, 67]]   # Am F C G
out = np.zeros(N)
bar = 4 * beat
def env(n, a, d):
    e = np.ones(n); A = min(n, int(a * SR)); Dd = min(n - A, int(d * SR))
    e[:A] = np.linspace(0, 1, A) if A else 1; e[-Dd:] *= np.linspace(1, 0, Dd) if Dd else 1; return e
# pad
for k in range(int(D / bar) + 2):
    s = int(k * bar * SR); n = min(int(bar * SR * 1.1), N - s)
    if n <= 0: break
    tt = np.arange(n) / SR; ch = CH[k % 4]; sig = sum(np.sin(2 * np.pi * note(m) * tt + .3 * np.sin(2 * np.pi * .3 * tt)) for m in ch)
    sig += .5 * sum(np.sin(2 * np.pi * note(m) * 2.003 * tt) for m in ch)
    out[s:s + n] += .045 * sig * env(n, .6, .8)
    # bass
    for b in range(4):
        bs = s + int(b * beat * SR); bn = min(int(beat * .9 * SR), N - bs)
        if bn > 0: out[bs:bs + bn] += .16 * np.tanh(2 * np.sin(2 * np.pi * note(ch[0] - 12) * np.arange(bn) / SR)) * np.exp(-np.arange(bn) / SR * 4)
    # pluck arpeggio 8th
    for j in range(8):
        ps = s + int(j * beat / 2 * SR); pn = min(int(.35 * SR), N - ps)
        if pn > 0 and k > 0:
            m = ch[[0, 2, 1, 3, 2, 1, 3, 2][j]] + 12; x = np.arange(pn) / SR
            out[ps:ps + pn] += .05 * np.sign(np.sin(2 * np.pi * note(m) * x)) * np.exp(-x * 14) * .6
    # hat
    for j in range(8):
        hs = s + int((j + .5) * beat / 2 * SR); hn = min(int(.05 * SR), N - hs)
        if hn > 0 and k > 1: out[hs:hs + hn] += .02 * rng.normal(size=hn) * np.exp(-np.arange(hn) / SR * 90)
    # kick
    for b in range(4):
        ks = s + int(b * beat * SR); kn = min(int(.3 * SR), N - ks)
        if kn > 0 and k > 0: x = np.arange(kn) / SR; out[ks:ks + kn] += .35 * np.sin(2 * np.pi * (50 + 90 * np.exp(-x * 30)) * x) * np.exp(-x * 9)
# SFX di pergantian scene
marks = json.load(open(R / "video/scene_marks.json")).get(name, [])
for i, m in enumerate(marks):
    s = int(m * SR)
    if i == 0: s = int(.05 * SR)
    # zap listrik: noise bandpass berderak + sine turun
    zn = min(int(.45 * SR), N - s); x = np.arange(zn) / SR
    crack = rng.normal(size=zn) * (rng.random(zn) < .25) * np.exp(-x * 8)
    out[s:s + zn] += .22 * crack + .12 * np.sin(2 * np.pi * (1800 * np.exp(-x * 9) + 120) * x) * np.exp(-x * 7)
    # whoosh air: noise tersaring naik-turun
    wn = min(int(.9 * SR), N - max(0, s - int(.5 * SR))); ws = max(0, s - int(.5 * SR))
    w = rng.normal(size=wn); w = np.convolve(w, np.ones(30) / 30, "same"); out[ws:ws + wn] += .25 * w * np.sin(np.linspace(0, np.pi, wn)) ** 2
# master: fade, normalisasi
fade = int(1.5 * SR); out[-fade:] *= np.linspace(1, 0, fade); out[:int(.02 * SR)] *= np.linspace(0, 1, int(.02 * SR))
out = np.tanh(out * 1.4); out /= np.abs(out).max() / .89
st = np.stack([out, np.roll(out, 240) * .96], 1)
with wave.open(str(R / f"video/audio_{name}.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
print("audio", name, D)
