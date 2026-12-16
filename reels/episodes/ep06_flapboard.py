"""EP06 — Rupee 97 -> 92.65. Format: split-flap departure board. Music: ethnic trailer (desi), drop synced."""
import sys, numpy as np, cv2
from fx import *

OUT = sys.argv[1]; END = 28.0; DROP = 16.0
MUSIC = make_music('3e75dfb1-audiodollar-ethnic-trailer-short-650802.mp3', 33.55, DROP, END, '/tmp/ep06.wav')
CHARS = ' ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,₹$@→~*/-'
rng = np.random.default_rng(6)

def flap_text(fr, text, x0, y0, cw, chh, t, t0, color=(236, 236, 232), stagger=0.045, dur=0.42, prev=None):
    """draw a row of flap cells showing `text`, flipping in from `prev` starting at t0"""
    prev = prev or ' ' * len(text)
    for i, ch in enumerate(text):
        x = x0 + i * (cw + 8)
        cell = fr[y0:y0 + chh, x:x + cw]
        cell[:] = 30; cell[: chh // 2] = 38
        ts = t0 + i * stagger
        if t < ts: c, sq = prev[i] if i < len(prev) else ' ', 1.0
        elif t < ts + dur:
            ph = (t - ts) / dur * 6; c = CHARS[rng.integers(0, len(CHARS))] if ph < 5 else ch
            sq = abs(np.cos((ph % 1) * np.pi))
        else: c, sq = ch, 1.0
        if c.strip():
            m = mask(c, MONO, int(chh * 0.78))
            h, w = m.shape
            m2 = cv2.resize(m, (w, max(1, int(h * max(sq, 0.05)))))
            blit(fr, m2, x + cw / 2, y0 + chh / 2, min(1, cw * 0.95 / max(1, w - 40)), 1, color)
        cv2.line(fr, (x, y0 + chh // 2), (x + cw, y0 + chh // 2), (8, 8, 8), 3)

def board(fr):
    cv2.rectangle(fr, (40, 380), (W - 40, 1560), (20, 20, 20), -1)
    cv2.rectangle(fr, (40, 380), (W - 40, 1560), (60, 60, 60), 3)
    blit(fr, mask('USD / INR', MONO, 46, track=8), W / 2, 450, 1, 1, (150, 150, 150))

def draw(t, fi):
    fr = np.zeros((H, W, 3), np.float32) + 10
    board(fr)
    BIGW, BIGH = 170, 260; bx = (W - 5 * (BIGW + 8)) // 2
    if t < 10.5:
        if t < 3.6: val, lab, t0, prev = ' ~97 ', 'OCT 2026 LOW', 0.3, None
        elif t < 7.0: val, lab, t0, prev = '92.65', '11 DEC 2026', 3.6, ' ~97 '
        else: val, lab, t0, prev = ' ~94 ', 'MARCH 2027 FORECAST', 7.0, '92.65'
        flap_text(fr, val, bx, 680, BIGW, BIGH, t, t0, prev=prev)
        lw = min(46, (W - 140) // len(lab) - 8); lx = (W - len(lab) * (lw + 8)) // 2
        flap_text(fr, lab, lx, 1020, lw, 76, t, t0 + 0.2, (170, 170, 170), 0.02, 0.3)
        tops = {0: ('Rupee yahan tak', 'gira tha 😬'), 1: ('Ab thoda', 'sambhla hai.'), 2: ('Aage kya?', 'Forecast:')}
        k = 0 if t < 3.6 else (1 if t < 7 else 2)
        l1, l2 = tops[k]; l2 = l2.replace(' 😬', '')
        a, sc = pop(t, t0); big(fr, l1, 160, 80, 'Bold', a, sc)
        a, sc = pop(t, t0 + 0.3); big(fr, l2, 270, 100, 'Black', a, sc)
        if k == 2 and t > 8.0:
            blit(fr, mask('*Bloomberg survey of forecasters, 10 Dec', MONT, 34, 'Medium'), W / 2, 1180, 1, min(1, (t - 8) * 3), (130, 130, 130))
        if k == 1 and t > 4.5:
            blit(fr, mask('TOI analysis: 90 tak bhi ja sakta hai', MONT, 34, 'Medium'), W / 2, 1180, 1, min(1, (t - 4.5) * 3), (130, 130, 130))
    elif t < 19.0:
        a, sc = pop(t, 10.5); big(fr, '$1,000 ki cheez', 160, 100, 'Black', a, sc)
        a, sc = pop(t, 10.9); big(fr, 'kharidni hai?', 270, 80, 'Bold', a, sc)
        cw, chh = 58, 100; row = lambda s: (W - len(s) * (cw + 8)) // 2
        r1, r2 = '@97.00→₹97,000', '@92.65→₹92,650'
        flap_text(fr, r1, row(r1), 680, cw, chh, t, 11.6)
        flap_text(fr, r2, row(r2), 840, cw, chh, t, 13.0)
        if t >= DROP:
            r3 = 'FARAK ₹4,350'
            flap_text(fr, r3, row(r3), 1080, cw, chh, t, DROP, RED, 0.03, 0.3)
            if t > DROP + 0.8: blit(fr, mask('sirf ek $1,000 ki cheez pe', MONT, 44, 'Medium'), W / 2, 1280, 1, min(1, (t - DROP - 0.8) * 4), (150, 150, 150))
    elif t < 24.6:
        a, sc = pop(t, 19.0); big(fr, 'Kahan chubhta hai?', 220, 100, 'Black', a, sc)
        items = ['US COLLEGE FEES', 'FOREIGN TRIP', 'IMPORTED PHONES', 'CRUDE OIL BILL']
        cw, chh = 52, 86
        for i, s in enumerate(items):
            flap_text(fr, s, (W - len(s) * (cw + 8)) // 2, 640 + i * 210, cw, chh, t, 19.4 + i * 0.6)
    elif t < 26.4:
        lt = t - 24.6
        fr[380:1560] *= 0.25
        a, sc = pop(lt, 0); big(fr, 'Kharcha dollar mein?', 860, 90, 'Bold', a, sc)
        a, sc = pop(lt, 0.4); big(fr, 'Rupee pe nazar rakho.', 1000, 100, 'Black', a, sc)
    else:
        fr *= 0.1; end_card(fr, t - 26.4)
    if 0 <= t - DROP < 0.15: fr += 160 * (1 - (t - DROP) / 0.15)
    return fr

render(draw, END, MUSIC, OUT)
contact(OUT, [1.5, 3.3, 5.0, 8.5, 12.5, 14.5, 16.5, 17.8, 21.5, 23.5, 25.5, 27.5], '/home/claude/reel/ep06_contact.png')
print('done')
