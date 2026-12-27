import sys, os, math, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import common
from common import *

# Sweden, Explained: the zipper works thanks to a Swedish engineer (Gideon Sundback)
# v4 renderer (common.py) with the white-paper look patched in here (as tools/celsius); common.py unchanged.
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
                d.rounded_rectangle([x - 8, y - size * 0.64, x + wd + 8, y + size * 0.64], radius=16, fill=BLUE + (255,))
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
common.synth_fx = lambda *a, **k: _sfx(*a, **k) * 0.28   # review r1: hits were masking key words; -7 dB vs celsius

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

def calendar(p, x, y, s=1.0, a=1.0, year='1893', col=BLUE):
    with p.at(x, y, s, a):
        p.rect(-120, -240, 120, 0, fill=WHITE, ol=INK, w=5, r=14)
        p.rect(-120, -240, 120, -170, fill=col, ol=INK, w=5, r=14)
        p.text(0, -205, 'YEAR', 40, WHITE)
        p.text(0, -86, year, 76, INK)
        for k in (-60, 60): p.rect(k - 8, -264, k + 8, -222, fill=STEEL, ol=INK, w=3, r=6)

# ---------------------------------------------------------------- zipper drawing
def zipper(p, x, y, s=1.0, k=1.0, L=600, gap=70, tooth=22, tape=26, col=BRASS, tapecol=TAPE, a=1.0, pull=True):
    """vertical zipper from y (bottom) up to y-L; k = closed fraction (slider position from bottom).
    Below the slider the two rows of teeth interlock; above it they open in a V."""
    with p.at(x, y, s, a):
        ys = -L * clamp(k)
        def g(yy):
            if yy >= ys: return 0.0
            return gap * (ys - yy) / max(1.0, (L + ys))
        n = int(L / tooth)
        # tapes
        for side in (-1, 1):
            pts_in = []; pts_out = []
            for j in range(n + 1):
                yy = -j * tooth
                gx = g(yy)
                pts_in.append((side * (gx + 8), yy)); pts_out.append((side * (gx + 8 + tape + 18), yy))
            p.poly(pts_in + pts_out[::-1], fill=tapecol)
            p.line(pts_out, INK, w=3)
        # teeth: left teeth at even j, right teeth at odd j, both reaching over the centre line when closed
        for j in range(n):
            yy = -j * tooth - tooth / 2
            gx = g(yy); side = -1 if j % 2 == 0 else 1
            x0 = side * (gx + 30); x1 = side * (gx - 8)
            p.rect(min(x0, x1), yy - tooth * 0.38, max(x0, x1), yy + tooth * 0.38, fill=col, ol=INK, w=2, r=4)
        # slider
        p.rect(-34, ys - 8, 34, ys + 46, fill=(205, 210, 220), ol=INK, w=4, r=12)
        p.rect(-14, ys + 4, 14, ys + 34, fill=(170, 176, 188), r=6)
        if pull:
            p.rect(-11, ys + 36, 11, ys + 110, fill=(205, 210, 220), ol=INK, w=4, r=10)
            p.circ(0, ys + 92, 6, fill=INK)

def jacket(p, x, y, s=1.0, k=1.0, a=1.0, t=0.0):
    """puffy jacket, front view, zipper up the middle"""
    with p.at(x, y, s, a):
        p.ell(0, 10, 300, 30, fill=(60, 40, 20, 30))
        # sleeves
        p.poly([(-170, -560), (-290, -420), (-330, -40), (-240, -30), (-200, -360)], fill=JACK2, ol=INK, w=5)
        p.poly([(170, -560), (290, -420), (330, -40), (240, -30), (200, -360)], fill=JACK2, ol=INK, w=5)
        p.rect(-345, -60, -228, 0, fill=YELLOW, ol=INK, w=4, r=14)
        p.rect(228, -60, 345, 0, fill=YELLOW, ol=INK, w=4, r=14)
        # body
        p.poly([(-200, -580), (200, -580), (215, 0), (-215, 0)], fill=JACK, ol=INK, w=5)
        for yy in (-450, -320, -190):
            p.line([(-205, yy), (205, yy)], JACK2, w=6)
        # collar
        p.poly([(-130, -600), (-20, -640), (-20, -560), (-150, -545)], fill=YELLOW, ol=INK, w=4)
        p.poly([(130, -600), (20, -640), (20, -560), (150, -545)], fill=YELLOW, ol=INK, w=4)
        # opening: show a lighter shirt where the zip is open
        ys = -600 * clamp(k)
        if k < 1:
            p.poly([(0, ys), (-60, -600), (60, -600)], fill=(250, 244, 232), ol=INK, w=3)
        zipper(p, 0, -6, 1.0, k=k, L=600, gap=60, tooth=20, tape=10, tapecol=JACK2)

def shoe(p, x, y, s=1.0, a=1.0, t=0.0, burst=0.0):
    """1890s high boot with a row of hook clasps up the side (Judson's 'clasp locker' idea)"""
    with p.at(x, y, s, a):
        p.ell(0, 6, 220, 22, fill=(60, 40, 20, 40))
        p.poly([(-90, -420), (40, -420), (60, -130), (200, -90), (220, -10), (-110, -10)], fill=LEATHER, ol=INK, w=5)
        p.rect(-120, -24, 225, 6, fill=INK, r=8)
        p.poly([(-90, -420), (40, -420), (34, -390), (-86, -390)], fill=(120, 70, 40), ol=INK, w=4)
        for j in range(8):
            yy = -380 + j * 44
            dx = 0; dy = 0; rot = 0
            if burst > 0 and j % 2 == 1:
                dx = 60 * burst * (1 if j % 4 == 1 else 0.6); dy = -30 * burst
            hx = 20 + dx; hy = yy + dy
            p.rect(hx - 6, hy - 14, hx + 34, hy + 14, fill=STEEL, ol=INK, w=3, r=6)
            p.arc(hx + 34, hy, 12, -90, 90, INK, w=5)

def inventor_us(p, x, y, s=1.0, a=1.0):
    """generic 1890s inventor: bowler hat, moustache, brown suit"""
    with p.at(x, y, s, a):
        p.ell(0, 4, 90, 14, fill=(60, 40, 20, 40))
        p.poly([(-70, -190), (70, -190), (90, 0), (-90, 0)], fill=(120, 84, 60), ol=INK, w=5)
        p.poly([(-20, -190), (20, -190), (0, -120)], fill=WHITE, ol=INK, w=3)
        p.circ(0, -250, 58, fill=SKIN, ol=INK, w=4)
        p.ell(0, -306, 80, 14, fill=INK)
        p.rect(-50, -362, 50, -306, fill=INK, r=24)
        p.circ(-20, -255, 6, fill=INK); p.circ(20, -255, 6, fill=INK)
        p.poly([(-30, -228), (0, -238), (30, -228), (0, -220)], fill=(90, 60, 40))

def engineer(p, x, y, s=1.0, a=1.0, t=0.0):
    """generic early-1900s engineer: grey suit, tie, holding a drawing"""
    with p.at(x, y, s, a):
        p.ell(0, 4, 90, 14, fill=(60, 40, 20, 40))
        p.poly([(-72, -190), (72, -190), (92, 0), (-92, 0)], fill=(90, 96, 112), ol=INK, w=5)
        p.poly([(-22, -190), (22, -190), (0, -110)], fill=WHITE, ol=INK, w=3)
        p.poly([(-8, -186), (8, -186), (12, -120), (0, -104), (-12, -120)], fill=BLUE, ol=INK, w=2)
        p.circ(0, -250, 58, fill=SKIN, ol=INK, w=4)
        p.ell(0, -296, 56, 24, fill=(200, 160, 90), ol=INK, w=3)
        p.circ(-20, -250, 6, fill=INK); p.circ(20, -250, 6, fill=INK)
        p.arc(0, -232, 16, 30, 150, INK, w=4)
        # a small blueprint sheet in hand
        sw = 4 * math.sin(t * 2.2)
        with p.at(120, -120 + sw, 1.0):
            p.rect(-44, -60, 44, 60, fill=(70, 120, 190), ol=INK, w=4, r=6)
            for k in range(5):
                yy = -44 + k * 20
                p.line([(-30, yy), (-2, yy)], WHITE, w=3); p.line([(6, yy), (30, yy)], WHITE, w=3)
            p.line([(0, -50), (0, 50)], WHITE, w=2)

def patent(p, x, y, s=1.0, a=1.0):
    with p.at(x, y, s, a):
        p.rect(-200, -520, 200, 0, fill=(252, 250, 244), ol=INK, w=5, r=10)
        p.text(0, -470, 'UNITED STATES', 30, INK, weight='Bold')
        p.text(0, -430, 'PATENT OFFICE', 30, INK, weight='Bold')
        p.text(0, -370, 'SEPARABLE FASTENER', 32, BLUE)
        # little zipper drawing on the patent
        zipper(p, -60, -60, 0.42, k=0.5, L=560, gap=60, tooth=26, tape=14, tapecol=(170, 176, 190), pull=False)
        for yy in (-300, -260, -220, -180, -140):
            p.line([(30, yy), (160, yy)], (190, 186, 176), w=6)
        p.text(95, -90, 'No. 1,219,881', 26, INK, weight='SemiBold')

def money_belt(p, x, y, s=1.0, a=1.0, k=1.0):
    with p.at(x, y, s, a):
        p.ell(0, 10, 360, 26, fill=(60, 40, 20, 36))
        p.rect(-360, -150, 360, -30, fill=(206, 186, 150), ol=INK, w=5, r=20)
        p.rect(-380, -130, -330, -50, fill=STEEL, ol=INK, w=4, r=8)
        # horizontal zip pocket on the belt
        with p.at(-240, -90, 1.0):
            L = 480; ks = clamp(k)
            p.rect(0, -16, L, 16, fill=TAPE, r=8)
            n = int(L / 20)
            for j in range(n):
                xx = j * 20 + 10
                if xx < L * ks:
                    p.rect(xx - 7, -12, xx + 7, 12, fill=BRASS, ol=INK, w=2, r=3)
                else:
                    off = 10 * (xx - L * ks) / L + 4
                    p.rect(xx - 7, -12 - off, xx + 7, -off, fill=BRASS, ol=INK, w=2, r=3)
                    p.rect(xx - 7, off, xx + 7, 12 + off, fill=BRASS, ol=INK, w=2, r=3)
            sx = L * ks
            p.rect(sx - 10, -26, sx + 34, 26, fill=(205, 210, 220), ol=INK, w=4, r=10)
            p.rect(sx + 30, -9, sx + 90, 9, fill=(205, 210, 220), ol=INK, w=3, r=8)

def sailor_cap(p, x, y, s=1.0, a=1.0):
    with p.at(x, y, s, a):
        p.ell(0, 4, 130, 16, fill=(60, 40, 20, 40))
        p.ell(0, -40, 130, 44, fill=WHITE, ol=INK, w=5)
        p.rect(-100, -70, 100, -10, fill=WHITE, ol=INK, w=5, r=10)
        p.rect(-100, -30, 100, -6, fill=NAVY, ol=INK, w=3, r=4)
        p.ell(0, -82, 120, 22, fill=(245, 246, 250), ol=INK, w=4)

def boot(p, x, y, s=1.0, a=1.0, k=1.0):
    """1920s rubber overshoe (galosh), side view, slide fastener up the front"""
    with p.at(x, y, s, a):
        p.ell(30, 6, 240, 24, fill=(60, 40, 20, 40))
        p.poly([(-120, -440), (60, -440), (80, -150), (230, -110), (250, -10), (-130, -10)], fill=RUBBER, ol=INK, w=5)
        p.rect(-140, -28, 258, 8, fill=INK, r=10)
        p.line([(-100, -420), (-100, -60)], (110, 116, 128), w=6, a=0.7)
        with p.at(40, -60, 1.0):
            zipper(p, 0, 0, 0.62, k=k, L=600, gap=50, tooth=24, tape=8, tapecol=(80, 84, 96))

def sign_board(p, x, y, txt, k=1.0, col=HOT):
    if k <= 0: return
    with p.at(x, y, 0.6 + 0.4 * k):
        wd = tw(txt, 84) / 2 + 40
        p.rect(-wd + 8, -70 + 10, wd + 8, 70 + 10, fill=INK, r=20)
        p.rect(-wd, -70, wd, 70, fill=YELLOW, ol=INK, w=6, r=20)
        p.text(0, 4, txt, 84, col)

# ---------------------------------------------------------------- beats
def st_hook(p, tl, R, i):
    table(p)
    cs = R.cue(i, 'Swedish')
    if CUR['prepass']:
        sfx(0.05, 'whoosh'); sfx(cs, 'stamp'); return
    kz = 0.12 + 0.88 * ease(tl / 2.2)               # zips up from frame 0, closed by ~2.2 s
    jacket(p, 0, -20, 0.8, k=kz, t=tl)
    # hook text + flag from frame 0; banner punches on "Swedish"
    flag(p, -300, -712, 160, 100, t=tl)
    stext(p, 85, -712, 'YOUR ZIPPER WORKS', 50, INK, outline=PAPER, ow=4)
    pulse = 1.0 + (0.06 * math.exp(-(tl - cs) * 10) if tl >= cs else 0.0)
    with p.at(0, -612, pulse):
        txt = 'THANKS TO A SWEDE'
        wd = tw(txt, 62) / 2 + 28
        p.rect(-wd + 6, -52 + 8, wd + 6, 52 + 8, fill=INK, r=22)
        p.rect(-wd, -52, wd, 52, fill=HOT, ol=INK, w=5, r=22)
        p.text(0, 3, txt, 62, WHITE)

def st_1893(p, tl, R, i):
    table(p)
    shoe(p, 60, -20, 1.25, a=fin(tl, 0.0, 0.3), t=tl)
    calendar(p, -245, -40, 0.95, a=fin(tl, 0.0, 0.3), year='1893', col=HOT)
    if CUR['prepass']:
        sfx(R.cue(i, 'American'), 'pop'); sfx(R.cue(i, 'slide'), 'pop'); return
    label(p, tl, R.cue(i, 'American'), -150, -440, 'an American inventor', None, None, size=32, col=BLUE, tcol=WHITE)
    label(p, tl, R.cue(i, 'slide'), 120, -610, 'a slide fastener for shoes', 105, -430, size=34, col=common.GOLD, tcol=INK)

def st_fail(p, tl, R, i):
    table(p)
    ch = R.cue(i, 'hooks'); cf = R.cue(i, 'tore'); co = R.cue(i, 'popping')
    burst = ease((tl - co + 0.1) / 0.4) if tl > co - 0.1 else 0.0
    shoe(p, 40, -20, 1.3, t=tl, burst=burst)
    if CUR['prepass']:
        sfx(ch, 'pop'); sfx(cf, 'pop'); sfx(co, 'stamp'); return
    label(p, tl, ch - 0.1, -230, -500, 'sharp hooks', 80, -380, size=36, col=HOT, tcol=WHITE)
    kf = fin(tl, cf - 0.1, 0.3)
    if kf > 0:
        # a tear in the cloth
        with p.at(-250, -230, 1.0, kf):
            p.rect(-90, -60, 90, 60, fill=(230, 220, 200), ol=INK, w=4, r=8)
            p.poly([(-50, -40), (-20, -10), (-40, 10), (0, 40), (10, 10), (30, 0), (10, -30)], fill=PAPER, ol=INK, w=3)
        pill(p, -250, -110, 'tore fabric', 32, INK, WHITE, k=pop(tl, cf - 0.1, 0.4))
    stamp(p, 0, -715, 'POPPED OPEN', pop(tl, co, 0.35), size=64)

def st_hired(p, tl, R, i):
    table(p)
    engineer(p, -150, -20, 1.6, a=fin(tl, 0.0, 0.3), t=tl)
    cg = R.cue(i, 'Gideon'); cb = R.cue(i, 'born')
    if CUR['prepass']:
        sfx(cg, 'pop'); sfx(cb, 'chime'); return
    label(p, tl, cg - 0.1, -150, -600, 'Gideon Sundback', None, None, size=46, col=BLUE, tcol=WHITE)
    kb = pop(tl, cb - 0.1, 0.45)
    if kb > 0:
        with p.at(220, -330, kb): flag(p, 0, 0, 200, 126, t=tl)
        pill(p, 215, -170, 'born in Sweden', 34, YELLOW, INK, k=kb)

def st_fix(p, tl, R, i):
    table(p)
    cn = R.cue(i, 'no'); ct = R.cue(i, 'teeth'); cs = R.cue(i, 'slider'); cp = R.cue(i, 'pulls')
    k = 0.05 + 0.9 * ease((tl - cp + 0.2) / 1.6) if tl > cp - 0.2 else 0.05
    zipper(p, -60, -40, 1.0, k=k, L=560, gap=150, tooth=44, tape=34)
    if CUR['prepass']:
        sfx(cn, 'stamp'); sfx(ct, 'pop'); sfx(cs, 'pop'); sfx(cp, 'whoosh'); return
    stamp(p, 0, -715, 'NO HOOKS', pop(tl, cn, 0.35), size=66, col=BLUE)
    label(p, tl, ct - 0.1, 230, -480, '2 rows of teeth', -40, -400, size=34, col=common.GOLD, tcol=INK)
    label(p, tl, cs - 0.1, 230, -200, 'slider', -30, -60 - 560 * k, size=34, col=BLUE, tcol=WHITE)

def st_patent(p, tl, R, i):
    table(p)
    patent(p, 0, -20, 1.15, a=fin(tl, 0.0, 0.3))
    c17 = R.cue(i, '1917')
    if CUR['prepass']: sfx(R.cue(i, 'patent'), 'stamp'); return
    stamp(p, 0, -715, 'PATENT 1917', pop(tl, R.cue(i, 'patent'), 0.35), size=66, col=HOT)

def st_belt(p, tl, R, i):
    table(p)
    cm = R.cue(i, 'Money'); cs = R.cue(i, 'sailors'); cp = R.cue(i, 'pockets')
    kz = ease((tl - cm) / 1.2) if tl > cm else 0.0
    money_belt(p, 0, -60, 1.0, a=fin(tl, 0.0, 0.3), k=0.1 + 0.9 * kz)
    if CUR['prepass']:
        sfx(cm, 'whoosh'); sfx(R.cue(i, 'first'), 'pop'); sfx(min(cs - 0.1, R.cue(i, 'first') + 1.0), 'pop'); sfx(cp, 'pop'); return
    cfh = R.cue(i, 'first')
    pill(p, 0, -715, 'First big hit: money belts', 42, common.GOLD, INK, k=pop(tl, cfh, 0.4))
    ks = pop(tl, min(cs - 0.1, cfh + 1.0), 0.45)
    if ks > 0:
        with p.at(-200, -212, ks): sailor_cap(p, 0, 0, 1.3)
        pill(p, -200, -420, 'WWI sailors', 32, NAVY, WHITE, k=ks)
    label(p, tl, cp - 0.1, 200, -360, 'no pockets', None, None, size=36, col=HOT, tcol=WHITE)

def st_name(p, tl, R, i):
    table(p)
    cb = R.cue(i, 'boot'); c23 = R.cue(i, '1923'); cg = R.cue(i, 'Goodrich'); cz = R.cue(i, 'Zippers')
    kz = 0.15 + 0.85 * ease((tl - cz + 0.2) / 0.8) if tl > cz - 0.2 else 0.15
    boot(p, -130, -20, 1.2, a=fin(tl, 0.0, 0.3), k=kz)
    if CUR['prepass']:
        sfx(cb, 'pop'); sfx(c23, 'pop'); sfx(cg, 'pop'); sfx(cz, 'stamp'); return
    label(p, tl, cb - 0.1, 230, -470, 'a rubber boot', -60, -330, size=34, col=common.GOLD, tcol=INK)
    pill(p, 250, -300, '1923', 44, BLUE, WHITE, k=pop(tl, c23 - 0.1, 0.4))
    label(p, tl, cg - 0.1, 250, -190, 'B.F. Goodrich', None, None, size=34, col=INK, tcol=WHITE)
    sign_board(p, 0, -715, 'ZIPPER', pop(tl, cz - 0.05, 0.4))

def st_q(p, tl, R, i):
    table(p)
    jig = 10 * math.sin(tl * 9) * (0.5 + 0.5 * math.sin(tl * 1.3))
    jacket(p, -110, -20, 0.72, k=0.55 + 0.02 * math.sin(tl * 9), t=tl)
    with p.at(-110, -20 - 600 * 0.72 * 0.55 + 60, 1.0): pass
    stext(p, 270, -260 + 8 * math.sin(tl * 2.5), '?', 220, HOT, outline=INK, ow=5)
    if CUR['prepass']: sfx(R.cue(i, 'never'), 'chime'); return
    label(p, tl, R.cue(i, 'zipper'), 0, -715, 'Your most stubborn zipper?', None, None, size=44, col=BLUE, tcol=WHITE)
    label(p, tl, R.cue(i, 'never'), 270, -60, 'Tell me below', None, None, size=30, col=common.GOLD, tcol=INK)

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
    'name': 'zipper', 'tag': 'SWEDEN, EXPLAINED',
    'beats': [('@0', st_hook), ('In', st_1893), ('But', st_fail), ('Then', st_hired), ('fix', st_fix),
              ('By', st_patent), ('first', st_belt), ('And', st_name), ('What', st_q), ('@sign', st_sign)],
    'credits': {},
    'my_credits': {0: 'Sources: Natl. Inventors Hall of Fame; CBC', 1: 'Sources: Scientific American; Lemelson-MIT',
                   2: 'Sources: Scientific American; JSTOR Daily', 3: 'Sources: Natl. Inventors Hall of Fame; CBC',
                   4: 'Sources: Natl. Inventors Hall of Fame; Smithsonian', 5: 'Sources: US patent 1,219,881; Wikipedia',
                   6: 'Sources: JSTOR Daily; Natl. Inventors Hall of Fame', 7: 'Sources: Scientific American; JSTOR Daily'},
}

if __name__ == '__main__':
    raw, sign, work, out = sys.argv[1:5]
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    frames = [float(x) for x in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
    render(SPEC, RAW, raw, sign, work, out, overrides=OVR, frames_only=frames, workers=workers)
    if frames is None:
        # single-pass loudnorm in common.py lands near -15.8 LUFS with ~-4 dBTP peaks; lift the mix 1.8 dB (-> about -14 LUFS, peaks about -2.5 dBTP)
        import subprocess, shutil
        tmp = out + '.tmp.mp4'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', out, '-map', '0', '-c:v', 'copy', '-af', 'volume=1.8dB', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp], check=True)
        shutil.move(tmp, out)
