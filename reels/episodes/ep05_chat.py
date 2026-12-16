"""EP05 — Meta Muse AI agent in India. Format: dark WhatsApp-style chat. Music: summer (upbeat)."""
import sys, numpy as np, cv2
from fx import *

OUT = sys.argv[1]; END = 29.0
INTER = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
INTERB = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
MUSIC = make_music('659c16ac-twisterium-summer-music-649366.mp3', 1.0, 0.0, END, '/tmp/ep05.wav')
BG = (16, 16, 16); ME = (62, 62, 60); AI = (34, 34, 34)
MSGS = [  # (time, who, text)
    (3.3, 'me', 'Kal party hai. 6 logon ka khana order kar do'),
    (5.3, 'ai', 'Zomato pe 3 options mile. Top-rated wala lagaun?'),
    (6.9, 'me', 'Haan. Aur Blinkit se cold drinks bhi'),
    (8.7, 'ai', 'Done. Cart ready hai.'),
]
TYPING = [(4.4, 5.3), (7.8, 8.7)]

def wrap(text, f, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        s = (cur + ' ' + w).strip()
        if f.getlength(s) > maxw and cur: lines.append(cur); cur = w
        else: cur = s
    return lines + [cur]

def bubble(fr, y, who, text, a, slide):
    f = font(INTER, 60); lines = wrap(text, f, 740)
    wmax = max(f.getlength(l) for l in lines); bh = 82 * len(lines) + 50; bw = int(wmax) + 70
    x = W - 60 - bw if who == 'me' else 60
    x += int((1 - slide) * (80 if who == 'me' else -80))
    col = np.array(ME if who == 'me' else AI, np.float32)
    ov = fr.copy(); cv2.rectangle(ov, (x, int(y)), (x + bw, int(y + bh)), col.tolist(), -1)
    cv2.circle(ov, (x + (bw if who == 'me' else 0), int(y + 18)), 16, col.tolist(), -1)
    fr[:] = fr * (1 - a) + ov * a
    for i, l in enumerate(lines):
        blit(fr, mask(l, INTER, 60), x + 35, y + 66 + i * 82, 1, a, (238, 238, 234), anchor='l')
    return bh

def chat(fr, t):
    fr[:] = BG
    # header
    cv2.rectangle(fr, (0, 0), (W, 250), (26, 26, 26), -1)
    cv2.circle(fr, (130, 165), 52, (230, 230, 226), -1, cv2.LINE_AA)
    blit(fr, mask('M', MONT, 64, 'Black'), 130, 165, 1, 1, (20, 20, 20))
    blit(fr, mask('Muse', INTERB, 54), 210, 140, 1, 1, (240, 240, 236), anchor='l')
    blit(fr, mask('AI agent · online', INTER, 36), 210, 200, 1, 1, (140, 140, 140), anchor='l')
    y = 400
    for (t0, who, txt) in MSGS:
        if t < t0: break
        p = ease_out((t - t0) / 0.25)
        y += bubble(fr, y, who, txt, p, p) + 44
    for (a0, a1) in TYPING:
        if a0 <= t < a1:
            cv2.rectangle(fr, (60, y), (270, y + 110), AI, -1)
            for k in range(3):
                ph = 0.5 + 0.5 * np.sin((t - a0) * 9 - k * 0.9)
                cv2.circle(fr, (115 + k * 50, y + 55), 14, (int(110 + 100 * ph),) * 3, -1, cv2.LINE_AA)
    if t >= 9.5:  # payment card
        p = ease_out((t - 9.5) / 0.3); cy = y + 20 + (1 - p) * 60
        cv2.rectangle(fr, (60, int(cy)), (900, int(cy + 330)), (40, 40, 40), -1)
        blit(fr, mask('Payment karun?', INTERB, 66), 110, cy + 90, 1, p, (240, 240, 236), anchor='l')
        blit(fr, mask('Zomato + Blinkit', INTER, 48), 110, cy + 165, 1, p, (150, 150, 150), anchor='l')
        pulse = 1 + 0.04 * np.sin((t - 9.5) * 8)
        cv2.rectangle(fr, (110, int(cy + 215)), (540, int(cy + 300)), RED, -1)
        blit(fr, mask('CONFIRM', INTERB, 52), 325, cy + 257, pulse, p, (245, 245, 245))
    blit(fr, mask('illustrative chat', INTER, 34), W / 2, H - 170, 1, 0.6, (120, 120, 120))

def draw(t, fi):
    fr = np.zeros((H, W, 3), np.float32) + 12
    if t < 3.0:
        a, sc = pop(t, 0.2); big(fr, 'Meta ka AI', 760, 110, 'Bold', a, sc)
        a, sc = pop(t, 0.8); big(fr, 'ab tumhare liye', 890, 100, 'Bold', a, sc)
        a, sc = pop(t, 1.5); big(fr, 'ORDER karega.', 1040, 150, 'Black', a, sc)
    elif t < 12.0:
        chat(fr, t)
        if t > 11.6: fr *= 1 - (t - 11.6) / 0.4 * 0.8
    elif t < 26.5:
        segs = [(12.0, 15.0, [('Ye hai MUSE', 140, 'Black'), ('Meta ka personal AI agent', 70, 'Bold'), ('India launch · Dec 2026', 52, 'Medium')]),
                (18.8, 22.4, [('WhatsApp + iOS pe', 110, 'Black'), ('18+ ke liye', 80, 'Bold'), ('Android: jaldi', 60, 'Medium')]),
                (22.4, 26.5, [('Kharidne se pehle', 90, 'Bold'), ('PERMISSION', 140, 'Black'), ('maangta hai.', 90, 'Bold'), ('Password/card details nahi dekh sakta — Meta', 38, 'Medium')])]
        for st, en, lines in segs:
            if st <= t < en:
                lt = t - st; out = ease_out((lt - (en - st - 0.15)) / 0.15)
                y0 = H / 2 - 80 * len(lines)
                for i, (ln, sz, v) in enumerate(lines):
                    a, sc = pop(lt, i * 0.4); big(fr, ln, y0 + i * 160, sz, v, a * (1 - out), sc, (150, 150, 150) if sz < 50 else WHITE)
        if 15.0 <= t < 18.8:  # brand chips flying in
            lt = t - 15.0
            big(fr, '~20 Indian brands connected', 470, 66, 'Bold', min(1, lt * 4))
            chips = ['Zomato', 'Blinkit', 'Swiggy', 'Instamart', 'MakeMyTrip', 'BookMyShow', 'BigBasket', 'Urban Company', 'Practo', 'ixigo']
            for i, c in enumerate(chips):
                ti = 0.3 + i * 0.22
                if lt < ti: continue
                p = ease_back((lt - ti) / 0.3)
                f = font(INTERB, 50); w = int(f.getlength(c)) + 70
                col, row = i % 2, i // 2
                cx = 290 + col * 500; cy = 640 + row * 150
                x0 = int(cx - w / 2); s = p
                cv2.rectangle(fr, (x0, int(cy - 50 * s)), (x0 + w, int(cy + 50 * s)), (48, 48, 48), -1)
                blit(fr, mask(c, INTERB, 50), cx, cy, s, min(1, (lt - ti) * 5), (240, 240, 236))
            out = ease_out((lt - 3.65) / 0.15); fr *= 1 - out
    elif t < END:
        lt = t - 26.5
        if lt < 1.2:
            a, sc = pop(lt, 0); big(fr, 'Tum AI ko apna', 860, 100, 'Bold', a, sc)
            a, sc = pop(lt, 0.3); big(fr, 'WALLET doge?', 1000, 140, 'Black', a, sc)
        else:
            end_card(fr, lt - 1.2)
    return fr

render(draw, END, MUSIC, OUT)
contact(OUT, [1.8, 3.8, 6.0, 8.0, 9.2, 10.8, 13.5, 16.8, 20.5, 24.5, 26.9, 28.6], '/home/claude/reel/ep05_contact.png')
print('done')
