"""EP11 — Parle-G shrinkflation (friends/nostalgia). Format: school notebook doodles, blue ink. Music: energetic (playful) + impact."""
import sys, numpy as np, cv2
from fx import *

OUT = sys.argv[1]; END = 26.0; DROP = 14.0
CAV = '/home/claude/reel/fonts/Caveat.ttf'
MUSIC = make_music('b6f639ab-sub_clair-energetic-628156.mp3', 6.06, 1.5, END, '/tmp/ep11.wav', impact_at=DROP)
INK = (165, 72, 25)   # blue ink (BGR)
PEN = (55, 55, 55)    # pencil
PAPER = (232, 236, 236)
rng = np.random.default_rng(11)

def paper():
    p = np.zeros((H, W, 3), np.float32); p[:] = PAPER
    for y in range(260, H, 72): cv2.line(p, (0, y), (W, y), (215, 205, 190), 2)
    cv2.line(p, (130, 0), (130, H), (190, 190, 210), 3)
    for y in (300, 960, 1620): cv2.circle(p, (60, y), 22, (200, 200, 200), -1, cv2.LINE_AA)
    return p
BASE = paper()

def hand(fr, text, x, y, size, t, t0, dur=0.6, color=INK, anchor='c', bold=True):
    """write-on: reveal text left→right"""
    if t < t0: return
    m = mask(text, CAV, size, 'Bold' if bold else 'Regular')
    k = min(1.0, (t - t0) / dur)
    m2 = m.copy(); m2[:, int(m.shape[1] * k):] = 0
    blit(fr, m2, x, y, fit(m, 960), 1, color, anchor=anchor)

def wob(pts, fi, amp=3):
    s = np.random.default_rng(fi // 3)  # boiling line: new jitter every 3 frames
    return (pts + s.uniform(-amp, amp, pts.shape)).astype(np.int32)

def rect(fr, x0, y0, x1, y1, fi, color=PEN, th=5):
    pts = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]], np.float32)
    cv2.polylines(fr, [wob(pts, fi)], False, color, th, cv2.LINE_AA)

def packet(fr, cx, cy, w, h, fi, nbis, label=True):
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    rect(fr, x0, y0, x1, y1, fi, PEN, 6)
    if label:
        hand(fr, 'Parle-G', cx, y0 + 70, 80, 99, 0, color=PEN)
    bw = (w - 60) / max(1, nbis)
    for i in range(nbis):  # biscuits as little rounded rects
        bx = x0 + 30 + i * bw
        rect(fr, bx + 4, y0 + 140, bx + bw - 4, y1 - 30, fi + i, (120, 120, 120), 3)

def cross(fr, x, y, w, t, t0, fi):
    if t < t0: return
    k = min(1, (t - t0) / 0.25)
    pts = np.array([[x - w / 2, y + 10], [x - w / 2 + w * k, y - 10]], np.float32)
    cv2.polylines(fr, [wob(pts, fi, 2)], False, (40, 40, 200), 7, cv2.LINE_AA)

def draw(t, fi):
    fr = BASE.copy()
    if t < 3.5:
        # chai cup doodle + biscuit dunk
        cx, cy = W // 2, 1180
        cup = np.array([[cx - 170, cy - 150], [cx + 170, cy - 150], [cx + 130, cy + 150], [cx - 130, cy + 150], [cx - 170, cy - 150]], np.float32)
        cv2.polylines(fr, [wob(cup, fi)], False, PEN, 6, cv2.LINE_AA)
        cv2.ellipse(fr, (cx + 200, cy - 20), (60, 80), 0, -80, 80, PEN, 6, cv2.LINE_AA)
        for k in range(3):  # steam
            pts = np.array([[cx - 80 + k * 80, cy - 190 - j * 30 + 10 * np.sin(t * 4 + j + k)] for j in range(6)], np.float32)
            pts[:, 0] += 15 * np.sin(np.arange(6) * 1.3 + t * 3)
            cv2.polylines(fr, [pts.astype(np.int32)], False, (130, 130, 130), 4, cv2.LINE_AA)
        dip = 40 * np.sin(min(t, 3.0) * 3.2) ** 2
        rect(fr, cx - 40, cy - 420 + dip, cx + 40, cy - 230 + dip, fi, (100, 100, 100), 5)
        hand(fr, '90s kids,', W / 2, 420, 120, t, 0.2)
        hand(fr, 'chai + Parle-G yaad hai?', W / 2, 560, 100, t, 0.9, 0.9)
    elif t < 7.5:
        lt = t - 3.5
        packet(fr, W / 2, 1150, 700, 460, fi, 7)
        hand(fr, '₹5 ka packet.', W / 2, 400, 130, t, 3.6)
        hand(fr, '25+ saal tak price SAME.', W / 2, 560, 96, t, 4.6, 0.9)
        if lt > 2.4: hand(fr, '(kya baat hai Parle!)', W / 2, 1520, 70, t, 6.0, 0.6, PEN, bold=False)
    elif t < 18.0:
        hand(fr, 'Lekin packet ke andar...', W / 2, 360, 96, t, 7.6, 0.9)
        # shrinking packet: 92.5 -> 88 -> 55
        if t < 10.0: g, nb, wv = 92.5, 7, 700
        elif t < DROP: g, nb, wv = 88.0, 7, 666
        else:
            p = ease_out((t - DROP) / 0.35); g, nb, wv = 55.0, 4, 666 - (666 - 416) * p
        packet(fr, W / 2, 1180, wv, 460, fi, nb)
        hand(fr, '92.5 g', 300, 560, 100, t, 8.2, 0.4, PEN)
        if t >= 10.0:
            cross(fr, 300, 560, 230, t, 10.0, fi)
            hand(fr, '88 g', 560, 560, 100, t, 10.3, 0.4, PEN)
        if t >= 12.4: cross(fr, 560, 560, 170, t, 12.4, fi)
        if t >= DROP:
            lt = t - DROP; sc = 1.8 - 0.8 * ease_out(lt / 0.15)
            m = mask('55 g', CAV, 190, 'Bold'); blit(fr, m, 840, 570, sc, min(1, lt * 8), INK)
            cv2.ellipse(fr, (840, 575), (170, 105), -4, 0, int(360 * min(1, lt / 0.4)), INK, 7, cv2.LINE_AA)
            hand(fr, '(2021 tak)', 840, 700, 60, t, DROP + 0.5, 0.4, PEN, bold=False)
            if lt > 1.4:
                hand(fr, 'Same ₹5.', W / 2, 1560, 110, t, DROP + 1.4, 0.4)
                hand(fr, '~40% kam biscuit!', W / 2, 1690, 110, t, DROP + 2.1, 0.6)
    elif t < 21.0:
        hand(fr, 'Isse kehte hain', W / 2, 700, 100, t, 18.1)
        hand(fr, 'SHRINKFLATION', W / 2, 880, 150, t, 18.6, 0.7)
        hand(fr, 'price wahi, maal kam.', W / 2, 1060, 100, t, 19.5, 0.7, PEN)
        pts = np.array([[200, 960], [880, 950]], np.float32); cv2.polylines(fr, [wob(pts, fi, 2)], False, INK, 6, cv2.LINE_AA)
    elif t < 24.0:
        hand(fr, 'Ye Reel us school wale', W / 2, 640, 96, t, 21.1, 0.7)
        hand(fr, 'dost ko bhejo jo', W / 2, 770, 96, t, 21.6, 0.6)
        hand(fr, '5 biscuit ek saath dubata tha', W / 2, 900, 90, t, 22.1, 0.8)
        hand(fr, 'aur aadha chai mein gir jaata tha 😂'.replace(' 😂', ''), W / 2, 1030, 80, t, 22.9, 0.8, PEN, bold=False)
    else:
        fr *= 0.08; end_card(fr, t - 24.0)
    if 0 <= t - DROP < 0.12: fr += 60 * (1 - (t - DROP) / 0.12)
    return fr

render(draw, END, MUSIC, OUT, grain_amt=5)
contact(OUT, [1.6, 3.2, 5.8, 7.4, 9.0, 11.5, 13.6, 14.6, 16.8, 20.2, 23.6, 25.5], '/home/claude/reel/ep11_contact.png')
print('done')
