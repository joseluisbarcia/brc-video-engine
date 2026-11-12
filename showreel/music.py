"""Dark techno minimal de 15 s a 128 BPM, sintetizado desde cero (numpy, sin muestras).

Pocos elementos y casi sin agudos: lo que manda es el bombo con cola de sub ("rumble") y el bajo.
8 compases de 4/4 = 15,0 s (compás = 1,875 s):
  1      intro: rumble filtrado, golpe de bombo ahogado y subida de ruido oscuro
  2-6    bombo 4/4 + rumble, bajo sub en contratiempo, charles muy oscuro a contratiempo,
         rimshot seco en el 4, dron grave que se abre poco a poco (compás 4-6)
  7      ruptura de 2 tiempos: solo dron + subida grave
  8      golpe final: bombo + sub largo + dron que se apaga
Escribe music.wav (48 kHz, estéreo) y beats.json con los tiempos de cada bombo.
"""
import json, sys, wave
import numpy as np

SR = 48000
BPM = 128
BEAT = 60 / BPM
BAR = 4 * BEAT
DUR = 8 * BAR
N = int(DUR * SR) + SR // 2
rng = np.random.default_rng(66)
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


# ---------------------------------------------------------------- instrumentos
def kick():
    """Bombo grueso: caída 140 -> 42 Hz, cuerpo largo, clic suave (sin agudos)."""
    q = t_(0.55)
    f = 42 + 98 * np.exp(-q * 22)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-q / 0.24)
    click = lp(rng.standard_normal(len(q)), 2500) * np.exp(-q / 0.004) * 0.5
    knock = np.sin(2 * np.pi * 180 * q) * np.exp(-q / 0.03) * 0.35   # 'golpe' a 180 Hz (móvil)
    return np.tanh((body * 1.25 + click + knock) * 2.2) * 0.95


def rumble(d=BEAT):
    """Cola de sub del bombo (el 'rumble' del techno oscuro): ruido y bombo filtrados por debajo de 110 Hz."""
    q = t_(d)
    src = kick()[:len(q)] if len(q) <= len(kick()) else np.pad(kick(), (0, len(q) - len(kick())))
    n = rng.standard_normal(len(q)) * 0.6
    y = lp2(np.tanh(src * 3) * 0.6 + n * np.exp(-q / 0.25), 110)
    env = np.minimum(q / 0.05, 1) * np.exp(-q / (d * 0.55))
    return np.tanh(y * env * 4) * 0.45


def sub(f, d):
    q = t_(d)
    y = np.sin(2 * np.pi * f * q) + 0.25 * np.sin(4 * np.pi * f * q)
    env = np.minimum(q / 0.006, 1) * np.exp(-q / (d * 0.5))
    saw = lp2(2 * ((q * f * 2) % 1) - 1, 380)            # armónicos para que se oiga en el móvil
    return (np.tanh(y * 2.6) * 0.8 + saw * 0.35) * env * 0.55


def hat_dark():
    q = t_(0.06); n = rng.standard_normal(len(q))
    y = lp(n - lp(n, 3000), 7000)                  # banda 3-7 kHz: sin brillo agresivo
    return y * np.exp(-q / 0.016) * 0.22


def rim():
    q = t_(0.09); n = rng.standard_normal(len(q))
    tone = np.sin(2 * np.pi * 420 * q) * np.exp(-q / 0.02)
    return lp(n * np.exp(-q / 0.01) * 0.5 + tone, 3500) * 0.22


def drone(d, open_from, open_to):
    """Dos dientes de sierra desafinados en Mi grave con un filtro que se abre poco."""
    q = t_(d); y = np.zeros(len(q))
    for f in (82.4, 82.4 * 1.004, 123.5 * 0.998):
        y += 2 * ((q * f) % 1) - 1
    cut = open_from + (open_to - open_from) * (q / d)
    return lp2(y / 3, cut) * np.minimum(q / 0.4, 1) * 0.42


def swell(d):
    q = t_(d); k = q / d
    y = lp2(rng.standard_normal(len(q)), 120 + 1400 * k ** 2)
    return y * k ** 2 * 0.9


def boom():
    q = t_(1.8)
    f = 38 + 60 * np.exp(-q * 9)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-q / 0.7)
    return np.tanh(y * 1.6) * 0.8


# ---------------------------------------------------------------- partitura
K, HH, RM = kick(), hat_dark(), rim()
RB = rumble()
beats = []
E1, G1 = 41.2, 49.0
bass = [E1, E1, E1, G1, E1, E1, E1, 36.7]          # mi, mi, mi, sol / mi, mi, mi, re

for bar in range(8):
    b0 = bar * BAR
    for b in range(4):
        t = b0 + b * BEAT
        main = 1 <= bar <= 6 and not (bar == 6 and b >= 2)
        if main or (bar == 7 and b == 0):
            put(K, t); put(RB, t + 0.03, g=0.9); beats.append(round(t, 4))
        if bar == 0 and b in (0, 2):                              # intro: golpes ahogados
            put(lp(K, 400), t, g=0.7); put(RB, t + 0.03, g=0.6)
        if main:
            put(sub(bass[(bar * 4 + b) % 8], BEAT * 0.45), t + BEAT / 2, g=1.0)
            put(HH, t + BEAT / 2, pan=0.2, g=0.9 if bar >= 3 else 0.6)
            if b == 3: put(RM, t + BEAT * 0.75, pan=-0.15)
        if bar == 0 and b >= 2:
            put(HH, t + BEAT / 2, g=0.5)

put(swell(BAR * 0.98), 0.0, g=0.55)                                # subida del gancho
put(drone(5 * BAR, 180, 900), 2 * BAR, g=0.9)                       # dron que se abre (compases 3-7)
put(swell(BAR / 2), 6 * BAR + BAR / 2, g=0.8)                       # ruptura
put(boom(), 7 * BAR, g=1.0)                                         # golpe final
put(drone(1.9, 600, 140), 7 * BAR, g=0.8)

# ---------------------------------------------------------------- mezcla
mix = np.stack([L, R], 1)
duck = np.ones(N)
for b in beats:                                                     # bombeo sidechain
    a = int(b * SR); q = t_(0.26)
    duck[a:a + len(q)] = np.minimum(duck[a:a + len(q)], 0.45 + 0.55 * (q / 0.26) ** 0.7)
mix *= duck[:, None] ** 0.35
mix[:, 0] = lp(mix[:, 0], 11000); mix[:, 1] = lp(mix[:, 1], 11000)  # techo de agudos
fade = np.ones(N); fl = int(0.45 * SR); fade[-fl:] = np.linspace(1, 0, fl)
mix *= fade[:, None]
mix = np.tanh(mix * 1.3) / np.tanh(1.3)
mix /= np.max(np.abs(mix)) / 0.89
out = sys.argv[1] if len(sys.argv) > 1 else "music.wav"
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
json.dump({"bpm": BPM, "beat": BEAT, "bar": BAR, "dur": DUR, "kicks": beats},
          open(out.rsplit("/", 1)[0] + "/beats.json" if "/" in out else "beats.json", "w"))
print("ok", out, f"{len(mix) / SR:.2f}s")
