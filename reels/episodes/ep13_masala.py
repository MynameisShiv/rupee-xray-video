"""EP13 — Indians eat ~8g salt vs WHO <5g (family/health). Format: masala dabba top-view + kitchen scale. Music: motivation background."""
import sys, numpy as np, cv2
from fx import *

OUT = sys.argv[1]; END = 27.0; DROP = 8.0
MUSIC = make_music('013b71f1-nastelbom-motivation-motivation-background-617070.mp3', 1.95, 2.0, END, '/tmp/ep13.wav')
rng = np.random.default_rng(13)
SEG = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
# pre-render masala dabba (top view) once
D = 900
dab = np.zeros((D, D, 3), np.float32)
yy, xx = np.mgrid[0:D, 0:D].astype(np.float32); c = D / 2
r = np.sqrt((xx - c) ** 2 + (yy - c) ** 2)
steel = 150 + 60 * np.cos((np.arctan2(yy - c, xx - c)) * 2) * 0.3 + 25 * (1 - r / c)
dab[r < c - 4] = steel[r < c - 4, None]
cv2.circle(dab, (int(c), int(c)), int(c - 6), (200, 200, 200), 6, cv2.LINE_AA)
BOWLS = [(c, c, 'NAMAK')] + [(c + 270 * np.cos(a), c + 270 * np.sin(a), n) for a, n in zip(np.linspace(0, 2 * np.pi, 7)[:-1], ['HALDI', 'MIRCH', 'JEERA', 'RAI', 'DHANIYA', 'GARAM M.'])]
TONES = {'NAMAK': 245, 'HALDI': 175, 'MIRCH': 95, 'JEERA': 120, 'RAI': 60, 'DHANIYA': 140, 'GARAM M.': 80}
for (bx, by, n) in BOWLS:
    rr = np.sqrt((xx - bx) ** 2 + (yy - by) ** 2)
    tex = TONES[n] + rng.normal(0, 14, (D, D)).astype(np.float32)
    inside = rr < 112
    dab[inside] = np.clip(tex[inside], 0, 255)[:, None]
    cv2.circle(dab, (int(bx), int(by)), 116, (215, 215, 215), 8, cv2.LINE_AA)

def dabba(fr, ang, cx=W // 2, cy=1150, scale=1.0, hi=False):
    M = cv2.getRotationMatrix2D((c, c), ang, scale)
    rot = cv2.warpAffine(dab, M, (D, D))
    msk = (np.sqrt((xx - c) ** 2 + (yy - c) ** 2) < (c - 2) * scale).astype(np.float32)[..., None]
    x0, y0 = int(cx - c), int(cy - c)
    roi = fr[y0:y0 + D, x0:x0 + D]
    roi[:] = roi * (1 - msk) + rot * msk
    if hi:
        cv2.circle(fr, (cx, cy), int(122 * scale), RED, 7, cv2.LINE_AA)
        blit(fr, mask('NAMAK', MONT, 44, 'Black'), cx, cy, 1, 1, (30, 30, 30))

def scale_disp(fr, g, y=1250):
    cv2.rectangle(fr, (190, y - 210), (890, y + 260), (200, 200, 198), -1)
    cv2.rectangle(fr, (290, y - 120), (790, y + 70), (35, 40, 35), -1)
    col = RED if g > 5.0 else (190, 215, 185)
    m = mask(f'{g:4.1f} g', SEG, 130); blit(fr, m, W / 2, y - 25, fit(m, 460), 1, col)
    cv2.line(fr, (190, y + 140), (890, y + 140), (160, 160, 160), 4)
    blit(fr, mask('KITCHEN SCALE', SEG, 30, track=4), W / 2, y + 200, 1, 0.7, (90, 90, 90))

def tick(fr, x, y, k):
    pts = np.array([[x, y], [x + 22, y + 26], [x + 62, y - 28]], np.float32)
    n = 1 + int(2 * min(1, k)); cv2.polylines(fr, [pts[:n + 1].astype(np.int32)], False, (240, 240, 236), 9, cv2.LINE_AA)

def draw(t, fi):
    fr = np.zeros((H, W, 3), np.float32) + 12
    if t < 3.4:
        dabba(fr, t * 12)
        a, sc = pop(t, 0.1); big(fr, 'Ghar ka khana healthy hai...', 330, 76, 'Bold', a, sc)
        a, sc = pop(t, 1.9); big(fr, 'par NAMAK?', 470, 150, 'Black', a, sc)
    elif t < DROP:
        lt = t - 3.4
        dabba(fr, 40 + lt * 4, hi=True)
        a, sc = pop(lt, 0); big(fr, 'WHO limit (adults):', 300, 70, 'Bold', a, sc)
        a, sc = pop(lt, 0.4); big(fr, '5 g/din se KAM', 430, 130, 'Black', a, sc)
        a, sc = pop(lt, 1.2); big(fr, '≈ ek teaspoon se thoda kam', 1780, 62, 'Bold', a, sc, (190, 190, 190))
    elif t < 13.4:
        lt = t - DROP
        g = 8.0 * ease_out(lt / 2.2)
        a, sc = pop(lt, 0); big(fr, 'Average Indian khaata hai:', 330, 74, 'Bold', a, sc)
        scale_disp(fr, g)
        if lt > 2.4:
            a, sc = pop(lt, 2.4); big(fr, 'Mard 8.9 g · Aurat 7.1 g', 1640, 64, 'Bold', a, sc)
            a, sc = pop(lt, 2.8); big(fr, 'ICMR-NCDIR national survey (Sci. Reports, 2023)', 1740, 34, 'Medium', a, sc, (140, 140, 140))
    elif t < 16.2:
        lt = t - 13.4
        scale_disp(fr, 8.0); fr *= 0.3
        a, sc = pop(lt, 0); big(fr, 'Limit se', 820, 100, 'Bold', a, sc)
        a, sc = pop(lt, 0.3); big(fr, '~60% ZYADA', 980, 160, 'Black', a, sc, RED)
    elif t < 22.4:
        lt = t - 16.2
        big(fr, 'Chhote badlav:', 380, 100, 'Black', min(1, lt * 4))
        tips = [('Upar se namak?', 'pehle chakh lo'), ('Achaar, papad, namkeen', '= chhupa namak'), ("Packet pe 'sodium'", 'check karo')]
        for i, (l1, l2) in enumerate(tips):
            ti = 0.5 + i * 1.5
            if lt > ti:
                y = 640 + i * 330
                tick(fr, 110, y + 20, (lt - ti) / 0.3)
                a, sc = pop(lt, ti + 0.15)
                m = mask(l1, MONT, 72, 'Black'); blit(fr, m, 220, y, fit(m, 800) * sc, a, WHITE, anchor='l')
                m = mask(l2, MONT, 60, 'Medium'); blit(fr, m, 220, y + 95, fit(m, 800), a, (170, 170, 170), anchor='l')
    elif t < 24.8:
        lt = t - 22.4
        dabba(fr, 80 + lt * 10, scale=0.6, cy=1250)
        a, sc = pop(lt, 0); big(fr, 'Ye Reel family group', 520, 96, 'Black', a, sc)
        a, sc = pop(lt, 0.3); big(fr, 'mein bhejo.', 640, 96, 'Black', a, sc)
        big(fr, 'General info. BP/kidney issue ho to doctor se poochho.', 1720, 34, 'Medium', min(1, lt * 3), 1, (140, 140, 140))
    else:
        end_card(fr, t - 24.8)
    if 0 <= t - DROP < 0.12: fr += 120 * (1 - (t - DROP) / 0.12)
    return fr

render(draw, END, MUSIC, OUT)
contact(OUT, [1.2, 3.0, 5.5, 7.6, 9.2, 11.5, 14.8, 17.5, 20.5, 23.6, 26.0], '/home/claude/reel/ep13_contact.png')
print('done')
