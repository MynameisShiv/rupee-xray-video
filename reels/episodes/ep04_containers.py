"""EP04 — India-US $500bn deal. Format: shipping containers stacking. Music: epic battle trailer (drop synced)."""
import sys, numpy as np, cv2
from fx import *

OUT = sys.argv[1]; END = 25.0; DROP = 17.0
MUSIC = make_music('1c16d90a-audioatlant-battle-after-battle-epic-action-cinematic-trailer-48sec-651284.mp3', 39.4, DROP, END, '/tmp/ep04.wav')
rng = np.random.default_rng(4)
GROUND = 1560; CW, CH = 200, 62
SHADES = [(70, 70, 70), (95, 95, 95), (120, 120, 118), (82, 82, 84), (105, 104, 104)]

def container(fr, x, y, shade, label=None, a=1.0):
    x, y = int(x), int(y)
    if y > H or y + CH < 0: return
    roi_y0, roi_y1 = max(0, y), min(H, y + CH)
    col = np.array(shade, np.float32)
    fr[roi_y0:roi_y1, x:x + CW] = fr[roi_y0:roi_y1, x:x + CW] * (1 - a) + col * a
    for k in range(x + 12, x + CW - 8, 14):  # corrugation
        cv2.line(fr, (k, max(0, y + 6)), (k, min(H - 1, y + CH - 6)), tuple(c * 0.7 for c in shade), 2)
    cv2.rectangle(fr, (x, y), (x + CW, y + CH), (30, 30, 30), 2)
    if label:
        m = mask(label, MONO, 22); blit(fr, m, x + CW / 2, y + CH / 2, fit(m, CW - 16), a, (235, 235, 230))

def stack(fr, t, x0, n, t_start, per, cols=1, labels=None):
    for i in range(n):
        ti = t_start + i * per
        if t < ti: break
        col = i % cols; row = i // cols
        ty = GROUND - (row + 1) * CH
        p = ease_out((t - ti) / 0.35); y = -CH + (ty + CH) * p
        if p >= 1: y = ty
        container(fr, x0 + col * (CW + 6), y, SHADES[i % 5], labels[i] if labels and i < len(labels) else None)

RAIN = [(rng.uniform(0, W - CW), rng.uniform(0, 3.0), rng.uniform(700, 1300), rng.integers(0, 5)) for _ in range(26)]
CATS = ['ENERGY', 'AIRCRAFT', 'GPUs', 'COKING COAL', 'DATA CENTRE GEAR']
base = np.zeros((H, W, 3), np.float32) + 12
base[GROUND:] = 26
for k in range(GROUND, H, 30): base[k:k + 2] = 34  # dock planks

def draw(t, fi):
    fr = base.copy()
    # crane silhouette
    cv2.line(fr, (980, 0), (980, GROUND), (28, 28, 28), 18); cv2.line(fr, (420, 120), (1080, 120), (28, 28, 28), 14)
    if t < 3.2:  # container rain
        for x, t0, v, s in RAIN:
            y = -CH + (t - t0) * v
            if t >= t0 and y < GROUND: container(fr, x, y, SHADES[s], a=0.55)
        a, sc = pop(t, 0.25); big(fr, '$500 BILLION', 640, 190, a=a, sc=sc)
        a, sc = pop(t, 1.0); big(fr, 'India ↔ US trade deal', 800, 72, 'Bold', a, sc)
        a, sc = pop(t, 1.6); big(fr, 'G20, Miami · 14 Dec 2026', 890, 46, 'Medium', a * 0.8, sc, (160, 160, 160))
    elif t < 6.5:
        lt = t - 3.2
        for i, (ln, sz, v) in enumerate([('India ne kaha:', 70, 'Medium'), ('agle 5 saal mein', 110, 'Black'), ('US se $500 bn ka', 120, 'Black'), ('maal khareedenge.', 110, 'Bold')]):
            a, sc = pop(lt, i * 0.55); big(fr, ln, 560 + i * 140, sz, v, a, sc)
    elif t < 10.0:
        lt = t - 6.5
        big(fr, 'Kya kya?', 420, 90, 'Bold', min(1, lt * 5))
        for i, c in enumerate(CATS):
            ti = 0.35 + i * 0.6
            if lt > ti:
                p = ease_out((lt - ti) / 0.3); x = -CW * 3 + (W / 2 - CW * 1.5 + CW * 3) * p
                y = 560 + i * 150
                cv2.rectangle(fr, (int(x), y), (int(x + CW * 3), y + 110), (90, 90, 90), -1)
                for k in range(int(x) + 14, int(x + CW * 3) - 8, 16): cv2.line(fr, (k, y + 8), (k, y + 102), (64, 64, 64), 2)
                m = mask(c, MONO, 56, track=4); blit(fr, m, x + CW * 1.5, y + 55, fit(m, CW * 3 - 30), 1, (240, 240, 236))
    if 10.0 <= t < 22.5:
        out = ease_out((t - 22.1) / 0.4) if t > 22.1 else 0
        # right stack: ~$100bn/yr needed (20 containers = $5bn each)
        stack(fr, t, 600, 20, 10.6, 0.12, cols=2)
        if t > 10.0:
            a, sc = pop(t, 10.0); big(fr, '$500 bn ÷ 5 saal', 300, 90, 'Bold', a * (1 - out), sc)
            a, sc = pop(t, 11.2); big(fr, '≈ $100 bn HAR SAAL', 420, 110, 'Black', a * (1 - out), sc)
        if t > 13.4:
            m = mask('ZAROORAT', MONO, 34, track=6); blit(fr, m, 806, GROUND + 50, 1, 1 - out, (170, 170, 170))
        if 13.6 <= t < DROP:
            big(fr, 'Abhi India kitna', 560, 80, 'Bold', min(1, (t - 13.6) * 5))
            big(fr, 'khareedta hai?', 660, 80, 'Bold', min(1, (t - 14.0) * 5) if t > 14.0 else 0)
            pul = 0.4 + 0.4 * np.sin((t - 13.6) * 9)
            cv2.rectangle(fr, (170, GROUND - 9 * CH), (170 + CW, GROUND), (90, 90, 90), 3)
            m = mask('?', MONT, 160, 'Black'); blit(fr, m, 170 + CW / 2, GROUND - 4.5 * CH, 1, pul, WHITE)
        if t >= DROP:
            stack(fr, t, 170, 9, DROP, 0.07)
            m = mask('ABHI', MONO, 34, track=6); blit(fr, m, 270, GROUND + 50, 1, 1 - out, (170, 170, 170))
            a, sc = pop(t, DROP + 0.1); big(fr, '$44.2 bn', 560, 150, 'Black', a * (1 - out), sc)
            a, sc = pop(t, DROP + 0.5); big(fr, '(Jan–Oct 2026, US Census)', 670, 44, 'Medium', a * (1 - out), sc, (150, 150, 150))
        if t >= DROP + 1.3:
            lt = t - DROP - 1.3; sc = 2.0 - 1.0 * ease_out(lt / 0.15)
            m = mask('≈ 2x', MONT, 120, 'Black')
            g = cv2.GaussianBlur(cv2.resize(m, (m.shape[1] // 4, m.shape[0] // 4)), (0, 0), 5)
            blit(fr, cv2.resize(g, m.shape[::-1]), 488, 1150, sc, (1 - out) * 0.8, RED)
            blit(fr, m, 488, 1150, sc, min(1, lt * 8) * (1 - out), RED)
        if t >= 19.6:
            lt = t - 19.6
            cv2.rectangle(fr, (0, 170), (W, 470), (12, 12, 12), -1)
            a, sc = pop(lt, 0); big(fr, 'Imports lagbhag', 230, 76, 'Bold', a * (1 - out), sc)
            a, sc = pop(lt, 0.35); big(fr, 'DOUBLE karne honge.', 330, 100, 'Black', a * (1 - out), sc)
            a, sc = pop(lt, 1.0); big(fr, '— Ajay Srivastava, GTRI (via CNBC)', 425, 36, 'Medium', a * (1 - out), sc, (150, 150, 150))
    if t >= 22.5:
        fr *= 0.2; end_card(fr, t - 22.5)
    if 0 <= t - DROP < 0.15: fr += 170 * (1 - (t - DROP) / 0.15)
    if 0 <= t - DROP < 0.6:
        k = (1 - (t - DROP) / 0.6) ** 2 * 30
        fr = cv2.warpAffine(fr, np.float32([[1, 0, rng.uniform(-k, k)], [0, 1, rng.uniform(-k, k)]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return fr

render(draw, END, MUSIC, OUT)
contact(OUT, [1.2, 2.6, 5.5, 8.8, 11.8, 15.5, 17.3, 18.6, 20.8, 23.8], '/home/claude/reel/ep04_contact.png', cols=5)
print('done')
