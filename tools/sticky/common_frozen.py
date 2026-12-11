# Curiositea 2D reel renderer v4 (Dec 2026)
# Changes vs v3: natural voice pacing (no speed-up, only long gaps trimmed), warmer and
# brighter lighting (warm glow + bloom), softer music and effects, readable outlined captions,
# hook visible from frame 0. Pillow + numpy + ffmpeg.
import os, sys, math, wave, subprocess
from contextlib import contextmanager
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H, FPS, SS = 1080, 1920, 30, 2
REG_Y0, REG_H = 460, 1300          # scene region on screen
GROUND = 1040                        # platform top, region coords
STEP = 1080
SCN = 1.3

# warm palette
PLUM = (52, 30, 78); INDIGO = (30, 28, 72); WARM = (110, 52, 70)
GOLD = (246, 188, 82); CREAM = (250, 240, 224); DARK = (28, 16, 40)
ROSE = (236, 112, 128); TEAL = (88, 198, 186); SKY = (120, 170, 240)
RED = (214, 64, 64); GREEN = (84, 160, 96); GREY = (140, 130, 160); LILAC = (160, 120, 210)
WHITE = (255, 255, 255); BLACK = (12, 10, 16); WOOD = (196, 140, 88); FALU = (168, 46, 40)
SNOW = (236, 240, 252); FLAME = (255, 196, 90); SKIN = (240, 200, 172)

_FD = next((d for d in (os.environ.get('INTER_DIR', ''), '/usr/share/fonts/opentype/inter', '/home/user/fonts')
            if d and os.path.exists(os.path.join(d, 'Inter-ExtraBold.otf'))), '/usr/share/fonts/opentype/inter')
FONTS = {k: os.path.join(_FD, 'Inter-%s.otf' % k) for k in ('ExtraBold', 'Bold', 'SemiBold', 'Medium')}
_F = {}
def font(size, weight='ExtraBold'):
    size = max(6, int(round(size))); key = (size, weight)
    if key not in _F:
        _F[key] = ImageFont.truetype(FONTS.get(weight, FONTS['ExtraBold']), size)
    return _F[key]

def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def eio(x): x = clamp(x); return 0.5 - 0.5 * math.cos(math.pi * x)
def back(x):
    x = clamp(x); c = 1.4
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def pop(t, t0, d=0.45): return 0.0 if t < t0 else back((t - t0) / d)
def fin(t, t0, d=0.35): return 0.0 if t < t0 else ease((t - t0) / d)
def lerp(a, b, k): return a + (b - a) * k
def mix(c1, c2, k): return tuple(int(lerp(a, b, k)) for a, b in zip(c1, c2))

class Pt:
    def __init__(s, img, ox=0.0, oy=0.0):
        s.d = ImageDraw.Draw(img, 'RGBA')
        s.st = [(ox * SS, oy * SS, float(SS), 1.0)]
    @contextmanager
    def at(s, x, y, sc=1.0, a=1.0):
        tx, ty, k, al = s.st[-1]
        s.st.append((tx + x * k, ty + y * k, k * sc, al * a))
        try: yield
        finally: s.st.pop()
    def P(s, x, y):
        tx, ty, k, _ = s.st[-1]; return (tx + x * k, ty + y * k)
    def k(s): return s.st[-1][2]
    def c(s, col, a=1.0):
        if col is None: return None
        al = s.st[-1][3] * a
        base = col[3] if len(col) == 4 else 255
        return (col[0], col[1], col[2], int(clamp(base * al / 255.0) * 255))
    def wid(s, w): return max(1, int(round(w * s.k()))) if w else 0
    def rect(s, x0, y0, x1, y1, fill=None, r=0, ol=None, w=0, a=1.0):
        if s.st[-1][3] * a <= 0.01: return
        p0, p1 = s.P(min(x0, x1), min(y0, y1)), s.P(max(x0, x1), max(y0, y1))
        rr = min(r * s.k(), (p1[0] - p0[0]) / 2, (p1[1] - p0[1]) / 2)
        s.d.rounded_rectangle([p0, p1], radius=max(0, rr), fill=s.c(fill, a), outline=s.c(ol, a), width=s.wid(w))
    def ell(s, cx, cy, rx, ry, fill=None, ol=None, w=0, a=1.0):
        if s.st[-1][3] * a <= 0.01 or rx <= 0 or ry <= 0: return
        s.d.ellipse([s.P(cx - rx, cy - ry), s.P(cx + rx, cy + ry)], fill=s.c(fill, a), outline=s.c(ol, a), width=s.wid(w))
    def circ(s, cx, cy, r, **kw): s.ell(cx, cy, r, r, **kw)
    def poly(s, pts, fill=None, ol=None, w=0, a=1.0):
        if s.st[-1][3] * a <= 0.01: return
        s.d.polygon([s.P(*q) for q in pts], fill=s.c(fill, a), outline=s.c(ol, a), width=s.wid(w))
    def line(s, pts, col, w=4, a=1.0):
        if s.st[-1][3] * a <= 0.01: return
        q = [s.P(*p) for p in pts]
        s.d.line(q, fill=s.c(col, a), width=s.wid(w), joint='curve')
        rr = s.wid(w) / 2.0
        if rr > 1.5:
            for p in (q[0], q[-1]):
                s.d.ellipse([p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr], fill=s.c(col, a))
    def arc(s, cx, cy, r, a0, a1, col, w=4, a=1.0):
        if s.st[-1][3] * a <= 0.01: return
        s.d.arc([s.P(cx - r, cy - r), s.P(cx + r, cy + r)], a0, a1, fill=s.c(col, a), width=s.wid(w))
    def text(s, x, y, txt, size, col, anchor='mm', weight='ExtraBold', a=1.0):
        if s.st[-1][3] * a <= 0.01: return
        s.d.text(s.P(x, y), txt, font=font(size * s.k(), weight), fill=s.c(col, a), anchor=anchor)
    def glow(s, x, y, r, col=FLAME, a=1.0, rings=6):
        # soft radial glow from stacked translucent circles
        for i in range(rings, 0, -1):
            rr = r * i / rings
            s.circ(x, y, rr, fill=col + (int(26 * a),) if len(col) == 3 else col)

def tw(txt, size, weight='ExtraBold'): return font(size, weight).getlength(txt)

LABELS = []; EXTRA = []
CUR = {'start': 0.0, 'prepass': False}

def label(p, t, t0, x, y, txt, tx=None, ty=None, size=34, col=GOLD, tcol=DARK):
    if CUR['prepass']:
        LABELS.append(CUR['start'] + t0); return
    k = pop(t, t0, 0.5)
    if k <= 0: return
    a = fin(t, t0, 0.25)
    if tx is not None:
        p.line([(tx, ty), (x, y)], col, w=3, a=a * 0.9)
        p.circ(tx, ty, 7, fill=col, a=a)
    with p.at(x, y, k, a):
        wdt = tw(txt, size) / 2 + 24; h = size * 0.9
        p.rect(-wdt + 3, -h + 6, wdt + 3, h + 6, fill=(0, 0, 0, 90), r=h)
        p.rect(-wdt, -h, wdt, h, fill=col, r=h)
        p.text(0, 1, txt, size, tcol)

def sfx(t0, kind='pop'):
    if CUR['prepass']:
        if kind == 'pop': LABELS.append(CUR['start'] + t0)
        else: EXTRA.append((CUR['start'] + t0, kind))

def platform(p, rx=400, ry=74, col=(98, 62, 126)):
    p.ell(0, 44, rx + 24, ry + 20, fill=(0, 0, 0, 70))
    p.ell(0, 26, rx, ry, fill=(62, 38, 88))
    p.rect(-rx, 0, rx, 26, fill=(62, 38, 88))
    p.ell(0, 0, rx, ry, fill=col)
    p.ell(0, -6, rx * 0.8, ry * 0.6, fill=(255, 210, 150, 26))
    p.ell(0, 0, rx, ry, ol=GOLD, w=3, a=0.9)

def snowground(p, rx=400, ry=74):
    p.ell(0, -4, rx - 14, ry - 10, fill=SNOW, a=0.92)
    p.ell(-80, -14, rx * 0.45, ry * 0.35, fill=WHITE, a=0.6)

def shadow(p, x, y, rx, ry=None):
    p.ell(x, y, rx, ry or rx * 0.18, fill=(0, 0, 0, 70))

def flame(p, x, y, s=1.0, t=0.0, seed=0):
    f = 1 + 0.12 * math.sin(t * 11 + seed * 1.7) + 0.06 * math.sin(t * 17 + seed)
    with p.at(x, y, s):
        p.circ(0, -12, 34 * f, fill=(255, 190, 90, 40))
        p.circ(0, -12, 20 * f, fill=(255, 200, 110, 70))
        p.poly([(0, -36 * f), (9, -10), (0, 2), (-9, -10)], fill=FLAME)
        p.poly([(0, -22 * f), (4, -8), (0, 0), (-4, -8)], fill=(255, 248, 220))

def candle(p, x, y, h=44, w=10, t=0.0, seed=0, s=1.0):
    with p.at(x, y, s):
        p.rect(-w / 2, -h, w / 2, 0, fill=(252, 246, 236), r=3)
        flame(p, 0, -h - 2, 0.8, t, seed)

def lucia(p, x, y, sc=1.0, t=0.0, a=1.0, hair=(214, 170, 92), sash=RED, hold_candle=True):
    """girl in white gown with candle crown"""
    with p.at(x, y, sc, a):
        shadow(p, 0, 2, 70, 12)
        p.poly([(-34, -150), (34, -150), (66, 0), (-66, 0)], fill=WHITE)
        p.poly([(-34, -150), (-4, -150), (-30, 0), (-66, 0)], fill=(232, 232, 244))
        p.poly([(-30, -112), (30, -112), (33, -96), (-33, -96)], fill=sash)
        p.poly([(18, -100), (30, -100), (40, -40), (26, -40)], fill=sash)
        p.circ(0, -182, 34, fill=SKIN)
        p.ell(0, -198, 37, 22, fill=hair)
        p.poly([(-36, -196), (-30, -150), (-22, -190)], fill=hair)
        p.poly([(36, -196), (30, -150), (22, -190)], fill=hair)
        p.circ(-11, -180, 3.5, fill=DARK); p.circ(11, -180, 3.5, fill=DARK)
        p.arc(0, -174, 9, 30, 150, DARK, w=3)
        p.circ(-20, -170, 6, fill=(240, 150, 150, 120)); p.circ(20, -170, 6, fill=(240, 150, 150, 120))
        # lingonberry wreath + candles
        p.ell(0, -214, 42, 11, fill=(54, 120, 70))
        for j in (-30, -12, 8, 26):
            p.circ(j, -212, 4, fill=RED)
        for j, cx in enumerate((-32, -16, 0, 16, 32)):
            hh = 30 if cx == 0 else 24
            candle(p, cx, -218, h=hh, w=8, t=t, seed=j, s=1.0)
        if hold_candle:
            p.rect(-8, -92, 8, -60, fill=SKIN, r=6)
            candle(p, 0, -88, h=40, w=11, t=t, seed=9)

def person(p, x, y, sc=1.0, col=TEAL, skin=SKIN, hair=(70, 45, 30), a=1.0):
    with p.at(x, y, sc, a):
        shadow(p, 0, 2, 44, 9)
        p.rect(-30, -120, 30, -10, fill=col, r=24)
        p.rect(-22, -20, -6, 0, fill=DARK, r=6); p.rect(6, -20, 22, 0, fill=DARK, r=6)
        p.circ(0, -150, 30, fill=skin)
        p.ell(0, -168, 31, 16, fill=hair)
        p.circ(-10, -150, 3.5, fill=DARK); p.circ(10, -150, 3.5, fill=DARK)
        p.arc(0, -146, 10, 30, 150, DARK, w=3)

def teacup(p, x, y, sc=1.0, t=0.0, a=1.0):
    with p.at(x, y, sc, a):
        p.ell(0, 0, 150, 26, fill=(205, 150, 50))
        p.ell(0, -6, 130, 20, fill=GOLD)
        p.poly([(-110, -150), (110, -150), (90, -30), (60, -14), (-60, -14), (-90, -30)], fill=GOLD)
        p.ell(0, -150, 110, 22, fill=(120, 70, 40))
        p.ell(0, -150, 110, 22, ol=(255, 225, 150), w=4)
        p.arc(118, -100, 34, -80, 100, GOLD, w=16)
        p.text(0, -270 + 6 * math.sin(t * 2.2), '?', 150, CREAM, a=0.92)
        p.arc(-30, -210, 26, 200, 330, CREAM, w=6, a=0.5 + 0.2 * math.sin(t * 3))

# ---------------------------------------------------------------- audio
def read_wav(path):
    w = wave.open(path); sr = w.getframerate(); ch = w.getnchannels()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    if ch > 1: x = x.reshape(-1, ch).mean(1)
    return x, sr

def write_wav(path, x, sr):
    y = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.tobytes()); w.close()

def trim_long_pauses(x, sr, max_gap=0.65, keep=0.52, rel_db=-42):
    """v4: keep natural breathing. Only gaps longer than max_gap are shortened to keep.
    Leading/trailing silence trimmed. Returns audio and time map."""
    fr = int(0.01 * sr); n = len(x) // fr
    rms = np.sqrt(np.mean(x[:n * fr].reshape(n, fr) ** 2, 1)) + 1e-9
    db = 20 * np.log10(rms); sil = db < (db.max() + rel_db)
    runs = []; i = 0
    while i < n:
        if sil[i]:
            j = i
            while j < n and sil[j]: j += 1
            runs.append((i, j)); i = j
        else: i += 1
    segs = []; cur = 0
    for (a, b) in runs:
        L = (b - a) * 0.01
        if a == 0: cut_a, cut_b = 0, max(0, b * fr - int(0.03 * sr))
        elif b >= n: cut_a, cut_b = a * fr + int(0.12 * sr), len(x)
        elif L > max_gap: cut_a, cut_b = a * fr + int(keep / 2 * sr), b * fr - int(keep / 2 * sr)
        else: continue
        if cut_b > cut_a: segs.append((cur, cut_a)); cur = cut_b
    segs.append((cur, len(x)))
    segs = [(a, b) for a, b in segs if b > a]
    out = []; m = []; o = 0; fade = int(0.006 * sr)
    for a, b in segs:
        seg = x[a:b].copy()
        if len(seg) > 2 * fade:
            seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
        out.append(seg); m.append((a / sr, b / sr, o / sr)); o += b - a
    return np.concatenate(out), m

def map_t(t, m):
    for a, b, o in m:
        if t < a: return o
        if t <= b: return o + (t - a)
    a, b, o = m[-1]; return o + (b - a)

def resample(inp, outp, tempo=1.0):
    af = ['aresample=44100']
    if abs(tempo - 1.0) > 1e-3: af.append('atempo=%.4f' % tempo)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', inp, '-af', ','.join(af), '-ac', '1', outp], check=True)

def synth_music(total, sr=44100, bpm=72, seed=1):
    """soft, warm bed: slow pad + gentle music-box notes. Quieter top end than v3."""
    t = np.arange(int(total * sr)) / sr
    out = np.zeros_like(t)
    beat = 60.0 / bpm; bar = 4 * beat
    def hz(m): return 440.0 * 2 ** ((m - 69) / 12.0)
    chords = [[48, 55, 60, 64], [45, 52, 57, 60], [41, 48, 53, 57], [43, 50, 55, 59]]
    nbars = int(total / bar) + 1
    for bi in range(nbars):
        ch = chords[bi % 4]; t0 = bi * bar
        a0, a1 = int(t0 * sr), min(len(t), int((t0 + bar + 1.0) * sr))
        if a0 >= len(t): break
        tt = t[a0:a1] - t0
        env = np.minimum(1, tt / 0.9) * np.exp(-np.maximum(0, tt - bar) / 0.5)
        pad = np.zeros_like(tt)
        for mnote in ch[1:]:
            f = hz(mnote)
            pad += np.sin(2 * np.pi * f * tt) + 0.6 * np.sin(2 * np.pi * f * 1.004 * tt) + 0.08 * np.sin(4 * np.pi * f * tt)
        out[a0:a1] += 0.06 * env * pad
        bass = np.sin(2 * np.pi * hz(ch[0] - 12) * tt) * np.exp(-tt / 2.0) * np.minimum(1, tt / 0.05)
        out[a0:a1] += 0.12 * bass
        notes = [ch[1] + 24, ch[3] + 24, ch[2] + 24, ch[3] + 24]
        for k2, mn in enumerate(notes):
            s0 = t0 + k2 * beat
            b0, b1 = int(s0 * sr), min(len(t), int((s0 + 1.2) * sr))
            if b0 >= len(t): break
            u = t[b0:b1] - s0; f = hz(mn)
            note = (np.sin(2 * np.pi * f * u) + 0.2 * np.sin(2 * np.pi * 3 * f * u) * np.exp(-u / 0.1)) * np.exp(-u / 0.45) * np.minimum(1, u / 0.004)
            out[b0:b1] += 0.045 * note
    fade = np.minimum(1, t / 0.8) * np.minimum(1, (total - t) / 1.2)
    out *= np.clip(fade, 0, 1)
    # gentle low-pass for warmth
    k = np.ones(6) / 6; out = np.convolve(out, k, 'same')
    return out / (np.abs(out).max() + 1e-9) * 0.5

def synth_fx(total, pops, extras, sr=44100):
    out = np.zeros(int(total * sr))
    def add(t0, sig):
        a = int(t0 * sr)
        if a < 0 or a >= len(out): return
        b = min(len(out), a + len(sig)); out[a:b] += sig[:b - a]
    u = np.arange(int(0.14 * sr)) / sr
    popsig = (np.sin(2 * np.pi * (420 + 900 * u) * u)) * np.exp(-u / 0.04) * 0.22   # softer, lower pop
    for t0 in sorted(set(round(x, 2) for x in pops)): add(t0, popsig)
    rng = np.random.default_rng(3)
    for t0, kind in extras:
        if kind == 'whoosh':
            n = int(0.6 * sr); v = rng.standard_normal(n); v = np.convolve(v, np.ones(60) / 60, 'same')
            env = np.sin(np.linspace(0, np.pi, n)) ** 2; add(t0 - 0.25, v * env * 0.18)
        elif kind == 'chime':
            u2 = np.arange(int(1.6 * sr)) / sr
            sig = sum(np.sin(2 * np.pi * f * u2) * g for f, g in ((1046.5, 0.5), (1568, 0.3), (2093, 0.15)))
            add(t0, sig * np.exp(-u2 / 0.6) * 0.25)
        elif kind == 'stamp':
            u2 = np.arange(int(0.25 * sr)) / sr
            add(t0, (np.sin(2 * np.pi * 90 * u2) + 0.3 * rng.standard_normal(len(u2)) * np.exp(-u2 / 0.02)) * np.exp(-u2 / 0.07) * 0.35)
    return out

# ---------------------------------------------------------------- captions
def build_chunks(words, maxw=4, maxc=22):
    chunks = []; cur = []
    for i, w in enumerate(words):
        if not w['d']: continue
        cur.append(i)
        txt = ' '.join(words[j]['d'] for j in cur)
        end = w['d'][-1] in '.,?!:;|'
        if end or len(cur) >= maxw or len(txt) >= maxc:
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    out = []
    for c in chunks:
        if out and len(c) == 1 and len(out[-1]) <= 3 and words[out[-1][-1]]['d'][-1] not in '.?!|':
            out[-1] = out[-1] + c
        else: out.append(c)
    return out

def draw_caption(img, words, chunks, t, size=68, yc=390):
    d = ImageDraw.Draw(img, 'RGBA')
    active = None
    for ci, c in enumerate(chunks):
        st = words[c[0]]['s'] - 0.05 if ci > 0 else -1
        if t >= st: active = ci
    if active is None: return
    c = chunks[active]
    f = font(size)
    toks = [words[i]['d'].rstrip('|') for i in c]
    lines = [[]]; maxw = 920
    for k, tok in enumerate(toks):
        trial = ' '.join(toks[j] for j in lines[-1] + [k])
        if lines[-1] and f.getlength(trial) > maxw: lines.append([k])
        else: lines[-1].append(k)
    lh = size * 1.3
    y0 = yc - (len(lines) - 1) * lh / 2
    cur_k = None
    for k, i in enumerate(c):
        if t >= words[i]['s'] - 0.03: cur_k = k
    sp = f.getlength(' ')
    for li, ln in enumerate(lines):
        wsum = sum(f.getlength(toks[k]) for k in ln) + sp * (len(ln) - 1)
        x = W / 2 - wsum / 2; y = y0 + li * lh
        for k in ln:
            wd = f.getlength(toks[k])
            spoken = cur_k is not None and k <= cur_k
            if k == cur_k:
                d.rounded_rectangle([x - 12, y - size * 0.64, x + wd + 12, y + size * 0.64], radius=16, fill=GOLD + (255,))
                d.text((x, y + 1), toks[k], font=f, fill=DARK + (255,), anchor='lm')
            else:
                d.text((x, y), toks[k], font=f, fill=CREAM + ((255,) if spoken else (150,)), anchor='lm',
                       stroke_width=5, stroke_fill=(20, 10, 30, 230 if spoken else 150))
            x += wd + sp

# ---------------------------------------------------------------- background + light
def make_bg(top=INDIGO, mid=PLUM, bot=WARM, glow_y=0.62, glow_col=(255, 176, 110), glow_a=0.30):
    y = np.linspace(0, 1, H)[:, None, None]
    top_, mid_, bot_ = (np.array(c, np.float32) for c in (top, mid, bot))
    g = np.where(y < 0.5, top_ * (1 - y * 2) + mid_ * (y * 2), mid_ * (2 - y * 2) + bot_ * (y * 2 - 1))
    g = np.repeat(g, W, axis=1)
    xx = np.linspace(-1, 1, W)[None, :]; yy = np.linspace(0, 1, H)[:, None]
    r2 = (xx * 0.9) ** 2 + ((yy - glow_y) * 2.2) ** 2
    glow = np.exp(-r2 * 1.6)[..., None] * glow_a
    g = g * (1 - glow) + np.array(glow_col, np.float32)[None, None, :] * glow
    vig = 1 - 0.22 * np.clip(xx ** 2 * 0.8 + ((yy - 0.5) * 2) ** 2 * 0.4, 0, 1)
    g = g * vig[..., None]
    img = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8), 'RGB')
    d = ImageDraw.Draw(img, 'RGBA'); rng = np.random.default_rng(7)
    for _ in range(90):
        x, yv, r = rng.uniform(0, W), rng.uniform(0, H * 0.55), rng.uniform(0.6, 2.0)
        d.ellipse([x - r, yv - r, x + r, yv + r], fill=(255, 240, 220, int(rng.uniform(25, 90))))
    return img

def bloom(img, strength=0.5, thresh=205):
    """warm bloom: bright areas blurred at quarter size and screened back"""
    small = img.resize((W // 4, H // 4), Image.BILINEAR)
    a = np.asarray(small).astype(np.int16)
    lum = a.max(axis=2)
    mask = np.clip((lum - thresh) * 3, 0, 255).astype(np.uint8)
    bright = Image.fromarray((a * (mask[..., None] / 255.0)).astype(np.uint8))
    bright = bright.filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR)
    bright = Image.eval(bright, lambda v: int(v * strength))
    return ImageChops.screen(img, bright)

# ---------------------------------------------------------------- reel model
class Reel:
    def __init__(s, spec, words, voice_len, sign_start, sign_len, total):
        s.spec = spec; s.words = words; s.total = total
        s.sign_start = sign_start; s.sign_len = sign_len; s.voice_len = voice_len
        s.chunks = build_chunks(words)
        s.starts = []; wi = -1
        for anchor, fn in spec['beats']:
            if anchor == '@sign': s.starts.append(sign_start - 0.35); continue
            if anchor == '@0': s.starts.append(0.0); continue
            j = wi + 1
            while j < len(words) and not words[j]['t'].lower().strip('.,?!:;').startswith(anchor.lower()): j += 1
            if j >= len(words): raise SystemExit('anchor not found: ' + anchor)
            s.starts.append(max(0.0, words[j]['s'] - 0.35)); wi = j
        s.starts[0] = 0.0
        s.bg = make_bg(**spec.get('bg', {}))
        crop = s.bg.crop((0, REG_Y0, W, REG_Y0 + REG_H))
        s.regbg = crop.resize((W * SS, REG_H * SS), Image.BILINEAR)

    def cue(s, beat, text, nth=1):
        st = s.starts[beat]; cnt = 0
        for w in s.words:
            if w['s'] >= st and w['t'].lower().strip('.,?!:;\'"').startswith(text.lower()):
                cnt += 1
                if cnt == nth: return w['s'] - st
        return 0.5

    def beat_at(s, t):
        b = 0
        for i, st in enumerate(s.starts):
            if t >= st: b = i
        return b

    def cam(s, t):
        b = s.beat_at(t)
        if b == 0: return 0.0
        k = eio((t - s.starts[b]) / 0.85)
        return lerp((b - 1) * STEP, b * STEP, k)

    def prepass(s):
        LABELS.clear(); EXTRA.clear(); CUR['prepass'] = True
        class Null:
            def __getattr__(self, n):
                if n == 'at':
                    @contextmanager
                    def cm(*a, **k): yield
                    return cm
                return lambda *a, **k: None
        for i, (anchor, fn) in enumerate(s.spec['beats']):
            CUR['start'] = s.starts[i]
            fn(Null(), 99.0, s, i)
            if i > 0: EXTRA.append((s.starts[i] + 0.05, 'whoosh'))
        CUR['prepass'] = False
        return list(LABELS), list(EXTRA)

    def frame(s, t):
        img = s.bg.copy()
        reg = s.regbg.copy()
        p = Pt(reg)
        cx = s.cam(t)
        gy = GROUND + 22
        p.line([(0, gy), (W, gy)], GOLD, w=12, a=0.10)
        p.line([(0, gy), (W, gy)], GOLD, w=3, a=0.5)
        off = (-cx) % 60
        for i in range(-1, 20): p.circ(off + i * 60, gy, 3.0, fill=GOLD, a=0.6)
        # gently falling snow / dust motes (parallax)
        rng = np.random.default_rng(11)
        for i in range(36):
            bx0 = rng.uniform(0, 2600); by0 = rng.uniform(0, 1200); sp = rng.uniform(18, 46); r = rng.uniform(2, 5.5)
            bx = (bx0 - cx * 0.35 + 14 * math.sin(t * 0.8 + i)) % 1300 - 110
            by = (by0 + t * sp) % 1150
            p.circ(bx, by, r, fill=SNOW, a=0.35 + 0.25 * (r / 5.5))
        b = s.beat_at(t)
        moving = b > 0 and (t - s.starts[b]) < 0.9
        for i, (anchor, fn) in enumerate(s.spec['beats']):
            sx = i * STEP - cx + W / 2
            if sx < -700 or sx > W + 700: continue
            if i != b and not (moving and i == b - 1): continue   # no stray edges of neighbour scenes
            CUR['start'] = s.starts[i]
            with p.at(sx, GROUND, SCN):
                fn(p, t - s.starts[i], s, i)
        small = reg.reduce(SS)
        img.paste(small, (0, REG_Y0))
        img = bloom(img)
        d = ImageDraw.Draw(img, 'RGBA')
        # series tag (small, top) for first 3 s
        if t < 3.2:
            a = 1 - ease((t - 2.7) / 0.5)
            tag = s.spec['tag']; f = font(30, 'Bold'); w2 = f.getlength(tag) / 2 + 22
            d.rounded_rectangle([W / 2 - w2, 222, W / 2 + w2, 272], radius=25, fill=GOLD + (int(235 * a),))
            d.text((W / 2, 247), tag, font=f, fill=DARK + (int(255 * a),), anchor='mm')
        if t < s.sign_start - 0.05:
            draw_caption(img, s.words, s.chunks, t)
        else:
            f = font(72); k = pop(t, s.sign_start - 0.05, 0.45)
            txt = "And that's the tea."; wd = f.getlength(txt)
            d.rounded_rectangle([W / 2 - wd / 2 - 20, 390 - 52, W / 2 + wd / 2 + 20, 390 + 52], radius=20, fill=GOLD + (int(255 * clamp(k)),))
            d.text((W / 2, 391), txt, font=f, fill=DARK + (int(255 * clamp(k)),), anchor='mm')
        cr = s.spec.get('credits', {}).get(b)
        if cr:
            a = fin(t, s.starts[b] + 0.6, 0.4) * (1 - fin(t, (s.starts[b + 1] if b + 1 < len(s.starts) else 1e9) - 0.2, 0.2))
            if a > 0:
                d.text((W / 2, 1552), cr, font=font(26, 'SemiBold'), fill=CREAM + (int(190 * a),), anchor='mm',
                       stroke_width=3, stroke_fill=(20, 10, 30, int(160 * a)))
        return img

def load_words(raw_words, overrides, m, tempo, lead):
    out = []
    for i, w in enumerate(raw_words):
        txt, s0, e0 = w
        s1 = map_t(s0 / 1000.0, m) / tempo + lead
        e1 = map_t(e0 / 1000.0, m) / tempo + lead
        out.append({'t': txt.rstrip('|'), 'd': overrides.get(i, txt), 's': s1, 'e': e1})
    return out

def prepare_audio(name, raw_path, sign_path, workdir, tempo=1.0, lead=0.15):
    resample(raw_path, f'{workdir}/{name}_44.wav'); resample(sign_path, f'{workdir}/sign_44.wav')
    x, sr = read_wav(f'{workdir}/{name}_44.wav')
    y, m = trim_long_pauses(x, sr)
    write_wav(f'{workdir}/{name}_v.wav', y, sr)
    if abs(tempo - 1) > 1e-3:
        resample(f'{workdir}/{name}_v.wav', f'{workdir}/{name}_vt.wav', tempo)
        os.replace(f'{workdir}/{name}_vt.wav', f'{workdir}/{name}_v.wav')
    sx, _ = read_wav(f'{workdir}/sign_44.wav'); sy, _ = trim_long_pauses(sx, sr)
    v, _ = read_wav(f'{workdir}/{name}_v.wav')
    vlen = len(v) / sr; slen = len(sy) / sr
    sign_start = lead + vlen + 0.7
    total = sign_start + slen + 0.75
    full = np.zeros(int(total * sr))
    a = int(lead * sr); full[a:a + len(v)] += v
    b = int(sign_start * sr); full[b:b + len(sy)] += sy
    write_wav(f'{workdir}/{name}_voice_full.wav', full, sr)
    return m, vlen, sign_start, slen, total

def render(spec, raw_words, raw_path, sign_path, workdir, outpath, overrides=None, frames_only=None, workers=1):
    os.makedirs(workdir, exist_ok=True)
    tempo = spec.get('tempo', 1.0); lead = 0.15
    m, vlen, sign_start, slen, total = prepare_audio(spec['name'], raw_path, sign_path, workdir, tempo, lead)
    words = load_words(raw_words, overrides or {}, m, tempo, lead)
    reel = Reel(spec, words, vlen, sign_start, slen, total)
    pops, extras = reel.prepass()
    extras = extras + [(sign_start - 0.45, 'chime')]
    print('total %.2f s, voice %.2f, beats %d, starts %s' % (total, vlen, len(reel.starts), [round(x, 2) for x in reel.starts]), flush=True)
    if frames_only is not None:
        for t in frames_only:
            reel.frame(t).save(f'{workdir}/f_{spec["name"]}_{t:05.2f}.png')
        return reel
    sr = 44100
    write_wav(f'{workdir}/music.wav', synth_music(total), sr)
    write_wav(f'{workdir}/fx.wav', synth_fx(total, pops, extras), sr)
    nfr = int(math.ceil(total * FPS))
    import multiprocessing as mp
    bounds = np.linspace(0, nfr, workers + 1).astype(int)
    args = [(spec, raw_words, overrides, m, tempo, lead, vlen, sign_start, slen, total, bounds[i], bounds[i + 1], f'{workdir}/part{i}.mp4') for i in range(workers)]
    if workers == 1: _render_part(args[0])
    else:
        with mp.Pool(workers) as pool: pool.map(_render_part, args)
    with open(f'{workdir}/parts.txt', 'w') as fh:
        for a in args: fh.write("file '%s'\n" % os.path.abspath(a[-1]))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{workdir}/parts.txt', '-c', 'copy', f'{workdir}/video.mp4'], check=True)
    # music sits well under the voice: -0.32 gain + strong ducking
    fc = ('[0:a]aformat=sample_rates=44100:channel_layouts=mono,asplit=2[v1][v2];'
          '[1:a]aformat=sample_rates=44100:channel_layouts=mono,volume=0.32[mu];'
          '[mu][v2]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=1200[md];'
          '[2:a]aformat=sample_rates=44100:channel_layouts=mono,volume=0.34[fx];'
          '[v1]equalizer=f=180:t=q:w=1:g=1.5,equalizer=f=6500:t=q:w=1.2:g=-1.5[vv];'
          '[vv][md][fx]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,aformat=sample_rates=44100:channel_layouts=stereo[a]')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{workdir}/{spec["name"]}_voice_full.wav', '-i', f'{workdir}/music.wav', '-i', f'{workdir}/fx.wav', '-i', f'{workdir}/video.mp4',
                    '-filter_complex', fc, '-map', '3:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', '%.3f' % total, '-movflags', '+faststart', outpath], check=True)
    print('done', outpath, flush=True)
    return reel

def _render_part(a):
    spec, raw_words, overrides, m, tempo, lead, vlen, sign_start, slen, total, f0, f1, out = a
    words = load_words(raw_words, overrides or {}, m, tempo, lead)
    reel = Reel(spec, words, vlen, sign_start, slen, total)
    reel.prepass()
    proc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
                             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', str(FPS), out], stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        proc.stdin.write(reel.frame(fi / FPS).tobytes())
    proc.stdin.close(); proc.wait()
