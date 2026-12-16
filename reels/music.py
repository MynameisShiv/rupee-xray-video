"""Original dark-minimal trap beat, 100 BPM, 11 bars (26.4s). Drop at bar 6.
Writes music.wav (44.1kHz stereo)."""
import numpy as np, wave, sys

SR = 44100
BPM = 100
BEAT = 60 / BPM
BAR = BEAT * 4
NBARS = int(sys.argv[2]) if len(sys.argv) > 2 else 11
DROP = int(sys.argv[3]) if len(sys.argv) > 3 else 6
VAR = int(sys.argv[4]) if len(sys.argv) > 4 else 0
DUR = NBARS * BAR + 1.5
N = int(DUR * SR)
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)

def t_(d): return np.arange(int(d * SR)) / SR
def put(sig, start, gl=1.0, gr=None):
    i = int(start * SR); gr = gl if gr is None else gr
    j = min(N, i + len(sig)); s = sig[:j - i]
    L[i:j] += s * gl; R[i:j] += s * gr

def lp(x, a):  # one-pole lowpass
    y = np.empty_like(x); acc = 0.0
    for k in range(len(x)):
        acc += a * (x[k] - acc); y[k] = acc
    return y

def hp_noise(d, rough=0.6):
    n = rng.standard_normal(int(d * SR))
    return n - rough * np.concatenate([[0], n[:-1]])

def midi(m): return 440 * 2 ** ((m - 69) / 12)

# ---- instruments
def kick():
    t = t_(0.45); f = 48 + 110 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.tanh(1.6 * np.sin(ph) * np.exp(-t * 7)) * 0.9

def snare():
    t = t_(0.28)
    tone = np.sin(2 * np.pi * 185 * t) * np.exp(-t * 30) * 0.5
    nz = hp_noise(0.28, 0.85) * np.exp(-t * 16) * 0.35
    return tone + nz

def hat(dec=55, amp=0.12):
    t = t_(0.08); return hp_noise(0.08, 0.97) * np.exp(-t * dec) * amp

def bass808(note, d):
    t = t_(d); f = midi(note)
    ph = 2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * f * t)
    env = np.minimum(1, t * 200) * np.exp(-t * 0.9)
    return np.tanh(2.2 * np.sin(ph) * env) * 0.42

def pad(notes, d):
    t = t_(d); s = np.zeros_like(t)
    for m in notes:
        for det in (-0.12, 0.0, 0.11):
            f = midi(m + det)
            s += 2 * ((f * t) % 1) - 1
    s = lp(s / (len(notes) * 3), 0.025)
    env = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.5)
    return s * env * 0.32

def bell(note, d=1.2):
    t = t_(d); f = midi(note)
    s = np.sin(2 * np.pi * f * t + 1.8 * np.sin(2 * np.pi * f * 3.5 * t) * np.exp(-t * 6))
    return s * np.exp(-t * 3.2) * 0.14

def riser(d):
    t = t_(d); n = hp_noise(d, 0.9)
    env = (t / d) ** 2.2
    sweep = np.sin(2 * np.pi * np.cumsum(200 + 1800 * (t / d) ** 2) / SR) * 0.15
    return (n * 0.25 + sweep) * env

def impact():
    t = t_(2.5); f = 38 + 60 * np.exp(-t * 9)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6)
    nz = hp_noise(2.5, 0.3) * np.exp(-t * 5) * 0.25
    return np.tanh(1.8 * (boom + nz)) * 0.8

# ---- arrangement: A minor-ish dark progression (Am - F - Dm - E)
PROGS = [[(57, [57, 60, 64]), (53, [53, 57, 60]), (50, [50, 53, 57]), (52, [52, 56, 59])],
         [(52, [52, 55, 59]), (48, [48, 52, 55]), (55, [55, 59, 62]), (50, [50, 54, 57])],
         [(50, [50, 53, 57]), (46, [46, 50, 53]), (48, [48, 52, 55]), (45, [45, 49, 52])]]
prog = PROGS[VAR % 3]
K, S, H = kick(), snare(), hat()
for b in range(NBARS):
    t0 = b * BAR
    root, chord = prog[b % 4]
    outro = b == NBARS - 1
    # pad everywhere (softer intro), cut during riser bar
    if b != DROP - 1:
        put(pad([c + 12 for c in chord], BAR + 0.3), t0, 0.9 if b >= 2 else 0.6, 0.8 if b >= 2 else 0.55)
    # hats from bar 0, rolls later
    if b != DROP - 1:
        for s in range(8):
            put(H, t0 + s * BEAT / 2, 0.7, 1.0)
        if b >= DROP and not outro:
            for s in range(6):
                put(hat(70, 0.08), t0 + 3 * BEAT + s * BEAT / 6, 1.0, 0.7)
    # drums from bar 2
    if 2 <= b <= NBARS - 2 and b != DROP - 1:
        heavy = b >= DROP
        kicks = [0, 1.5, 2.5] if not heavy else [0, 0.75, 1.5, 2.5, 3.25]
        for k in kicks: put(K, t0 + k * BEAT)
        put(S, t0 + 2 * BEAT, 0.9, 1.0)
        if heavy: put(S * 0.5, t0 + 3.75 * BEAT)
    # 808 from bar 6 (drop)
    if DROP <= b <= NBARS - 2:
        put(bass808(root - 24, BEAT * 1.5), t0)
        put(bass808(root - 24, BEAT * 1.0), t0 + 1.5 * BEAT)
        put(bass808(root - 22 if b % 2 else root - 24, BEAT * 1.4), t0 + 2.5 * BEAT)
    # bell motif
    if b in (0, 1, 3, 4, DROP + 1, DROP + 2, NBARS - 1):
        for i, n in enumerate([chord[2] + 24, chord[1] + 24, chord[0] + 24, chord[1] + 24][: 4 if not outro else 2]):
            put(bell(n), t0 + i * BEAT * 0.75 + (BEAT if b % 2 else 0), 1.0 - 0.3 * (i % 2), 0.7 + 0.3 * (i % 2))

put(riser(BAR), (DROP - 1) * BAR)
put(impact(), DROP * BAR)
put(impact() * 0.5, (NBARS - 1) * BAR)

mix = np.stack([L, R], 1)
# glue: soft clip + fade out
mix = np.tanh(mix * 1.1) * 0.9
fo = int(1.8 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix /= np.abs(mix).max() / 0.92
pcm = (mix * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', DUR)
