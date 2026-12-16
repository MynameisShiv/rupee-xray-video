"""EP02 — Karur AI workers. Format: bodycam / CCTV footage. Music: dark cinematic drone + heartbeat."""
import sys, wave, numpy as np, cv2
from fx import *

OUT = sys.argv[1]
END = 30.0
DROP = 17.0
# (start, end, kind, lines)  kind: type=typewriter subtitle, slam=big hit, stamp=drop
SEG = [
    (0.3, 3.0, 'type', ['KARUR, TAMIL NADU', 'Factory workers ke', 'sar pe camera.']),
    (3.0, 5.0, 'slam', ['KYUN?']),
    (5.0, 8.0, 'type', ['Har haath ki movement', 'record ho rahi hai.']),
    (8.0, 11.0, 'type', ['Roz ka normal kaam.', 'Ab ye AI ka data hai.']),
    (11.0, 14.0, 'type', ['Footage jaata hai', 'US clients ke', 'AI datasets mein.']),
    (14.0, 17.0, 'type', ['Taaki machines', 'insaano jaisa kaam', 'seekh sakein.']),
    (17.0, 20.5, 'stamp', ['+₹300', 'PER GHANTA EXTRA', 'sirf headset pehenne ke liye']),
    (20.5, 23.5, 'type', ['Aaj woh', 'AI ko sikha rahe hain.']),
    (23.5, 26.8, 'type', ['Sawaal ye hai:', 'kal ye kaam', 'kiska hoga?']),
    (26.8, 30.0, 'end', ['FOOTAGE ENDS', 'RUPEE X-RAY', 'follow karo · comment karo']),
]
# reading pass: every typed segment lasts long enough to read after typing finishes
_n, _t = [], SEG[0][0]
for _st, _en, _k, _ls in SEG:
    _d = _en - _st
    if _k == 'type': _d = max(_d, sum(len(l) for l in _ls) / 26 + 0.5 + 0.2 * sum(len(l.split()) for l in _ls))
    elif _k == 'stamp': _d = max(_d, 4.4)
    _n.append((round(_t, 2), round(_t + _d, 2), _k, _ls)); _t += _d
SEG = _n; END = SEG[-1][1]; DROP = [x for x in SEG if x[2] == 'stamp'][0][0]
CUTS = [s[0] for s in SEG[1:]]

# ---------------- music ----------------
SR = 44100; N = int((END + 0.5) * SR)
L = np.zeros(N); R = np.zeros(N); rng = np.random.default_rng(11)
def t_(d): return np.arange(int(d * SR)) / SR
def put(sig, st, gl=1.0, gr=None):
    i = int(st * SR); j = min(N, i + len(sig)); gr = gl if gr is None else gr
    L[i:j] += sig[:j - i] * gl; R[i:j] += sig[:j - i] * gr
def lp(x, a):
    from scipy.signal import lfilter
    return lfilter([a], [1, a - 1], x)
T = np.arange(N) / SR
# drone: low A + E, slow filter breathing, swells toward drop
dr = sum(np.sin(2 * np.pi * f * T + 0.3 * np.sin(2 * np.pi * 0.07 * T)) for f in (55, 55.2, 82.4, 110.1))
saw = sum(2 * ((f * T) % 1) - 1 for f in (110, 110.4, 164.8))
lfo = 0.5 + 0.5 * np.sin(2 * np.pi * 0.11 * T)
saw = lp(saw, 0.008) * (1 - lfo) + lp(saw, 0.02) * lfo
swell = np.clip(T / DROP, 0, 1) ** 2
env = np.where(T < DROP, 0.25 + 0.5 * swell, 0.55) * np.clip((END - T) / 2.5, 0, 1)
L += (dr * 0.16 + saw * 0.5) * env; R += (dr * 0.16 + saw * 0.47) * env
# heartbeat: speeds up toward the drop, stops after
def thump(a=0.9):
    t = t_(0.25); f = 45 + 50 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * a
t = 5.0
while t < DROP - 0.2:
    gap = 1.05 - 0.45 * (t - 5) / (DROP - 5)
    put(thump(), t); put(thump(0.6), t + 0.22); t += gap
t = DROP + 0.9
while t < SEG[-1][0] - 0.3:
    put(thump(0.7), t); put(thump(0.45), t + 0.2); t += 0.85
# clock ticks
for k in np.arange(0.3, DROP, 0.5):
    tk = t_(0.02); put(rng.standard_normal(len(tk)) * np.exp(-tk * 400) * 0.09, k, 0.6, 1.0)
# glitch stutter on each cut
for c in CUTS:
    if abs(c - DROP) < 0.01: continue
    g = t_(0.18); sq = np.sign(np.sin(2 * np.pi * rng.uniform(300, 900) * g)) * (np.sin(2 * np.pi * 40 * g) > 0)
    put(sq * np.exp(-g * 12) * 0.12, c - 0.05)
# reverse riser into drop + sub boom + high tension tone after
rd = 2.5; rr = t_(rd); n = rng.standard_normal(len(rr)); n = lp(n, 0.08) * (1 - rr / rd) + lp(n, 0.5) * (rr / rd)
put(n * (rr / rd) ** 3 * 0.5, DROP - rd)
bt = t_(3.0); boom = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(32 + 70 * np.exp(-bt * 8)) / SR) * np.exp(-bt * 1.3))
put(boom * 0.95, DROP)
hi = t_(9.0); put(np.sin(2 * np.pi * 880 * hi + 0.002 * np.sin(2 * np.pi * 5 * hi)) * 0.025 * np.minimum(1, hi / 2) * np.clip((9 - hi) / 2, 0, 1), DROP + 0.5)
# tape-stop at end card
ts = t_(1.2); f = 220 * (1 - ts / 1.2) ** 2 + 20
put(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.08 * (1 - ts / 1.2), SEG[-1][0])
mix = np.stack([L, R], 1); mix = np.tanh(mix * 1.2); mix /= np.abs(mix).max() / 0.9
with wave.open('ep02_music.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())

# ---------------- video ----------------
rng = np.random.default_rng(5)
# "footage": large fog/shape texture panned with handheld motion
big = rng.standard_normal((300, 170)).astype(np.float32)
big = cv2.GaussianBlur(big, (0, 0), 6); big = cv2.resize(big, (1500, 2600), interpolation=cv2.INTER_CUBIC)
big = cv2.normalize(big, None, 8, 70, cv2.NORM_MINMAX)
stripes = np.zeros((H, W), np.float32); stripes[::4] = 7
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vg = np.clip(1.15 - 0.9 * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 2.4, 0.15, 1)
vg3 = cv2.merge([vg] * 3)
G = grains(6, 14)
WHITE = (235, 235, 230)

def hud(fr, t, fi, cross=True):
    c = (220, 220, 215); m = 70; L_ = 90; th = 5
    for (x, y, dx, dy) in [(m, 230, 1, 1), (W - m, 230, -1, 1), (m, H - 230, 1, -1), (W - m, H - 230, -1, -1)]:
        cv2.line(fr, (x, y), (x + dx * L_, y), c, th); cv2.line(fr, (x, y), (x, y + dy * L_), c, th)
    if (fi // 15) % 2 == 0: cv2.circle(fr, (m + 40, 300), 14, RED, -1, cv2.LINE_AA)
    blit(fr, mask('REC', MONO, 38), m + 70, 300, anchor='l', color=c)
    s = 12 * 3600 + 47 * 60 + 3 + t
    tc = f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d}:{int((s * 30) % 30):02d}"
    blit(fr, mask(tc, MONO, 38), W - m - 260, 300, anchor='l', color=c)
    blit(fr, mask('CAM 03 · LINE B', MONO_R, 32), m + 10, H - 300, anchor='l', color=c, alpha=0.8)
    blit(fr, mask('08.12.2026', MONO_R, 32), W - m - 230, H - 300, anchor='l', color=c, alpha=0.8)
    if cross: cv2.line(fr, (W // 2 - 30, H // 2), (W // 2 + 30, H // 2), c, 2); cv2.line(fr, (W // 2, H // 2 - 30), (W // 2, H // 2 + 30), c, 2)

def glitch(fr, k):
    for _ in range(int(6 * k) + 1):
        y = rng.integers(0, H - 60); h = rng.integers(10, 80); s = int(rng.uniform(-80, 80) * k)
        fr[y:y + h] = np.roll(fr[y:y + h], s, axis=1)

enc = encoder(OUT, 'ep02_music.wav')
for fi in range(int(END * FPS)):
    t = fi / FPS
    sx = int(200 + 120 * np.sin(t * 0.37) + 18 * np.sin(t * 2.3)); sy = int(300 + t * 14 + 14 * np.sin(t * 1.7))
    zoom = 1.0 + (0.12 if DROP <= t < DROP + 3.5 else 0)
    crop = big[sy:sy + int(H / zoom), sx:sx + int(W / zoom)]
    bg = cv2.resize(crop, (W, H)) + stripes
    fr = cv2.merge([bg] * 3)
    seg = next((s for s in SEG if s[0] <= t < s[1]), None)
    if seg:
        st, en, kind, lines = seg; lt = t - st; out = ease_out((lt - (en - st - 0.12)) / 0.12)
        if kind == 'type':
            cps = 26; shown = int(lt * cps); y = H / 2 + 230 - 60 * len(lines); used = 0
            for i, ln in enumerate(lines):
                n = max(0, min(len(ln), shown - used)); used += len(ln) + 3
                small = i == 0 and ln.isupper()
                sz = 46 if small else 74
                txt = ln[:n] + ('█' if 0 < n < len(ln) or (n == len(ln) and used - 3 >= shown and (fi // 8) % 2) else '')
                if txt:
                    mm = mask(txt, MONO if not small else MONO_R, sz)
                    sc = fit(mask(ln, MONO, sz), 900)
                    bw = int((mm.shape[1] - 30) * sc)
                    x0 = int(W / 2 - fit(mask(ln, MONO, sz), 900) * (mask(ln, MONO, sz).shape[1] - 40) / 2)
                    cv2.rectangle(fr, (x0 - 16, int(y - sz * 0.72)), (x0 + bw, int(y + sz * 0.62)), (0, 0, 0), -1)
                    blit(fr, mm, x0, y, sc, 1 - out, (150, 150, 150) if small else WHITE, anchor='l')
                y += sz * 1.55
        elif kind == 'slam':
            p = ease_back(lt / 0.25)
            blit(fr, mask(lines[0], MONT, 300, 'Black'), W / 2, H / 2, (2.2 - 1.2 * p), min(1, lt * 6) * (1 - out), WHITE)
        elif kind == 'stamp':
            v = int(300 * ease_out(lt / 0.5))
            m1 = mask(f'+₹{v}', MONT, 250, 'Black')
            g = cv2.GaussianBlur(cv2.resize(m1, (m1.shape[1] // 4, m1.shape[0] // 4)), (0, 0), 6)
            blit(fr, cv2.resize(g, m1.shape[::-1]), W / 2, H / 2 - 120, 1.05, 0.9 * (1 - out), RED)
            blit(fr, m1, W / 2, H / 2 - 120, 1, 1 - out, RED)
            if lt > 0.6: blit(fr, mask(lines[1], MONO, 58, track=6), W / 2, H / 2 + 60, 1, min(1, (lt - 0.6) * 5) * (1 - out), WHITE)
            if lt > 1.4: blit(fr, mask(lines[2], MONO_R, 44), W / 2, H / 2 + 150, 1, min(1, (lt - 1.4) * 5) * (1 - out), (170, 170, 170))
        elif kind == 'end':
            k = min(1, lt / 0.6); fr *= (1 - 0.85 * k)
            blit(fr, mask(lines[0], MONO, 48, track=8), W / 2, H / 2 - 140, 1, min(1, lt * 3), (140, 140, 140))
            if lt > 0.7: blit(fr, mask(lines[1], MONT, 120, 'Black', 4), W / 2, H / 2, fit(mask(lines[1], MONT, 120, 'Black', 4)), min(1, (lt - 0.7) * 4), WHITE)
            if lt > 1.4: blit(fr, mask(lines[2], MONO_R, 42), W / 2, H / 2 + 110, 1, min(1, (lt - 1.4) * 4), (170, 170, 170))
    hud(fr, t, fi, cross=not (seg and seg[2] in ('slam', 'stamp', 'end')))
    for c in CUTS:
        d = t - c
        if -0.07 < d < 0.2: glitch(fr, 1 - abs(d) / 0.2)
    if 0 <= t - DROP < 0.15: fr += 170 * (1 - (t - DROP) / 0.15)
    fr = fr * vg3 + G[fi % 6]
    np.clip(fr, 0, 255, out=fr)
    enc.stdin.write(fr.astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print('done')
