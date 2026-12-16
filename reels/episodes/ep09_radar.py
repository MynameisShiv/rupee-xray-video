"""EP09 — Army's offline AI Mandarin translator. Format: military radar / comms HUD. Music: darkness mystery + impact."""
import sys, numpy as np, cv2
from fx import *

OUT = sys.argv[1]; END = 27.0; DROP = 9.0
MUSIC = make_music('063894b9-leberch-darkness-mystery-355606.mp3', 1.0, 0.0, END, '/tmp/ep09.wav', impact_at=DROP)
AMBER = (0, 168, 255)  # BGR
HUDC = (200, 200, 196)
rng = np.random.default_rng(9)
BLIPS = [(rng.uniform(0, 2 * np.pi), rng.uniform(0.2, 0.92)) for _ in range(9)]
CX, CY, RR = W // 2, 700, 380

def radar(fr, t, a=1.0):
    ov = np.zeros_like(fr)
    for k in (1, 2, 3, 4): cv2.circle(ov, (CX, CY), RR * k // 4, (60, 60, 60), 2, cv2.LINE_AA)
    cv2.line(ov, (CX - RR, CY), (CX + RR, CY), (55, 55, 55), 2); cv2.line(ov, (CX, CY - RR), (CX, CY + RR), (55, 55, 55), 2)
    ang = (t * 1.6) % (2 * np.pi)
    for k in range(40):  # sweep trail
        aa = ang - k * 0.02; c = 160 * (1 - k / 40)
        cv2.line(ov, (CX, CY), (int(CX + RR * np.cos(aa)), int(CY + RR * np.sin(aa))), (c, c, c), 3, cv2.LINE_AA)
    for (ba, br) in BLIPS:
        d = (ang - ba) % (2 * np.pi); b = max(0, 1 - d / 2.5)
        if b > 0: cv2.circle(ov, (int(CX + RR * br * np.cos(ba)), int(CY + RR * br * np.sin(ba))), 9, (220 * b, 220 * b, 220 * b), -1, cv2.LINE_AA)
    fr += ov * a

def wave(fr, t, y, a=1.0, amber=False):
    xs = np.arange(120, 960, 6)
    env = 0.5 + 0.5 * np.sin(xs * 0.013 + t * 3)
    amp = (np.sin(xs * 0.09 + t * 17) * np.sin(xs * 0.031 - t * 5)) * 70 * env
    pts = np.stack([xs, y + amp], 1).astype(np.int32)
    cv2.polylines(fr, [pts], False, AMBER if amber else HUDC, 3, cv2.LINE_AA)

def hud_frame(fr, t):
    c = (150, 150, 146)
    for (x, y, dx, dy) in [(50, 150, 1, 1), (W - 50, 150, -1, 1), (50, H - 150, 1, -1), (W - 50, H - 150, -1, -1)]:
        cv2.line(fr, (x, y), (x + dx * 70, y), c, 4); cv2.line(fr, (x, y), (x, y + dy * 70), c, 4)
    blit(fr, mask('SECURE LINK · OFFLINE', MONO, 30, track=3), 70, 120, 1, 0.8, c, anchor='l')
    blit(fr, mask(f'T+{t:05.1f}s', MONO, 30), W - 260, 120, 1, 0.8, c, anchor='l')

def typed(fr, text, x, y, t, t0, size=46, color=HUDC, cps=30):
    n = int(max(0, t - t0) * cps)
    if n <= 0: return
    s = text[:n] + ('█' if n < len(text) and (int(t * 8) % 2) else '')
    blit(fr, mask(s, MONO, size), x, y, 1, 1, color, anchor='l')

def draw(t, fi):
    fr = np.zeros((H, W, 3), np.float32) + 9
    fr[::4] += 4  # scanlines
    hud_frame(fr, t)
    if t < 3.0:
        radar(fr, t, 0.5)
        a, sc = pop(t, 0.2); big(fr, 'China border pe', 1240, 90, 'Bold', a, sc)
        a, sc = pop(t, 0.8); big(fr, 'Indian Army ka', 1360, 90, 'Bold', a, sc)
        a, sc = pop(t, 1.4); big(fr, 'AI TRANSLATOR', 1500, 130, 'Black', a, sc)
    elif t < DROP:
        radar(fr, t, 0.9)
        cv2.rectangle(fr, (100, 1150), (980, 1330), (40, 40, 40), 2)
        blit(fr, mask('AUDIO IN', MONO, 28, track=3), 120, 1130, 1, 0.8, (150, 150, 150), anchor='l')
        wave(fr, t, 1240)
        typed(fr, '> INPUT : MANDARIN SPEECH', 110, 1430, t, 3.4)
        typed(fr, '> MODE  : OFFLINE, NO INTERNET', 110, 1510, t, 4.6)
        typed(fr, '> OUTPUT: HINDI / ENGLISH TEXT', 110, 1590, t, 5.9)
        typed(fr, '> STATUS: IDENTIFYING SYSTEM...', 110, 1670, t, 7.2, color=(150, 150, 150))
    elif t < 13.0:
        lt = t - DROP
        radar(fr, t, 0.25)
        m = mask('DAO BHASHA SETU', MONT, 120, 'Black')
        g = cv2.GaussianBlur(cv2.resize(m, (m.shape[1] // 4, m.shape[0] // 4)), (0, 0), 6)
        sc = (2.0 - 1.0 * ease_out(lt / 0.18)) * fit(m)
        blit(fr, cv2.resize(g, m.shape[::-1]), W / 2, 1180, sc, 0.8, AMBER)
        blit(fr, m, W / 2, 1180, sc, min(1, lt * 8), AMBER)
        a, sc2 = pop(lt, 0.6); big(fr, 'Army ka offline AI platform', 1330, 64, 'Bold', a, sc2)
    elif t < 17.0:
        lt = t - 13.0
        cv2.rectangle(fr, (100, 420), (980, 640), (40, 40, 40), 2); wave(fr, t, 530)
        blit(fr, mask('MANDARIN (bolna)', MONO, 34), 120, 395, 1, 1, (150, 150, 150), anchor='l')
        p = ease_out(lt / 0.6); yarrow = 700 + 40 * p
        cv2.arrowedLine(fr, (W // 2, 680), (W // 2, int(yarrow + 60)), AMBER, 8, tipLength=0.35)
        cv2.rectangle(fr, (100, 820), (980, 1100), (40, 40, 40), 2)
        blit(fr, mask('TEXT OUTPUT', MONO, 34), 120, 795, 1, 1, (150, 150, 150), anchor='l')
        typed(fr, 'HINDI   : ████ ███ ██████', 130, 900, t, 13.6, 44)
        typed(fr, 'ENGLISH : ████ ███ ██████', 130, 990, t, 14.3, 44)
        blit(fr, mask('(illustration)', MONO, 28), W / 2, 1140, 1, 0.6, (120, 120, 120))
        a, sc = pop(lt, 1.4); big(fr, 'Aur wapas bhi:', 1300, 80, 'Bold', a, sc)
        a, sc = pop(lt, 1.8); big(fr, 'text → Mandarin.', 1420, 100, 'Black', a, sc)
        a, sc = pop(lt, 2.4); big(fr, 'Bina internet ke.', 1540, 80, 'Bold', a, sc, AMBER)
    elif t < 21.4:
        lt = t - 17.0
        radar(fr, t, 0.2)
        a, sc = pop(lt, 0); big(fr, 'Kahan dikha?', 600, 90, 'Bold', a, sc)
        typed(fr, '> EVENT : INNO-YODDHA 2026-27', 80, 800, t, 17.4, 38)
        typed(fr, '> VENUE : MANEKSHAW CENTRE, DELHI', 80, 890, t, 18.2, 38)
        typed(fr, '> DATE  : 11 DEC 2026', 80, 980, t, 19.1, 38)
        typed(fr, '> REVIEW: ARMY CHIEF GEN. DHIRAJ SETH', 80, 1070, t, 19.7, 38)
        blit(fr, mask('Source: PTI via Deccan Herald / The Defense Post', MONT, 32, 'Medium'), W / 2, 1250, 1, 0.7, (120, 120, 120))
    elif t < 24.6:
        lt = t - 21.4
        radar(fr, t, 0.35)
        a, sc = pop(lt, 0); big(fr, 'AI ab sirf chatbot nahi.', 1250, 80, 'Bold', a, sc)
        a, sc = pop(lt, 0.5); big(fr, 'Border pe duty pe hai.', 1380, 100, 'Black', a, sc)
    else:
        end_card(fr, t - 24.6)
    if 0 <= t - DROP < 0.15: fr += 150 * (1 - (t - DROP) / 0.15)
    return fr

render(draw, END, MUSIC, OUT, grain_amt=10)
contact(OUT, [1.9, 4.2, 6.5, 8.6, 9.6, 11.8, 14.0, 16.4, 20.8, 23.4, 25.2, 26.6], '/home/claude/reel/ep09_contact.png')
print('done')
