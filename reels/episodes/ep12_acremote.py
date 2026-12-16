"""EP12 — AC 18°C myth (family/money). Format: AC remote LCD + electricity meter. Music: energetic sport + impact."""
import sys, numpy as np, cv2
from fx import *

OUT = sys.argv[1]; END = 26.0; DROP = 12.0
MUSIC = make_music('4512c41a-sub_clair-energetic-sport-630157.mp3', 8.0, 0.0, END, '/tmp/ep12.wav', impact_at=DROP)
ICE = (235, 190, 90)  # cool LCD blue (BGR)
SEG = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'

def remote(fr, temp, t, glow=False, ytop=520):
    x0, x1 = 300, 780; y0, y1 = ytop, ytop + 1000
    cv2.rectangle(fr, (x0, y0), (x1, y1), (225, 225, 222), -1)
    cv2.rectangle(fr, (x0, y0), (x1, y1), (150, 150, 150), 4)
    # LCD
    cv2.rectangle(fr, (x0 + 50, y0 + 70), (x1 - 50, y0 + 360), (40, 46, 40), -1)
    col = ICE if glow else (180, 200, 170)
    m = mask(f'{temp}°C', SEG, 150); blit(fr, m, (x0 + x1) / 2, y0 + 215, fit(m, 330), 1, col)
    blit(fr, mask('COOL  FAN:AUTO', SEG, 26), (x0 + x1) / 2, y0 + 325, 1, 0.8, col)
    # buttons
    for i, lab in enumerate(['▲', '▼']):
        cx = x0 + 140 + i * 200; cy = y0 + 500
        cv2.circle(fr, (cx, cy), 62, (90, 90, 90), -1, cv2.LINE_AA)
        blit(fr, mask(lab, SEG, 60), cx, cy, 1, 1, (240, 240, 240))
    for r in range(3):
        for c in range(3):
            cv2.circle(fr, (x0 + 110 + c * 130, y0 + 680 + r * 100), 34, (175, 175, 175), -1, cv2.LINE_AA)
    cv2.circle(fr, ((x0 + x1) // 2, y0 + 960 - 40), 26, (60, 60, 200) if (int(t * 4) % 2) else (90, 90, 90), -1, cv2.LINE_AA)

def meter(fr, frac, cx=W // 2, cy=1330, r=260):
    cv2.ellipse(fr, (cx, cy), (r, r), 0, 180, 360, (90, 90, 90), 6, cv2.LINE_AA)
    for k in range(11):
        a = np.pi + np.pi * k / 10
        cv2.line(fr, (int(cx + (r - 30) * np.cos(a)), int(cy + (r - 30) * np.sin(a))), (int(cx + r * np.cos(a)), int(cy + r * np.sin(a))), (150, 150, 150), 4)
    a = np.pi + np.pi * frac
    cv2.line(fr, (cx, cy), (int(cx + (r - 50) * np.cos(a)), int(cy + (r - 50) * np.sin(a))), (240, 240, 236), 9, cv2.LINE_AA)
    cv2.circle(fr, (cx, cy), 18, (240, 240, 236), -1, cv2.LINE_AA)
    blit(fr, mask('BIJLI', SEG, 34, track=6), cx, cy + 60, 1, 0.8, (170, 170, 170))

def draw(t, fi):
    fr = np.zeros((H, W, 3), np.float32) + 13
    if t < 3.2:
        remote(fr, 18, t, glow=True)
        fr[:] = fr * 0.35
        a, sc = pop(t, 0.1); big(fr, 'Papa ka AC:', 300, 90, 'Bold', a, sc)
        a, sc = pop(t, 0.6); big(fr, 'hamesha 18°C 🥶'.replace(' 🥶', ''), 430, 130, 'Black', a, sc)
        a, sc = pop(t, 1.4); big(fr, '"Jaldi thanda hoga"', 1700, 80, 'Bold', a, sc)
    elif t < 8.0:
        lt = t - 3.2
        remote(fr, 18, t, glow=True)
        big(fr, 'Ghar ka sabse bada MYTH:', 300, 70, 'Bold', 1)
        big(fr, '"18 pe jaldi thanda"', 410, 92, 'Black', 1)
        if lt > 1.6:  # stamp
            from PIL import Image as I, ImageDraw as D
            f = font(MONT, 150, 'Black'); w = int(f.getlength('GALAT')) + 80
            im = I.new('L', (w, 230), 0); d = D.Draw(im); d.rounded_rectangle((6, 6, w - 6, 224), 16, outline=255, width=12); d.text((40, 20), 'GALAT', font=f, fill=255)
            sc = 2.0 - ease_out((lt - 1.6) / 0.12)
            blit(fr, np.asarray(im), W / 2, 1000, sc, min(1, (lt - 1.6) * 8) * 0.95, RED, angle=-9)
    elif t < DROP:
        lt = t - 8.0
        big(fr, 'Sach:', 300, 90, 'Black', 1)
        lines = ['Thermostat sirf temperature', 'check karta hai.', '18 pe compressor', 'ZYADA DER chalta hai', '= zyada bill.']
        for i, ln in enumerate(lines):
            a, sc = pop(lt, 0.3 + i * 0.55); big(fr, ln, 560 + i * 140, 90 if i != 3 else 110, 'Black' if i in (3, 4) else 'Bold', a, sc)
        big(fr, '— BEE / Ministry of Power FAQ', 1400, 40, 'Medium', min(1, max(0, lt - 3) * 3), 1, (140, 140, 140))
    elif t < 18.5:
        lt = t - DROP
        temp = min(24, 20 + int(lt / 0.75))
        remote(fr, temp, t, glow=True, ytop=380)
        fr[380:1380] *= 1.0
        saved = (temp - 20) * 6
        cv2.rectangle(fr, (0, 1400), (W, H), (13, 13, 13), -1)
        meter(fr, 0.85 - 0.0085 * saved * 1.4, cy=1720, r=200)
        big(fr, 'Har +1°C ≈ 6% bijli bachat', 210, 74, 'Bold', 1)
        m = mask(f'−{saved}%', MONT, 160, 'Black'); blit(fr, m, W / 2, 1480, 1, 1 if saved else 0, ICE)
        if lt > 3.2:
            a, sc = pop(lt, 3.2); big(fr, '20°C → 24°C ≈ 24% kam bijli', 300, 62, 'Black', a, sc, ICE)
    elif t < 21.2:
        lt = t - 18.5
        a, sc = pop(lt, 0); big(fr, 'Example: AC ka bill', 640, 80, 'Bold', a, sc)
        a, sc = pop(lt, 0.4); big(fr, '₹3,000/mahina', 780, 120, 'Black', a, sc)
        a, sc = pop(lt, 1.0); big(fr, '→ ~₹720 bachat', 930, 130, 'Black', a, sc, ICE)
        a, sc = pop(lt, 1.5); big(fr, '(20→24°C pe ~24%, estimate)', 1060, 48, 'Medium', a, sc, (150, 150, 150))
    elif t < 24.0:
        lt = t - 21.2
        a, sc = pop(lt, 0); big(fr, 'Comfort: 24–25°C', 700, 100, 'Black', a, sc)
        a, sc = pop(lt, 0.5); big(fr, 'Ye Reel papa ko bhejo', 880, 96, 'Black', a, sc)
        a, sc = pop(lt, 1.0); big(fr, '(aur remote chhupa lo)', 1000, 70, 'Bold', a, sc, (170, 170, 170))
    else:
        end_card(fr, t - 24.0)
    if 0 <= t - DROP < 0.13: fr += 150 * (1 - (t - DROP) / 0.13)
    return fr

render(draw, END, MUSIC, OUT)
contact(OUT, [1.8, 4.2, 6.2, 9.6, 11.4, 12.6, 14.0, 16.5, 19.8, 22.8, 25.2], '/home/claude/reel/ep12_contact.png')
print('done')
