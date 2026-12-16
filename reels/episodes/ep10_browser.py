"""EP10 — Goa lost ₹70 crore to cybercrime. Format: browser with fake-site tabs getting BLOCKED. Music: energetic motivational (drop synced)."""
import sys, numpy as np, cv2
from fx import *

OUT = sys.argv[1]; END = 28.0; DROP = 15.0
MUSIC = make_music('fa96507c-atlasaudio-energetic-motivational-645983.mp3', 20.27, DROP, END, '/tmp/ep10.wav')
INTER = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
INTERB = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
SITES = [  # (domain, scam type, headline, sub)
    ('goa-luxury-villa-deal.xyz', 'FAKE HOTEL BOOKING', 'Sea-view villa ₹999/night', 'Pay advance now →'),
    ('nifty-profit-pro.app', 'FAKE INVESTMENT APP', '+300% returns guaranteed', 'Withdraw: "processing..."'),
    ('cbi-verify-case.online', 'DIGITAL ARREST', 'Aap par case darj hai', 'Video call pe raho, transfer karo'),
    ('bank-kyc-update.link', 'OTP / PHISHING', 'KYC expired! Enter OTP', '[ _ _ _ _ _ _ ]'),
]
WX0, WX1, WY0, WY1 = 60, 1020, 420, 1380

def window(fr, t, idx, p):
    cv2.rectangle(fr, (WX0, WY0), (WX1, WY1), (28, 28, 28), -1)
    cv2.rectangle(fr, (WX0, WY0), (WX1, WY0 + 150), (40, 40, 40), -1)
    for k, c in enumerate([(90, 90, 230), (80, 190, 230), (100, 200, 100)]):
        cv2.circle(fr, (WX0 + 40 + k * 40, WY0 + 36), 11, (90, 90, 90), -1, cv2.LINE_AA)
    for i in range(min(idx + 1, 4)):  # tabs
        x = WX0 + 160 + i * 200
        cv2.rectangle(fr, (x, WY0 + 14), (x + 190, WY0 + 62), (52, 52, 52) if i == idx else (36, 36, 36), -1)
        blit(fr, mask(SITES[i][0][:14] + '…', INTER, 24), x + 14, WY0 + 38, 1, 0.9, (190, 190, 190), anchor='l')
    cv2.rectangle(fr, (WX0 + 24, WY0 + 82), (WX1 - 24, WY0 + 132), (22, 22, 22), -1)
    dom = SITES[idx][0]; n = int(len(dom) * min(1, p * 2.5))
    blit(fr, mask('🔒 '.replace('🔒 ', '') + dom[:n], MONO, 32), WX0 + 50, WY0 + 107, 1, 1, (210, 210, 206), anchor='l')
    _, typ, h1, h2 = SITES[idx]
    a = min(1, max(0, p - 0.25) * 4)
    cv2.rectangle(fr, (WX0 + 60, WY0 + 260), (WX1 - 60, WY0 + 620), (44, 44, 44), -1)
    m = mask(h1, INTERB, 62); blit(fr, m, W / 2, WY0 + 380, fit(m, 820), a, (240, 240, 236))
    m = mask(h2, INTER, 44); blit(fr, m, W / 2, WY0 + 480, fit(m, 820), a, (170, 170, 170))
    cv2.rectangle(fr, (W // 2 - 170, WY0 + 690), (W // 2 + 170, WY0 + 780), (70, 70, 70), -1)
    blit(fr, mask('CONTINUE', INTERB, 40), W / 2, WY0 + 735, 1, a, (240, 240, 236))
    # scam-type pill
    m = mask(typ, MONO, 40, track=3); w = m.shape[1]
    cv2.rectangle(fr, (int(W / 2 - w / 2 - 10), WY1 + 60), (int(W / 2 + w / 2 + 10), WY1 + 140), (235, 235, 230), -1)
    blit(fr, m, W / 2, WY1 + 100, 1, a, (20, 20, 20))

def stamp(fr, text, cx, cy, lt, size=110, angle=-8):
    sc = 2.0 - 1.0 * ease_out(lt / 0.12)
    from PIL import Image as I, ImageDraw as D
    f = font(MONT, size, 'Black'); w = int(f.getlength(text)) + 80
    im = I.new('L', (w, size + 80), 0); d = D.Draw(im)
    d.rounded_rectangle((6, 6, w - 6, size + 74), 14, outline=255, width=9); d.text((40, 22), text, font=f, fill=255)
    blit(fr, np.asarray(im), cx, cy, sc, min(1, lt * 8) * 0.92, RED, angle=angle)

def draw(t, fi):
    fr = np.zeros((H, W, 3), np.float32) + 11
    if t < 3.2:
        a, sc = pop(t, 0.2); big(fr, 'Goa walon ke', 720, 96, 'Bold', a, sc)
        v = int(70 * ease_out((t - 0.7) / 0.9)) if t > 0.7 else 0
        a, sc = pop(t, 0.7); big(fr, f'₹{v} CRORE', 880, 180, 'Black', a, sc)
        a, sc = pop(t, 1.5); big(fr, 'cyber thug le gaye.', 1040, 96, 'Bold', a, sc)
        a, sc = pop(t, 2.0); big(fr, 'Sirf 2026 mein.', 1150, 66, 'Medium', a, sc, (160, 160, 160))
    elif t < 7.0:
        lt = t - 3.2
        v = int(5700 * ease_out(lt / 1.0))
        a, sc = pop(lt, 0); big(fr, f'~{inr(v)} log', 780, 160, 'Black', a, sc)
        a, sc = pop(lt, 0.4); big(fr, 'shikaar bane', 920, 90, 'Bold', a, sc)
        a, sc = pop(lt, 1.4); big(fr, 'Har din 20–25 nayi complaints', 1120, 66, 'Bold', a, sc, (190, 190, 190))
    elif t < 20.0:
        if t < DROP:
            idx = min(3, int((t - 7.0) / 2.0)); p = ((t - 7.0) % 2.0) / 2.0
            big(fr, 'Trap kaise lagta hai?', 260, 86, 'Black', min(1, (t - 7) * 4))
            window(fr, t, idx, p if (t - 7.0) < 8.0 else 1.0)
        else:
            lt = t - DROP
            window(fr, t, 3, 1.0); fr[WY0:WY1 + 160] *= 0.45
            for i in range(4):
                if lt > i * 0.22: stamp(fr, 'BLOCKED', W / 2 + (i % 2) * 120 - 60, WY0 + 160 + i * 230, lt - i * 0.22, 96, -8 + i * 4)
            big(fr, 'Goa Police ne block kiye:', 260, 70, 'Bold', 1)
            stats = [(814, 'fake websites'), (722, 'social media accounts'), (1717, 'SIM cards')]
            for i, (n, lab) in enumerate(stats):
                ti = 1.0 + i * 0.7
                if lt > ti:
                    v = int(n * ease_out((lt - ti) / 0.6))
                    cv2.rectangle(fr, (100, 1450 + i * 140 - 60), (980, 1450 + i * 140 + 60), (14, 14, 14), -1)
                    blit(fr, mask(inr(v), MONT, 96, 'Black'), 130, 1450 + i * 140, 1, 1, WHITE, anchor='l')
                    blit(fr, mask(lab, MONT, 50, 'Bold'), 470, 1450 + i * 140, 1, 1, (180, 180, 180), anchor='l')
    elif t < 23.0:
        lt = t - 20.0
        a, sc = pop(lt, 0); big(fr, 'Har victim ka average', 760, 80, 'Bold', a, sc)
        a, sc = pop(lt, 0.4); big(fr, '≈ ₹1.2 lakh', 910, 170, 'Black', a, sc)
        a, sc = pop(lt, 1.0); big(fr, '(₹70 crore ÷ ~5,700 log)', 1050, 50, 'Medium', a, sc, (150, 150, 150))
    elif t < 26.0:
        lt = t - 23.0
        a, sc = pop(lt, 0); big(fr, 'Fraud hua? Turant call:', 700, 80, 'Bold', a, sc)
        a, sc = pop(lt, 0.4)
        m = mask('1930', MONT, 300, 'Black'); blit(fr, m, W / 2, 900, sc, a, WHITE)
        a, sc = pop(lt, 0.9); big(fr, 'ya cybercrime.gov.in', 1090, 66, 'Bold', a, sc)
        blit(fr, mask('Source: Goa DGP Alok Kumar, via Indian Masterminds (1 Dec 2026)', MONT, 30, 'Medium'), W / 2, 1250, 1, 0.7, (120, 120, 120))
    else:
        end_card(fr, t - 26.0)
    if 0 <= t - DROP < 0.15: fr += 160 * (1 - (t - DROP) / 0.15)
    return fr

render(draw, END, MUSIC, OUT)
contact(OUT, [1.8, 5.0, 7.9, 9.8, 11.9, 13.9, 15.3, 16.5, 18.5, 21.5, 24.5, 27.2], '/home/claude/reel/ep10_contact.png')
print('done')
