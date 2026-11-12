"""Ambient oscuro, denso y lento (Boards of Canada en su lado más negro), 16 s, sintetizado desde cero (numpy).

- Dron profundo: sub en re (36,7 Hz) + quinta, con respiración lenta.
- Colchón denso: pad grave de sierras desafinadas (Rem add9 en voces bajas), filtrado por debajo de 700 Hz, con wow de cinta.
- Capa alta casi inaudible: ruido "tonal" filtrado (aire, textura).
- Campanas FM graves y escasas con eco y reverb oscura.
- Golpes de bombo AMORTIGUADOS cada 2 s (0,5 / 2,5 / … / 14,5): son los pulsos de luz y las proyecciones del vídeo.
  Cola de reverb oscura; subida invertida grave antes de cada cambio de plano (4 / 8 / 12 s).
Escribe music.wav (48 kHz estéreo) y beats.json (golpes + envolvente a 60 fps).
"""
import json, sys, wave
import numpy as np

SR = 48000
DUR = 16.0
N = int(DUR * SR)
rng = np.random.default_rng(2002)
HITS = [0.5 + 2 * k for k in range(8)]
CUTS = [4.0, 8.0, 12.0]
L = np.zeros(N); R = np.zeros(N)


def t_(d): return np.arange(int(d * SR)) / SR


def lp(x, fc):
    fc = np.broadcast_to(np.asarray(fc, float), x.shape)
    a = 1 - np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); z = 0.0
    for i in range(len(x)):
        z += a[i] * (x[i] - z); y[i] = z
    return y


def lp2(x, fc): return lp(lp(x, fc), fc)


def reverb(x, dec=3.5, tone=1600, seed=0):
    r = np.random.default_rng(seed); n = int(dec * SR)
    ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR / (dec / 5.5)); ir = lp(ir, tone); ir /= np.sqrt(np.sum(ir ** 2))
    m = len(x) + n - 1; f = 1 << (m - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, f) * np.fft.rfft(ir, f), f)[:m]


def wow(n, depth=0.005, rate=0.21):
    q = np.arange(n) / SR
    return 1 + depth * np.sin(2 * np.pi * rate * q + 0.4) + depth * 0.5 * np.sin(2 * np.pi * rate * 2.7 * q) + 0.0007 * np.sin(2 * np.pi * 5.3 * q)


def osc_bank(freqs, det, w, seed, mix_sin=0.35):
    n = len(w); y = np.zeros(n); r = np.random.default_rng(seed)
    for f in freqs:
        for dd in (-det, -det / 3, det / 3, det):
            ph = np.cumsum(f * (1 + dd / 100) * w) / SR + r.random()
            y += (2 * (ph % 1) - 1) * (1 - mix_sin) + np.sin(2 * np.pi * ph) * mix_sin
    return y / (len(freqs) * 4)


q = t_(DUR)
breath = 0.75 + 0.25 * np.sin(2 * np.pi * q / 8 - 1.2)
# dron
drone = (np.sin(2 * np.pi * 36.71 * q) + 0.45 * np.sin(2 * np.pi * 55.0 * q + 1) + 0.2 * np.sin(2 * np.pi * 73.42 * q)) * 0.28 * breath
# colchón grave denso (re, la, re, mi, fa) + segundo acorde a partir de 8 s (sib, fa, re, do)
w = wow(N)
pa = osc_bank([73.42, 110.0, 146.83, 164.81, 174.61], 0.35, w, 1)
pb = osc_bank([58.27, 87.31, 146.83, 130.81, 174.61], 0.35, w, 2)
xf = np.clip((q - 7.0) / 2.0, 0, 1)
padL = lp2(pa * (1 - xf) + pb * xf, 420 + 260 * np.sin(2 * np.pi * q / 11) ** 2)
pc = osc_bank([73.42, 110.0, 146.83, 164.81, 174.61], 0.5, w, 3); pd = osc_bank([58.27, 87.31, 146.83, 130.81, 174.61], 0.5, w, 4)
padR = lp2(pc * (1 - xf) + pd * xf, 440 + 240 * np.cos(2 * np.pi * q / 13) ** 2)
env = np.minimum(q / 2.5, 1) * np.minimum(1, (DUR - q) / 2.5)
padL = np.tanh(padL * 2.4) * env * 0.55; padR = np.tanh(padR * 2.4) * env * 0.55
# aire / textura alta
air = lp(rng.standard_normal(N), 2400) - lp(rng.standard_normal(N), 900); air *= 0.03 * env * (0.6 + 0.4 * np.sin(2 * np.pi * q / 5))
L += padL + drone + air; R += padR + drone + air[::-1]
# campanas graves con eco
bells = np.zeros(N)
for f, at in [(220.0, 1.6), (146.83, 5.3), (174.61, 9.7), (130.81, 13.2)]:
    tq = t_(3.0); ww = wow(len(tq), 0.004)
    mod = np.sin(2 * np.pi * np.cumsum(f * 2.0 * ww) / SR) * 1.3 * np.exp(-tq / 0.7)
    b = lp(np.sin(2 * np.pi * np.cumsum(f * ww) / SR + mod) * np.exp(-tq / 1.2) * np.minimum(tq / 0.02, 1), 1400) * 0.12
    a = int(at * SR); bells[a:a + len(b)] += b[:N - a]
for d, g in [(0.6, .4), (1.2, .2)]:
    sh = int(d * SR); e = np.zeros(N); e[sh:] = bells[:N - sh] * g; bells += lp(e, 1000)
bw = reverb(bells, 4.0, 1200, 7)[:N]
L += bells + bw * 0.6; R += bells + bw[::-1][::-1] * 0.6
# golpes amortiguados
kicks = np.zeros(N)
for h in HITS:
    kq = t_(1.6); f = 32 + 55 * np.exp(-kq * 11)
    k = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-kq / 0.6)
    k = lp(np.tanh(k * 1.6) + np.sin(2 * np.pi * 95 * kq) * np.exp(-kq / 0.05) * 0.3, 380) * 0.9
    a = int(h * SR); kicks[a:a + len(k)] += k[:N - a]
kw = reverb(kicks, 3.2, 500, 11)[:N]
L += kicks * 0.6 + kw * 0.4; R += kicks * 0.6 + kw * 0.4
# subidas graves antes de cada cambio de plano
for c in CUTS:
    d = 1.2; sq = t_(d); kk = sq / d
    sw = lp2(rng.standard_normal(len(sq)), 80 + 900 * kk ** 2) * kk ** 2.5 * 0.5
    a = int((c - d) * SR); L[a:a + len(sw)] += sw; R[a:a + len(sw)] += sw
# mezcla
mix = np.stack([L, R], 1)
mix[:, 0] = lp(mix[:, 0], 7000); mix[:, 1] = lp(mix[:, 1], 7000)
fi = int(0.6 * SR); mix[:fi] *= np.linspace(0, 1, fi)[:, None]
fl = int(2.0 * SR); mix[-fl:] *= np.linspace(1, 0, fl)[:, None] ** 1.4
mix /= np.max(np.abs(mix)); mix = np.tanh(mix * 2.2) / np.tanh(2.2); mix *= 0.89
out = sys.argv[1] if len(sys.argv) > 1 else "music.wav"
with wave.open(out, "wb") as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR)
    wv.writeframes((mix * 32767).astype("<i2").tobytes())
mono = mix.mean(1)
envf = [round(float(np.sqrt(np.mean(mono[int(i / 60 * SR):int((i + 1) / 60 * SR)] ** 2))), 4) for i in range(int(DUR * 60))] + [0.0]
json.dump({"dur": DUR, "hits": HITS, "cuts": CUTS, "env": envf}, open(out.rsplit("/", 1)[0] + "/beats.json" if "/" in out else "beats.json", "w"))
print("ok", out, f"{len(mix) / SR:.2f}s")
