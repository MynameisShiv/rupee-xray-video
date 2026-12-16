"""Shared toolkit for format-specific Reel renderers."""
import os
import subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
MONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
MONO_R = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
RED = (40, 45, 235)  # BGR

_f = {}
def font(path, size, var=None):
    k = (path, size, var)
    if k not in _f:
        f = ImageFont.truetype(path, size)
        if var: f.set_variation_by_name(var)
        _f[k] = f
    return _f[k]

_m = {}
def mask(text, path, size, var=None, track=0):
    k = (text, path, size, var, track)
    if k in _m: return _m[k]
    f = font(path, size, var)
    widths = [f.getlength(c) + track for c in text] if track else None
    tw = int(sum(widths)) if track else int(f.getlength(text))
    a, d = f.getmetrics()
    im = Image.new('L', (max(1, tw) + 40, a + d + 40), 0); dr = ImageDraw.Draw(im)
    if track:
        x = 20
        for c, cw in zip(text, widths): dr.text((x, 20), c, font=f, fill=255); x += cw
    else:
        dr.text((20, 20), text, font=f, fill=255)
    m = np.asarray(im)
    if len(_m) < 4000: _m[k] = m
    return m

def blit(frame, m, cx, cy, scale=1.0, alpha=1.0, color=(242, 242, 238), anchor='c', angle=0.0):
    if alpha <= 0.01 or scale <= 0.01: return
    if angle:
        h, w = m.shape; M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)
        c, s = abs(M[0, 0]), abs(M[0, 1]); nw, nh = int(h * s + w * c), int(h * c + w * s)
        M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
        m = cv2.warpAffine(m, M, (nw, nh), flags=cv2.INTER_LINEAR)
    h, w = m.shape
    nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    if (nw, nh) != (w, h):
        m = cv2.resize(m, (nw, nh), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)
    x0 = int(cx - (nw / 2 if anchor == 'c' else 20 * scale)); y0 = int(cy - nh / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + nw), min(H, y0 + nh)
    if xa >= xb or ya >= yb: return
    a = m[ya - y0:yb - y0, xa - x0:xb - x0].astype(np.float32)[..., None] * (alpha / 255)
    roi = frame[ya:yb, xa:xb]
    roi[:] = roi * (1 - a) + np.array(color, np.float32) * a

def fit(m, maxw=960):
    return min(1.0, maxw / max(1, m.shape[1] - 40))

def ease_out(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def ease_back(x):
    x = min(max(x, 0), 1); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def inr(n):
    s = str(int(n))
    if len(s) <= 3: return s
    head, tail = s[:-3], s[-3:]; parts = []
    while len(head) > 2: parts.insert(0, head[-2:]); head = head[:-2]
    if head: parts.insert(0, head)
    return ','.join(parts + [tail])

def grains(n=6, amt=9, seed=3):
    r = np.random.default_rng(seed)
    return [cv2.merge([cv2.resize((r.standard_normal((H // 2, W // 2)) * amt).astype(np.float32), (W, H))] * 3) for _ in range(n)]

def encoder(out, music):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                             '-i', '-', '-i', music, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast',
                             '-crf', '21', '-maxrate', '10M', '-bufsize', '20M', '-pix_fmt', 'yuv420p',
                             '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100',
                             '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)


# ---------- reading holds: freeze the frame at script time h for d extra seconds ----------
HOLDS = sorted((float(a), float(b)) for a, b in (p.split(':') for p in os.environ.get('HOLDS', '').split(',') if p))
def O(s):
    """script time -> output time"""
    return s + sum(d for h, d in HOLDS if h < s)
def S(o):
    """output time -> script time"""
    acc = 0.0
    for h, d in HOLDS:
        if o < h + acc: return o - acc
        if o < h + acc + d: return h
        acc += d
    return o - acc

# ---------- shared helpers for the format renderers ----------
LIB = '/home/claude/reel/music_lib/'
WHITE = (240, 240, 236)
def make_music(track, track_drop, video_drop, end, out, intro_lp=0.0, impact_at=None):
    """Cut a library track so its drop lands on video_drop; fades; optional muffled intro; optional sub-impact."""
    import subprocess, numpy as np, wave, json
    video_drop, end = O(video_drop), O(end)
    if impact_at is not None: impact_at = O(impact_at)
    if intro_lp: intro_lp = O(intro_lp)
    off = max(0.0, track_drop - video_drop)
    lead = max(0.0, video_drop - track_drop)
    af = f"atrim=start={off:.3f},asetpts=PTS-STARTPTS"
    if lead: af += f",adelay={int(lead*1000)}|{int(lead*1000)}"
    af += f",atrim=0:{end:.3f}"
    if intro_lp:
        af = (f"{af},asplit=2[a][b];[a]atrim=0:{intro_lp:.3f},lowpass=f=900,volume=1.5[i];"
              f"[b]atrim={intro_lp:.3f},asetpts=PTS-STARTPTS[r];[i][r]concat=n=2:v=0:a=1")
    try: dur = {x['file']: x['dur'] for x in json.load(open(LIB + 'library.json'))}[track]
    except Exception: dur = 1e9
    stop = min(end, dur - off + lead)
    if stop < end: print(f'WARN {track}: track ends at {stop:.1f}s, video {end:.1f}s; fading early')
    af += f",apad,atrim=0:{end:.3f},afade=t=in:d=0.25,afade=t=out:st={stop-1.5:.3f}:d=1.5"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', LIB + track, '-filter_complex', af, '-ar', '44100', '-ac', '2', out], check=True)
    if impact_at is not None:
        import soundfile as sf
        y, sr = sf.read(out); t = np.arange(int(2.0 * sr)) / sr
        boom = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(34 + 70 * np.exp(-t * 9)) / sr) * np.exp(-t * 2.2)) * 0.45
        i = int(impact_at * sr); j = min(len(y), i + len(boom)); y[i:j] += boom[:j - i, None]
        y /= max(1.0, np.abs(y).max() / 0.95); sf.write(out, y, sr)
    return out

def big(fr, text, y, size=130, var='Black', a=1.0, sc=1.0, color=WHITE, maxw=960, x=None):
    m = mask(text, MONT, size, var); blit(fr, m, W / 2 if x is None else x, y, fit(m, maxw) * sc, a, color)

def pop(t, t0, d=0.28):
    """(alpha, scale) for a pop-in starting at t0"""
    if t < t0: return 0.0, 0.0
    return min(1.0, (t - t0) * 5), ease_back((t - t0) / d)

def render(draw, end, music, out, grain_amt=8, seed=3):
    G = grains(6, grain_amt, seed)
    enc = encoder(out, music)
    for fi in range(int(O(end) * FPS)):
        t = S(fi / FPS)
        fr = draw(t, fi)
        fr += G[fi % 6]
        np.clip(fr, 0, 255, out=fr)
        enc.stdin.write(fr.astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()

def end_card(fr, lt, style='classic'):
    a = min(1, lt * 4)
    big(fr, 'RUPEE X-RAY', H / 2 - 30, 112, a=a)
    m = mask('paise ka sach, bina filter', MONT, 50, 'Medium'); blit(fr, m, W / 2, H / 2 + 70, 1, min(1, max(0, lt - 0.3) * 3), (150, 150, 150))
    if lt > 0.8:
        m = mask('Follow karo →', MONT, 60, 'Bold'); blit(fr, m, W / 2, H / 2 + 160, 1, min(1, (lt - 0.8) * 4), WHITE)

def contact(path, times, out, cols=6, w=270):
    import subprocess
    from PIL import Image
    ims = []
    for i, s in enumerate(times):
        p = f'/tmp/c_{os.getpid()}_{i:02d}.png'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s), '-i', path, '-frames:v', '1', '-vf', f'scale={w}:-1', p], check=True)
        ims.append(Image.open(p))
    rows = (len(ims) + cols - 1) // cols; ww, hh = ims[0].size
    sheet = Image.new('RGB', (ww * cols, hh * rows))
    for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * ww, (i // cols) * hh))
    sheet.save(out)
