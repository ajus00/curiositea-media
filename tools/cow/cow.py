import sys, os, math, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import common
from common import *

# History, Explained: Chicago's innocent cow (Great Chicago Fire, 1871)
# v4 renderer (common.py) with the white-paper look patched in here (as tools/zipper); common.py unchanged.
WORDS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'words.json')))
RAW = [(w['text'], w['start_ms'], w['end_ms']) for w in WORDS]
OVR = {}

INK = (24, 26, 34); PAPER = (250, 246, 238)
BLUE = (0, 106, 167); YELLOW = (254, 204, 0); HOT = (222, 60, 52); ICE = (150, 210, 240)
STEEL = (196, 202, 214); MUTE = (120, 116, 130); LEAF = (60, 140, 80)
ACCENT = (214, 84, 30)          # burnt orange: this reel's accent
EMBER = (255, 150, 40); FIRE1 = (255, 196, 70); FIRE2 = (240, 96, 34); SMOKE = (120, 112, 110)
BARN = (178, 52, 42); BARN_D = (130, 36, 30); WOODC = (196, 150, 98); BRICK = (184, 86, 62)
COWW = (252, 250, 246); COWB = (40, 34, 36); PINK = (244, 170, 170); HAY = (232, 196, 96)
NAVY = (30, 44, 90)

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
                d.rounded_rectangle([x - 8, y - size * 0.64, x + wd + 8, y + size * 0.64], radius=16, fill=ACCENT + (255,))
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

_pre = common.Reel.prepass
def _prepass(self):
    pops, extras = _pre(self)
    b4 = self.starts[4] + 0.05
    extras = [(t + 0.25, k) if (k == 'whoosh' and abs(t - b4) < 1e-6) else (t, k) for t, k in extras]
    return pops, extras
common.Reel.prepass = _prepass

_sfx = common.synth_fx
common.synth_fx = lambda *a, **k: _sfx(*a, **k) * 0.28   # review r1: hits were masking key words; -7 dB vs celsius
_smu = common.synth_music
common.synth_music = lambda *a, **k: _smu(*a, **k) * 0.79   # -2 dB bed: keeps speech-gated voice >= ~15 dB above music at sentence ends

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

JACK = None
# ---------------------------------------------------------------- helpers
def pill(p, x, y, txt, size=34, col=ACCENT, tcol=WHITE, k=1.0, a=1.0):
    if k <= 0: return
    with p.at(x, y, k, a):
        wd = tw(txt, size) / 2 + 22; h = size * 0.85
        p.rect(-wd + 3, -h + 6, wd + 3, h + 6, fill=(0, 0, 0, 70), r=h)
        p.rect(-wd, -h, wd, h, fill=col, ol=INK, w=3, r=h)
        p.text(0, 1, txt, size, tcol)

def calendar(p, x, y, s=1.0, a=1.0, top='OCT 8', year='1871', col=ACCENT):
    with p.at(x, y, s, a):
        p.rect(-130, -250, 130, 0, fill=WHITE, ol=INK, w=5, r=14)
        p.rect(-130, -250, 130, -170, fill=col, ol=INK, w=5, r=14)
        p.text(0, -210, top, 44, WHITE)
        p.text(0, -86, year, 80, INK)
        for k in (-60, 60): p.rect(k - 8, -274, k + 8, -232, fill=STEEL, ol=INK, w=3, r=6)

def blaze(p, x, y, s=1.0, t=0.0, seed=0, a=1.0):
    """a big flickering flame tongue (base at y)"""
    f = 1 + 0.10 * math.sin(t * 9 + seed * 2.1) + 0.06 * math.sin(t * 15 + seed)
    sw = 8 * math.sin(t * 6 + seed)
    with p.at(x, y, s, a):
        p.ell(0, -40, 70 * f, 60 * f, fill=(255, 170, 60, 50))
        p.poly([(-50, 0), (-46, -50), (-20, -90 * f), (sw - 4, -150 * f), (10, -100 * f), (34, -120 * f), (50, -50), (46, 0)], fill=FIRE2, ol=INK, w=3)
        p.poly([(-30, 0), (-26, -40), (sw * 0.6, -100 * f), (14, -66 * f), (30, -40), (28, 0)], fill=FIRE1)
        p.poly([(-12, 0), (-10, -24), (sw * 0.3, -54 * f), (10, -24), (10, 0)], fill=(255, 246, 210))

def lantern(p, x, y, s=1.0, t=0.0, a=1.0, lit=True):
    with p.at(x, y, s, a):
        p.arc(0, -96, 22, 180, 360, INK, w=5)
        p.rect(-26, -96, 26, -82, fill=STEEL, ol=INK, w=3, r=4)
        p.rect(-22, -82, 22, -14, fill=(255, 236, 170) if lit else (230, 230, 230), ol=INK, w=3, r=8)
        if lit:
            f = 1 + 0.12 * math.sin(t * 12)
            p.poly([(0, -64 * f), (8, -40), (0, -30), (-8, -40)], fill=FIRE2)
        p.rect(-30, -14, 30, 0, fill=STEEL, ol=INK, w=3, r=4)
        for xx in (-22, 22): p.line([(xx, -82), (xx, -14)], INK, w=3)

def cow(p, x, y, s=1.0, a=1.0, t=0.0, kick=0.0, halo=0.0, blink=True, face=1):
    """friendly black-and-white cow, side view; face=1 looks right. kick lifts the back leg."""
    with p.at(x, y, s, a):
        F = face
        p.ell(0, 6, 190, 20, fill=(60, 40, 20, 36))
        # tail (swishes from frame 0)
        sw = 0.5 * math.sin(t * 3.2)
        tx0, ty0 = -F * 150, -230
        tx1, ty1 = tx0 - F * (40 + 20 * sw), -120 + 10 * sw
        p.line([(tx0, ty0), (tx0 - F * 30, -180), (tx1, ty1)], INK, w=7)
        p.ell(tx1, ty1 + 14, 12, 20, fill=COWB)
        # legs (back leg = the one away from the face)
        kb = clamp(kick)
        for lx, back in ((-F * 110, True), (-F * 70, True), (F * 70, False), (F * 110, False)):
            dx = -F * 60 * kb if (back and lx == -F * 110) else 0
            dy = -60 * kb if (back and lx == -F * 110) else 0
            p.poly([(lx - 18, -160), (lx + 18, -160), (lx + 16 + dx, -20 + dy), (lx - 16 + dx, -20 + dy)], fill=COWW, ol=INK, w=4)
            p.rect(lx - 18 + dx, -24 + dy, lx + 18 + dx, 0 + dy, fill=COWB, r=6)
        # body
        p.ell(0, -220, 165, 92, fill=COWW, ol=INK, w=5)
        p.ell(-F * 60, -250, 52, 40, fill=COWB)
        p.ell(F * 40, -180, 40, 30, fill=COWB)
        p.ell(-F * 110, -190, 30, 34, fill=COWB)
        p.ell(F * 10, -150, 34, 16, fill=PINK, ol=INK, w=3)      # udder
        # head
        hx = F * 175
        p.ell(hx, -290, 62, 70, fill=COWW, ol=INK, w=5)
        p.ell(hx - F * 14, -320, 30, 26, fill=COWB)
        p.poly([(hx - 40, -350), (hx - 58, -392), (hx - 30, -360)], fill=HAY, ol=INK, w=3)
        p.poly([(hx + 40, -350), (hx + 58, -392), (hx + 30, -360)], fill=HAY, ol=INK, w=3)
        p.ell(hx - F * 70, -330, 30, 14, fill=COWW, ol=INK, w=4)
        p.ell(hx + F * 5, -244, 52, 34, fill=PINK, ol=INK, w=4)
        p.circ(hx - 14, -246, 6, fill=INK); p.circ(hx + 22, -246, 6, fill=INK)
        bl = blink and ((t + 1.5) % 3.1) < 0.12
        for ex in (hx - 22, hx + 22):
            if bl: p.line([(ex - 10, -300), (ex + 10, -300)], INK, w=4)
            else:
                p.circ(ex, -300, 11, fill=INK); p.circ(ex + 3, -304, 3.5, fill=WHITE)
        p.ell(hx - 40, -276, 10, 6, fill=(250, 150, 150, 160)); p.ell(hx + 40, -276, 10, 6, fill=(250, 150, 150, 160))
        # bell
        p.line([(hx - 34, -228), (hx, -212), (hx + 34, -228)], ACCENT, w=6)
        p.circ(hx, -200, 14, fill=common.GOLD, ol=INK, w=3)
        if halo > 0:
            with p.at(hx, -410, halo):
                p.ell(0, 0, 70, 18, ol=common.GOLD, w=10)
                p.ell(0, 0, 70, 18, ol=(255, 240, 180), w=3)

def skyline(p, y=0, t=0.0, burn=1.0, a=1.0, wide=1.0):
    """1870s city: row of buildings + church spire, burning"""
    with p.at(0, y, 1.0, a):
        bs = [(-400, -250, -300), (-300, -200, -360), (-200, -120, -280), (-120, -30, -420), (-30, 60, -320),
              (60, 150, -380), (150, 240, -290), (240, 330, -350), (330, 410, -270)]
        for i, (x0, x1, top) in enumerate(bs):
            x0 *= wide; x1 *= wide
            p.rect(x0, top, x1, 0, fill=(92, 84, 90) if i % 2 else (112, 100, 104), ol=INK, w=4)
            for wy in range(int(top) + 40, -30, 60):
                for wx in (x0 + 22, (x0 + x1) / 2 - 8, x1 - 38):
                    lit = (int(wx * 7 + wy * 3) % 5) < 3
                    p.rect(wx, wy, wx + 16, wy + 26, fill=(255, 190, 90) if lit else (70, 64, 70))
        # spire
        p.poly([(-75 * wide, -420), (-75 * wide, -520), (-60 * wide, -470)], fill=(92, 84, 90), ol=INK, w=4)
        if burn > 0:
            for i, (x0, x1, top) in enumerate(bs):
                cx = (x0 + x1) / 2 * wide
                blaze(p, cx, top + 10, (0.8 + 0.25 * ((i * 37) % 3) / 2) * burn, t, seed=i)
            # smoke
            for i in range(5):
                sx = -300 + i * 150; sy = -470 - 30 * math.sin(t * 0.8 + i) - (t * 12 + i * 40) % 60
                p.ell(sx, sy, 90, 40, fill=SMOKE + (int(70 * burn),))

def cottage(p, x, y, s=1.0, a=1.0, night=False):
    with p.at(x, y, s, a):
        p.ell(0, 6, 170, 16, fill=(60, 40, 20, 36))
        p.rect(-140, -190, 140, 0, fill=WOODC, ol=INK, w=5)
        for yy in range(-170, 0, 30): p.line([(-138, yy), (138, yy)], (170, 124, 78), w=3)
        p.poly([(-170, -186), (0, -300), (170, -186)], fill=(110, 80, 60), ol=INK, w=5)
        p.rect(-30, -110, 30, 0, fill=(110, 70, 40), ol=INK, w=4, r=4)
        for wx in (-95, 95):
            p.rect(wx - 30, -140, wx + 30, -80, fill=(60, 70, 110) if night else (255, 236, 170), ol=INK, w=4)
            p.line([(wx, -140), (wx, -80)], INK, w=3)
        p.rect(70, -290, 104, -220, fill=BRICK, ol=INK, w=4)

def barn(p, x, y, s=1.0, a=1.0):
    with p.at(x, y, s, a):
        p.ell(0, 6, 170, 16, fill=(60, 40, 20, 36))
        p.poly([(-150, 0), (-150, -200), (-110, -280), (0, -330), (110, -280), (150, -200), (150, 0)], fill=BARN, ol=INK, w=5)
        p.rect(-60, -150, 60, 0, fill=BARN_D, ol=INK, w=4)
        p.line([(-60, -150), (60, 0)], WHITE, w=6); p.line([(60, -150), (-60, 0)], WHITE, w=6)
        p.rect(-30, -250, 30, -200, fill=HAY, ol=INK, w=4)

def newspaper(p, x, y, s=1.0, a=1.0, t=0.0):
    with p.at(x, y, s, a):
        p.rect(-180 + 8, -480 + 10, 180 + 8, 0 + 10, fill=(0, 0, 0, 40), r=6)
        p.rect(-180, -480, 180, 0, fill=(248, 244, 230), ol=INK, w=5, r=6)
        p.text(0, -440, 'CHICAGO DAILY', 30, INK, weight='Bold')
        p.line([(-160, -414), (160, -414)], INK, w=3)
        p.text(0, -374, 'THE COW', 54, INK)
        p.text(0, -320, 'DID IT!', 54, ACCENT)
        p.rect(-150, -280, 150, -130, fill=(230, 224, 206), ol=INK, w=3)
        cow(p, -10, -146, 0.33, t=t, blink=False)
        lantern(p, -105, -150, 0.6, t=t)
        for yy in (-100, -70, -40):
            p.line([(-150, yy), (150, yy)], (190, 186, 176), w=6)

def bed(p, x, y, s=1.0, a=1.0, t=0.0):
    with p.at(x, y, s, a):
        p.ell(0, 6, 300, 18, fill=(60, 40, 20, 36))
        p.rect(-290, -220, -260, 0, fill=(130, 84, 50), ol=INK, w=4, r=6)
        p.rect(260, -160, 290, 0, fill=(130, 84, 50), ol=INK, w=4, r=6)
        p.rect(-262, -110, 262, -50, fill=(150, 100, 60), ol=INK, w=4, r=6)
        # sleepers (heads on pillows) under one big quilt
        p.rect(-250, -150, -150, -110, fill=WHITE, ol=INK, w=3, r=14)
        for i, hx in enumerate((-200, -120, -40, 40, 120)):
            r = 30 if i < 2 else 22
            p.circ(hx, -140 - (6 if i < 2 else 0), r, fill=SKIN, ol=INK, w=3)
            p.ell(hx, -140 - r * 0.6, r * 0.9, r * 0.4, fill=(90, 60, 40))
            p.line([(hx - 10, -140), (hx - 3, -138)], INK, w=3); p.line([(hx + 3, -138), (hx + 10, -140)], INK, w=3)
        p.rect(-250, -140, 250, -100, fill=(90, 120, 190), ol=INK, w=4, r=18)
        for xx in range(-220, 240, 60): p.line([(xx, -138), (xx, -102)], (70, 96, 160), w=3)
        # Zzz
        for k in range(3):
            ph = (t * 0.7 + k / 3) % 1
            p.text(170 + 60 * ph, -230 - 160 * ph, 'z', int(40 + 30 * ph), BLUE, a=1 - ph)

def moon(p, x, y, s=1.0):
    with p.at(x, y, s):
        p.circ(0, 0, 60, fill=(255, 236, 170), ol=INK, w=4)
        p.circ(30, -20, 52, fill=PAPER)

def reporter(p, x, y, s=1.0, a=1.0, t=0.0):
    """generic 1870s newspaperman: bowler hat, waistcoat, notepad and pencil"""
    with p.at(x, y, s, a):
        p.ell(0, 4, 90, 14, fill=(60, 40, 20, 40))
        p.poly([(-70, -190), (70, -190), (90, 0), (-90, 0)], fill=(70, 74, 92), ol=INK, w=5)
        p.poly([(-20, -190), (20, -190), (0, -120)], fill=WHITE, ol=INK, w=3)
        p.circ(0, -250, 58, fill=SKIN, ol=INK, w=4)
        p.ell(0, -306, 80, 14, fill=INK)
        p.rect(-50, -362, 50, -306, fill=INK, r=24)
        p.circ(-20, -255, 6, fill=INK); p.circ(20, -255, 6, fill=INK)
        p.arc(0, -236, 16, 20, 160, INK, w=4)
        wr = 6 * math.sin(t * 8)
        with p.at(110, -140, 1.0):
            p.rect(-50, -70, 50, 60, fill=WHITE, ol=INK, w=4, r=6)
            for k in range(4): p.line([(-34, -44 + k * 26), (30, -44 + k * 26)], (190, 186, 176), w=4)
            p.line([(40 + wr, -80), (10 + wr, 0)], HAY, w=10); p.line([(10 + wr, 0), (4 + wr, 12)], INK, w=5)

def spark(p, x, y, s=1.0, t=0.0, a=1.0):
    with p.at(x, y, s, a):
        f = 1 + 0.15 * math.sin(t * 14)
        pts = []
        for k in range(16):
            ang = k * math.pi / 8; r = (60 if k % 2 == 0 else 22) * f
            pts.append((r * math.cos(ang), r * math.sin(ang)))
        p.poly(pts, fill=FIRE1, ol=INK, w=3)
        p.circ(0, 0, 14, fill=(255, 246, 210))

def neighbour(p, x, y, s=1.0, a=1.0):
    with p.at(x, y, s, a):
        p.ell(0, 4, 80, 12, fill=(60, 40, 20, 40))
        p.poly([(-60, -180), (60, -180), (76, 0), (-76, 0)], fill=MUTE, ol=INK, w=5)
        p.circ(0, -235, 52, fill=MUTE, ol=INK, w=4)
        p.text(0, -232, '?', 70, WHITE)

def document(p, x, y, s=1.0, a=1.0):
    with p.at(x, y, s, a):
        p.rect(-170 + 8, -460 + 10, 170 + 8, 10, fill=(0, 0, 0, 40), r=8)
        p.rect(-170, -460, 170, 0, fill=(252, 250, 244), ol=INK, w=5, r=8)
        p.text(0, -414, 'CITY OF CHICAGO', 28, INK, weight='Bold')
        p.text(0, -370, 'RESOLUTION', 40, ACCENT)
        for yy in (-320, -290, -260, -230, -200, -170):
            p.line([(-130, yy), (130, yy)], (190, 186, 176), w=6)
        p.circ(90, -80, 46, fill=common.GOLD, ol=INK, w=4)
        p.circ(90, -80, 30, ol=(200, 140, 30), w=3)
        p.line([(-130, -80), (20, -80)], INK, w=3)

def academy(p, x, y, s=1.0, a=1.0, t=0.0):
    """generic modern fire-training building (no logo)"""
    with p.at(x, y, s, a):
        p.ell(0, 6, 330, 20, fill=(60, 40, 20, 36))
        p.rect(-310, -330, 310, 0, fill=BRICK, ol=INK, w=5)
        for yy in range(-310, 0, 26):
            p.line([(-308, yy), (308, yy)], (160, 70, 50), w=2)
        p.rect(-320, -360, 320, -330, fill=(90, 90, 100), ol=INK, w=4)
        p.rect(-250, -300, 250, -244, fill=WHITE, ol=INK, w=4, r=8)
        p.text(0, -271, 'FIRE ACADEMY', 40, ACCENT)
        for k, dx in enumerate((-190, 0, 190)):
            p.rect(dx - 80, -200, dx + 80, 0, fill=(200, 204, 214), ol=INK, w=4)
            for yy in (-160, -120, -80, -40): p.line([(dx - 78, yy), (dx + 78, yy)], (160, 164, 176), w=3)
        # a fire truck nosing out of the middle door
        with p.at(-20, 0, 1.0):
            p.rect(-70, -120, 90, -24, fill=(214, 40, 40), ol=INK, w=4, r=10)
            p.rect(30, -110, 80, -70, fill=(190, 220, 240), ol=INK, w=3, r=6)
            p.circ(-30, -20, 22, fill=INK); p.circ(55, -20, 22, fill=INK)
            p.circ(-30, -20, 9, fill=STEEL); p.circ(55, -20, 9, fill=STEEL)
            bl = (t * 2) % 1 < 0.5
            p.rect(-40, -136, -10, -120, fill=(80, 140, 255) if bl else (255, 80, 80), ol=INK, w=3, r=4)

# ---------------------------------------------------------------- beats
def st_hook(p, tl, R, i):
    table(p)
    ci = R.cue(i, 'innocent')
    if CUR['prepass']:
        sfx(ci, 'stamp'); return
    # burning city small, behind the cow (flames move from frame 0)
    with p.at(0, -300, 0.55): skyline(p, 0, t=tl, burn=1.0, wide=1.45)
    cow(p, -20, -10, 1.05, t=tl)
    lantern(p, 270, -10, 1.1, t=tl)
    # hook headline, static from frame 0
    stext(p, 0, -712, 'THIS COW WAS BLAMED', 58, INK, outline=PAPER, ow=4)
    stext(p, 0, -644, 'FOR BURNING CHICAGO', 58, ACCENT, outline=PAPER, ow=4)
    # stamp punches on "innocent"
    # review r1: the twist is on screen from frame 0; it punches again when "innocent" is spoken
    pulse = 1.0 + (0.10 * math.exp(-(tl - ci) * 7) if tl >= ci else 0.0)
    with p.at(-10, -470, pulse): stamp(p, 0, 0, 'INNOCENT', 1.0, size=76, col=LEAF)

def st_1871(p, tl, R, i):
    with p.at(0, 0, 1.0 + 0.04 * eio(tl / 6.0)):
        _st_1871(p, tl, R, i)

def _st_1871(p, tl, R, i):
    table(p)
    cf = R.cue(i, 'fire'); cb = R.cue(i, 'barn'); co = R.cue(i, "O'Leary")
    calendar(p, -255, -470, 0.75, a=fin(tl, 0.0, 0.3))
    barn(p, 180, -40, 1.0, a=fin(tl, 0.0, 0.3))
    cottage(p, -120, -10, 0.95, a=fin(tl, 0.0, 0.3))
    if CUR['prepass']:
        sfx(cf, 'whoosh'); sfx(cb, 'pop'); sfx(co, 'pop'); return
    kf = fin(tl, cf - 0.1, 1.2)
    if kf > 0:
        blaze(p, 250, -60, 0.35 + 0.65 * kf, tl, seed=3)
        for j in range(3):
            ph = ((tl - cf) * 0.5 + j / 3) % 1
            p.ell(240 + 60 * ph, -260 - 220 * ph, 40 + 40 * ph, 22 + 16 * ph, fill=SMOKE + (int(90 * kf * (1 - ph)),))
    label(p, tl, cb - 0.05, 230, -470, 'barn', 180, -360, size=36, col=BARN, tcol=WHITE)
    label(p, tl, co - 0.05, -120, -380, "the O'Learys' cottage", None, None, size=30, col=INK, tcol=WHITE)

def st_burns(p, tl, R, i):
    table(p)
    skyline(p, -20, t=tl, burn=0.6 + 0.4 * ease(tl / 1.5), a=fin(tl, 0.0, 0.3))
    c2 = R.cue(i, 'two'); ce = R.cue(i, 'estimated'); ch = R.cue(i, '100,000')
    if CUR['prepass']:
        sfx(c2, 'pop'); sfx(ce, 'pop'); sfx(ch, 'pop'); return
    pill(p, 0, -720, 'burned for 2 days', 42, INK, WHITE, k=pop(tl, c2 - 0.1, 0.4))
    pill(p, 0, -630, 'about 300 dead (estimate)', 40, ACCENT, WHITE, k=pop(tl, ce - 0.1, 0.4))
    pill(p, 0, -540, 'about 100,000 homeless', 40, common.GOLD, INK, k=pop(tl, ch - 0.1, 0.4))

def st_papers(p, tl, R, i):
    table(p)
    newspaper(p, -170, -20, 1.0, a=fin(tl, 0.0, 0.3), t=tl)
    ck = R.cue(i, 'kicked'); cc = R.cue(i, 'culprit')
    if CUR['prepass']:
        sfx(cc, 'pop'); sfx(ck, 'whoosh'); return
    kk = clamp((tl - ck) / 0.35) if tl > ck else 0.0
    kick = math.sin(math.pi * kk) if kk < 1 else 0.0
    cow(p, 230, -10, 0.62, t=tl, kick=kick, face=-1)
    # lantern tips over after the kick
    tip = ease((tl - ck - 0.2) / 0.4) if tl > ck + 0.2 else 0.0
    with p.at(355 + 20 * tip, -10, 0.8):
        if tip < 0.5: lantern(p, 0, 0, 1.0, t=tl)
        else:
            p.poly([(-90, -20), (-14, -50), (0, -14), (-76, 14)], fill=(255, 236, 170), ol=INK, w=3)
            blaze(p, -20, 0, 0.5 * ease((tip - 0.5) * 2), tl, seed=7)
    pill(p, 0, -715, "The papers' story", 44, INK, WHITE, k=pop(tl, cc - 0.1, 0.4))

def st_asleep(p, tl, R, i):
    table(p)
    moon(p, 260, -520, 0.9)
    bed(p, 0, -20, 1.2, a=fin(tl, 0.0, 0.3), t=tl)
    cs = R.cue(i, 'swore'); ca = R.cue(i, 'asleep')
    if CUR['prepass']:
        sfx(cs, 'pop'); sfx(ca, 'chime'); return
    label(p, tl, cs - 0.1, 0, -715, 'Catherine testified:', None, None, size=38, col=INK, tcol=WHITE)
    label(p, tl, ca - 0.15, 0, -600, 'whole family asleep in bed', None, None, size=40, col=BLUE, tcol=WHITE)

def st_madeup(p, tl, R, i):
    table(p)
    reporter(p, -130, -20, 1.5, a=fin(tl, 0.0, 0.3), t=tl)
    cy = R.cue(i, 'Years'); cr = R.cue(i, 'reporter'); cm = R.cue(i, 'made')
    if CUR['prepass']:
        sfx(cy, 'pop'); sfx(cr, 'pop'); sfx(cm, 'stamp'); return
    pill(p, 230, -520, 'years later', 38, common.GOLD, INK, k=pop(tl, cy, 0.4))
    label(p, tl, cr - 0.1, 230, -400, 'a reporter', None, None, size=36, col=INK, tcol=WHITE)
    stamp(p, 0, -715, 'MADE UP', pop(tl, cm, 0.35), size=74, col=HOT)

def st_cause(p, tl, R, i):
    table(p)
    cr = R.cue(i, 'real'); cs = R.cue(i, 'spark'); cn = R.cue(i, 'neighbour'); cb = R.cue(i, 'Nobody')
    stext(p, 0, -300 + 10 * math.sin(tl * 2.2), '?', 300, ACCENT, outline=INK, ow=6)
    if CUR['prepass']:
        sfx(cr, 'pop'); sfx(cs, 'pop'); sfx(cn, 'pop'); sfx(cb, 'stamp'); return
    ks = pop(tl, cs - 0.1, 0.45)
    if ks > 0:
        with p.at(-250, -200, ks): spark(p, 0, 0, 1.2, t=tl)
        pill(p, -250, -60, 'a stray spark?', 32, common.GOLD, INK, k=ks)
    kn = pop(tl, cn - 0.1, 0.45)
    if kn > 0:
        with p.at(235, -20, kn): neighbour(p, 0, 0, 1.0)
        pill(p, 235, -330, 'a neighbour?', 32, MUTE, WHITE, k=kn)
    label(p, tl, cr - 0.1, 0, -600, 'the real cause', None, None, size=40, col=INK, tcol=WHITE)
    stamp(p, 0, -715, 'NEVER PROVED', pop(tl, cb, 0.35), size=64, col=HOT)

def st_cleared(p, tl, R, i):
    table(p)
    document(p, -200, -20, 0.95, a=fin(tl, 0.0, 0.3))
    c97 = R.cue(i, '1997'); cc = R.cue(i, 'Council'); ccl = R.cue(i, 'cleared'); ccw = R.cue(i, 'cow')
    if CUR['prepass']:
        sfx(c97, 'pop'); sfx(cc, 'pop'); sfx(ccl, 'stamp'); sfx(ccw, 'chime'); return
    cow(p, 200, -10, 0.62, t=tl, halo=pop(tl, ccw - 0.05, 0.5), face=-1)
    pill(p, -200, -520, '1997', 46, ACCENT, WHITE, k=pop(tl, c97 - 0.1, 0.4))
    label(p, tl, cc - 0.1, 180, -440, 'Chicago City Council', None, None, size=32, col=INK, tcol=WHITE)
    stamp(p, 0, -715, 'CLEARED', pop(tl, ccl, 0.35), size=74, col=LEAF)

def st_today(p, tl, R, i):
    table(p)
    cf = R.cue(i, 'fire'); cs = R.cue(i, 'spot'); cw = R.cue(i, 'Who')
    academy(p, -60, -20, 1.0, a=fin(tl, 0.0, 0.3), t=tl)
    kc = pop(tl, cw - 0.1, 0.5) if not CUR['prepass'] else 0
    if kc > 0:
        with p.at(270, -10, kc): cow(p, 0, 0, 0.5, t=tl, face=-1)   # the cow is back for the question (loops to frame 0)
    if CUR['prepass']:
        sfx(cf, 'pop'); sfx(cs, 'chime'); sfx(cw, 'pop'); return
    label(p, tl, cs - 0.15, 0, -520, "on the O'Leary site", None, None, size=38, col=common.GOLD, tcol=INK)
    kw = pop(tl, cw - 0.05, 0.45)
    if kw > 0:
        label(p, tl, cw - 0.05, 0, -715, 'Who would you have blamed?', None, None, size=42, col=ACCENT, tcol=WHITE)
        for j, (ox, txt, col, tc) in enumerate(((-255, 'the cow', WHITE, INK), (0, 'a spark', common.GOLD, INK), (255, 'a neighbour', MUTE, WHITE))):
            pill(p, ox, -610, txt, 30, col, tc, k=pop(tl, cw + 0.25 + 0.2 * j, 0.4))
    else:
        pill(p, 0, -715, 'Chicago today', 42, INK, WHITE, k=pop(tl, cf - 0.3, 0.4))

def st_sign(p, tl, R, i):
    table(p)
    with p.at(0, -20, 1.35, fin(tl, 0.1, 0.4)):
        p.ell(0, 0, 150, 26, fill=(205, 150, 50), ol=INK, w=3)
        p.poly([(-110, -150), (110, -150), (90, -30), (60, -14), (-60, -14), (-90, -30)], fill=common.GOLD, ol=INK, w=4)
        p.ell(0, -150, 110, 22, fill=(120, 70, 40), ol=INK, w=3)
        p.circ(112, -92, 36, ol=INK, w=20); p.circ(112, -92, 36, ol=common.GOLD, w=12)
        p.text(0, -270 + 6 * math.sin(tl * 2.2), '?', 150, INK)
    p.text(0, -640, '@curiositea.tea', 56, INK, a=fin(tl, 0.4, 0.4))
    p.text(0, -570, 'Follow for one story a day', 32, ACCENT, a=fin(tl, 0.7, 0.4))

SPEC = {
    'name': 'cow', 'tag': 'HISTORY, EXPLAINED',
    'beats': [('@0', st_hook), ('October', st_1871), ('It', st_burns), ('Then', st_papers), ('But', st_asleep),
              ('Years', st_madeup), ('And', st_cause), ('In', st_cleared), ('Today', st_today), ('@sign', st_sign)],
    'credits': {},
    'my_credits': {0: 'Sources: Smithsonian; Chicago Public Library', 1: 'Sources: HISTORY; Chicago History Museum',
                   2: 'Sources: HISTORY; Smithsonian', 3: 'Sources: Smithsonian; Chicago Public Library',
                   4: 'Sources: Chicago History Museum; HISTORY', 5: 'Sources: Mental Floss; The Irish Times',
                   6: 'Sources: HISTORY; Chicago Public Library', 7: 'Sources: Smithsonian; HISTORY',
                   8: 'Sources: HISTORY; The Irish Times'},
}

if __name__ == '__main__':
    raw, sign, work, out = sys.argv[1:5]
    # review r1: cut 0.30 s of silence (raw 2.66-2.96 s) from the pause after "Chicago,"; words after it move 300 ms earlier.
    # raw.wav itself stays the exact transcribed take.
    import wave as _wv
    os.makedirs(work, exist_ok=True)
    _w = _wv.open(raw); _sr = _w.getframerate(); _par = _w.getparams(); _x = _w.readframes(_w.getnframes()); _w.close()
    _bps = _par.sampwidth * _par.nchannels; _a = int(2.66 * _sr) * _bps; _b = int(2.96 * _sr) * _bps
    raw_cut = os.path.join(work, 'raw_cut.wav')
    _o = _wv.open(raw_cut, 'wb'); _o.setparams(_par); _o.writeframes(_x[:_a] + _x[_b:]); _o.close()
    RAW = [(t, s0 - 300 if s0 >= 2960 else s0, e0 - 300 if e0 >= 2960 else e0) for t, s0, e0 in RAW]
    raw = raw_cut
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    frames = [float(x) for x in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
    render(SPEC, RAW, raw, sign, work, out, overrides=OVR, frames_only=frames, workers=workers)
    if frames is None:
        # single-pass loudnorm in common.py lands near -15.8 LUFS; lift the mix 1.8 dB (-> about -14 LUFS) as in tools/zipper
        import subprocess, shutil
        tmp = out + '.tmp.mp4'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', out, '-map', '0', '-c:v', 'copy', '-af', 'volume=1.8dB', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp], check=True)
        shutil.move(tmp, out)
