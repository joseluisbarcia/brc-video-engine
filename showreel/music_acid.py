"""Techno de 15 s a 128 BPM sintetizado desde cero (numpy, sin muestras).

8 compases de 4/4 a 128 BPM = 15,0 s exactos. Estructura (compás = 1,875 s):
  1      intro: charles, bajo filtrado y redoble que sube -> el gancho
  2-6    drop: bombo 4/4, palmada en 2 y 4, charles a contratiempo, bajo rodante, línea ácida
  7      ruptura de 2 tiempos + subida de ruido
  8      golpe final (bombo + platillo) y cola
Escribe music.wav (48 kHz, estéreo) y beats.json con los tiempos de cada golpe para el vídeo.
"""
import json, sys, wave
import numpy as np

SR = 48000
BPM = 128
BEAT = 60 / BPM
BAR = 4 * BEAT
DUR = 8 * BAR                      # 15.0 s
N = int(DUR * SR) + SR // 2        # medio segundo de cola
rng = np.random.default_rng(128)
L = np.zeros(N); R = np.zeros(N)


def t_(d): return np.arange(int(d * SR)) / SR


def put(sig, at, pan=0.0, g=1.0):
    a = int(at * SR)
    if a >= N: return
    s = sig[:N - a] * g
    L[a:a + len(s)] += s * (1 - max(0, pan)); R[a:a + len(s)] += s * (1 + min(0, pan))


def onepole_lp(x, fc):
    """Paso bajo de un polo; fc puede ser un array (barrido)."""
    fc = np.broadcast_to(np.asarray(fc, float), x.shape)
    a = 1 - np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); z = 0.0
    for i in range(len(x)):
        z += a[i] * (x[i] - z); y[i] = z
    return y


def svf_lp(x, fc, q):
    """Filtro de estado variable (resonante) para la línea ácida."""
    fc = np.broadcast_to(np.asarray(fc, float), x.shape)
    y = np.empty_like(x); lo = bp = 0.0
    for i in range(len(x)):
        f = 2 * np.sin(np.pi * min(fc[i], SR / 6) / SR)
        hi = x[i] - lo - q * bp
        bp += f * hi; lo += f * bp
        y[i] = lo
    return y


# ---------------------------------------------------------------- instrumentos
def kick():
    q = t_(0.42)
    f = 46 + 120 * np.exp(-q * 32)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-q / 0.17)
    click = rng.standard_normal(len(q)) * np.exp(-q / 0.002) * 0.4
    return np.tanh((body + click) * 1.6) * 0.9


def clap():
    q = t_(0.3); n = rng.standard_normal(len(q))
    env = sum(np.exp(-np.maximum(q - d, 0) / 0.008) * (q >= d) for d in (0, 0.011, 0.022)) * 0.5 + np.exp(-q / 0.09) * 0.6
    bp = n - onepole_lp(n, 900)
    bp = onepole_lp(bp, 3500)
    return bp * env * 0.9


def hat(open_=False):
    q = t_(0.16 if open_ else 0.05)
    n = rng.standard_normal(len(q))
    hp = n - onepole_lp(n, 7000)
    return hp * np.exp(-q / (0.05 if open_ else 0.012)) * (0.32 if open_ else 0.26)


def bass_note(f, d, cutoff=420):
    q = t_(d)
    saw = 2 * ((q * f) % 1) - 1
    sub = np.sin(2 * np.pi * f / 2 * q)
    env = np.minimum(q / 0.004, 1) * np.exp(-q / (d * 0.6))
    return onepole_lp(saw * 0.5 + sub * 0.8, cutoff) * env * 0.55


def acid_note(f, d, acc):
    q = t_(d)
    saw = 2 * ((q * f) % 1) - 1
    cut = 300 + (1800 + 1600 * acc) * np.exp(-q / 0.07)
    y = svf_lp(saw, cut, 0.18)
    return np.tanh(y * 2.2) * np.minimum(q / 0.003, 1) * np.exp(-q / (d * 0.9)) * 0.20


def crash():
    q = t_(2.0); n = rng.standard_normal(len(q))
    hp = n - onepole_lp(n, 4000)
    return hp * np.exp(-q / 0.55) * 0.35


def riser(d):
    q = t_(d); k = q / d; n = rng.standard_normal(len(q))
    sw = onepole_lp(n, 400 + 9000 * k ** 2)
    return sw * k ** 2.2 * 0.5


def roll(d):
    """Redoble de caja que se acelera (1/8 -> 1/32)."""
    out = np.zeros(int(d * SR)); t = 0.0; k = 0
    while t < d:
        step = BEAT / (2 if t < d / 2 else 4 if t < d * 0.8 else 8)
        q = t_(0.08); n = rng.standard_normal(len(q))
        s = (n - onepole_lp(n, 1200)) * np.exp(-q / 0.03) * (0.15 + 0.5 * t / d)
        a = int(t * SR); out[a:a + len(s)] += s[:len(out) - a]
        t += step; k += 1
    return out


# ---------------------------------------------------------------- partitura
K, CL, HC, HO = kick(), clap(), hat(), hat(True)
beats = []
E1, G1, A1, D2 = 41.2, 49.0, 55.0, 73.4        # Mi menor: mi, sol, la, re
bass_line = [E1, E1, G1, E1, A1, E1, G1, D2]   # una nota por corchea, en contratiempo
acid_seq = [(164.8, 1), (164.8, 0), (329.6, 1), (164.8, 0), (196.0, 0), (164.8, 1), (246.9, 0), (293.7, 1),
            (164.8, 0), (329.6, 1), (164.8, 0), (220.0, 0), (164.8, 1), (196.0, 0), (329.6, 1), (246.9, 0)]

for bar in range(8):
    b0 = bar * BAR
    for b in range(4):
        t = b0 + b * BEAT
        drop = 1 <= bar <= 6 and not (bar == 6 and b >= 2)
        if drop or (bar == 7 and b == 0):
            put(K, t, g=1.0); beats.append(round(t, 4))
        if drop and b in (1, 3):
            put(CL, t, pan=0.1, g=0.8)
        # charles: cerrados en semicorcheas (intro y drop), abiertos en contratiempo en el drop
        if bar < 7:
            for s16 in range(4):
                g = 0.5 if s16 % 2 == 0 else 0.8
                if bar == 0 and b < 2 and s16 % 2 == 0: continue
                put(HC, t + s16 * BEAT / 4, pan=-0.25 if s16 % 2 else 0.25, g=g)
            if drop: put(HO, t + BEAT / 2, pan=0.3, g=0.9)
        # bajo rodante en contratiempo (intro filtrado)
        if bar < 7 and not (bar == 6 and b >= 2):
            for e in range(2):
                f = bass_line[(b * 2 + e) % 8]
                put(bass_note(f * (2 if e else 1), BEAT / 2 * 0.92, 260 if bar == 0 else 620), t + e * BEAT / 2 + (BEAT / 4 if e == 0 else 0), g=0.9)
    # línea ácida desde el compás 3
    if 2 <= bar <= 5:
        for s in range(16):
            f, acc = acid_seq[s]
            put(acid_note(f, BEAT / 4 * 0.9, acc + (bar - 2) * 0.3), b0 + s * BEAT / 4, pan=0.15 * ((s % 2) * 2 - 1), g=1.0)

put(roll(BAR * 0.98), 0.0, g=0.9)                          # redoble del gancho
put(riser(BAR * 0.98), 0.0, g=0.6)
put(crash(), BAR, pan=-0.2)                                 # entra el drop
put(crash(), 4 * BAR, pan=0.2, g=0.7)                       # fluido
put(riser(BAR / 2), 6 * BAR + BAR / 2, g=1.8)               # ruptura
for s16 in range(8):                                        # charles que se aceleran en la ruptura
    put(HC, 6 * BAR + BAR / 2 + s16 * BEAT / 4, g=0.4 + 0.08 * s16)


def pad(fs, d):
    q = t_(d); y = np.zeros(len(q))
    for f in fs:
        for det in (-0.12, 0.0, 0.12):
            y += 2 * ((q * f * (1 + det / 100)) % 1) - 1
    y = onepole_lp(y / (len(fs) * 3), 300 + 2200 * np.minimum(q / 0.6, 1))
    return y * np.minimum(q / 0.02, 1) * np.exp(-q / 1.1) * 0.5


put(pad((164.8, 196.0, 246.9, 329.6), 1.9), 7 * BAR, g=1.0)  # acorde de mi menor del cierre
put(bass_note(E1, 1.2, 380), 7 * BAR, g=1.0)
put(crash(), 7 * BAR, g=1.0)                                # golpe final
put(K, 7 * BAR, g=0.6)

# ---------------------------------------------------------------- mezcla
mix = np.stack([L, R], 1)
# "sidechain" suave: baja todo salvo el bombo tras cada golpe (bombeo techno)
duck = np.ones(N)
for b in beats:
    a = int(b * SR); q = t_(0.2)
    duck[a:a + len(q)] = np.minimum(duck[a:a + len(q)], 0.55 + 0.45 * (q / 0.2) ** 0.6)
mix *= duck[:, None] ** 0.5
fade = np.ones(N); fl = int(0.45 * SR); fade[-fl:] = np.linspace(1, 0, fl)
mix *= fade[:, None]
mix = np.tanh(mix * 1.15) / np.tanh(1.15)
mix /= np.max(np.abs(mix)) / 0.89
out = sys.argv[1] if len(sys.argv) > 1 else "music.wav"
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
json.dump({"bpm": BPM, "beat": BEAT, "bar": BAR, "dur": DUR, "kicks": beats}, open(out.rsplit("/", 1)[0] + "/beats.json" if "/" in out else "beats.json", "w"))
print("ok", out, f"{len(mix) / SR:.2f}s")
