"""EP08 — ₹50k salary, save 20%. Format: salary slip -> jars -> growth chart. Music: motivation (drop synced)."""
import sys, numpy as np, cv2
from fx import *

OUT = sys.argv[1]; END = 27.0; DROP = 15.0
MUSIC = make_music('64bac046-nastelbom-motivation-motivation-music-617080.mp3', 20.04, DROP, END, '/tmp/ep08.wav')
GREEN = (95, 205, 95)
r = 0.10 / 12
FV = lambda n: 10000 * (((1 + r) ** n - 1) / r) * (1 + r)

def jar(fr, cx, top, w, h, level, label, amt, a, hi=False):
    x0, x1, y1 = int(cx - w / 2), int(cx + w / 2), int(top + h)
    lv = int(y1 - (h - 30) * level)
    if level > 0:
        c = (200, 200, 196) if not hi else (235, 235, 230)
        ov = fr.copy(); cv2.rectangle(ov, (x0 + 8, lv), (x1 - 8, y1 - 8), c, -1); fr[:] = fr * (1 - 0.85 * a) + ov * 0.85 * a
        cv2.ellipse(fr, (int(cx), lv), (int(w / 2 - 8), 14), 0, 0, 360, (250, 250, 248), -1, cv2.LINE_AA)
    cv2.rectangle(fr, (x0, int(top)), (x1, y1), (170, 170, 170), 5)
    cv2.rectangle(fr, (x0 - 12, int(top) - 30), (x1 + 12, int(top)), (120, 120, 120), -1)
    blit(fr, mask(label, MONO, 34, track=2), cx, y1 + 50, 1, a, (190, 190, 190))
    m = mask(amt, MONT, 54, 'Black'); blit(fr, m, cx, y1 + 110, fit(m, w + 40), a, WHITE)

def draw(t, fi):
    fr = np.zeros((H, W, 3), np.float32) + 12
    if t < 3.2:
        a, sc = pop(t, 0.15); big(fr, '₹50,000 salary?', 800, 130, 'Black', a, sc)
        a, sc = pop(t, 0.9); big(fr, 'Pehle 20% bachao.', 960, 100, 'Bold', a, sc)
        a, sc = pop(t, 1.6); big(fr, 'Baaki baad mein.', 1080, 80, 'Medium', a, sc, (170, 170, 170))
    elif t < 7.0:
        lt = t - 3.2; p = ease_out(lt / 0.4)
        y = 520 + (1 - p) * 200
        cv2.rectangle(fr, (120, int(y)), (960, int(y + 520)), (232, 232, 228), -1)
        for k in range(int(y) + 150, int(y) + 500, 60): cv2.line(fr, (170, k), (910, k), (205, 205, 200), 2)
        blit(fr, mask('SALARY SLIP · DEC', MONO, 40, track=3), W / 2, y + 70, 1, 1, (60, 60, 60))
        blit(fr, mask('NET CREDITED', MONO, 36), 180, y + 200, 1, 1, (90, 90, 90), anchor='l')
        v = int(50000 * ease_out(lt / 0.8))
        blit(fr, mask('₹' + inr(v), MONT, 120, 'Black'), W / 2, y + 330, 1, 1, (25, 25, 25))
        if lt > 1.2:
            a = min(1, (lt - 1.2) * 4)
            big(fr, 'Expert advice: 10–20% se shuru karo', 1180, 50, 'Bold', a)
            big(fr, '— Aditya Agarwal, Wealthy (via Mint)', 1250, 36, 'Medium', a, 1, (140, 140, 140))
    elif t < DROP:
        lt = t - 7.0
        big(fr, 'Example: har mahine ka split', 330, 76, 'Bold', min(1, lt * 4))
        jars = [('RENT/EMI', '₹20,000', 0.4), ('KHARCHA', '₹20,000', 0.4), ('BACHAT 20%', '₹10,000', 0.2)]
        for i, (lab, amt, frac) in enumerate(jars):
            ti = 0.3 + i * 0.6; lv = ease_out((lt - ti) / 0.9) * (0.35 + frac) if lt > ti else 0
            jar(fr, 200 + i * 340, 560, 250, 520, lv, lab, amt, min(1, max(0, lt - ti) * 4), hi=(i == 2))
        if lt > 2.6:
            l2 = lt - 2.6; fr[1340:1700] *= 0.3
            a, sc = pop(l2, 0); big(fr, '₹10,000 × 12 × 10 saal', 1420, 76, 'Bold', a, sc)
            a, sc = pop(l2, 0.6); big(fr, '= ₹12 lakh', 1540, 120, 'Black', a, sc)
            if l2 > 1.6: big(fr, 'sirf gullak mein... lekin agar SIP?', 1650, 50, 'Medium', min(1, (l2 - 1.6) * 4), 1, (160, 160, 160))
    elif t < 24.2:
        lt = t - DROP
        big(fr, 'Same ₹10,000/mahina SIP', 300, 76, 'Bold', 1)
        big(fr, '(maan lo 10% saalana return)', 390, 46, 'Medium', 1, 1, (150, 150, 150))
        X0, X1, Y0, Y1 = 140, 960, 1400, 620
        cv2.line(fr, (X0, Y0), (X1, Y0), (90, 90, 90), 3); cv2.line(fr, (X0, Y0), (X0, Y1), (90, 90, 90), 3)
        prog = ease_out(lt / 3.5); nmax = 240
        pts = []
        for n in range(0, int(nmax * prog) + 1, 2):
            x = X0 + (X1 - X0) * n / nmax; y = Y0 - (Y0 - Y1) * FV(n) / FV(nmax)
            pts.append((int(x), int(y)))
        if len(pts) > 1: cv2.polylines(fr, [np.array(pts, np.int32)], False, (235, 235, 230), 7, cv2.LINE_AA)
        for yrs in (5, 10, 20):
            n = yrs * 12
            if prog * nmax >= n:
                x = X0 + (X1 - X0) * n / nmax; y = Y0 - (Y0 - Y1) * FV(n) / FV(nmax)
                hi = yrs == 20
                cv2.circle(fr, (int(x), int(y)), 16 if hi else 12, GREEN if hi else WHITE, -1, cv2.LINE_AA)
                lab = f'{yrs} saal: ₹{FV(n) / 1e5:.1f}L'
                m = mask(lab, MONT, 50 if hi else 42, 'Black' if hi else 'Bold')
                hw0 = (m.shape[1] - 40) / 2; lx = min(x, 760) if hi else max(hw0 + 40, x - 250); ly = y + 70 if hi else y - 70
                hw = (m.shape[1] - 40) / 2; cv2.rectangle(fr, (int(lx - hw - 14), int(ly - 34)), (int(lx + hw + 14), int(ly + 34)), (12, 12, 12), -1)
                blit(fr, m, lx, ly, 1, 1, GREEN if hi else WHITE)
            blit(fr, mask(f'{yrs}y', MONO, 30), X0 + (X1 - X0) * n / nmax, Y0 + 40, 1, 0.8, (140, 140, 140))
        if lt > 3.8:
            a, sc = pop(lt - 3.8, 0); big(fr, '₹24L lagaye → ~₹76.6L', 1580, 76, 'Black', a, sc, GREEN)
            big(fr, '*assumption hai, guarantee nahi. Market risk hota hai.', 1680, 36, 'Medium', a, 1, (130, 130, 130))
    elif t < 25.4:
        lt = t - 24.2
        a, sc = pop(lt, 0); big(fr, 'Chhota start.', 880, 110, 'Black', a, sc)
        a, sc = pop(lt, 0.35); big(fr, 'Lamba khel.', 1010, 110, 'Black', a, sc)
    else:
        end_card(fr, t - 25.4)
    if 0 <= t - DROP < 0.15: fr += 150 * (1 - (t - DROP) / 0.15)
    return fr

render(draw, END, MUSIC, OUT)
contact(OUT, [1.8, 4.5, 6.5, 8.6, 10.8, 13.8, 15.6, 17.4, 19.2, 21.5, 24.8, 26.4], '/home/claude/reel/ep08_contact.png')
print('done')
