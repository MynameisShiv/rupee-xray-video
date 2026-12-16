"""EP07 — China passes France & Italy in gold reserves. Format: vault bar-stacks race. Music: mystery secret + impact."""
import sys, numpy as np, cv2
from fx import *

OUT = sys.argv[1]; END = 27.0; DROP = 14.0
MUSIC = make_music('64d5f328-leberch-mystery-secret-255437.mp3', 4.0, 0.0, END, '/tmp/ep07.wav', impact_at=DROP)
GOLD = (40, 178, 232)  # BGR
BASE = 1500; K = 14.0; AX = 2400
COLS = [('ITALY', 2451.8, 200), ('CHINA', 2455.3, 540), ('FRANCE', 2437.0, 880)]
BW = 230

def bricks(fr, x, top, colr, alpha=1.0):
    y = BASE; row = 0
    while y > top:
        h = min(38, y - top); off = 0 if row % 2 == 0 else BW // 4
        for bx in range(x - BW // 2 - off, x + BW // 2, BW // 2):
            x0, x1 = max(bx, x - BW // 2), min(bx + BW // 2 - 4, x + BW // 2)
            if x1 <= x0: continue
            c = np.array(colr, np.float32) * (0.85 + 0.15 * ((bx // 10 + row) % 3) / 2)
            fr[int(y - h):int(y - 3), x0:x1] = fr[int(y - h):int(y - 3), x0:x1] * (1 - alpha) + c * alpha
            fr[int(y - h):int(y - h) + 5, x0:x1] = np.minimum(255, c * 1.35)
        y -= 38; row += 1

def draw(t, fi):
    fr = np.zeros((H, W, 3), np.float32) + 11
    # vault door rings in background
    for r, c in [(760, 18), (700, 22), (520, 16)]: cv2.circle(fr, (W // 2, 980), r, (c, c, c), 6, cv2.LINE_AA)
    if t < 3.0:
        a, sc = pop(t, 0.2); big(fr, 'Sone ki race mein', 760, 90, 'Bold', a, sc)
        a, sc = pop(t, 0.8); big(fr, 'CHINA', 920, 210, 'Black', a, sc)
        a, sc = pop(t, 1.4); big(fr, 'ne France aur Italy ko', 1080, 76, 'Bold', a, sc)
        a, sc = pop(t, 1.8); big(fr, 'peeche chhod diya.', 1180, 76, 'Bold', a, sc)
    elif t < 6.8:
        lt = t - 3.0
        a, sc = pop(lt, 0); big(fr, 'Sarkari sone ke bhandaar:', 520, 70, 'Bold', a, sc)
        for i, (r, n) in enumerate([('#1', 'USA'), ('#2', 'GERMANY'), ('#3', '?')]):
            a, sc = pop(lt, 0.5 + i * 0.6)
            m = mask(f'{r}   {n}', MONO, 96, track=4); blit(fr, m, W / 2, 760 + i * 190, sc, a, WHITE)
    elif t < 19.4:
        lt = t - 6.8; out = ease_out((t - 19.0) / 0.4) if t > 19.0 else 0
        grow = ease_out(lt / 1.2)
        for name, tons, x in COLS:
            val = tons
            if name == 'CHINA':  # creeps up and overtakes Italy at the drop
                val = AX + (2449.0 - AX) * ease_out(min(1, lt / 6.5)) if t < DROP else 2449.0 + (tons - 2449.0) * ease_out((t - DROP) / 0.5)
            top = BASE - (val - AX) * K * grow
            col = GOLD if (name == 'CHINA' and t >= DROP) else (150, 150, 148)
            bricks(fr, x, top, col, 1 - out)
            m = mask(name, MONO, 44, track=4); blit(fr, m, x, BASE + 60, 1, 1 - out, (190, 190, 190) if not (name == 'CHINA' and t >= DROP) else GOLD)
            m = mask(f'{val:,.1f} t', MONO, 46); blit(fr, m, x, top - 50, fit(m, BW + 40), (1 - out) * min(1, lt * 3), WHITE if not (name == 'CHINA' and t >= DROP) else GOLD)
        blit(fr, mask('zoom: 2,400 tonne ke upar ka hissa', MONT, 32, 'Medium'), W / 2, BASE + 130, 1, 0.7 * (1 - out), (120, 120, 120))
        blit(fr, mask('China: Nov-end · Italy/France: Sep-end (World Gold Council)', MONT, 28, 'Medium'), W / 2, BASE + 180, 1, 0.6 * (1 - out), (110, 110, 110))
        if t < DROP:
            big(fr, 'Teeno lagbhag barabar...', 330, 80, 'Bold', min(1, lt * 4) * (1 - out))
        else:
            dl = t - DROP
            if dl < 1.8:
                a, sc = pop(dl, 0); big(fr, 'China #3', 300, 130, 'Black', a * (1 - out), sc, GOLD)
                a, sc = pop(dl, 0.5); big(fr, 'Italy se sirf 3.5 tonne aage', 430, 66, 'Bold', a * (1 - out), sc)
            else:
                facts = [('25 mahine', 'lagatar khareed'), ('+19.9 tonne', 'sirf November mein'), ('+149 tonne', '2026 mein ab tak')]
                k = min(2, int((dl - 1.8) / 1.2)); f1, f2 = facts[k]
                a, sc = pop(dl - 1.8 - k * 1.2, 0); big(fr, f1, 300, 130, 'Black', a * (1 - out), sc, GOLD); big(fr, f2, 430, 66, 'Bold', a * (1 - out), 1)
    elif t < 23.2:
        lt = t - 19.4
        a, sc = pop(lt, 0); big(fr, 'Aur twist?', 640, 90, 'Bold', a, sc)
        a, sc = pop(lt, 0.6); big(fr, 'Gold price January ke', 820, 80, 'Bold', a, sc)
        a, sc = pop(lt, 1.0); big(fr, 'record se 33% neeche', 940, 100, 'Black', a, sc)
        a, sc = pop(lt, 1.8); big(fr, 'phir bhi China khareed raha hai.', 1080, 66, 'Bold', a, sc)
        blit(fr, mask('(Reuters, 7 Dec)', MONT, 32, 'Medium'), W / 2, 1170, 1, min(1, max(0, lt - 2) * 3), (120, 120, 120))
    elif t < 25.2:
        lt = t - 23.2
        a, sc = pop(lt, 0); big(fr, 'Woh kya jaanta hai', 880, 100, 'Black', a, sc)
        a, sc = pop(lt, 0.4); big(fr, 'jo hum nahi? ↓', 1010, 100, 'Black', a, sc, GOLD)
    else:
        fr *= 0.15; end_card(fr, t - 25.2)
    if 0 <= t - DROP < 0.15: fr += 150 * (1 - (t - DROP) / 0.15)
    return fr

render(draw, END, MUSIC, OUT)
contact(OUT, [1.9, 5.5, 9.0, 12.5, 14.3, 15.5, 16.4, 17.6, 18.8, 21.8, 24.5, 26.6], '/home/claude/reel/ep07_contact.png')
print('done')
