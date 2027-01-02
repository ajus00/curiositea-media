import sys, os, math, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import common
from common import *

# Sweden, Explained: the semla, the cream bun blamed for killing King Adolf Frederick (1771). The 14-buns detail is legend.
# v4 renderer (common.py) with the white-paper look patched in here (as tools/pacemaker); common.py unchanged.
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
def _chunks(words, **k):
    """caption chunks that always fit on ONE line: end at punctuation or '|', break before a word that would
    make the line wider than 990 px at 68 px, at most 6 words (keeps 'gets blamed for killing a king.' whole for the cover)"""
    f = font(68); out = []; cur = []
    for i, w in enumerate(words):
        if not w['d']: continue
        if cur and (f.getlength(' '.join(words[j]['d'].rstrip('|') for j in cur + [i])) > 990 or len(cur) >= 6):
            out.append(cur); cur = []
        cur.append(i)
        if w['d'][-1] in '.,?!:;|': out.append(cur); cur = []
    if cur: out.append(cur)
    return out
common.build_chunks = _chunks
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
PAD = float(os.environ.get('PM_PAD', '0.68'))   # shortest sentence-break pause (s); varied ±0.06 s per break so gaps don't sound identical
SENT_END = [w['end_ms'] / 1000.0 for w in WORDS if w['text'].rstrip('|')[-1:] in '.?']
def _trim_pad(x, sr, **k):
    if len(x) < 3 * sr: return _trim(x, sr, max_gap=0.75, keep=0.66)     # the sign-off clip: default handling
    y, m = _trim_var(x, sr)
    fr = int(0.01 * sr); n = len(y) // fr
    rms = np.sqrt(np.mean(y[:n * fr].reshape(n, fr) ** 2, 1)) + 1e-9
    sil = 20 * np.log10(rms) < (20 * np.log10(rms.max()) - 42)
    ins = []
    for si, te in enumerate(SENT_END[:-1]):
        tgt = PAD + (-0.06, 0.0, 0.06)[si % 3]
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
        if 0.2 <= L < tgt and (after - b1) * 0.01 > 0.3: ins.append(((b0 + b1) // 2 * fr, int((tgt - L) * sr)))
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
BUN = (214, 150, 74); BUN_D = (170, 104, 44); BUN_L = (238, 188, 110); CREAM_W = (255, 253, 248); PASTE = (226, 200, 150)
ROBE = (170, 36, 52); ERMINE = (250, 248, 244); WIG = (236, 234, 230); CROWN = (240, 186, 40); MILK = (250, 244, 228)
LOB = (214, 66, 44); BOTTLE = (40, 96, 70)

def crown(p, x, y, s=1.0, a=1.0, rot=0.0):
    with p.at(x, y, s, a):
        c, sn = math.cos(rot), math.sin(rot)
        R = lambda pts: [(u * c - v * sn, u * sn + v * c) for u, v in pts]
        p.poly(R([(-70, 0), (70, 0), (80, -70), (40, -30), (0, -90), (-40, -30), (-80, -70)]), fill=CROWN, ol=INK, w=5)
        for u, v in ((-80, -70), (0, -90), (80, -70)):
            q = R([(u, v)])[0]; p.circ(q[0], q[1], 11, fill=HOT, ol=INK, w=3)
        q = R([(0, -22)])[0]; p.circ(q[0], q[1], 12, fill=BLUE, ol=INK, w=3)

def semla(p, x, y, s=1.0, a=1.0, t=0.0, squash=0.0, lid=0.0, section=False):
    """Swedish semla: cardamom bun base, almond paste, thick whipped cream, bun lid dusted with icing sugar"""
    sy = 1.0 - 0.12 * squash; sx = 1.0 + 0.10 * squash
    with p.at(x, y, s, a):
        p.ell(0, 8, 200 * sx, 26, fill=(60, 40, 20, 40))
        # base
        p.poly([(-180 * sx * math.cos(math.pi * j / 20), -60 * sy + 64 * math.sin(math.pi * j / 20) ** 0.55) for j in range(21)], fill=BUN, ol=INK, w=5)
        p.ell(0, -60 * sy, 180 * sx, 26, fill=PASTE if section else BUN_L, ol=INK, w=4)
        if section:
            p.ell(0, -64 * sy, 120 * sx, 14, fill=(206, 176, 120))
        # whipped cream: one fluffy mass (outline pass, then fill pass, so inner edges vanish)
        puffs = [(-150, -86, 44), (-110, -112, 54), (-50, -134, 60), (20, -140, 62), (90, -124, 56), (145, -94, 44),
                 (-80, -84, 50), (0, -92, 56), (80, -84, 50), (-160, -70, 30), (160, -70, 30)]
        for cx, cy, r in puffs: p.circ(cx * sx, cy * sy, r + 5, fill=INK)
        for cx, cy, r in puffs: p.circ(cx * sx, cy * sy, r, fill=CREAM_W)
        for cx, cy, r in puffs[1:5]: p.arc((cx - 6) * sx, (cy - 6) * sy, r * 0.62, 200, 290, (214, 214, 226), w=5)
        p.ell(-40 * sx, -150 * sy, 26, 12, fill=(255, 255, 255))
        # lid: a domed bun cap with a cut edge, dusted with icing sugar
        ly = -178 * sy - 60 * lid; lr = -0.14 - 0.2 * lid
        with p.at(14 * sx, ly, 1.0):
            c, sn = math.cos(lr), math.sin(lr)
            R = lambda pts: [(u * c - v * sn, u * sn + v * c) for u, v in pts]
            dome = [(-120 + 240 * j / 24, 10 - 92 * math.sin(math.pi * j / 24) ** 0.8) for j in range(25)]
            p.poly(R(dome), fill=BUN, ol=INK, w=5)
            p.poly(R([(-120, 10), (120, 10), (112, 22), (-112, 22)]), fill=PASTE, ol=INK, w=3)
            p.poly(R([(-80 + 160 * j / 16, -8 - 70 * math.sin(math.pi * j / 16) ** 0.8) for j in range(17)]), fill=BUN_L)
            rng = np.random.default_rng(3)
            for j in range(34):
                u = rng.uniform(-96, 96); top = -86 * math.sin(math.pi * (u + 120) / 240) ** 0.8
                v = rng.uniform(top + 4, top + 34)
                q = R([(u, v)])[0]; p.circ(q[0], q[1], rng.uniform(3, 6), fill=(255, 255, 255, 240))

def king(p, x, y, s=1.0, a=1.0, t=0.0, face='smile', with_crown=True, fork=True):
    """generic 18th-century king: red robe, ermine collar, powdered wig (not a likeness)"""
    with p.at(x, y, s, a):
        p.ell(0, 4, 120, 16, fill=(60, 40, 20, 40))
        p.poly([(-100, -220), (100, -220), (130, 0), (-130, 0)], fill=ROBE, ol=INK, w=5)
        p.rect(-110, -236, 110, -196, fill=ERMINE, ol=INK, w=4, r=20)
        for k in range(-90, 100, 36): p.rect(k - 4, -222, k + 4, -210, fill=INK)
        p.rect(-14, -196, 14, -10, fill=ERMINE, ol=INK, w=3)
        # wig curls
        for cx, cy in ((-66, -300), (-74, -256), (66, -300), (74, -256)): p.circ(cx, cy, 26, fill=WIG, ol=INK, w=3)
        p.circ(0, -292, 66, fill=SKIN, ol=INK, w=4)
        p.ell(0, -346, 66, 30, fill=WIG, ol=INK, w=3)
        p.circ(-34, -268, 12, fill=(240, 150, 140, 160)); p.circ(34, -268, 12, fill=(240, 150, 140, 160))
        if face == 'faint':
            for ex in (-24, 24): p.line([(ex - 10, -298), (ex + 10, -298)], INK, w=5)
            p.ell(0, -258, 12, 7, fill=(150, 80, 80), ol=INK, w=2)
        else:
            p.circ(-24, -300, 7, fill=INK); p.circ(24, -300, 7, fill=INK)
            p.arc(0, -276, 26, 20, 160, INK, w=5)
        if with_crown: crown(p, 0, -368, 0.7)
        if fork:
            sw = 8 * math.sin(t * 4)
            p.line([(90, -150), (170, -200 + sw)], ROBE, w=30); p.circ(176, -204 + sw, 16, fill=SKIN, ol=INK, w=3)
            p.line([(178, -214 + sw), (188, -290 + sw)], STEEL, w=7)
            for dx in (-8, 0, 8): p.line([(188 + dx, -290 + sw), (190 + dx, -320 + sw)], STEEL, w=4)

def lobster(p, x, y, s=1.0, a=1.0):
    with p.at(x, y, s, a):
        p.ell(0, 0, 90, 34, fill=LOB, ol=INK, w=4)
        for k in (-50, -15, 20, 55): p.line([(k, -30), (k, 30)], (170, 40, 30), w=4)
        p.poly([(86, -10), (130, -34), (130, 34), (86, 10)], fill=LOB, ol=INK, w=4)
        for sgn in (-1, 1):
            p.line([(-80, sgn * 20), (-120, sgn * 50)], LOB, w=10)
            p.ell(-140, sgn * 62, 30, 18, fill=LOB, ol=INK, w=4)
        p.circ(-84, -14, 5, fill=INK)

def caviar(p, x, y, s=1.0, a=1.0):
    with p.at(x, y, s, a):
        p.rect(-70, -40, 70, 0, fill=(70, 74, 90), ol=INK, w=4, r=6)
        p.ell(0, -40, 70, 18, fill=(30, 30, 36), ol=INK, w=4)
        for k in range(18):
            p.circ(-50 + (k % 6) * 20, -46 + (k // 6) * 6, 6, fill=(60, 60, 70))

def kraut(p, x, y, s=1.0, a=1.0):
    with p.at(x, y, s, a):
        p.poly([(-80, -30), (80, -30), (60, 10), (-60, 10)], fill=(230, 236, 246), ol=INK, w=4)
        for k in range(9):
            p.arc(-50 + k * 12, -34, 20, 200, 340, (214, 196, 110), w=6)

def champagne(p, x, y, s=1.0, a=1.0):
    with p.at(x, y, s, a):
        p.rect(-26, -150, 26, 0, fill=BOTTLE, ol=INK, w=4, r=14)
        p.rect(-12, -210, 12, -140, fill=BOTTLE, ol=INK, w=4, r=6)
        p.rect(-14, -220, 14, -196, fill=CROWN, ol=INK, w=3, r=4)
        p.rect(-22, -100, 22, -60, fill=(244, 232, 200), ol=INK, w=3, r=4)
        p.poly([(50, -120), (90, -120), (76, -70), (64, -70)], fill=(250, 230, 150, 200), ol=INK, w=3)
        p.line([(70, -70), (70, -20)], INK, w=4); p.line([(52, -18), (88, -18)], INK, w=4)

def diary(p, x, y, s=1.0, a=1.0):
    with p.at(x, y, s, a):
        p.poly([(-200, -20), (0, 0), (200, -20), (200, -270), (0, -250), (-200, -270)], fill=(120, 70, 40), ol=INK, w=5)
        p.poly([(-186, -30), (0, -12), (0, -246), (-186, -262)], fill=(252, 244, 222), ol=INK, w=3)
        p.poly([(186, -30), (0, -12), (0, -246), (186, -262)], fill=(252, 244, 222), ol=INK, w=3)
        for k in range(7):
            yy = -230 + k * 28
            p.line([(-166, yy), (-24, yy + 14)], (150, 140, 160), w=3)
            p.line([(24, yy + 14), (166, yy)], (150, 140, 160), w=3)
        p.text(-92, -236, '1771', 30, INK, weight='Bold')

def bowl(p, x, y, s=1.0, a=1.0, t=0.0):
    """hetvägg: a semla in a bowl of hot milk, with steam"""
    with p.at(x, y, s, a):
        p.ell(0, 10, 250, 26, fill=(60, 40, 20, 40))
        p.poly([(-250, -120), (250, -120), (200, -20), (130, 10), (-130, 10), (-200, -20)], fill=(236, 242, 250), ol=INK, w=5)
        p.line([(-232, -84), (232, -84)], BLUE, w=10)
        p.ell(0, -120, 250, 40, fill=MILK, ol=INK, w=5)
        with p.at(0, -104, 0.9): semla(p, 0, 0, 1.0, section=False)
        for j in range(3):
            xs = -150 + j * 150; ph = t * 1.6 + j * 1.3
            pts = [(xs + 18 * math.sin(ph + v * 0.05), -380 - v) for v in range(0, 160, 10)]
            p.line(pts, (170, 160, 180), w=7, a=0.55 + 0.25 * math.sin(ph))

def clock(p, x, y, s=1.0, a=1.0, t=0.0, spin=0.0):
    with p.at(x, y, s, a):
        p.circ(0, 0, 110, fill=WHITE, ol=INK, w=7)
        for k in range(12):
            an = k / 12 * 2 * math.pi
            p.line([(92 * math.sin(an), -92 * math.cos(an)), (78 * math.sin(an), -78 * math.cos(an))], INK, w=5)
        am = spin * 2 * math.pi * 3; ah = spin * 2 * math.pi * 3 / 12 + 0.5
        p.line([(0, 0), (70 * math.sin(am), -70 * math.cos(am))], INK, w=7)
        p.line([(0, 0), (48 * math.sin(ah), -48 * math.cos(ah))], HOT, w=9)
        p.circ(0, 0, 9, fill=INK)

def archive(p, x, y, s=1.0, a=1.0):
    with p.at(x, y, s, a):
        p.ell(0, 6, 190, 18, fill=(60, 40, 20, 34))
        p.rect(-170, -200, 170, 0, fill=(200, 160, 110), ol=INK, w=5, r=8)
        p.rect(-170, -240, 170, -196, fill=(180, 140, 92), ol=INK, w=5, r=8)
        p.rect(-70, -140, 70, -80, fill=(250, 244, 230), ol=INK, w=3, r=6)
        p.text(0, -110, 'ARCHIVES', 24, INK, weight='Bold')
        for k in range(4):
            p.rect(-130 + k * 18, -290 + k * 6, 30 + k * 18, -236, fill=(252, 248, 236), ol=INK, w=3, r=3)

def doctor(p, x, y, s=1.0, a=1.0):
    """generic 18th-century physician: dark coat, white wig, holding a note (not a likeness)"""
    with p.at(x, y, s, a):
        p.ell(0, 4, 100, 14, fill=(60, 40, 20, 40))
        p.poly([(-76, -210), (76, -210), (98, 0), (-98, 0)], fill=(50, 56, 80), ol=INK, w=5)
        p.poly([(-16, -210), (16, -210), (0, -150)], fill=WHITE, ol=INK, w=3)
        for cx, cy in ((-58, -280), (58, -280)): p.circ(cx, cy, 22, fill=WIG, ol=INK, w=3)
        p.circ(0, -272, 58, fill=SKIN, ol=INK, w=4)
        p.ell(0, -322, 58, 24, fill=WIG, ol=INK, w=3)
        p.circ(-20, -278, 6, fill=INK); p.circ(20, -278, 6, fill=INK)
        p.line([(-14, -248), (14, -248)], INK, w=5)

# ---------------------------------------------------------------- beats
def bounce(tl, per=1.6):
    """gentle squash-and-stretch from 0.0 s"""
    ph = (tl % per) / per
    return max(0.0, math.sin(ph * 2 * math.pi)) * 0.9

def st_hook(p, tl, R, i):
    table(p)
    ck = R.cue(i, 'killing')
    if CUR['prepass']:
        sfx(0.05, 'whoosh'); sfx(ck, 'pop'); return
    sq = bounce(tl)
    semla(p, 0, -20, 1.55, t=tl, squash=sq)
    # the crown, knocked askew, rocks on top of the cream (the king it 'killed')
    crown(p, 175, -350 + 8 * math.sin(tl * 3) + 12 * sq, 0.9, rot=0.35 + 0.08 * math.sin(tl * 3))
    hw = tw('SWEDEN', 62)
    fx = -(hw + 170) / 2 + 70
    flag(p, fx, -712, 130, 82, t=tl, amp=8)
    stext(p, fx + 85 + hw / 2, -712, 'SWEDEN', 62, INK, outline=PAPER, ow=4)
    banner(p, 0, -612, 'THE CREAM BUN BLAMED', 46, BLUE, pulse=pulse_at(tl, ck))
    kp = 1.0 + (0.3 * math.exp(-(tl - ck) * 9) if tl >= ck else 0.0)      # on screen from frame 0, punches on "killing"
    stamp(p, 0, -500, 'FOR KILLING A KING', kp, size=58, col=HOT)

def st_name(p, tl, R, i):
    table(p)
    cs = R.cue(i, 'semla')
    lid = ease((tl - 0.2) / 0.8)
    semla(p, 0, -20, 1.55, t=tl, squash=0.3 * bounce(tl), lid=lid, section=True)
    if CUR['prepass']:
        sfx(cs, 'stamp'); sfx(cs + 0.35, 'pop'); sfx(cs + 0.65, 'pop'); return
    pill(p, 0, -700, 'SEMLA', 70, common.GOLD, INK, k=pop(tl, cs - 0.1, 0.45))
    label(p, tl, cs - 0.2, -250, -500, 'whipped cream', -120, -220, size=32, col=BLUE, tcol=WHITE)
    label(p, tl, cs + 0.05, 250, -420, 'almond paste', 150, -115, size=32, col=HOT, tcol=WHITE)
    label(p, tl, cs + 0.3, 250, -20 - 60, 'cardamom bun', 180, -60, size=32, col=INK, tcol=WHITE)

def st_1771(p, tl, R, i):
    table(p)
    cf = R.cue(i, 'Fat'); ck = R.cue(i, 'King'); cd = R.cue(i, 'dinner')
    calendar(p, 190, -330, 0.75, a=fin(tl, 0.0, 0.3), year='1771', col=BLUE, top='STOCKHOLM')
    king(p, -150, -20, 1.2, a=fin(tl, 0.0, 0.3), t=tl)
    if CUR['prepass']:
        sfx(cf, 'pop'); sfx(ck, 'pop'); sfx(cd, 'pop'); return
    label(p, tl, cf - 0.1, 190, -560, 'Fat Tuesday', None, None, size=40, col=HOT, tcol=WHITE)
    label(p, tl, ck - 0.1, -150, -700, 'King Adolf Frederick', None, None, size=38, col=INK, tcol=WHITE)
    kd = pop(tl, cd - 0.15, 0.45)
    if kd > 0:
        with p.at(200, -40, kd):
            p.ell(0, 0, 130, 30, fill=WHITE, ol=INK, w=4)
            p.ell(0, -8, 80, 18, fill=(236, 226, 208))
            p.text(0, -90, 'huge dinner', 34, INK)

def st_menu(p, tl, R, i):
    table(p)
    cl = R.cue(i, 'lobster'); cc = R.cue(i, 'caviar'); cs = R.cue(i, 'sauerkraut'); cp = R.cue(i, 'champagne')
    diary(p, 0, -430, 1.0, a=fin(tl, 0.0, 0.3))
    items = [(cl, lambda k: lobster(p, -200, -60, 0.8 * k)), (cc, lambda k: caviar(p, -10, -30, 1.15 * k)),
             (cs, lambda k: kraut(p, 145, -30, 1.1 * k)), (cp, lambda k: champagne(p, 265, -10, 1.1 * k))]
    for c, fn in items:
        k = pop(tl, c - 0.1, 0.4)
        if k > 0: fn(k)
    if CUR['prepass']:
        sfx(cl, 'pop'); sfx(cc, 'pop'); sfx(cs, 'pop'); sfx(cp, 'pop'); return
    label(p, tl, 0.1, 0, -740, "a courtier's diary lists:", None, None, size=36, col=common.GOLD, tcol=INK)

def st_dessert(p, tl, R, i):
    table(p)
    cd = R.cue(i, 'dessert'); cb = R.cue(i, 'bowl'); cm = R.cue(i, 'milk')
    kb = fin(tl, cb - 0.3, 0.4)
    if kb < 1:
        semla(p, 0, -20 - 160 * ease((tl - (cb - 0.3)) / 0.4) if tl > cb - 0.3 else -20, 1.3, a=1 - kb if tl > cb - 0.3 else fin(tl, 0, 0.3), t=tl, squash=0.3 * bounce(tl))
    if kb > 0:
        bowl(p, 0, -20, 1.1, a=kb, t=tl)
    if CUR['prepass']:
        sfx(cd, 'chime'); sfx(cb, 'pop'); sfx(cm, 'pop'); return
    label(p, tl, cd - 0.1, 0, -720, 'then: dessert', None, None, size=42, col=HOT, tcol=WHITE)
    label(p, tl, cm, 0, -600, 'hetvägg: semla in hot milk', None, None, size=34, col=BLUE, tcol=WHITE)

def st_later(p, tl, R, i):
    table(p)
    c3 = R.cue(i, '3'); cd = R.cue(i, 'dead')
    clock(p, 170, -330, 1.0, a=fin(tl, 0.0, 0.3), t=tl, spin=ease((tl - 0.2) / 1.6))
    dead = tl > cd - 0.1
    king(p, -170, -20, 1.2, a=fin(tl, 0.0, 0.3), t=tl, face='faint' if dead else 'smile', with_crown=not dead, fork=not dead)
    if dead:
        kc = ease((tl - cd + 0.1) / 0.6)
        crown(p, lerp(-170, -20, kc), lerp(-465, -60, kc) - 90 * math.sin(kc * math.pi), 0.84, rot=kc * 2.2)
    if CUR['prepass']:
        sfx(c3, 'pop'); sfx(cd + 0.5, 'stamp'); return
    label(p, tl, c3 - 0.1, 160, -510, 'about 3 hours later', None, None, size=34, col=INK, tcol=WHITE)
    label(p, tl, cd, -170, -700, '12 February 1771', None, None, size=36, col=HOT, tcol=WHITE)

def st_legend(p, tl, R, i):
    table(p)
    c14 = R.cue(i, '14'); cr = R.cue(i, 'record'); cl = R.cue(i, 'later')
    n = 14
    for k in range(n):
        kk = pop(tl, c14 - 0.5 + k * 0.06, 0.35)
        if kk > 0:
            cx = -300 + (k % 7) * 100; cy = -40 - (k // 7) * 125
            with p.at(cx, cy, kk * 0.36): semla(p, 0, 0, 1.0)
    if CUR['prepass']:
        sfx(c14, 'pop'); sfx(cr, 'stamp'); sfx(cl, 'pop'); return
    kb = pop(tl, c14 - 0.15, 0.45)
    if kb > 0:
        with p.at(0, -520, 0.6 + 0.4 * kb):
            txt = '14 SEMLOR?'
            wd = tw(txt, 74) / 2 + 36
            p.rect(-wd + 8, -60 + 10, wd + 8, 60 + 10, fill=INK, r=20)
            p.rect(-wd, -60, wd, 60, fill=common.GOLD, ol=INK, w=6, r=20)
            p.text(0, 4, txt, 74, INK)
    label(p, tl, 0.1, 0, -700, 'the legend says', None, None, size=38, col=BLUE, tcol=WHITE)
    stamp(p, 0, -305, 'NO RECORD IN THE ARCHIVES', pop(tl, cr - 0.05, 0.4), size=46, col=HOT)
    label(p, tl, cl - 0.2, 0, -415, 'the number came much later', None, None, size=32, col=INK, tcol=WHITE)

def st_doctors(p, tl, R, i):
    table(p)
    cs = R.cue(i, 'stroke'); c60 = R.cue(i, '60'); cu = R.cue(i, 'unwell')
    doctor(p, -170, -20, 1.2, a=fin(tl, 0.0, 0.3))
    king(p, 190, -20, 1.15, a=fin(tl, 0.0, 0.3), t=tl, with_crown=True, fork=False)
    if CUR['prepass']:
        sfx(cs, 'stamp'); sfx(c60, 'pop'); sfx(cu, 'pop'); return
    label(p, tl, cs - 0.15, -150, -560, 'doctors: a stroke', None, None, size=38, col=HOT, tcol=WHITE)
    label(p, tl, c60 - 0.1, 190, -640, 'age 60', None, None, size=40, col=INK, tcol=WHITE)
    label(p, tl, cu - 0.1, 150, -740, 'unwell for years', None, None, size=36, col=common.GOLD, tcol=INK)

def st_long(p, tl, R, i):
    table(p)
    cb = R.cue(i, 'bun'); cl = R.cue(i, 'long')
    # a tall stack of plates: years of rich dinners, the semla on top
    n = int(clamp((tl - 0.1) / 1.4) * 9)
    for k in range(n):
        yy = -30 - k * 34
        p.ell(0, yy, 190, 30, fill=WHITE, ol=INK, w=4)
        p.ell(0, yy - 4, 120, 16, fill=(236, 226, 208))
    top = -30 - max(0, n - 1) * 34
    ks = pop(tl, cb - 0.2, 0.45)
    if ks > 0:
        with p.at(0, top - 20, ks * 0.55): semla(p, 0, 0, 1.0, t=tl)
    if CUR['prepass']:
        sfx(cb, 'pop'); sfx(cl, 'chime'); return
    stext(p, 300, -330 + 8 * math.sin(tl * 2.5), '?', 200, HOT, outline=INK, ow=5)
    label(p, tl, cl - 0.3, 0, -720, 'years of rich dinners', None, None, size=38, col=BLUE, tcol=WHITE)

def st_q(p, tl, R, i):
    table(p)
    cs = R.cue(i, 'season'); ce = R.cue(i, 'eat')
    semla(p, -130, -20, 1.2, t=tl, squash=bounce(tl))
    hw = tw('SEMLA SEASON', 50)
    flag(p, -hw / 2 - 20, -600, 100, 64, t=tl, amp=6, a=fin(tl, cs - 0.2, 0.3))
    if CUR['prepass']:
        sfx(cs, 'pop'); sfx(ce + 0.6, 'chime'); return
    kp = pop(tl, cs - 0.15, 0.45)
    if kp > 0:
        with p.at(60, -600, kp): stext(p, 0, 0, 'SEMLA SEASON', 50, INK, outline=PAPER, ow=4)
    label(p, tl, cs + 0.4, 0, -500, 'after Christmas until Easter', None, None, size=32, col=common.GOLD, tcol=INK)
    stext(p, 250, -280 + 8 * math.sin(tl * 2.5), '?', 200, HOT, outline=INK, ow=5)
    label(p, tl, ce - 0.6, 0, -720, 'How many could you eat?', None, None, size=44, col=BLUE, tcol=WHITE)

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
    'name': 'semla', 'tag': 'SWEDEN, EXPLAINED',
    'beats': [('@0', st_hook), ("it's", st_name), ('Stockholm', st_1771), ('diary', st_menu), ('Then', st_dessert),
              ('About', st_later), ('legend', st_legend), ('His', st_doctors), ('So', st_long), ('In', st_q), ('@sign', st_sign)],
    'credits': {},
    'my_credits': {0: 'Sources: Livrustkammaren; Snopes', 1: 'Sources: Visit Sweden; Wikipedia',
                   2: 'Sources: Livrustkammaren; Royal Palaces', 3: "Sources: Livrustkammaren (Oxenstierna's diary); The Local",
                   4: 'Sources: Livrustkammaren; Wikipedia', 5: 'Sources: Livrustkammaren (post-mortem); Snopes',
                   6: 'Sources: Snopes (Bernadotte Archive); Wikipedia', 7: 'Sources: Royal Palaces; Livrustkammaren',
                   8: 'Source: Livrustkammaren', 9: 'Sources: Wikipedia; Visit Sweden'},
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
