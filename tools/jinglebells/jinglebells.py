import sys, os, math, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import common
from common import *

# History, Explained: Jingle Bells, the first instruments played in space (Gemini 6, Dec 1965)
# v4 renderer (common.py) with the white-paper look patched in here; common.py unchanged.
WORDS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'words.json')))
RAW = [(w['text'], w['start_ms'], w['end_ms']) for w in WORDS]
OVR = {}

INK = (24, 26, 34); PAPER = (250, 246, 238)
XRED = (206, 44, 52); XGREEN = (40, 140, 90); NAVY = (32, 52, 120); SKYB = (176, 214, 244)
STEEL = (196, 202, 214); CAPS = (52, 56, 72); BRASS = (236, 182, 48); MUTE = (120, 116, 130)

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
    lines = [[]]; maxw = 920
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
                d.rounded_rectangle([x - 8, y - size * 0.64, x + wd + 8, y + size * 0.64], radius=16, fill=XRED + (255,))
                d.text((x, y + 1), toks[k], font=f, fill=WHITE + (255,), anchor='lm')
            else:
                d.text((x, y), toks[k], font=f, fill=INK + ((255,) if spoken else (110,)), anchor='lm',
                       stroke_width=4, stroke_fill=PAPER + (255,))
            x += wd + sp

common.make_bg = paper_bg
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
common.synth_fx = lambda *a, **k: _sfx(*a, **k) * 0.63   # stingers ~4 dB lower (review round 1)

# ---------------------------------------------------------------- helpers
def earth(p, rx=420, ry=78):
    """the platform is a slice of Earth seen from orbit"""
    p.ell(0, 30, rx + 20, ry + 14, fill=(60, 40, 20, 26))
    p.ell(0, 0, rx, ry, fill=(150, 200, 238))
    p.ell(-170, -6, 90, 26, fill=(110, 178, 120)); p.ell(120, 18, 120, 28, fill=(110, 178, 120)); p.ell(250, -22, 50, 16, fill=(110, 178, 120))
    p.ell(-40, -30, 120, 14, fill=(255, 255, 255, 170)); p.ell(200, -40, 70, 10, fill=(255, 255, 255, 150))
    p.ell(0, 0, rx, ry, ol=INK, w=4)

def stext(p, x, y, txt, size, col, outline=INK, ow=5):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-0.7, -0.7), (0.7, 0.7), (-0.7, 0.7), (0.7, -0.7)):
        p.text(x + dx * ow, y + dy * ow, txt, size, outline)
    p.text(x, y, txt, size, col)

def sparkle(p, x, y, r, col=BRASS, a=1.0):
    q = r * 0.28
    p.poly([(x, y - r), (x + q, y - q), (x + r, y), (x + q, y + q), (x, y + r), (x - q, y + q), (x - r, y), (x - q, y - q)], fill=col, a=a)

def stars(p, t, pts):
    for j, (x, y, r) in enumerate(pts):
        tw_ = 0.75 + 0.25 * math.sin(t * 3 + j * 1.9)
        sparkle(p, x, y, r * tw_, a=0.9)

def note(p, x, y, s=1.0, col=INK, a=1.0, double=False):
    with p.at(x, y, s, a):
        p.ell(0, 0, 16, 12, fill=col)
        p.line([(14, -2), (14, -62)], col, w=5)
        if double:
            p.ell(44, -8, 16, 12, fill=col); p.line([(58, -10), (58, -70)], col, w=5)
            p.line([(14, -62), (58, -70)], col, w=10)
        else:
            p.line([(14, -62), (34, -44)], col, w=6)

def notes_stream(p, t, x, y, n=5, spread=1.0, t0=0.0, rise=260):
    """music notes drifting up and right from (x, y), looping; visible from t0"""
    if t < t0: return
    for j in range(n):
        u = ((t - t0) * 0.45 + j / n) % 1.0
        a = math.sin(math.pi * u)
        col = (XRED, XGREEN, NAVY)[j % 3]
        note(p, x + 70 * u * spread + 30 * math.sin(u * 6 + j), y - rise * u, 0.9, col=col, a=a, double=(j % 2 == 0))

def capsule(p, x, y, s=1.0, a=1.0, flip=False, hat=0.0):
    """Gemini-style capsule (dark cone) with a white adapter section, side view, nose to the right"""
    sx = -1 if flip else 1
    with p.at(x, y, s, a):
        def P(pts): return [(sx * px, py) for px, py in pts]
        p.poly(P([(-190, -74), (-60, -62), (-60, 62), (-190, 74)]), fill=WHITE, ol=INK, w=5)
        p.line(P([(-150, -70), (-150, 70)]), (190, 190, 200), w=4)
        p.poly(P([(-60, -62), (86, -34), (86, 34), (-60, 62)]), fill=CAPS, ol=INK, w=5)
        p.rect(min(sx * 86, sx * 132), -24, max(sx * 86, sx * 132), 24, fill=CAPS, ol=INK, w=5, r=8)
        p.poly(P([(-10, -50), (40, -40), (40, -14), (-10, -18)]), fill=SKYB, ol=INK, w=3)
        p.line(P([(-40, 10), (60, 10)]), (90, 96, 120), w=4)
        if hat > 0:
            with p.at(sx * 112, -26, hat):
                p.poly([(-34, 4), (34, 4), (sx * 46, -64)], fill=XRED, ol=INK, w=4)
                p.rect(-40, -6, 40, 12, fill=WHITE, ol=INK, w=3, r=6)
                p.circ(sx * 48, -66, 12, fill=WHITE, ol=INK, w=3)

def harmonica(p, x, y, s=1.0, a=1.0, rot=0.0):
    with p.at(x, y, s, a):
        p.rect(-110, -40, 110, 40, fill=(200, 140, 80), ol=INK, w=4, r=8)        # wooden comb
        p.rect(-116, -44, 116, -14, fill=STEEL, ol=INK, w=4, r=10)                # top cover
        p.rect(-116, 14, 116, 44, fill=STEEL, ol=INK, w=4, r=10)                  # bottom cover
        for k in range(4):
            p.rect(-84 + k * 48, -10, -60 + k * 48, 10, fill=INK, r=4)           # 4 holes, 8 notes
        p.line([(-96, -30), (96, -30)], WHITE, w=3, a=0.7)

def bell(p, x, y, r=26):
    p.circ(x, y, r, fill=BRASS, ol=INK, w=4)
    p.circ(x - r * 0.35, y - r * 0.35, r * 0.25, fill=(255, 236, 170))
    p.line([(x - r * 0.5, y + r * 0.3), (x + r * 0.5, y + r * 0.3)], INK, w=4)
    p.circ(x, y + r * 0.55, r * 0.14, fill=INK)

def bells(p, x, y, s=1.0, t=0.0, shake=1.0, a=1.0):
    with p.at(x, y, s, a):
        p.line([(-90, -40), (90, -40)], XRED, w=12)
        for k, bx in enumerate((-72, -36, 0, 36, 72)):
            j = shake * 8 * math.sin(t * 22 + k * 1.3)
            p.line([(bx, -40), (bx + j * 0.4, -10)], INK, w=3)
            bell(p, bx + j, 12 + (k % 2) * 14, 24)
        p.poly([(-90, -40), (-120, -70), (-112, -24)], fill=XRED, ol=INK, w=3)

def astronaut(p, x, y, s=1.0, a=1.0, skin=SKIN, hair=(90, 60, 40)):
    with p.at(x, y, s, a):
        p.rect(-70, -120, 70, 0, fill=(236, 238, 244), ol=INK, w=4, r=40)
        p.rect(-36, -112, 36, -84, fill=(200, 205, 215), ol=INK, w=3, r=8)
        p.circ(0, -178, 66, fill=WHITE, ol=INK, w=5)                              # helmet
        p.circ(0, -172, 48, fill=skin, ol=INK, w=3)
        p.ell(0, -206, 44, 18, fill=hair)
        p.circ(-16, -172, 5, fill=INK); p.circ(16, -172, 5, fill=INK)
        p.arc(0, -162, 14, 30, 150, INK, w=3)

def calendar(p, x, y, s=1.0, a=1.0):
    with p.at(x, y, s, a):
        p.rect(-120, -260, 120, 0, fill=WHITE, ol=INK, w=5, r=14)
        p.rect(-120, -260, 120, -180, fill=XRED, ol=INK, w=5, r=14)
        p.text(0, -220, 'DEC', 50, WHITE)
        p.text(0, -92, '1965', 76, INK)
        for k in (-60, 60): p.rect(k - 8, -284, k + 8, -240, fill=STEEL, ol=INK, w=3, r=6)

def bubble(p, x, y, lines, size=40, a=1.0, tail=(0, 1), col=WHITE, tcol=INK, k=1.0):
    if k <= 0: return
    with p.at(x, y, k, a):
        wd = max(tw(l, size) for l in lines) / 2 + 34; h = len(lines) * size * 0.62 + 26
        tx, ty = tail
        p.poly([(-24 + tx * 40, h - 4), (24 + tx * 40, h - 4), (tx * 90, h + 60 * ty)], fill=col, ol=INK, w=4)
        p.rect(-wd, -h, wd, h, fill=col, ol=INK, w=4, r=30)
        p.rect(-24 + tx * 40 + 3, h - 10, 24 + tx * 40 - 3, h + 2, fill=col)
        for li, l in enumerate(lines):
            p.text(0, -h + 26 + size * 0.62 + li * size * 1.24, l, size, tcol)

def console(p, x, y, s=1.0, a=1.0, t=0.0):
    """Mission Control desk with a flight controller in a headset"""
    with p.at(x, y, s, a):
        p.circ(0, -190, 36, fill=SKIN, ol=INK, w=4); p.ell(0, -214, 36, 16, fill=(60, 45, 35))
        p.circ(-12, -190, 4, fill=INK); p.circ(12, -190, 4, fill=INK); p.arc(0, -182, 10, 30, 150, INK, w=3)
        p.arc(0, -196, 42, 190, 350, INK, w=6); p.circ(-40, -188, 10, fill=INK)
        p.line([(-40, -184), (-20, -164)], INK, w=4)
        p.rect(-56, -152, 56, -60, fill=(250, 250, 252), ol=INK, w=4, r=26)
        p.poly([(-200, -70), (200, -70), (230, 0), (-230, 0)], fill=(120, 128, 150), ol=INK, w=5)
        for k, mx in enumerate((-150, 150)):
            p.rect(mx - 60, -170, mx + 60, -80, fill=(40, 60, 70), ol=INK, w=4, r=8)
            for j in range(3):
                ww = 30 + 50 * (0.5 + 0.5 * math.sin(t * 3 + j + k * 2))
                p.line([(mx - 44, -150 + j * 24), (mx - 44 + ww, -150 + j * 24)], (120, 230, 150), w=5)

def waves(p, x, y, t, n=3, s=1.0, a=1.0, ang=0):
    with p.at(x, y, s, a):
        for k in range(n):
            u = ((t * 1.2) + k / n) % 1.0
            p.arc(0, 0, 30 + 90 * u, ang - 35, ang + 35, NAVY, w=8, a=math.sin(math.pi * u))

def sleigh(p, x, y, s=1.0, a=1.0):
    with p.at(x, y, s, a):
        p.line([(-110, 40), (100, 40), (130, 10)], INK, w=8)
        p.line([(-70, 40), (-70, 10)], INK, w=6); p.line([(60, 40), (60, 10)], INK, w=6)
        p.poly([(-120, -60), (90, -40), (110, 10), (-110, 10)], fill=XRED, ol=INK, w=5)
        p.rect(-70, -100, 30, -40, fill=(150, 40, 40), ol=INK, w=4, r=20)   # a sack of gifts
        p.line([(-20, -100), (-20, -112)], INK, w=6)

def museum_case(p, x, y, s=1.0, a=1.0, t=0.0):
    with p.at(x, y, s, a):
        p.rect(-230, -60, 230, 0, fill=(236, 228, 214), ol=INK, w=5, r=6)        # plinth
        p.rect(-210, -340, 210, -60, fill=(210, 234, 246, 140), ol=INK, w=5, r=8)  # glass
        p.line([(-170, -320), (-120, -90)], WHITE, w=8, a=0.8)
        harmonica(p, -60, -150, 0.7)
        bells(p, 100, -210, 0.62, t=t, shake=0.15)

def stamp(p, x, y, txt, k, size=64, col=XRED):
    if k <= 0: return
    with p.at(x, y, 0.6 + 0.4 * k + (0.25 * (1 - k) if k < 1 else 0)):
        wd = tw(txt, size) / 2 + 30; h = size * 0.82
        p.rect(-wd, -h, wd, h, fill=(255, 250, 244, 240), ol=col, w=9, r=14)
        p.text(0, 3, txt, size, col)

STARS = [(-330, -470, 16), (330, -520, 14), (-250, -150, 12), (320, -200, 18), (-360, -320, 10), (230, -440, 10)]

# ---------------------------------------------------------------- beats
def st_hook(p, tl, R, i):
    earth(p)
    cj = R.cue(i, 'Jingle')
    if CUR['prepass']:
        sfx(cj, 'stamp'); sfx(R.cue(i, 'space'), 'chime'); return
    stars(p, tl, STARS)
    bob = 10 * math.sin(tl * 2.2)
    capsule(p, -150, -260 + bob, 0.95)
    harmonica(p, 190, -170 - 8 * math.sin(tl * 2.6 + 1), 0.8)
    bells(p, 262, -415 + 8 * math.sin(tl * 2.0), 0.75, t=tl, shake=1.0)
    for j, (nx, ny, col, dbl) in enumerate(((40, -250, XRED, True), (100, -360, XGREEN, False), (-10, -420, NAVY, False))):
        note(p, nx + 6 * math.sin(tl * 2.4 + j), ny + 10 * math.sin(tl * 2.9 + j * 1.7), 1.0, col=col, double=dbl)
    # hook text from frame 0; JINGLE BELLS punches when it is spoken
    stext(p, 0, -752, 'FIRST INSTRUMENTS', 56, INK, outline=PAPER, ow=4)
    stext(p, 0, -684, 'PLAYED IN SPACE:', 56, INK, outline=PAPER, ow=4)
    pulse = 1.0 + (0.16 * math.exp(-(tl - cj) * 5) if tl >= cj else 0.0)
    with p.at(0, -574, pulse):
        wd = tw('JINGLE BELLS', 72) / 2 + 34
        p.rect(-wd + 6, -56 + 8, wd + 6, 56 + 8, fill=INK, r=22)
        p.rect(-wd, -56, wd, 56, fill=XRED, ol=INK, w=5, r=22)
        p.text(0, 3, 'JINGLE BELLS', 72, WHITE)
        sparkle(p, -wd + 4, -52, 22, col=BRASS); sparkle(p, wd - 4, 50, 18, col=BRASS)

def st_prank(p, tl, R, i):
    earth(p)
    stars(p, tl, STARS)
    cp = R.cue(i, 'prank')
    capsule(p, -20, -300 + 8 * math.sin(tl * 2.2), 1.05, hat=pop(tl, cp - 0.1, 0.45))
    if CUR['prepass']: sfx(cp, 'stamp'); return
    stamp(p, 0, -620, 'A PRANK', pop(tl, cp, 0.35), size=72)

def st_dec(p, tl, R, i):
    earth(p)
    calendar(p, -230, -150, 0.95, a=fin(tl, 0.0, 0.3))
    k1 = pop(tl, R.cue(i, 'Wally'), 0.45); k2 = pop(tl, R.cue(i, 'Tom'), 0.45)
    if k1 > 0:
        with p.at(70, -40, k1): astronaut(p, 0, 0, 0.9)
    if k2 > 0:
        with p.at(270, -40, k2): astronaut(p, 0, 0, 0.9, hair=(60, 45, 35), skin=(236, 196, 166))
    if CUR['prepass']: sfx(R.cue(i, 'Wally')); sfx(R.cue(i, 'Tom'))
    label(p, tl, R.cue(i, 'Wally') + 0.1, 70, -330, 'Wally Schirra', None, None, size=30, col=BRASS, tcol=INK)
    label(p, tl, R.cue(i, 'Tom') + 0.1, 270, -420, 'Tom Stafford', None, None, size=30, col=BRASS, tcol=INK)
    label(p, tl, R.cue(i, 'Gemini'), 0, -560, 'Gemini 6', None, None, size=44, col=NAVY, tcol=WHITE)

def st_meet(p, tl, R, i):
    earth(p)
    stars(p, tl, STARS)
    k = ease(tl / 1.6)
    capsule(p, lerp(-520, -150, k), -330, 0.62)
    capsule(p, lerp(520, 150, k), -330, 0.62, flip=True)
    label(p, tl, 0.3, -170, -470, 'Gemini 6', None, None, size=32, col=NAVY, tcol=WHITE)
    label(p, tl, 0.5, 170, -200, 'Gemini 7', None, None, size=32, col=STEEL, tcol=INK)
    cf = R.cue(i, 'first')
    if CUR['prepass']: sfx(cf, 'stamp'); return
    kf = pop(tl, cf, 0.4)
    if kf > 0:
        with p.at(0, -640, kf):
            stext(p, 0, -40, 'FIRST MEETING', 54, WHITE, outline=NAVY, ow=6)
            stext(p, 0, 30, 'IN ORBIT', 54, WHITE, outline=NAVY, ow=6)

def st_radio(p, tl, R, i):
    earth(p)
    capsule(p, -210, -470 + 6 * math.sin(tl * 2), 0.55)
    console(p, 120, -10, 0.8, t=tl)
    cr = R.cue(i, 'radioed'); co = R.cue(i, 'object'); cn = R.cue(i, 'north')
    if tl > cr - 0.2: waves(p, -110, -400, tl, s=1.0, ang=40)
    if CUR['prepass']: sfx(cr); sfx(co, 'pop'); sfx(cn, 'whoosh'); return
    bubble(p, -150, -680, ['An object…', 'like a satellite'] if tl >= co else ['Mission Control…'],
           size=36, tail=(-0.6, 1), k=pop(tl, cr, 0.4))
    if tl > cn - 0.2:
        u = clamp((tl - cn + 0.2) / 1.4)
        y = lerp(-560, -250, ease(u))
        p.text(330, -600, 'N', 38, INK, a=fin(tl, cn - 0.2, 0.2)); p.text(330, -190, 'S', 38, INK, a=fin(tl, cn - 0.2, 0.2))
        p.line([(330, -560), (330, y)], (200, 190, 175), w=6)
        sparkle(p, 330, y, 30, col=XRED)
        p.circ(330, y, 10, fill=WHITE)

def st_santa(p, tl, R, i):
    earth(p)
    stars(p, tl, STARS)
    cs = R.cue(i, 'Santa')
    k = clamp((tl + 0.2) / 2.6)
    sx = lerp(-480, 360, k); sy = -300 - 80 * math.sin(math.pi * k)
    for j in range(7):
        sparkle(p, sx - 70 - j * 46, sy + 30 + 6 * math.sin(j + tl * 4), 12 - j, col=BRASS, a=0.9 - j * 0.11)
    sleigh(p, sx, sy, 0.8)
    if CUR['prepass']: sfx(R.cue(i, 'pilot')); sfx(cs, 'chime'); return
    bubble(p, 0, -640, ['Its pilot?'] if tl < cs else ['Its pilot?', 'SANTA.'], size=44, tail=(-0.5, 1), k=pop(tl, R.cue(i, 'hinted'), 0.4))

def st_music(p, tl, R, i):
    earth(p)
    stars(p, tl, STARS)
    ch = R.cue(i, 'harmonica'); cb = R.cue(i, 'bells'); cl = R.cue(i, 'Live'); cj = R.cue(i, 'Jingle')
    kh = pop(tl, ch - 0.3, 0.45)
    if kh > 0:
        with p.at(-90, -230 + 6 * math.sin(tl * 3), kh): harmonica(p, 0, 0, 1.25)
    kb = pop(tl, cb - 0.3, 0.45)
    if kb > 0:
        with p.at(230, -430, kb): bells(p, 0, 0, 0.9, t=tl, shake=1.0 if tl > cb - 0.3 else 0)
    notes_stream(p, tl, 30, -320, n=6, t0=cl - 0.2)
    if CUR['prepass']:
        sfx(ch - 0.3); sfx(cb - 0.3); sfx(cl, 'stamp'); sfx(cj, 'chime'); return
    label(p, tl, R.cue(i, 'eight'), -90, -90, 'just 8 notes', None, None, size=34, col=BRASS, tcol=INK)
    label(p, tl, cb, 230, -300, 'small bells', None, None, size=32, col=XRED, tcol=WHITE)
    stamp(p, 0, -650, 'LIVE FROM ORBIT', pop(tl, cl, 0.35), size=52, col=NAVY)

def st_secret(p, tl, R, i):
    earth(p)
    cm = R.cue(i, 'Mission'); cy = R.cue(i, "you're")
    with p.at(-210, -40, 0.9, fin(tl, 0.0, 0.3)):
        p.rect(-120, -330, 120, 0, fill=WHITE, ol=INK, w=5, r=12)
        p.rect(-50, -350, 50, -310, fill=STEEL, ol=INK, w=4, r=8)
        p.text(0, -270, 'FLIGHT PLAN', 30, INK)
        for k in range(5): p.line([(-86, -220 + k * 40), (86 - 50 * (k % 2), -220 + k * 40)], (170, 165, 160), w=6)
    label(p, tl, R.cue(i, 'secretly'), -210, -440, 'Rehearsed in secret', None, None, size=32, col=INK, tcol=WHITE)
    console(p, 200, -10, 0.62, a=fin(tl, cm - 0.3, 0.3), t=tl)
    if CUR['prepass']: sfx(cm - 0.3); sfx(cy, 'chime'); return
    bubble(p, 150, -470, ["You're", 'too much.'], size=50, tail=(0.3, 1), k=pop(tl, cy, 0.4))

def st_museum(p, tl, R, i):
    earth(p)
    museum_case(p, 0, -20, 1.0, a=fin(tl, 0.0, 0.3), t=tl)
    c7 = R.cue(i, '1967'); cs = R.cue(i, 'Smithsonian')
    if CUR['prepass']: sfx(c7); sfx(cs, 'chime'); return
    k = pop(tl, c7, 0.4)
    if k > 0:
        with p.at(0, -620, k): stext(p, 0, 0, '1967', 100, NAVY, outline=PAPER, ow=5)
    label(p, tl, cs, 0, -470, 'National Air and Space Museum', None, None, size=30, col=BRASS, tcol=INK)

def st_q(p, tl, R, i):
    earth(p)
    stars(p, tl, STARS)
    capsule(p, -150, -280 + 8 * math.sin(tl * 2.2), 0.7)
    notes_stream(p, tl, -60, -300, n=5, t0=0.0)
    stext(p, 170, -380 + 8 * math.sin(tl * 2.5), '?', 200, XRED, outline=PAPER, ow=5)
    if CUR['prepass']: sfx(R.cue(i, 'song'), 'chime'); return
    label(p, tl, R.cue(i, 'song'), 0, -640, 'Your song from space?', None, None, size=40, col=NAVY, tcol=WHITE)
    label(p, tl, R.cue(i, 'what'), 0, -100, 'Tell me in the comments', None, None, size=32, col=BRASS, tcol=INK)

def st_sign(p, tl, R, i):
    earth(p)
    with p.at(0, -20, 1.35, fin(tl, 0.1, 0.4)):
        p.ell(0, 0, 150, 26, fill=(205, 150, 50), ol=INK, w=3)
        p.poly([(-110, -150), (110, -150), (90, -30), (60, -14), (-60, -14), (-90, -30)], fill=common.GOLD, ol=INK, w=4)
        p.ell(0, -150, 110, 22, fill=(120, 70, 40), ol=INK, w=3)
        p.arc(118, -100, 34, -80, 100, INK, w=20); p.arc(118, -100, 34, -80, 100, common.GOLD, w=12)
        p.text(0, -270 + 6 * math.sin(tl * 2.2), '?', 150, INK)
    p.text(0, -640, '@curiositea.tea', 56, INK, a=fin(tl, 0.4, 0.4))
    p.text(0, -570, 'Follow for one story a day', 32, NAVY, a=fin(tl, 0.7, 0.4))

SPEC = {
    'name': 'jinglebells', 'tag': 'HISTORY, EXPLAINED',
    'beats': [('@0', st_hook), ('It', st_prank), ('December', st_dec), ('had', st_meet), ('Before', st_radio),
              ('Then', st_santa), ('Schirra', st_music), ('Both', st_secret), ('In', st_museum), ('So', st_q), ('@sign', st_sign)],
    'credits': {},
    'my_credits': {0: 'Sources: NASA; Smithsonian', 2: 'Source: National Air and Space Museum',
                   3: 'Source: National Air and Space Museum', 4: 'Sources: NASA; Smithsonian',
                   5: 'Sources: Smithsonian; National Air and Space Museum', 6: 'Sources: NASA; Smithsonian',
                   7: 'Sources: Smithsonian Magazine; National Air and Space Museum', 8: 'Source: National Air and Space Museum'},
}

if __name__ == '__main__':
    raw, sign, work, out = sys.argv[1:5]
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    frames = [float(x) for x in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
    render(SPEC, RAW, raw, sign, work, out, overrides=OVR, frames_only=frames, workers=workers)
