"""EP03 — RBI hike -> EMI. Format: thermal receipt printing. Music: phonk (cowbell, 808 glides)."""
import sys, wave, numpy as np, cv2
from scipy.signal import lfilter, butter
from fx import *

OUT = sys.argv[1]
BPM = float(sys.argv[2]) if len(sys.argv) > 2 else 130
EXT = sys.argv[3] if len(sys.argv) > 3 else None; BEAT = 60 / BPM; BAR = 4 * BEAT
PX = 2  # extra bars of slower receipt printing (readability)
NB = 16 + PX + 2; END = NB * BAR + 0.2
DROP = (9 + PX) * BAR
SR = 44100; N = int((END + 1) * SR)
L = np.zeros(N); R = np.zeros(N); rng = np.random.default_rng(21)
def t_(d): return np.arange(int(d * SR)) / SR
def put(sig, st, gl=1.0, gr=None):
    i = int(st * SR); j = min(N, i + len(sig)); gr = gl if gr is None else gr
    if i >= N: return
    L[i:j] += sig[:j - i] * gl; R[i:j] += sig[:j - i] * gr
def bp(x, lo, hi):
    b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)
def lowp(x, fc):
    b, a = butter(2, fc / (SR / 2)); return lfilter(b, a, x)

# ---- phonk instruments
def cowbell(semi, d=0.32):
    t = t_(d); k = 2 ** (semi / 12)
    s = np.sign(np.sin(2 * np.pi * 562 * k * t)) + np.sign(np.sin(2 * np.pi * 845 * k * t))
    s = bp(s, 450 * k, 2600 * k)
    env = np.exp(-t * 9) * 0.75 + np.exp(-t * 40) * 0.25
    return s * env * 0.22
def kick():
    t = t_(0.35); f = 50 + 140 * np.exp(-t * 35)
    return np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)) * 0.75
def clap():
    t = t_(0.3); n = rng.standard_normal(len(t))
    env = sum(np.exp(-np.clip(t - o, 0, None) * 60) * (t >= o) for o in (0, 0.012, 0.024)) + np.exp(-t * 14) * 0.6
    return bp(n, 900, 5000) * env * 0.33
def hat(a=0.08):
    t = t_(0.05); return bp(rng.standard_normal(len(t)), 7000, 15000) * np.exp(-t * 90) * a
def b808(note_from, note_to, d):
    t = t_(d); f0, f1 = 440 * 2 ** ((note_from - 69) / 12), 440 * 2 ** ((note_to - 69) / 12)
    glide = np.clip(t / 0.09, 0, 1); f = f0 + (f1 - f0) * glide
    s = np.sin(2 * np.pi * np.cumsum(f) / SR)
    env = np.minimum(1, t * 300) * np.clip((d - t) / 0.03, 0, 1)
    return np.tanh(3.2 * s * env) * 0.42

# riff in F# minor: semitone offsets vs base cowbell pitch, 16 steps/bar (None = rest)
RIFF = [[0, None, 0, 3, None, 0, 7, None, 5, None, 3, None, 0, None, 3, 5],
        [0, None, 0, 3, None, 0, 7, None, 8, None, 7, 5, 3, None, 2, None]]
ROOTS = [30, 30, 33, 28]  # 808 roots (F#1, F#1, A1, E1)
S16 = BEAT / 4
for b in range(NB):
    t0 = b * BAR; intro = b < 2; outro = b == NB - 1
    riff = RIFF[b % 2]
    for i, n in enumerate(riff):
        if n is None or (outro and i > 7): continue
        cb = cowbell(n)
        if intro: cb = lowp(cb, 900) * 1.6  # "radio" intro
        put(cb, t0 + i * S16, 0.8 + 0.2 * (i % 2), 1.0 - 0.2 * (i % 2))
    if intro or outro: continue
    full = b >= 9
    # half-time drums: kick on 1 (+ syncopation), clap on 3
    for k in ([0, 1.75, 2.5] if not full else [0, 0.75, 1.75, 2.5, 3.5]): put(kick(), t0 + k * BEAT)
    put(clap(), t0 + 2 * BEAT, 0.95, 1.0)
    for s in range(8): put(hat(), t0 + s * BEAT / 2, 0.7, 1.0)
    if full:  # triplet hat rolls
        for s in range(6): put(hat(0.06), t0 + 3 * BEAT + s * BEAT / 6, 1.0, 0.7)
    if b == 8:  # riser + cut before drop
        rt = t_(BAR); put(bp(rng.standard_normal(len(rt)), 2000, 9000) * (rt / BAR) ** 3 * 0.5, t0)
    if full and b < NB - 1:
        r = ROOTS[(b - 9) % 4]
        put(b808(r, r, BEAT * 1.6), t0); put(b808(r + 12, r, BEAT * 0.9), t0 + 1.75 * BEAT)
        put(b808(r, r + 3, BEAT * 1.2), t0 + 2.5 * BEAT)
# impact at drop
it = t_(1.6); put(np.tanh(2 * np.sin(2 * np.pi * np.cumsum(35 + 80 * np.exp(-it * 10)) / SR) * np.exp(-it * 2)) * 0.8, DROP)
mix = np.stack([L, R], 1); mix = np.tanh(mix * 1.4); mix /= np.abs(mix).max() / 0.9
fo = int(1.2 * SR); mix[int(END * SR) - fo:int(END * SR)] *= np.linspace(1, 0, fo)[:, None]; mix[int(END * SR):] = 0
MUSIC_OUT = 'ep03_music.wav'
if not EXT:
  with wave.open(MUSIC_OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
else:
  MUSIC_OUT = EXT

# ---------------- video ----------------
WHITE = (240, 240, 236); INK = (25, 25, 25); PAPER = (228, 230, 230)
RX = [  # receipt lines (label, value) or special
    ('#', 'RUPEE X-RAY  ·  EMI BILL'), ('-', ''), ('DATE', '04-DEC-2026'),
    ('REPO RATE (PEHLE)', '5.50%'), ('REPO RATE (AB)', '6.00%'), ('KYUN?', 'MEHNGAI > 6%'), ('-', ''),
    ('LOAN', '₹30,00,000'), ('TENURE', '20 SAAL'), ('BANK RATE', '8.5% → 9.0%'), ('-', ''),
    ('EMI PEHLE', '₹26,035'), ('EMI AB', '₹26,992'), ('EXTRA / MAHINA', '+₹957'), ('=', ''),
    ('TOTAL EXTRA BYAAJ', ''),
]
LH = 70; COLS = 27; PX0 = (W - 880) // 2; PX1 = PX0 + 880; SLOT = 300
print_t0 = 2 * BAR; step = (DROP - print_t0 - 0.3) / len(RX)
times = [print_t0 + i * step for i in range(len(RX))]
def rline(lbl, val):
    if lbl == '-': return '-' * COLS
    if lbl == '=': return '=' * COLS
    if lbl == '#': return val.center(COLS)
    return lbl + ' ' * max(1, COLS - len(lbl) - len(val)) + val

G = grains(6, 8)
from PIL import Image as _I, ImageDraw as _D
_im = _I.new('L', (760, 230), 0); _d = _D.Draw(_im)
_d.rounded_rectangle((8, 8, 752, 222), 18, outline=255, width=10)
_f = font(MONT, 128, 'Black'); _txt = '₹' + inr(229700); _w = _f.getlength(_txt)
_d.text(((760 - _w) / 2, 34), _txt, font=_f, fill=255)
_n = (np.random.default_rng(1).random((230, 760)) > 0.12).astype(np.float32)  # ink texture
STAMP = (np.asarray(_im).astype(np.float32) * _n).astype(np.uint8)
yy = np.arange(H, dtype=np.float32)[:, None]
base = np.zeros((H, W, 3), np.float32) + 10
def big(fr, text, y, size, a=1.0, sc=1.0, color=WHITE, var='Black'):
    m = mask(text, MONT, size, var); blit(fr, m, W / 2, y, fit(m) * sc, a, color)

enc = encoder(OUT, MUSIC_OUT)
shake = 0.0
for fi in range(int(END * FPS)):
    t = fi / FPS; fr = base.copy()
    # hook (radio intro)
    if t < 2 * BAR:
        p = ease_back(t / 0.3)
        big(fr, 'Tumhari EMI ka', H / 2 - 90, 120, min(1, t * 5), p)
        if t > BAR: big(fr, 'naya bill aa gaya.', H / 2 + 70, 110, min(1, (t - BAR) * 5), ease_back((t - BAR) / 0.3), var='Bold')
    # receipt printing phase
    if 2 * BAR <= t < (12.8 + PX) * BAR:
        n = sum(1 for x in times if x <= t)
        cur = max([x for x in times if x <= t], default=print_t0)
        feed_anim = ease_out((t - cur) / 0.18)
        exit_k = ease_out((t - (12 + PX) * BAR) / (BAR * 0.8)) if t > (12 + PX) * BAR else 0
        feed = (n - 1 + feed_anim) * LH + 150 if n else 60 * ease_out((t - print_t0) / 0.3)
        extra = 3.2 * LH * ease_out((t - DROP) / 0.25) if t >= DROP else 0
        feed += extra
        top_y = SLOT + feed - extra - (n * LH + 130) - exit_k * 1900
        bot_y = SLOT + feed - exit_k * 1900
        y0, y1 = int(max(SLOT, top_y)), int(min(H, bot_y))
        if y1 > y0:
            fr[y0:y1, PX0:PX1] = PAPER
            # torn zigzag bottom edge
            for x in range(PX0, PX1, 24):
                pts = np.array([[x, y1], [x + 12, y1 + 14], [x + 24, y1]], np.int32)
                cv2.fillConvexPoly(fr, pts, PAPER)
            for i in range(n):
                lbl, val = RX[i]; s = rline(lbl, val)
                ly = SLOT + feed - extra - (n - i) * LH - 40 - exit_k * 1900
                if ly < SLOT + 20 or ly > H: continue
                reveal = 1.0 if i < n - 1 else ease_out((t - times[i]) / 0.15)
                s = s[:max(1, int(len(s) * reveal))]
                sz = 46
                blit(fr, mask(s, MONO, sz), PX0 + 44, ly, 1, 1, INK, anchor='l')
            # stamp after drop
            if t >= DROP:
                lt = t - DROP; p = ease_out(lt / 0.12)
                sc = 2.2 - 1.2 * p
                sy = SLOT + feed - 2.2 * LH - exit_k * 1900
                blit(fr, STAMP, W / 2, sy, sc, min(1, lt * 8) * 0.93, RED, angle=-6)
                if lt > 0.5:
                    fn = mask('*agar bank poora hike pass kare', MONO_R, 30)
                    blit(fr, fn, W / 2, sy + 1.95 * LH, 1, min(1, (lt - 0.5) * 4), (90, 90, 90))
        # printer slot on top
        cv2.rectangle(fr, (PX0 - 60, SLOT - 70), (PX1 + 60, SLOT), (38, 38, 38), -1)
        cv2.rectangle(fr, (PX0 - 10, SLOT - 12), (PX1 + 10, SLOT), (5, 5, 5), -1)
        blit(fr, mask('RUPEE X-RAY  THERMAL', MONO, 26, track=4), W / 2, SLOT - 42, 1, 0.6, (160, 160, 160))
    # after receipt: big punch lines
    segs = [((12.8 + PX) * BAR, (15.5 + PX) * BAR, ['Floating rate loan?', 'Bank ka SMS', 'check karo.']),
            ((15.5 + PX) * BAR, NB * BAR - 0.9, ['Ye Reel bhejo', 'EMI wale dost ko ↓'])]
    for st, en, lines in segs:
        if st <= t < en:
            lt = t - st
            for i, ln in enumerate(lines):
                d = i * BEAT
                if lt > d:
                    big(fr, ln, H / 2 - 120 + i * 150, 130 if i else 100, min(1, (lt - d) * 6), ease_back((lt - d) / 0.25), var='Black' if i else 'Bold')
    if t >= NB * BAR - 0.9:
        lt = t - (NB * BAR - 0.9)
        big(fr, 'RUPEE X-RAY', H / 2 - 30, 112, min(1, lt * 4))
        fr_m = mask('paise ka sach, bina filter', MONT, 52, 'Medium'); blit(fr, fr_m, W / 2, H / 2 + 70, 1, min(1, lt * 3), (150, 150, 150))
    # beat pulse + drop flash/shake
    bp_ = (t % BEAT) / BEAT
    if 2 * BAR <= t < DROP: fr *= 1 + 0.05 * np.exp(-bp_ * 6)
    if 0 <= t - DROP < 0.15: fr += 190 * (1 - (t - DROP) / 0.15)
    if 0 <= t - DROP < 0.7:
        k = (1 - (t - DROP) / 0.7) ** 2 * 28
        fr = cv2.warpAffine(fr, np.float32([[1, 0, rng.uniform(-k, k)], [0, 1, rng.uniform(-k, k)]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    fr += G[fi % 6]
    np.clip(fr, 0, 255, out=fr)
    enc.stdin.write(fr.astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print('done')
