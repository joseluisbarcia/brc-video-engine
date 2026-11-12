"""Techno minimal ambiental (Óscar Mulero × Boards of Canada) de 7,0 s, sintetizado desde cero (numpy, sin muestras).

137,14 BPM -> 4 compases = 7,000 s exactos (compás 1,75 s).
  Mulero: bombo profundo con rumble, charles oscuro a contratiempo, hipnótico y casi sin agudos.
  BoC:   pad Rem9 de sierras desafinadas con "wow & flutter" de cinta, campanas FM con eco, siseo de cinta.
  1      pad + siseo + bombos ahogados (intro)
  2      entra el bombo con rumble y los charles; campanas
  3      golpe (impacto + subida invertida) y apertura del filtro del pad
  4      todo sigue; el último tiempo se queda solo el pad que se apaga
Escribe music.wav (48 kHz estéreo) y beats.json (bombos y golpes) para el vídeo.
"""
import json, sys, wave
import numpy as np

SR = 48000
BAR = 1.75
BEAT = BAR / 4
DUR = 4 * BAR
N = int(DUR * SR)
rng = np.random.default_rng(1993)
L = np.zeros(N); R = np.zeros(N)


def t_(d): return np.arange(int(d * SR)) / SR


def put(sig, at, pan=0.0, g=1.0):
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


# ---------------------------------------------------------------- Mulero
def kick(muffle=None):
    q = t_(0.6)
    f = 40 + 92 * np.exp(-q * 20)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-q / 0.26)
    knock = np.sin(2 * np.pi * 170 * q) * np.exp(-q / 0.025) * 0.3
    click = lp(rng.standard_normal(len(q)), 2200) * np.exp(-q / 0.003) * 0.35
    y = np.tanh((body * 1.2 + knock + click) * 2.0) * 0.9
    return lp(y, muffle) if muffle else y


def rumble(d=BEAT * 1.6):
    q = t_(d); n = rng.standard_normal(len(q))
    k = np.pad(kick(), (0, max(0, len(q) - len(kick()))))[:len(q)]
    y = lp2(np.tanh(k * 3) * 0.5 + n * np.exp(-q / 0.3) * 0.5, 95)
    return np.tanh(y * np.minimum(q / 0.06, 1) * np.exp(-q / (d * 0.5)) * 4.5) * 0.42


def hat():
    q = t_(0.07); n = rng.standard_normal(len(q))
    return lp(n - lp(n, 3500), 7000) * np.exp(-q / 0.018) * 0.16


# ---------------------------------------------------------------- Boards of Canada
def wow(n, depth=0.0035, rate=0.42, flutter=0.0006):
    q = np.arange(n) / SR
    return 1 + depth * np.sin(2 * np.pi * rate * q + 1.3) + flutter * np.sin(2 * np.pi * 6.1 * q)


def pad(freqs, d, cut0, cut1, det):
    n = int(d * SR); q = np.arange(n) / SR; w = wow(n)
    y = np.zeros(n)
    for f in freqs:
        for dd in (-det, 0, det):
            ph = np.cumsum(f * (1 + dd / 100) * w) / SR
            y += 2 * (ph % 1) - 1
    y /= len(freqs) * 3
    cut = cut0 + (cut1 - cut0) * np.clip(q / d, 0, 1) ** 1.5
    env = np.minimum(q / 1.1, 1) * np.minimum(1, (d - q) / 0.9)
    return np.tanh(lp2(y, cut) * 2.2) * env * 0.5


def bell(f, d=1.4):
    q = t_(d); w = wow(len(q), 0.002, 0.42, 0.0004)
    mod = np.sin(2 * np.pi * np.cumsum(f * 2.0 * w) / SR) * 2.2 * np.exp(-q / 0.35)
    car = np.sin(2 * np.pi * np.cumsum(f * w) / SR + mod)
    return lp(car * np.exp(-q / 0.55) * np.minimum(q / 0.004, 1), 3200) * 0.16


def echo(x, delay, fb, n):
    y = x.copy(); dl = int(delay * SR)
    for k in range(1, n + 1):
        y[k * dl:] += x[:len(x) - k * dl] * (fb ** k) if k * dl < len(x) else 0
    return lp(y, 2600)


def hiss():
    n = rng.standard_normal(N)
    return lp(lp(n, 5500) - lp(n, 300), 9000) * 0.035


def swell(d):
    q = t_(d); k = q / d
    return lp2(rng.standard_normal(len(q)), 150 + 2200 * k ** 2) * k ** 2.4 * 0.9


def impact():
    q = t_(1.6)
    f = 36 + 70 * np.exp(-q * 8)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-q / 0.6)
    air = lp(rng.standard_normal(len(q)), 1800) * np.exp(-q / 0.4) * 0.35
    return np.tanh((y + air) * 1.5) * 0.75


# ---------------------------------------------------------------- partitura
kicks, hits = [], []
K, KM, RB, HH = kick(), kick(260), rumble(), hat()
for bar in range(4):
    for b in range(4):
        t = bar * BAR + b * BEAT
        if bar == 0:
            if b in (0, 2): put(KM, t, g=0.6); put(RB, t + 0.03, g=0.45); kicks.append(round(t, 4))
            continue
        if bar == 3 and b == 3: continue                     # el último tiempo respira
        put(K, t); put(RB, t + 0.03, g=0.85); kicks.append(round(t, 4))
        put(HH, t + BEAT / 2, pan=0.25, g=0.9)
        if b == 1: put(HH * 0.6, t + BEAT * 0.75, pan=-0.3)

# pad Rem9 (re, fa, la, do, mi) con el filtro que se abre en el golpe del compás 3
D = [73.42, 146.83, 174.61, 220.0, 261.63, 329.63]
pl = pad(D, DUR, 380, 1500, 0.22); pr = pad(D, DUR, 380, 1500, 0.31)
L[:len(pl)] += pl * 0.85; R[:len(pr)] += pr * 0.85
# campanas BoC con eco (re5, la4, fa5, mi5)
for k, (f, at) in enumerate([(587.3, BAR), (440.0, BAR + 2 * BEAT), (698.5, 2 * BAR), (659.3, 2 * BAR + 2 * BEAT),
                             (587.3, 3 * BAR), (440.0, 3 * BAR + 2 * BEAT)]):
    put(echo(bell(f), BEAT * 0.75, 0.45, 3), at, pan=-0.35 if k % 2 else 0.35, g=0.9)
h = hiss(); L += h; R += h[::-1]
put(swell(BAR * 0.9), BAR * 1.1, g=0.5)
put(impact(), 2 * BAR, g=0.9); hits.append(round(2 * BAR, 4))
hits.append(round(BAR, 4))

# ---------------------------------------------------------------- mezcla
mix = np.stack([L, R], 1)
duck = np.ones(N)
for b in kicks:
    a = int(b * SR); q = t_(0.28)
    duck[a:a + len(q)] = np.minimum(duck[a:a + len(q)], 0.5 + 0.5 * (q / 0.28) ** 0.7)
mix *= duck[:, None] ** 0.4
mix[:, 0] = lp(mix[:, 0], 10000); mix[:, 1] = lp(mix[:, 1], 10000)
fl = int(0.5 * SR); mix[-fl:] *= np.linspace(1, 0, fl)[:, None]; mix[:int(0.01 * SR)] *= np.linspace(0, 1, int(0.01 * SR))[:, None]
mix = np.tanh(mix * 1.2) / np.tanh(1.2)
mix /= np.max(np.abs(mix)) / 0.89
out = sys.argv[1] if len(sys.argv) > 1 else "music.wav"
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
# envolvente por fotograma (60 fps) para que la luz respire con TODO el audio, no solo con el bombo
mono = mix.mean(1); env = [round(float(np.sqrt(np.mean(mono[int(i / 60 * SR):int((i + 1) / 60 * SR)] ** 2))), 4) for i in range(int(DUR * 60))] + [0.0]
json.dump({"bar": BAR, "beat": BEAT, "dur": DUR, "kicks": kicks, "hits": sorted(hits), "env": env},
          open(out.rsplit("/", 1)[0] + "/beats.json" if "/" in out else "beats.json", "w"))
print("ok", out, f"{len(mix) / SR:.2f}s")
