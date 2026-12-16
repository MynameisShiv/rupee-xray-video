"""B&W kinetic-text Reel renderer. Usage: python3 render.py script.json out.mp4 music.wav
Script JSON: {"bpm":100, "scenes":[{"bar":0,"bars":1,"lines":[{"t":"text","size":150,"w":"Black","beat":0,"accent":false,"count":null}]}], "end":27.5}
"""
import json, sys, subprocess, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
MONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
INTER = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
WHITE = (242, 242, 238)
ACCENT = (40, 45, 235)  # BGR red  (#EB2D28)
GREY = (150, 150, 150)

spec = json.load(open(sys.argv[1]))
OUT, MUSIC = sys.argv[2], sys.argv[3]
BEAT = 60 / spec.get('bpm', 100); BAR = BEAT * 4
END = spec['end']
rng = np.random.default_rng(3)

_fonts = {}
def font(size, w):
    k = (size, w)
    if k not in _fonts:
        if w == 'inter':
            _fonts[k] = ImageFont.truetype(INTER, size)
        else:
            f = ImageFont.truetype(MONT, size); f.set_variation_by_name(w); _fonts[k] = f
    return _fonts[k]

def text_mask(t, size, w, track=0):
    f = font(size, w)
    if track:
        widths = [f.getlength(c) + track for c in t]; tw = int(sum(widths))
    else:
        tw = int(f.getlength(t))
    asc, desc = f.getmetrics(); h = asc + desc
    im = Image.new('L', (tw + 40, h + 40), 0); d = ImageDraw.Draw(im)
    if track:
        x = 20
        for c, cw in zip(t, widths): d.text((x, 20), c, font=f, fill=255); x += cw
    else:
        d.text((20, 20), t, font=f, fill=255)
    return np.asarray(im)

_cache = {}
def mask_cached(*a):
    if a not in _cache: _cache[a] = text_mask(*a)
    return _cache[a]

# ---------- static layers
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
vign = np.clip(1.0 - 0.75 * r ** 2.2, 0.18, 1).astype(np.float32)
base = (14 + 10 * (1 - r).clip(0, 1)).astype(np.float32)  # very dark charcoal, lighter centre
grid = np.zeros((H, W), np.float32)
grid[::90, :] = 5; grid[:, ::90] = 5
base_u8 = np.clip(base + grid, 0, 255).astype(np.uint8)
grains = [cv2.resize((rng.standard_normal((H // 2, W // 2)) * 9).astype(np.float32), (W, H)) for _ in range(6)]
vign3 = cv2.merge([vign] * 3)

def inr(n):  # Indian digit grouping: 346700 -> 3,46,700
    s = str(n)
    if len(s) <= 3: return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2: parts.insert(0, head[-2:]); head = head[:-2]
    if head: parts.insert(0, head)
    return ','.join(parts + [tail])

def ease_out(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def ease_back(x):
    x = min(max(x, 0), 1); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def blit(frame, m, cx, cy, scale, alpha, color, dx=0):
    if alpha <= 0.01 or scale <= 0.01: return
    h, w = m.shape
    nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    mm = cv2.resize(m, (nw, nh), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)
    x0, y0 = int(cx - nw / 2 + dx), int(cy - nh / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + nw), min(H, y0 + nh)
    if xa >= xb or ya >= yb: return
    a = mm[ya - y0:yb - y0, xa - x0:xb - x0].astype(np.float32)[..., None] * (alpha / 255)
    roi = frame[ya:yb, xa:xb]
    roi[:] = roi * (1 - a) + np.array(color, np.float32) * a

scenes = spec['scenes']
nframes = int(END * FPS)
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                       '-i', '-', '-i', MUSIC, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-maxrate', '10M', '-bufsize', '20M',
                       '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT],
                      stdin=subprocess.PIPE)

flash_times = [s['bar'] * BAR for s in scenes if s.get('flash')]
shake_times = [s['bar'] * BAR for s in scenes if s.get('shake')]

for fi in range(nframes):
    t = fi / FPS
    frame = cv2.cvtColor(base_u8, cv2.COLOR_GRAY2BGR).astype(np.float32)
    # x-ray scan line drifting down
    sy = int(((t * 260) % (H + 400)) - 200)
    y0, y1 = max(0, sy - 120), min(H, sy + 120)
    if y0 < y1:
        band = np.exp(-((np.arange(y0, y1) - sy) / 55.0) ** 2)[:, None, None] * 10
        frame[y0:y1] += band
    # camera shake
    shx = shy = 0
    for st in shake_times:
        if 0 <= t - st < 0.6:
            k = (1 - (t - st) / 0.6) ** 2 * 26
            shx, shy = rng.uniform(-k, k), rng.uniform(-k, k)
    for s in scenes:
        st = s['bar'] * BAR; en = st + s.get('bars', 1) * BAR
        if not (st <= t < en): continue
        lt = t - st; dur = en - st
        out = ease_out((lt - (dur - 0.14)) / 0.14)  # fast exit
        drift = 1 + 0.035 * lt / dur
        lines = s['lines']
        heights = [l['size'] * 1.18 for l in lines]
        y = H / 2 - sum(heights) / 2 + s.get('yoff', 0)
        for l, lh in zip(lines, heights):
            cy = y + lh / 2; y += lh
            appear = l.get('beat', 0) * BEAT
            p = (lt - appear) / 0.22
            if p <= 0: continue
            txt = l['t']
            if l.get('count'):
                c0, c1, cd = l['count']
                v = c0 + (c1 - c0) * ease_out((lt - appear) / cd)
                txt = l['t'].replace('{n}', inr(int(round(v))))
            m = text_mask(txt, l['size'], l.get('w', 'Black'), l.get('track', 0)) if l.get('count') else mask_cached(txt, l['size'], l.get('w', 'Black'), l.get('track', 0))
            anim = l.get('anim', 'pop')
            if anim == 'pop':
                sc = ease_back(p) * drift; al = min(1, p * 1.6)
                dx = 0
            elif anim == 'slide':
                sc = drift; al = min(1, p * 1.4); dx = (1 - ease_out(p)) * 140
            else:  # glitch
                sc = drift; al = 1 if (fi // 2) % 5 else 0.35; dx = rng.uniform(-14, 14) if (fi % 7 == 0) else 0
            sc *= min(1.0, 960 / max(1, m.shape[1] - 40))  # auto-fit long lines
            sc *= 1 - 0.25 * out; al *= 1 - out
            col = ACCENT if l.get('accent') else (GREY if l.get('dim') else WHITE)
            if l.get('accent'):  # soft glow behind accent
                g = cv2.GaussianBlur(cv2.resize(m, (m.shape[1] // 4, m.shape[0] // 4)), (0, 0), 6)
                g = cv2.resize(g, (m.shape[1], m.shape[0]))
                blit(frame, g, W / 2 + shx, cy + shy, sc * 1.05, al * 0.8, ACCENT)
            blit(frame, m, W / 2 + shx, cy + shy, sc, al, col, dx)
            if l.get('underline') and lt > appear + 0.25:
                u = ease_out((lt - appear - 0.25) / 0.3) * (1 - out)
                uw = int(m.shape[1] * sc * 0.85 * u); uy = int(cy + l['size'] * 0.78)
                cv2.rectangle(frame, (int(W / 2 - uw / 2), uy), (int(W / 2 + uw / 2), uy + 10), WHITE, -1)
    # brand tag + progress bar
    tag = mask_cached('RUPEE X-RAY', 30, 'inter', 6)
    blit(frame, tag, W / 2, 150, 1, 0.55, WHITE)
    cv2.rectangle(frame, (0, H - 14), (int(W * t / END), H - 8), (235, 235, 235), -1)
    # flash on drop
    for ft in flash_times:
        if 0 <= t - ft < 0.18: frame += (1 - (t - ft) / 0.18) * 160
    frame = frame * vign3 + cv2.merge([grains[fi % 6]] * 3)
    np.clip(frame, 0, 255, out=frame)
    ff.stdin.write(frame.astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
print('done', OUT)
