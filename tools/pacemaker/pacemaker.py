import sys, os, math, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import common
from common import *

# Sweden, Explained: the first implanted pacemaker (Stockholm, 1958). Arne Larsson outlived its engineer and its surgeon.
# v4 renderer (common.py) with the white-paper look patched in here (as tools/zipper); common.py unchanged.
WORDS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'words.json')))
RAW = [(w['text'], w['start_ms'], w['end_ms']) for w in WORDS]
OVR = {}

INK = (24, 26, 34); PAPER = (250, 246, 238)
BLUE = (0, 106, 167); YELLOW = (254, 204, 0); HOT = (222, 60, 52); ICE = (150, 210, 240)
STEEL = (196, 202, 214); MUTE = (120, 116, 130); COAT = (40, 70, 130); LEAF = (70, 150, 90)

# ---------------------------------------------------------------- white-paper look
def paper_bg(**kw):
    y = np.linspace(0, 1, H)[:, None, None]
    top = np.array((252, 249, 243), np.float32); bot = np.array((244, 237, 226), np.float32)
    g = np.repeat(top * (1 - y) + bot * y, W, axis=1)
    xx = np.linspace(-1, 1, W)[None, :]; yy = np.linspace(0, 1, H)[:, None]
    g = g * (1 - 0.05 * np.clip(xx ** 2 + ((yy - 0.55) * 1.6) ** 2, 0, 1))[..., None]
    img = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8), 'RGB')
    d = ImageDraw.Draw(img, 'RGBA')
    for yv in range(30, H, 44):
        for xv in range(30, W, 44):
            d.ellipse([xv - 2, yv - 2, xv + 2, yv + 2], fill=(200, 190, 175, 70))
    return img

def ink_caption(img, words, chunks, t, size=68, yc=390):
    d = ImageDraw.Draw(img, 'RGBA')
    active = None
    for ci, c in enumerate(chunks):
        st = words[c[0]]['s'] - 0.05 if ci > 0 else -1
        if t >= st: active = ci
    if active is None: return
    c = chunks[active]; f = font(size)
    toks = [words[i]['d'].rstrip('|') for i in c]
    lines = [[]]; maxw = 990
    for k, tok in enumerate(toks):
        trial = ' '.join(toks[j] for j in lines[-1] + [k])
        if lines[-1] and f.getlength(trial) > maxw: lines.append([k])
        else: lines[-1].append(k)
    lh = size * 1.3; y0 = yc - (len(lines) - 1) * lh / 2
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
                d.rounded_rectangle([x - 8, y - size * 0.64, x + wd + 8, y + size * 0.64], radius=16, fill=BLUE + (255,))
                d.text((x, y + 1), toks[k], font=f, fill=WHITE + (255,), anchor='lm')
            else:
                d.text((x, y), toks[k], font=f, fill=INK + ((255,) if spoken else (110,)), anchor='lm',
                       stroke_width=4, stroke_fill=PAPER + (255,))
            x += wd + sp

common.make_bg = paper_bg
_bc = common.build_chunks
common.build_chunks = lambda words, **k: _bc(words, maxw=5, maxc=30)   # keeps 'outlived both men behind it.' in one caption
common.draw_caption = ink_caption
common.bloom = lambda img, **kw: img
common.SNOW = (200, 190, 175)
common.CREAM = INK
common.GOLD = (240, 180, 40)

_orig_frame = common.Reel.frame
def _frame(self, t):
    img = _orig_frame(self, t)
    b = self.beat_at(t)
    cr = self.spec.get('my_credits', {}).get(b)
    if cr:
        a = fin(t, self.starts[b] + 0.6, 0.4) * (1 - fin(t, (self.starts[b + 1] if b + 1 < len(self.starts) else 1e9) - 0.2, 0.2))
        if b == 0: a = 1 - fin(t, self.starts[1] - 0.2, 0.2)       # hook credit visible from frame 0
        if a > 0:
            d = ImageDraw.Draw(img, 'RGBA'); f = font(28, 'SemiBold'); wd = f.getlength(cr) / 2 + 22
            d.rounded_rectangle([W / 2 - wd, 1552 - 24, W / 2 + wd, 1552 + 24], radius=24, fill=(255, 255, 255, int(235 * a)), outline=INK + (int(120 * a),), width=2)
            d.text((W / 2, 1553), cr, font=f, fill=INK + (int(255 * a),), anchor='mm')
    return img
common.Reel.frame = _frame

_sfx = common.synth_fx
def _pm_fx(total, pops, extras, sr=44100):
    out = _sfx(total, pops, extras, sr) * 0.28          # pops/stamps kept low under the voice (as tools/zipper)
    u = np.arange(int(0.16 * sr)) / sr
    beep = np.sin(2 * np.pi * 988 * u) * np.minimum(1, u / 0.01) * np.exp(-u / 0.07) * 0.32   # soft monitor beep, only in speech gaps
    for t0, kind in extras:
        if kind == 'beep':
            a = int(t0 * sr); b = min(len(out), a + len(beep))
            if 0 <= a < len(out): out[a:b] += beep[:b - a]
    return out
common.synth_fx = _pm_fx

# pacing (as tools/bells): keep sentence gaps a little longer than the v4 default (gaps > 0.75 s -> 0.66 s, not > 0.65 -> 0.52).
# Silence only; no tempo change. raw.wav itself is untouched.
_trim = common.trim_long_pauses
def _trim_var(x, sr, rel_db=-42):
    """as common.trim_long_pauses, but each long pause is shortened in proportion instead of to one fixed length:
    a pause of L s (L > 0.62) becomes 0.52 + 0.16 * (L - 0.52) s, at most 0.8 s. Silence only; speech untouched."""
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
        elif L > 0.62:
            keep = min(0.8, 0.52 + 0.16 * (L - 0.52))
            cut_a, cut_b = a * fr + int(keep / 2 * sr), b * fr - int(keep / 2 * sr)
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

# Long pauses are shortened in proportion (_trim_var); sentence breaks shorter than PAD are padded with silence
# (zeros inserted in the middle of the existing pause). Silence only; speech samples and tempo are untouched.
PAD = float(os.environ.get('PM_PAD', '0.5'))   # shortest sentence-break pause (s)
SENT_END = [w['end_ms'] / 1000.0 for w in WORDS if w['text'].rstrip('|')[-1:] in '.?']
def _trim_pad(x, sr, **k):
    if len(x) < 3 * sr: return _trim(x, sr, max_gap=0.75, keep=0.66)     # the sign-off clip: default handling
    y, m = _trim_var(x, sr)
    fr = int(0.01 * sr); n = len(y) // fr
    rms = np.sqrt(np.mean(y[:n * fr].reshape(n, fr) ** 2, 1)) + 1e-9
    sil = 20 * np.log10(rms) < (20 * np.log10(rms.max()) - 42)
    ins = []
    for te in SENT_END[:-1]:
        c = int(common.map_t(te, m) / 0.01)
        a = c
        while a > 0 and a > c - 30 and not sil[a]: a -= 1          # word end times are coarse: find the pause nearby
        if not sil[a]:
            a = c
            while a < n - 1 and a < c + 30 and not sil[a]: a += 1
        if not sil[a]: continue
        b0 = a
        while b0 > 0 and sil[b0 - 1]: b0 -= 1
        b1 = a
        while b1 < n and sil[b1]: b1 += 1
        L = (b1 - b0) * 0.01
        after = b1
        while after < n and not sil[after]: after += 1
        # only a real pause: at least 0.2 s long and followed by more than 0.3 s of speech (not a stop gap inside a word like 'weeks')
        if 0.2 <= L < PAD and (after - b1) * 0.01 > 0.3: ins.append(((b0 + b1) // 2 * fr, int((PAD - L) * sr)))
    ins = sorted(set(ins))
    out = []; prev = 0
    for pos, d in ins:
        out.append(y[prev:pos]); out.append(np.zeros(d)); prev = pos
    out.append(y[prev:]); y2 = np.concatenate(out)
    # new map: split the old segments at the insertion points and shift what follows
    m2 = []
    for a0, b0_, o in m:
        segs = [(a0, b0_, o)]
        for pos, d in ins:
            P = pos / sr; nseg = []
            for sa, sb, so in segs:
                if so < P < so + (sb - sa):
                    cut = sa + (P - so); nseg += [(sa, cut, so), (cut, sb, P)]
                else: nseg.append((sa, sb, so))
            segs = nseg
        for sa, sb, so in segs:
            shift = sum(d for pos, d in ins if pos / sr <= so + 1e-9) / sr
            m2.append((sa, sb, so + shift))
    return y2, m2
common.trim_long_pauses = _trim_pad

# ---------------------------------------------------------------- helpers
def table(p, rx=410, ry=70):
    p.ell(0, 30, rx + 20, ry + 14, fill=(60, 40, 20, 26))
    p.ell(0, 0, rx, ry, fill=(236, 226, 208))
    p.ell(-60, -14, rx * 0.6, ry * 0.4, fill=(255, 255, 255, 90))
    p.ell(0, 0, rx, ry, ol=INK, w=4)

def stext(p, x, y, txt, size, col, outline=INK, ow=5):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-0.7, -0.7), (0.7, 0.7), (-0.7, 0.7), (0.7, -0.7)):
        p.text(x + dx * ow, y + dy * ow, txt, size, outline)
    p.text(x, y, txt, size, col)

def stamp(p, x, y, txt, k, size=64, col=HOT):
    if k <= 0: return
    with p.at(x, y, 0.6 + 0.4 * k + (0.25 * (1 - k) if k < 1 else 0)):
        wd = tw(txt, size) / 2 + 30; h = size * 0.82
        p.rect(-wd, -h, wd, h, fill=(255, 250, 244, 240), ol=col, w=9, r=14)
        p.text(0, 3, txt, size, col)

def flag(p, x, y, w=220, h=138, t=0.0, a=1.0, amp=10):
    """Swedish flag: blue with yellow Nordic cross (5:2:9 by 4:2:4), waving, on a short pole"""
    with p.at(x, y, 1.0, a):
        p.rect(-w / 2 - 14, -h / 2 - 10, -w / 2 - 4, h / 2 + 70, fill=INK, r=4)
        p.circ(-w / 2 - 9, -h / 2 - 14, 9, fill=common.GOLD)
        n = 22
        def off(u): return amp * math.sin(u * 6.0 - t * 5.0) * u
        for i in range(n):
            u0, u1 = i / n, (i + 1) / n
            x0, x1 = -w / 2 + u0 * w, -w / 2 + u1 * w
            o0, o1 = off(u0), off(u1)
            def band(v0, v1, col):
                p.poly([(x0, -h / 2 + v0 * h + o0), (x1, -h / 2 + v0 * h + o1), (x1, -h / 2 + v1 * h + o1), (x0, -h / 2 + v1 * h + o0)], fill=col)
            if 5 / 16 <= (u0 + u1) / 2 <= 7 / 16: band(0, 1, YELLOW)
            else:
                band(0, 0.4, BLUE); band(0.4, 0.6, YELLOW); band(0.6, 1, BLUE)
        top = [(-w / 2 + u * w, -h / 2 + off(u)) for u in [k / n for k in range(n + 1)]]
        bot = [(-w / 2 + u * w, h / 2 + off(u)) for u in [k / n for k in range(n + 1)]]
        p.line(top, INK, w=4); p.line(bot, INK, w=4)
        p.line([top[0], bot[0]], INK, w=4); p.line([top[-1], bot[-1]], INK, w=4)

JACK = (0, 92, 150); JACK2 = (0, 70, 120); BRASS = (214, 170, 60); BRASS_D = (150, 110, 30)
RUBBER = (52, 56, 64); LEATHER = (150, 92, 54); NAVY = (30, 44, 90); TAPE = (60, 64, 80)

def pill(p, x, y, txt, size=34, col=BLUE, tcol=WHITE, k=1.0, a=1.0):
    if k <= 0: return
    with p.at(x, y, k, a):
        wd = tw(txt, size) / 2 + 22; h = size * 0.85
        p.rect(-wd + 3, -h + 6, wd + 3, h + 6, fill=(0, 0, 0, 70), r=h)
        p.rect(-wd, -h, wd, h, fill=col, ol=INK, w=3, r=h)
        p.text(0, 1, txt, size, tcol)

def arrow(p, x0, y0, x1, y1, col=INK, w=10, a=1.0):
    p.line([(x0, y0), (x1, y1)], col, w=w, a=a)
    ang = math.atan2(y1 - y0, x1 - x0); L = 34
    p.poly([(x1 + math.cos(ang) * 10, y1 + math.sin(ang) * 10),
            (x1 - L * math.cos(ang - 0.5), y1 - L * math.sin(ang - 0.5)),
            (x1 - L * math.cos(ang + 0.5), y1 - L * math.sin(ang + 0.5))], fill=col, a=a)

def calendar(p, x, y, s=1.0, a=1.0, year='1958', col=BLUE, top='YEAR'):
    with p.at(x, y, s, a):
        p.rect(-130, -240, 130, 0, fill=WHITE, ol=INK, w=5, r=14)
        p.rect(-130, -240, 130, -170, fill=col, ol=INK, w=5, r=14)
        p.text(0, -205, top, 40 if len(top) <= 6 else 30, WHITE)
        p.text(0, -86, year, 76 if len(year) <= 4 else 58, INK)
        for k in (-60, 60): p.rect(k - 8, -264, k + 8, -222, fill=STEEL, ol=INK, w=3, r=6)

def headline(p, y, txt, size=54, col=INK):
    stext(p, 0, y, txt, size, col, outline=PAPER, ow=4)

def banner(p, x, y, txt, size=58, col=HOT, k=1.0, pulse=1.0):
    if k <= 0: return
    with p.at(x, y, k * pulse):
        wd = tw(txt, size) / 2 + 28; h = size * 0.86
        p.rect(-wd + 6, -h + 8, wd + 6, h + 8, fill=INK, r=22)
        p.rect(-wd, -h, wd, h, fill=col, ol=INK, w=5, r=22)
        p.text(0, 3, txt, size, WHITE)

def pulse_at(tl, c, amt=0.07):
    return 1.0 + (amt * math.exp(-(tl - c) * 10) if tl >= c else 0.0)

# ---------------------------------------------------------------- props (all generic drawings, no likenesses)
RESIN = (232, 176, 70); RESIN_L = (252, 222, 140); SCRUB = (70, 150, 140); COATW = (236, 238, 244)
HEARTC = (222, 60, 70); DEAD = (150, 150, 160); BED = (210, 220, 236)

def beat_k(t, bpm=72):
    """0..1 heartbeat pulse shape (lub-dub) for a given bpm"""
    ph = (t * bpm / 60.0) % 1.0
    return math.exp(-((ph - 0.05) / 0.045) ** 2) + 0.6 * math.exp(-((ph - 0.22) / 0.045) ** 2)

def heart(p, x, y, s=1.0, a=1.0, t=0.0, bpm=72, col=HEARTC, alive=True):
    k = 1.0 + (0.10 * beat_k(t, bpm) if alive else 0.0)
    with p.at(x, y, s * k, a):
        pts = []
        for j in range(48):
            u = j / 48 * 2 * math.pi
            hx = 16 * math.sin(u) ** 3
            hy = -(13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u))
            pts.append((hx * 4.2, hy * 4.2))
        p.poly(pts, fill=col, ol=INK, w=5)
        p.ell(-26, -22, 14, 9, fill=(255, 255, 255, 120))

def pacer(p, x, y, s=1.0, a=1.0, glow=0.0, dead=False, leads=True):
    """disc-shaped pacemaker cast in amber resin, two wire leads"""
    with p.at(x, y, s, a):
        if leads:
            p.line([(-18, -40), (-40, -90), (-20, -140)], INK, w=6)
            p.line([(18, -40), (40, -90), (20, -140)], INK, w=6)
        if glow > 0 and not dead:
            p.circ(0, 0, 70 + 10 * glow, fill=(255, 214, 110, int(90 * glow)))
        p.circ(0, 0, 56, fill=DEAD if dead else RESIN, ol=INK, w=5)
        p.circ(-16, -16, 20, fill=(255, 255, 255, 90))
        p.rect(-22, -6, 22, 14, fill=(90, 80, 70) if not dead else (110, 110, 118), r=4)   # parts inside the resin
        p.circ(-10, 26, 6, fill=(120, 90, 50)); p.circ(12, 26, 6, fill=(120, 90, 50))

def ecg(p, x0, x1, y, t, mode='ok', col=LEAF, amp=70, a=1.0, speed=260.0):
    """scrolling heart-monitor trace; mode ok / weak / flat"""
    pts = []; per = 150.0 if mode == 'ok' else 420.0
    xv = x0
    while xv <= x1:
        ph = ((xv - x0) - t * speed) % per
        yy = 0.0
        if mode != 'flat':
            if 10 < ph < 22: yy = -amp * (1 - abs(ph - 16) / 6)
            elif 22 <= ph < 32: yy = amp * 0.35 * (1 - abs(ph - 27) / 5)
            elif 48 < ph < 70: yy = -amp * 0.18 * math.sin((ph - 48) / 22 * math.pi)
            if mode == 'weak': yy *= 0.5
        pts.append((xv, y + yy)); xv += 5
    p.line(pts, col, w=7, a=a)

def monitor(p, x, y, s=1.0, a=1.0, t=0.0, mode='ok'):
    with p.at(x, y, s, a):
        p.ell(0, 6, 150, 14, fill=(60, 40, 20, 30))
        p.rect(-14, -60, 14, 0, fill=STEEL, ol=INK, w=4)
        p.rect(-150, -280, 150, -60, fill=(34, 40, 52), ol=INK, w=6, r=22)
        p.rect(-130, -262, 130, -78, fill=(20, 28, 34), r=14)
        ecg(p, -120, 120, -170, t, mode, col=(110, 230, 140) if mode != 'flat' else HOT, amp=60)

def man(p, x, y, s=1.0, a=1.0, t=0.0, shirt=(120, 160, 210), hair=(120, 90, 60), face='smile', grey=False):
    """generic 1950s man in shirt and tie (Arne; not a likeness)"""
    sk = (205, 205, 210) if grey else SKIN
    sh = (170, 172, 180) if grey else shirt
    with p.at(x, y, s, a):
        p.ell(0, 4, 100, 14, fill=(60, 40, 20, 40))
        p.poly([(-76, -210), (76, -210), (96, 0), (-96, 0)], fill=sh, ol=INK, w=5)
        p.poly([(-10, -206), (10, -206), (16, -120), (0, -100), (-16, -120)], fill=(60, 64, 90) if not grey else (130, 130, 140), ol=INK, w=3)
        p.circ(0, -272, 62, fill=sk, ol=INK, w=4)
        p.poly([(-62, -284), (-54, -330), (-10, -344), (40, -338), (62, -292), (40, -312), (-30, -316)], fill=hair if not grey else (160, 160, 168), ol=INK, w=3)
        if face == 'faint':
            for ex in (-22, 22): p.line([(ex - 9, -276), (ex + 9, -276)], INK, w=5)
            p.ell(0, -238, 10, 6, fill=(150, 80, 80), ol=INK, w=2)
        else:
            p.circ(-22, -278, 7, fill=INK); p.circ(22, -278, 7, fill=INK)
            p.arc(0, -252, 24, 20, 160, INK, w=5)

def woman(p, x, y, s=1.0, a=1.0, t=0.0):
    """generic 1950s woman with a determined look, one arm pointing forward"""
    with p.at(x, y, s, a):
        p.ell(0, 4, 100, 14, fill=(60, 40, 20, 40))
        p.poly([(-60, -210), (60, -210), (110, 0), (-110, 0)], fill=(190, 70, 90), ol=INK, w=5)
        p.rect(-64, -120, 64, -100, fill=(150, 50, 70))
        sw = 6 * math.sin(t * 5)
        p.line([(50, -180), (150, -220 + sw)], (190, 70, 90), w=26); p.circ(160, -224 + sw, 16, fill=SKIN, ol=INK, w=3)
        p.circ(0, -270, 58, fill=SKIN, ol=INK, w=4)
        p.ell(0, -300, 74, 50, fill=(150, 100, 50), ol=INK, w=3)
        p.circ(0, -268, 50, fill=SKIN)
        p.line([(-34, -296), (-12, -290)], INK, w=5); p.line([(34, -296), (12, -290)], INK, w=5)
        p.circ(-22, -276, 6, fill=INK); p.circ(22, -276, 6, fill=INK)
        p.line([(-14, -240), (14, -240)], INK, w=5)

def engineer(p, x, y, s=1.0, a=1.0, grey=False):
    """generic engineer in a lab coat with round glasses (not a likeness)"""
    c = (185, 185, 192) if grey else COATW; sk = (205, 205, 210) if grey else SKIN
    with p.at(x, y, s, a):
        p.ell(0, 4, 100, 14, fill=(60, 40, 20, 40))
        p.poly([(-74, -210), (74, -210), (98, 0), (-98, 0)], fill=c, ol=INK, w=5)
        p.line([(0, -206), (0, -10)], INK, w=3)
        p.rect(30, -170, 58, -130, fill=(210, 220, 236) if not grey else (175, 175, 182), ol=INK, w=3, r=4)
        p.circ(0, -272, 60, fill=sk, ol=INK, w=4)
        p.ell(0, -326, 56, 20, fill=(90, 80, 70) if not grey else (150, 150, 158), ol=INK, w=3)
        for ex in (-22, 22): p.circ(ex, -278, 17, ol=INK, w=4)
        p.line([(-5, -278), (5, -278)], INK, w=4)
        p.circ(-22, -278, 5, fill=INK); p.circ(22, -278, 5, fill=INK)
        p.arc(0, -250, 18, 30, 150, INK, w=4)

def surgeon(p, x, y, s=1.0, a=1.0, grey=False):
    """generic surgeon in green scrubs, cap and mask (not a likeness)"""
    c = (175, 180, 180) if grey else SCRUB; sk = (205, 205, 210) if grey else SKIN
    with p.at(x, y, s, a):
        p.ell(0, 4, 100, 14, fill=(60, 40, 20, 40))
        p.poly([(-74, -210), (74, -210), (98, 0), (-98, 0)], fill=c, ol=INK, w=5)
        p.poly([(-20, -210), (20, -210), (0, -170)], fill=mix(c, INK, 0.25))
        p.circ(0, -272, 60, fill=sk, ol=INK, w=4)
        p.poly([(-62, -290), (-50, -336), (50, -336), (62, -290)], fill=mix(c, WHITE, 0.25), ol=INK, w=3)
        p.rect(-46, -262, 46, -220, fill=mix(c, WHITE, 0.55), ol=INK, w=3, r=10)
        p.circ(-22, -282, 7, fill=INK); p.circ(22, -282, 7, fill=INK)

def tin(p, x, y, s=1.0, a=1.0, lid=0.0):
    """plain round shoe polish tin (unbranded); lid lifts with lid 0..1"""
    with p.at(x, y, s, a):
        p.ell(0, 6, 150, 20, fill=(60, 40, 20, 34))
        p.rect(-130, -70, 130, 0, fill=(70, 74, 90), ol=INK, w=5, r=8)
        p.ell(0, -70, 130, 26, fill=(40, 44, 56), ol=INK, w=5)
        p.ell(0, -70, 104, 18, fill=(30, 26, 24))
        ly = -70 - 120 * ease(lid); lx = -20 * ease(lid)
        with p.at(lx, ly, 1.0):
            p.rect(-140, -30, 140, 0, fill=(200, 170, 60), ol=INK, w=5, r=8)
            p.ell(0, -30, 140, 26, fill=(226, 196, 80), ol=INK, w=5)
            p.text(0, -30, 'SHOE POLISH', 30, INK)

def body(p, x, y, s=1.0, a=1.0, t=0.0, alive=True, glow=0.0, dead_pacer=False):
    """simple patient silhouette seen from the front: heart, pacemaker in the belly wall, leads to the heart"""
    with p.at(x, y, s, a):
        p.ell(0, 6, 190, 18, fill=(60, 40, 20, 34))
        p.poly([(-150, -470), (150, -470), (170, -300), (140, 0), (-140, 0), (-170, -300)], fill=(244, 214, 190), ol=INK, w=6)
        p.circ(0, -560, 86, fill=SKIN, ol=INK, w=5)
        p.circ(-30, -566, 9, fill=INK); p.circ(30, -566, 9, fill=INK)
        p.arc(0, -536, 30, 20, 160, INK, w=6)
        p.poly([(-86, -580), (-72, -640), (0, -656), (70, -640), (86, -586), (40, -620), (-40, -620)], fill=(120, 90, 60), ol=INK, w=3)
        heart(p, 30, -340, 0.9, t=t, alive=alive, col=HEARTC if alive else DEAD)
        p.line([(-6, -128), (-40, -220), (12, -320)], INK, w=6)
        p.line([(26, -128), (60, -220), (44, -320)], INK, w=6)
        pacer(p, 10, -110, 0.9, glow=glow, dead=dead_pacer, leads=False)

def spare_box(p, x, y, s=1.0, a=1.0, k=0.0):
    with p.at(x, y, s, a):
        p.ell(0, 6, 120, 14, fill=(60, 40, 20, 34))
        p.rect(-110, -120, 110, 0, fill=WHITE, ol=INK, w=5, r=10)
        p.rect(-110, -120, 110, -86, fill=BLUE, ol=INK, w=5, r=10)
        p.text(0, -103, 'SPARE', 30, WHITE)
        p.text(0, -44, '× 1', 44, INK)

# ---------------------------------------------------------------- beats
def st_hook(p, tl, R, i):
    table(p)
    co = R.cue(i, 'outlived')
    if CUR['prepass']:
        sfx(0.05, 'whoosh'); sfx(co, 'pop'); return
    # the twist as a picture from frame 0: Arne smiling with his glowing pacemaker, the engineer and surgeon greyed out
    with p.at(-275, -20, 0.92): engineer(p, 0, 0, 1.0, grey=True)
    with p.at(275, -20, 0.92): surgeon(p, 0, 0, 1.0, grey=True)
    man(p, 0, -20, 1.18, t=tl)
    pacer(p, 0, -150, 0.72, glow=0.6 + 0.4 * beat_k(tl), leads=False)
    heart(p, 95, -420, 0.62, t=tl)
    hw = tw('SWEDEN, 1958', 50)
    fx = -(hw + 140) / 2 + 60
    flag(p, fx, -720, 110, 70, t=tl, amp=7)
    stext(p, fx + 70 + hw / 2, -720, 'SWEDEN, 1958', 50, INK, outline=PAPER, ow=4)
    banner(p, 0, -628, 'FIRST PACEMAKER INSIDE A BODY', 38, BLUE, pulse=pulse_at(tl, co))
    kp = 1.0 + (0.3 * math.exp(-(tl - co) * 9) if tl >= co else 0.0)      # on screen from frame 0, punches on "outlived" (kept inside the frame)
    stamp(p, 0, -522, 'HE OUTLIVED THEM BOTH', kp, size=50, col=HOT)

def st_1958(p, tl, R, i):
    table(p)
    cs = R.cue(i, 'Stockholm'); ca = R.cue(i, 'Arne'); cb = R.cue(i, 'blacking'); ch = R.cue(i, 'heart')
    calendar(p, 230, -330, 0.75, a=fin(tl, 0.0, 0.3), year='1958', col=BLUE, top='STOCKHOLM')
    sway = 0.0
    faint = tl > cb - 0.1
    man(p, -160, -20, 1.32, a=fin(tl, 0.0, 0.3), t=tl, face='faint' if faint else 'smile')
    if faint:
        for j in range(3):
            ang = tl * 3 + j * 2.1
            p.circ(-160 + 90 * math.cos(ang), -480 + 24 * math.sin(ang), 12, fill=YELLOW, ol=INK, w=2)
    km = fin(tl, ch - 0.2, 0.3)
    if km > 0:
        monitor(p, 230, -20, 0.8, a=km, t=tl, mode='weak')
    if CUR['prepass']:
        sfx(cs, 'pop'); sfx(ca, 'pop'); sfx(cb, 'pop'); sfx(ch, 'pop'); return
    label(p, tl, ca - 0.1, -160, -600, 'Arne Larsson', None, None, size=44, col=INK, tcol=WHITE)
    label(p, tl, cb, -160, -700, 'kept blacking out', None, None, size=38, col=HOT, tcol=WHITE)
    label(p, tl, ch + 0.2, 230, -300, 'heart out of rhythm', None, None, size=28, col=common.GOLD, tcol=INK)

def st_wife(p, tl, R, i):
    table(p)
    cw = R.cue(i, 'wife'); ce = R.cue(i, 'engineer'); cs = R.cue(i, 'surgeon'); cn = R.cue(i, 'help')
    woman(p, -260, -20, 1.15, a=fin(tl, 0.0, 0.3), t=tl)
    ke = pop(tl, ce - 0.2, 0.45)
    if ke > 0:
        with p.at(20, -20, ke): engineer(p, 0, 0, 1.0)
    ks = pop(tl, cs - 0.2, 0.45)
    if ks > 0:
        with p.at(260, -20, ks): surgeon(p, 0, 0, 1.0)
    if CUR['prepass']:
        sfx(cw, 'pop'); sfx(ce, 'pop'); sfx(cs, 'pop'); sfx(cn, 'chime'); return
    label(p, tl, cw - 0.1, -215, -470, 'his wife, Else-Marie', None, None, size=28, col=HOT, tcol=WHITE)
    label(p, tl, ce + 0.1, 20, -590, 'engineer: Rune Elmqvist', None, None, size=28, col=INK, tcol=WHITE)
    label(p, tl, cs + 0.1, 215, -470, 'surgeon: Åke Senning', None, None, size=26, col=SCRUB, tcol=WHITE)
    label(p, tl, cw + 0.6, 0, -710, 'she would not give up', None, None, size=40, col=common.GOLD, tcol=INK)

def st_cast(p, tl, R, i):
    table(p)
    cc = R.cue(i, 'cast'); cr = R.cue(i, 'resin'); cm = R.cue(i, 'mould'); ct = R.cue(i, 'tin', nth=2)   # nth=2: 'tiny' also starts with 'tin'
    lid = ease((tl - cm) / 0.6) if tl > cm else 0.0
    tin(p, 170, -20, 1.0, a=fin(tl, 0.0, 0.3), lid=lid)
    # the disc rises out of the tin once it is opened
    kd = pop(tl, cc - 0.1, 0.45)
    if kd > 0:
        dy = -330 if lid <= 0 else -330 - 30 * lid
        with p.at(-150 + 0 * lid, dy, kd): pacer(p, 0, 0, 1.6, glow=0.5)
    if CUR['prepass']:
        sfx(cc, 'pop'); sfx(cr, 'pop'); sfx(cm, 'pop'); sfx(ct + 0.35, 'stamp'); return
    label(p, tl, cr - 0.1, -150, -580, 'cast in resin', None, None, size=40, col=common.GOLD, tcol=INK)
    label(p, tl, ct - 0.2, 60, -700, 'the mould: a shoe polish tin', None, None, size=34, col=BLUE, tcol=WHITE)

def st_implant(p, tl, R, i):
    table(p)
    cs = R.cue(i, 'surgeon'); cst = R.cue(i, 'stopped'); ch = R.cue(i, 'hours')
    dead = tl > cst
    body(p, -150, -20, 1.0, a=fin(tl, 0.0, 0.3), t=tl, alive=True, glow=0.0 if dead else 0.5 + 0.5 * beat_k(tl), dead_pacer=dead)
    monitor(p, 240, -20, 0.8, a=fin(tl, 0.1, 0.3), t=tl, mode='weak' if dead else 'ok')
    if dead:
        kx = pop(tl, cst, 0.4)
        with p.at(-140, -130, kx):
            p.line([(-50, -50), (50, 50)], HOT, w=16); p.line([(50, -50), (-50, 50)], HOT, w=16)
    if CUR['prepass']:
        sfx(cs, 'pop'); sfx(cst, 'pop'); return
    label(p, tl, cs, 180, -600, 'Karolinska, 8 Oct 1958', None, None, size=30, col=INK, tcol=WHITE)
    label(p, tl, ch - 0.2, 220, -400, 'failed within hours', None, None, size=32, col=HOT, tcol=WHITE)

def st_spare(p, tl, R, i):
    table(p)
    cs = R.cue(i, 'spare'); cw = R.cue(i, 'weeks'); co = R.cue(i, 'only')
    k_in = ease((tl - cs + 0.2) / 0.7) if tl > cs - 0.2 else 0.0
    body(p, -150, -20, 1.0, t=tl, glow=k_in * (0.5 + 0.5 * beat_k(tl)), dead_pacer=k_in < 0.5)
    spare_box(p, 240, -20, 1.0, a=fin(tl, 0.0, 0.3))
    if 0 < k_in < 1:   # the spare flies from the box into the patient
        px = lerp(240, -140, k_in); py = lerp(-220, -130, k_in) - 160 * math.sin(k_in * math.pi)
        pacer(p, px, py, 0.9, glow=0.6, leads=False)
    elif k_in <= 0:
        pacer(p, 240, -220, 0.9, glow=0.3, leads=False)
    if CUR['prepass']:
        sfx(co, 'pop'); sfx(cs, 'whoosh'); sfx(cw, 'pop'); sfx(cw + 0.75, 'beep'); return
    label(p, tl, co - 0.1, 240, -420, 'the only spare', None, None, size=38, col=BLUE, tcol=WHITE)
    label(p, tl, cw - 0.3, 150, -700, 'worked for weeks', None, None, size=44, col=LEAF, tcol=WHITE)

def st_many(p, tl, R, i):
    table(p)
    cm = R.cue(i, 'more'); c20 = R.cue(i, '20'); cp = R.cue(i, 'pacemakers')
    man(p, -250, -20, 1.2, a=fin(tl, 0.0, 0.3), t=tl)
    n = int(clamp((tl - (cm - 0.6)) / 1.6) * 22)
    for k in range(n):
        col_, row = k % 6, k // 6
        kx = pop(tl, cm - 0.6 + k * 1.6 / 22, 0.35)
        with p.at(-10 + col_ * 72, -90 - row * 92, kx): pacer(p, 0, 0, 0.55, leads=False)
    if CUR['prepass']:
        sfx(R.cue(i, 'years'), 'pop'); sfx(c20, 'stamp'); return
    label(p, tl, R.cue(i, 'Arne') - 0.1, -250, -560, 'Arne', None, None, size=40, col=INK, tcol=WHITE)
    pill(p, 110, -560, 'more than 20 pacemakers', 34, common.GOLD, INK, k=pop(tl, c20 - 0.2, 0.4))

def st_lived(p, tl, R, i):
    table(p)
    c43 = R.cue(i, '43')
    # timeline 1958 -> 2001
    x0, x1, yl = -330, 330, -470
    kk = ease((tl - 0.1) / 1.6)
    p.line([(x0, yl), (x1, yl)], STEEL, w=14)
    p.line([(x0, yl), (lerp(x0, x1, kk), yl)], LEAF, w=14)
    p.circ(x0, yl, 20, fill=BLUE, ol=INK, w=4); p.text(x0 + 10, yl + 60, '1958', 38, INK)
    if kk > 0.98: p.circ(x1, yl, 20, fill=HOT, ol=INK, w=4)
    p.text(x1 - 10, yl + 60, '2001', 38, INK, a=fin(tl, 1.4, 0.3))
    heart(p, lerp(x0, x1, kk), yl - 80, 0.55, t=tl)
    man(p, 0, -20, 1.0, a=fin(tl, 0.0, 0.3), t=tl)
    if CUR['prepass']:
        sfx(c43, 'stamp'); return
    kb = pop(tl, c43 - 0.15, 0.45)
    if kb > 0:
        with p.at(0, -680, 0.6 + 0.4 * kb):
            txt = '43 MORE YEARS'
            wd = tw(txt, 70) / 2 + 36
            p.rect(-wd + 8, -60 + 10, wd + 8, 60 + 10, fill=INK, r=20)
            p.rect(-wd, -60, wd, 60, fill=LEAF, ol=INK, w=6, r=20)
            p.text(0, 4, txt, 70, WHITE)

def st_outlived(p, tl, R, i):
    table(p)
    co = R.cue(i, 'outlived'); ce = R.cue(i, 'engineer'); cs = R.cue(i, 'surgeon')
    man(p, 0, -20, 1.25, t=tl)
    pacer(p, 0, -150, 0.5, glow=0.6 + 0.4 * beat_k(tl), leads=False)
    ge = fin(tl, ce + 0.2, 0.5); gs = fin(tl, cs + 0.2, 0.5)
    with p.at(-270, -20, 0.95): engineer(p, 0, 0, 1.0, grey=ge > 0.5)
    with p.at(270, -20, 0.95): surgeon(p, 0, 0, 1.0, grey=gs > 0.5)
    if CUR['prepass']:
        sfx(co, 'pop'); sfx(ce, 'pop'); sfx(cs, 'pop'); return
    kp = pop(tl, co - 0.1, 0.45)
    stamp(p, 0, -690, 'OUTLIVED THEM BOTH', kp, size=52, col=HOT)
    label(p, tl, ce, -270, -470, 'the engineer', None, None, size=30, col=INK, tcol=WHITE)
    label(p, tl, cs, 270, -470, 'the surgeon', None, None, size=30, col=SCRUB, tcol=WHITE)

def st_q(p, tl, R, i):
    table(p)
    pacer(p, -170, -300, 1.5, glow=0.6 + 0.4 * beat_k(tl))
    stext(p, 220, -290 + 8 * math.sin(tl * 2.5), '?', 220, HOT, outline=INK, ow=5)
    if CUR['prepass']: sfx(R.cue(i, 'first'), 'chime'); return
    label(p, tl, R.cue(i, 'Would'), 0, -715, 'Would you go first?', None, None, size=46, col=BLUE, tcol=WHITE)
    label(p, tl, R.cue(i, 'first'), 220, -60, 'Tell me below', None, None, size=30, col=common.GOLD, tcol=INK)

def st_sign(p, tl, R, i):
    table(p)
    with p.at(0, -20, 1.35, fin(tl, 0.1, 0.4)):
        p.ell(0, 0, 150, 26, fill=(205, 150, 50), ol=INK, w=3)
        p.poly([(-110, -150), (110, -150), (90, -30), (60, -14), (-60, -14), (-90, -30)], fill=common.GOLD, ol=INK, w=4)
        p.ell(0, -150, 110, 22, fill=(120, 70, 40), ol=INK, w=3)
        p.arc(118, -100, 34, -80, 100, INK, w=20); p.arc(118, -100, 34, -80, 100, common.GOLD, w=12)
        p.text(0, -270 + 6 * math.sin(tl * 2.2), '?', 150, INK)
    p.text(0, -640, '@curiositea.tea', 56, INK, a=fin(tl, 0.4, 0.4))
    p.text(0, -570, 'Follow for one story a day', 32, BLUE, a=fin(tl, 0.7, 0.4))

SPEC = {
    'name': 'pacemaker', 'tag': 'SWEDEN, EXPLAINED',
    'beats': [('@0', st_hook), ('Stockholm', st_1958), ('wife', st_wife), ('The', st_cast), ('The', st_implant),
              ('So', st_spare), ('Over', st_many), ('He', st_lived), ('And', st_outlived), ('Would', st_q), ('@sign', st_sign)],
    'credits': {},
    'my_credits': {0: 'Sources: IEEE Spectrum; Wikipedia', 1: 'Sources: IEEE Spectrum; AP',
                   2: 'Sources: IEEE Spectrum; Wikipedia', 3: 'Sources: IEEE Spectrum; Wikipedia',
                   4: 'Sources: IEEE Spectrum; AP; Wikipedia', 5: 'Sources: IEEE Spectrum; Wikipedia',
                   6: 'Sources: AP; Wikipedia; PMC', 7: 'Sources: PMC; Wikipedia', 8: 'Sources: IEEE Spectrum; Wikipedia'},
}

if __name__ == '__main__':
    raw, sign, work, out = sys.argv[1:5]
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    frames = [float(x) for x in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
    render(SPEC, RAW, raw, sign, work, out, overrides=OVR, frames_only=frames, workers=workers)
    if frames is None:
        # single-pass loudnorm lands near -15.8 LUFS: lift 1.8 dB (as tools/bells), with a limiter so true peak stays under -1 dBTP
        import subprocess, shutil
        tmp = out + '.tmp.mp4'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', out, '-map', '0', '-c:v', 'copy', '-af', 'volume=1.8dB,alimiter=limit=0.78:level=disabled', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp], check=True)
        shutil.move(tmp, out)
