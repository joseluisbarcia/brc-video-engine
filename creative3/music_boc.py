"""Ambient tipo Boards of Canada, 10 s, sintetizado desde cero (numpy, sin muestras).

Lento y suave: pads cálidos desafinados con "wow & flutter" de cinta (Rem9 -> Sib maj9), dron sub en re,
campanas FM sueltas con eco, siseo y crujido de cinta. Golpes de bombo muy espaciados (2,6 / 5,0 / 7,4 s)
con cola de reverb larga y una subida invertida antes de cada uno. Son los momentos de explosión del vídeo.
Escribe music.wav (48 kHz estéreo) y beats.json (golpes + envolvente por fotograma a 60 fps).
"""
import json, sys, wave
import numpy as np

SR = 48000
DUR = 10.0
N = int(DUR * SR)
rng = np.random.default_rng(1998)
L = np.zeros(N); R = np.zeros(N)
HITS = [2.6, 5.0, 7.4]


def t_(d): return np.arange(int(d * SR)) / SR


def put(sig, at, pan=0.0, g=1.0, buf=None):
    a = int(at * SR)
    if a >= N: return
    s = sig[:N - a] * g
    L[a:a + len(s)] += s * (1 - max(0, pan)); R[a:a + len(s)] += s * (1 + min(0, pan))


def lp(x, fc):
    fc = np.broadcast_to(np.asarray(fc, float), x.shape)
    a = 1 - np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); z = 0.0
    for i in range(len(x)):
        z += a[i] * (x[i] - z); y[i] = z
    return y


def lp2(x, fc): return lp(lp(x, fc), fc)


def reverb(x, dec=2.6, tone=2500, seed=0):
    """Reverb por convolución con ruido que decae (FFT)."""
    r = np.random.default_rng(seed); n = int(dec * SR)
    ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR / (dec / 5.5))
    ir = lp(ir, tone); ir /= np.sqrt(np.sum(ir ** 2))
    m = len(x) + n - 1; f = 1 << (m - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, f) * np.fft.rfft(ir, f), f)[:m]


def wow(n, depth=0.006, rate=0.33, flutter=0.0008):
    q = np.arange(n) / SR
    return 1 + depth * np.sin(2 * np.pi * rate * q + 0.7) + depth * 0.4 * np.sin(2 * np.pi * rate * 2.13 * q) + flutter * np.sin(2 * np.pi * 5.7 * q)


def pad(freqs, d, cut=900, det=0.25, seed=0):
    n = int(d * SR); q = np.arange(n) / SR; w = wow(n)
    y = np.zeros(n); r = np.random.default_rng(seed)
    for f in freqs:
        for dd in (-det, 0, det):
            ph = np.cumsum(f * (1 + dd / 100) * w) / SR + r.random()
            y += (2 * (ph % 1) - 1) * 0.6 + np.sin(2 * np.pi * ph) * 0.4   # sierra + seno: cálido
    y /= len(freqs) * 3
    c = cut * (1 + 0.35 * np.sin(2 * np.pi * 0.18 * q))
    env = np.minimum(q / 1.6, 1) * np.minimum(1, (d - q) / 1.6)
    return np.tanh(lp2(y, c) * 1.8) * env * 0.85


def bell(f, d=2.4):
    q = t_(d); w = wow(len(q), 0.004)
    mod = np.sin(2 * np.pi * np.cumsum(f * 3.5 * w) / SR) * 1.6 * np.exp(-q / 0.5)
    car = np.sin(2 * np.pi * np.cumsum(f * w) / SR + mod)
    return lp(car * np.exp(-q / 0.9) * np.minimum(q / 0.01, 1), 2400) * 0.13


def softkick():
    q = t_(1.2)
    f = 34 + 70 * np.exp(-q * 14)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-q / 0.45)
    thump = np.sin(2 * np.pi * 120 * q) * np.exp(-q / 0.04) * 0.25          # se oye en el móvil
    return np.tanh((y + thump) * 1.4) * 0.8


def swell(d):
    q = t_(d); k = q / d
    return lp2(rng.standard_normal(len(q)), 120 + 1600 * k ** 2) * k ** 2.6


# ---------------------------------------------------------------- partitura
Dm9 = [73.42, 110.0, 174.61, 220.0, 261.63, 329.63]        # re la fa la do mi
Bbmaj9 = [58.27, 116.54, 174.61, 220.0, 293.66, 261.63]     # sib sib fa la re do
p1l, p1r = pad(Dm9, 5.8, seed=1), pad(Dm9, 5.8, det=0.33, seed=2)
p2l, p2r = pad(Bbmaj9, 5.4, seed=3), pad(Bbmaj9, 5.4, det=0.33, seed=4)
L[:len(p1l)] += p1l; R[:len(p1r)] += p1r
put(p2l, 4.6, pan=0.2, g=1.0); put(p2r, 4.6, pan=-0.2, g=1.0)
q = t_(DUR); sub = np.sin(2 * np.pi * 36.71 * q) * 0.16 * np.minimum(q / 2, 1) * np.minimum(1, (DUR - q) / 1.5)
L += sub; R += sub
bells = np.zeros(N)
for f, at, pan in [(440.0, 1.2, .4), (349.2, 3.4, -.4), (659.3, 6.1, .3), (587.3, 8.3, -.3)]:
    b = bell(f); a = int(at * SR); bells[a:a + len(b)] += b[:N - a]
for k, (d, g) in enumerate([(0.42, .45), (0.84, .25), (1.26, .12)]):      # eco de cinta
    sh = int(d * SR); e = np.zeros(N); e[sh:] = bells[:N - sh] * g; bells += lp(e, 1800)
wet = reverb(bells, 3.0, 2200, 5)[:N]
L += bells * 0.8 + wet * 0.5; R += bells * 0.8 + wet[::-1][::-1] * 0.5
hiss = lp(rng.standard_normal(N), 6000) - lp(rng.standard_normal(N), 400); hiss *= 0.02
crk = (rng.random(N) < 0.00012) * rng.standard_normal(N) * 0.25; crk = lp(crk, 4000)
L += hiss + crk; R += hiss[::-1] + crk
kicks = np.zeros(N)
for h in HITS:
    sw = swell(0.9); a = int((h - 0.9) * SR); L[a:a + len(sw)] += sw * 0.35; R[a:a + len(sw)] += sw * 0.35
    k = softkick(); a = int(h * SR); kicks[a:a + len(k)] += k[:N - a]
kw = reverb(kicks, 2.4, 900, 9)[:N]
L += kicks * 0.42 + kw * 0.3; R += kicks * 0.42 + kw * 0.3

# ---------------------------------------------------------------- mezcla
mix = np.stack([L, R], 1)
mix[:, 0] = lp(mix[:, 0], 9000); mix[:, 1] = lp(mix[:, 1], 9000)
fl = int(1.2 * SR); mix[-fl:] *= np.linspace(1, 0, fl)[:, None] ** 1.5
fi = int(0.4 * SR); mix[:fi] *= np.linspace(0, 1, fi)[:, None]
mix /= np.max(np.abs(mix)); mix = np.tanh(mix * 2.4) / np.tanh(2.4); mix /= np.max(np.abs(mix)) / 0.89
out = sys.argv[1] if len(sys.argv) > 1 else "music.wav"
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
mono = mix.mean(1)
env = [round(float(np.sqrt(np.mean(mono[int(i / 60 * SR):int((i + 1) / 60 * SR)] ** 2))), 4) for i in range(int(DUR * 60))] + [0.0]
json.dump({"dur": DUR, "hits": HITS, "env": env}, open(out.rsplit("/", 1)[0] + "/beats.json" if "/" in out else "beats.json", "w"))
print("ok", out, f"{len(mix) / SR:.2f}s")
