import sys, os, math, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import common
from common import *

# Sweden, Explained: Nyårsklockan, Sweden's New Year countdown is an English poem (Tennyson, "Ring Out, Wild Bells")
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
def _bells_fx(total, pops, extras, sr=44100):
    out = _sfx(total, pops, extras, sr) * 0.28          # pops/stamps kept low under the voice (as tools/zipper)
    u = np.arange(int(1.4 * sr)) / sr
    toll = sum(np.sin(2 * np.pi * f * u) * g for f, g in ((196, 0.45), (392, 0.5), (466, 0.25), (588, 0.3), (784, 0.18), (1046, 0.1)))
    toll = toll * np.exp(-u / 0.32) * 0.55               # bronze bell toll in the speech gap (review r1: make the bell ring)
    for t0, kind in extras:
        if kind == 'toll':
            a = int(t0 * sr); b = min(len(out), a + len(toll))
            if 0 <= a < len(out): out[a:b] += toll[:b - a]
    return out
common.synth_fx = _bells_fx

# review r1 (pacing): keep sentence gaps a little longer than the v4 default (gaps > 0.75 s -> 0.66 s, not > 0.65 -> 0.52).
# Silence only; no tempo change. raw.wav itself is untouched.
_trim = common.trim_long_pauses
common.trim_long_pauses = lambda x, sr, **k: _trim(x, sr, max_gap=0.75, keep=0.66)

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


def calendar(p, x, y, s=1.0, a=1.0, year='1850', col=BLUE, top='YEAR'):
    with p.at(x, y, s, a):
        p.rect(-130, -240, 130, 0, fill=WHITE, ol=INK, w=5, r=14)
        p.rect(-130, -240, 130, -170, fill=col, ol=INK, w=5, r=14)
        p.text(0, -205, top, 40, WHITE)
        p.text(0, -86, year, 76 if len(year) <= 4 else 62, INK)
        for k in (-60, 60): p.rect(k - 8, -264, k + 8, -222, fill=STEEL, ol=INK, w=3, r=6)

# ---------------------------------------------------------------- props
BRONZE = (214, 156, 58); BRONZE_D = (150, 100, 30); BRONZE_L = (250, 214, 130)
WOODC = (150, 98, 58); WOOD_D = (100, 62, 34); FALU_R = (168, 46, 40); NIGHT = (34, 44, 96)
FIRE = [(240, 180, 40), (222, 60, 52), (0, 106, 167), (254, 204, 0), (120, 190, 110)]

def _rot(pts, ang, px=0.0, py=0.0):
    c, s = math.cos(ang), math.sin(ang)
    return [(px + (x - px) * c - (y - py) * s, py + (x - px) * s + (y - py) * c) for x, y in pts]

def bell(p, x, y, s=1.0, ang=0.0, a=1.0):
    """church bell hanging from a pivot at (x, y); ang in radians (swing)"""
    with p.at(x, y, s, a):
        prof = [(-34, 30), (34, 30), (58, 60), (72, 120), (88, 190), (120, 240), (130, 262),
                (-130, 262), (-120, 240), (-88, 190), (-72, 120), (-58, 60)]
        p.poly(_rot([(-16, 0), (16, 0), (16, 34), (-16, 34)], ang), fill=BRONZE_D, ol=INK, w=4)
        p.poly(_rot(prof, ang), fill=BRONZE, ol=INK, w=5)
        p.poly(_rot([(-44, 70), (-24, 64), (-34, 200), (-60, 210)], ang), fill=BRONZE_L, a=0.75)
        p.poly(_rot([(-122, 236), (122, 236), (128, 250), (-128, 250)], ang), fill=BRONZE_D)
        ca = ang * 1.6
        cx, cy = _rot([(0, 300)], ca)[0]
        p.line([_rot([(0, 40)], ang)[0], (cx, cy - 18)], INK, w=7)
        p.circ(cx, cy, 22, fill=(90, 70, 50), ol=INK, w=4)

def bell_frame(p, x, y, s=1.0, ang=0.0, a=1.0):
    """bell on a small wooden yoke standing on the table; bell pivot at local (0, -470)"""
    with p.at(x, y, s, a):
        p.ell(0, 6, 210, 18, fill=(60, 40, 20, 30))
        for sx in (-170, 170):
            p.poly([(sx - 18, -490), (sx + 18, -490), (sx + 30, 0), (sx - 30, 0)], fill=WOODC, ol=INK, w=5)
        p.rect(-200, -520, 200, -470, fill=WOOD_D, ol=INK, w=5, r=10)
        bell(p, 0, -470, 1.0, ang)

def ringlines(p, x, y, t, a=1.0, col=INK):
    """little 'ring' motion arcs either side of a bell"""
    for side in (-1, 1):
        for j in range(3):
            ph = (t * 1.6 + j / 3) % 1
            r = 150 + 60 * ph
            p.arc(x, y, r, (-40 if side > 0 else 140), (40 if side > 0 else 220), col, w=6, a=a * (1 - ph))

def scroll(p, x, y, s=1.0, a=1.0, lines=('Ring out,', 'wild bells'), size=40, col=INK):
    with p.at(x, y, s, a):
        p.ell(0, 6, 180, 16, fill=(60, 40, 20, 30))
        p.rect(-160, -420, 160, -40, fill=(252, 244, 222), ol=INK, w=5, r=6)
        for yy in (-420, -40):
            p.rect(-180, yy - 24, 180, yy + 24, fill=(232, 214, 176), ol=INK, w=5, r=24)
        n = len(lines)
        for k, ln in enumerate(lines):
            p.text(0, -230 + (k - (n - 1) / 2) * size * 1.35, ln, size, col)

def quill_book(p, x, y, s=1.0, a=1.0, title=('IN', 'MEMORIAM')):
    with p.at(x, y, s, a):
        p.ell(0, 6, 190, 18, fill=(60, 40, 20, 34))
        p.poly([(-170, -40), (170, -40), (180, 0), (-180, 0)], fill=(230, 222, 204), ol=INK, w=4)
        p.rect(-160, -330, 160, -40, fill=NIGHT, ol=INK, w=5, r=10)
        p.rect(-140, -310, 140, -60, ol=common.GOLD, w=4, r=6)
        p.text(0, -225, title[0], 40, common.GOLD)
        p.text(0, -170, title[1], 40, common.GOLD)
        p.line([(-80, -110), (80, -110)], common.GOLD, w=3)
        # quill + inkpot
        p.rect(190, -60, 260, 0, fill=INK, r=10); p.rect(200, -74, 250, -56, fill=(60, 60, 70), r=6)
        p.poly([(230, -70), (300, -300), (320, -296), (238, -66)], fill=WHITE, ol=INK, w=3)
        p.poly([(300, -300), (340, -380), (330, -300), (312, -260)], fill=(240, 236, 228), ol=INK, w=3)

def poet(p, x, y, s=1.0, a=1.0, t=0.0):
    """generic Victorian poet: long dark coat, full beard, holding a page (not a portrait of anyone)"""
    with p.at(x, y, s, a):
        p.ell(0, 4, 96, 14, fill=(60, 40, 20, 40))
        p.poly([(-74, -200), (74, -200), (98, 0), (-98, 0)], fill=(52, 56, 72), ol=INK, w=5)
        p.poly([(-24, -200), (24, -200), (0, -130)], fill=WHITE, ol=INK, w=3)
        p.circ(0, -262, 60, fill=SKIN, ol=INK, w=4)
        p.poly([(-62, -270), (-50, -330), (0, -340), (50, -330), (62, -270), (40, -300), (-40, -300)], fill=(70, 50, 36), ol=INK, w=3)
        p.poly([(-56, -258), (56, -258), (40, -196), (0, -176), (-40, -196)], fill=(70, 50, 36), ol=INK, w=3)
        p.circ(-22, -270, 6, fill=INK); p.circ(22, -270, 6, fill=INK)
        sw = 4 * math.sin(t * 2.0)
        with p.at(112, -120 + sw, 1.0):
            p.rect(-40, -54, 40, 54, fill=(252, 246, 230), ol=INK, w=4, r=4)
            for k in range(5): p.line([(-26, -36 + k * 18), (26, -36 + k * 18)], (150, 140, 130), w=3)

def portrait(p, x, y, s=1.0, a=1.0):
    """oval frame with a plain silhouette and a black mourning ribbon"""
    with p.at(x, y, s, a):
        p.rect(-12, -40, 12, 0, fill=WOOD_D, r=4)
        p.ell(0, -210, 140, 175, fill=common.GOLD, ol=INK, w=5)
        p.ell(0, -210, 112, 146, fill=(236, 230, 218), ol=INK, w=4)
        p.circ(0, -250, 46, fill=(110, 116, 136))
        p.poly([(-80, -110), (-60, -180), (60, -180), (80, -110), (60, -80), (-60, -80)], fill=(110, 116, 136))
        # black mourning bow at the top of the frame
        p.poly([(0, -385), (-60, -415), (-60, -355)], fill=INK); p.poly([(0, -385), (60, -415), (60, -355)], fill=INK)
        p.poly([(-8, -385), (-34, -320), (-18, -316)], fill=INK); p.poly([(8, -385), (34, -320), (18, -316)], fill=INK)
        p.circ(0, -385, 12, fill=INK)

def wilt_flower(p, x, y, s=1.0, a=1.0, t=0.0):
    with p.at(x, y, s, a):
        p.rect(-40, -80, 40, 0, fill=(110, 140, 190), ol=INK, w=4, r=10)
        p.line([(0, -80), (10, -200), (40, -250)], LEAF, w=6)
        for k in range(5):
            ang = k * 2 * math.pi / 5 + 0.3
            p.ell(40 + 24 * math.cos(ang), -250 + 24 * math.sin(ang), 18, 14, fill=WHITE, ol=INK, w=3)
        p.circ(40, -250, 12, fill=YELLOW, ol=INK, w=3)

def clock(p, x, y, r=120, s=1.0, a=1.0, mins=59.0, col=INK):
    with p.at(x, y, s, a):
        p.circ(0, 0, r + 14, fill=common.GOLD, ol=INK, w=5)
        p.circ(0, 0, r, fill=WHITE, ol=INK, w=4)
        for k in range(12):
            ang = k * math.pi / 6
            p.line([(math.sin(ang) * r * 0.82, -math.cos(ang) * r * 0.82), (math.sin(ang) * r * 0.94, -math.cos(ang) * r * 0.94)], INK, w=5)
        mh = mins / 60 * 2 * math.pi; hh = (11 + mins / 60) / 12 * 2 * math.pi
        p.line([(0, 0), (math.sin(hh) * r * 0.5, -math.cos(hh) * r * 0.5)], INK, w=10)
        p.line([(0, 0), (math.sin(mh) * r * 0.8, -math.cos(mh) * r * 0.8)], HOT, w=6)
        p.circ(0, 0, 10, fill=INK)

def cottage(p, x, y, s=1.0, a=1.0, lit=1.0):
    """falu-red Swedish wooden cottage with white trim"""
    with p.at(x, y, s, a):
        p.ell(0, 6, 210, 18, fill=(60, 40, 20, 30))
        p.rect(-180, -220, 180, 0, fill=FALU_R, ol=INK, w=5)
        for xx in range(-160, 181, 40): p.line([(xx, -214), (xx, -6)], (140, 36, 32), w=3)
        p.poly([(-210, -210), (0, -360), (210, -210)], fill=(60, 64, 76), ol=INK, w=5)
        p.rect(-30, -120, 30, 0, fill=WHITE, ol=INK, w=4)
        p.rect(-20, -110, 20, 0, fill=(110, 60, 40))
        for xx in (-110, 110):
            p.rect(xx - 40, -170, xx + 40, -90, fill=WHITE, ol=INK, w=4)
            p.rect(xx - 32, -162, xx + 32, -98, fill=mix((200, 210, 230), (255, 214, 110), lit))
            p.line([(xx, -162), (xx, -98)], WHITE, w=4); p.line([(xx - 32, -130), (xx + 32, -130)], WHITE, w=4)

def radio(p, x, y, s=1.0, a=1.0, t=0.0, on=1.0):
    """1920s wooden cabinet radio"""
    with p.at(x, y, s, a):
        p.ell(0, 6, 150, 16, fill=(60, 40, 20, 34))
        p.poly([(-130, 0), (-130, -220), (-100, -280), (100, -280), (130, -220), (130, 0)], fill=WOODC, ol=INK, w=5)
        p.ell(0, -170, 80, 70, fill=(230, 206, 160), ol=INK, w=4)
        for k in range(-3, 4): p.line([(k * 20, -232), (k * 20, -108)], WOOD_D, w=4)
        for xx in (-60, 60): p.circ(xx, -50, 18, fill=(70, 50, 30), ol=INK, w=3)
        if on > 0:
            for j in range(3):
                ph = (t * 1.2 + j / 3) % 1
                p.arc(0, -300, 40 + 80 * ph, 230, 310, BLUE, w=6, a=on * (1 - ph))

def tv(p, x, y, s=1.0, a=1.0, t=0.0, screen=None):
    """1970s TV set on short legs; screen shows a tiny bell"""
    with p.at(x, y, s, a):
        p.ell(0, 6, 170, 16, fill=(60, 40, 20, 34))
        for xx in (-110, 110): p.line([(xx, 0), (xx * 0.8, -60)], INK, w=8)
        p.rect(-170, -300, 170, -60, fill=(120, 80, 50), ol=INK, w=5, r=24)
        p.rect(-140, -276, 80, -84, fill=NIGHT, ol=INK, w=4, r=30)
        for k in range(3): p.circ(125, -240 + k * 50, 14, fill=STEEL, ol=INK, w=3)
        p.line([(-30, -300), (-90, -400)], INK, w=4); p.line([(10, -300), (60, -410)], INK, w=4)
        with p.at(-30, -250, 0.42): bell(p, 0, 0, 1.0, 0.18 * math.sin(t * 3.0))
        p.text(-30, -104, 'LIVE', 28, HOT)

def actor(p, x, y, s=1.0, a=1.0, t=0.0):
    """generic person in evening dress reading at a lectern (not a likeness of anyone)"""
    with p.at(x, y, s, a):
        p.ell(0, 4, 100, 14, fill=(60, 40, 20, 40))
        p.poly([(-70, -200), (70, -200), (92, 0), (-92, 0)], fill=INK, ol=INK, w=5)
        p.poly([(-22, -200), (22, -200), (0, -130)], fill=WHITE, ol=INK, w=3)
        p.poly([(-14, -196), (0, -188), (14, -196), (14, -180), (0, -188), (-14, -180)], fill=INK)
        p.circ(0, -260, 58, fill=SKIN, ol=INK, w=4)
        p.ell(0, -300, 58, 26, fill=(130, 100, 80), ol=INK, w=3)
        p.circ(-20, -262, 6, fill=INK); p.circ(20, -262, 6, fill=INK)
        mo = 4 + 4 * abs(math.sin(t * 7))
        p.ell(0, -228, 12, mo, fill=(150, 60, 60), ol=INK, w=2)
        # lectern + microphone
        p.poly([(-110, -150), (110, -150), (70, 0), (-70, 0)], fill=WOODC, ol=INK, w=5)
        p.poly([(-130, -170), (130, -170), (110, -140), (-110, -140)], fill=WOOD_D, ol=INK, w=4)
        p.rect(-60, -196, 60, -168, fill=(252, 246, 230), ol=INK, w=3, r=4)
        p.line([(40, -172), (40, -200), (22, -214)], INK, w=6)
        p.ell(16, -220, 12, 16, fill=(80, 84, 96), ol=INK, w=3)

def firework(p, x, y, t0, t, col, r=130, a=1.0):
    if t < t0: return
    k = clamp((t - t0) / 1.4)
    if k >= 1: return
    rr = r * ease(min(1, k * 1.8)); al = a * (1 - k)
    if rr < 15: return
    for j in range(12):
        ang = j * math.pi / 6
        p.line([(x + math.cos(ang) * rr * 0.4, y + math.sin(ang) * rr * 0.4), (x + math.cos(ang) * rr, y + math.sin(ang) * rr)], col, w=7, a=al)
        p.circ(x + math.cos(ang) * rr, y + math.sin(ang) * rr, 7, fill=col, a=al)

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

# ---------------------------------------------------------------- beats
def st_hook(p, tl, R, i):
    table(p)
    ce = R.cue(i, 'English'); cg = R.cue(i, 'grief')
    if CUR['prepass']:
        sfx(0.05, 'whoosh'); sfx(ce, 'chime'); sfx(cg, 'stamp'); return
    ang = 0.20 * math.sin(tl * 2.6)                  # bell swings from frame 0
    bell_frame(p, -150, -10, 0.92, ang)
    ringlines(p, -150, -10 - 0.92 * 300, tl, a=0.8)
    scroll(p, 215, -10, 0.78, lines=('Ring out,', 'wild', 'bells'), size=46)
    hw = tw("SWEDEN'S COUNTDOWN", 48)
    fx = -(hw + 150) / 2 + 80                       # flag + headline centred as one group
    flag(p, fx, -712, 120, 76, t=tl, amp=7)
    stext(p, fx + 75 + hw / 2, -712, "SWEDEN'S COUNTDOWN", 48, INK, outline=PAPER, ow=4)
    banner(p, 0, -612, 'STARTS WITH AN ENGLISH POEM', 44, BLUE, pulse=pulse_at(tl, ce))
    kp = 1.0 + (0.6 * math.exp(-(tl - cg) * 9) if tl >= cg else 0.0)   # on screen from frame 0, punches on "grief"
    stamp(p, 205, -400, 'BORN OF GRIEF', kp, size=38, col=HOT)

def st_1850(p, tl, R, i):
    table(p)
    cp = R.cue(i, 'poet'); cm = R.cue(i, 'Memoriam')
    poet(p, -200, -20, 1.45, a=fin(tl, 0.0, 0.3), t=tl)
    calendar(p, 225, -400, 0.8, a=fin(tl, 0.0, 0.3), year='1850', col=BLUE)
    kb = pop(tl, cm - 0.25, 0.45)
    if kb > 0:
        with p.at(150, -20, kb): quill_book(p, 0, 0, 0.75)
    if CUR['prepass']:
        sfx(cp, 'pop'); sfx(cm, 'pop'); return
    label(p, tl, cp, -200, -640, 'Alfred Tennyson', None, None, size=44, col=INK, tcol=WHITE)
    label(p, tl, cm + 0.2, 160, -330, 'a long poem of mourning', None, None, size=30, col=common.GOLD, tcol=INK)

def st_friend(p, tl, R, i):
    table(p)
    cf = R.cue(i, 'friend'); ch = R.cue(i, 'Arthur'); cy = R.cue(i, 'young')
    portrait(p, -120, -20, 1.22, a=fin(tl, 0.0, 0.35))
    wilt_flower(p, 230, -20, 1.2, a=fin(tl, 0.1, 0.35), t=tl)
    if CUR['prepass']:
        sfx(cf, 'pop'); sfx(ch, 'pop'); sfx(cy, 'pop'); return
    label(p, tl, cf - 0.1, 0, -715, 'his closest friend', None, None, size=44, col=common.GOLD, tcol=INK)
    label(p, tl, ch - 0.1, -120, -620, 'Arthur Hallam', None, None, size=40, col=INK, tcol=WHITE)
    label(p, tl, cy - 0.1, 230, -380, 'died young', None, None, size=36, col=HOT, tcol=WHITE)

def st_ring(p, tl, R, i):
    table(p)
    cr = R.cue(i, 'Ring'); cw = R.cue(i, 'wild'); cb = R.cue(i, 'bells')
    sw = ease((tl - cb + 0.2) / 0.6) if tl > cb - 0.2 else 0.0
    ang = 0.30 * math.sin(tl * 3.2) * sw
    bell_frame(p, 200, -10, 0.82, ang)
    if sw > 0: ringlines(p, 200, -10 - 0.82 * 300, tl, a=sw)
    scroll(p, -185, -10, 1.0, a=fin(tl, 0.0, 0.3), lines=('In Memoriam', '— CVI —'), size=34)
    if CUR['prepass']:
        sfx(cr, 'pop'); sfx(cb + 0.45, 'toll'); return
    kr = pop(tl, cr - 0.1, 0.45)
    if kr > 0:
        with p.at(0, -660, kr):
            txt = '"Ring out, wild bells"'
            wd = tw(txt, 54) / 2 + 30
            p.rect(-wd + 6, -50 + 8, wd + 6, 50 + 8, fill=INK, r=20)
            p.rect(-wd, -50, wd, 50, fill=YELLOW, ol=INK, w=5, r=20)
            p.text(0, 3, txt, 54, INK)
    label(p, tl, cr + 0.4, -185, -470, 'one part of the poem', None, None, size=32, col=BLUE, tcol=WHITE)

def st_skansen(p, tl, R, i):
    table(p)
    c90 = R.cue(i, '1890s'); cs = R.cue(i, 'Stockholm'); csk = R.cue(i, 'Skansen'); csw = R.cue(i, 'Swedish'); cm = R.cue(i, 'midnight')
    cottage(p, -150, -20, 1.15, a=fin(tl, 0.0, 0.3), lit=0.6 + 0.4 * (0.5 + 0.5 * math.sin(tl * 2)))
    mins = 50 + 9 * ease((tl - cm + 1.2) / 1.2)
    clock(p, 250, -330, 100, a=fin(tl, 0.1, 0.3), mins=mins)
    pts = [(-380 + k * 76, -470 + 26 * math.sin(k * 0.62) ** 2) for k in range(11)]
    p.line(pts, INK, w=3, a=fin(tl, 0.0, 0.3))
    for k, (lx, ly) in enumerate(pts):
        on = fin(tl, 0.3 + k * 0.45, 0.2)
        p.circ(lx, ly + 16, 13, fill=mix((210, 206, 196), (255, 200, 70), on), ol=INK, w=2)
    kc = fin(tl, csw - 0.3, 0.4)
    for k, cx in enumerate((-330, 30, 110)):
        with p.at(cx, -20, 0.55, kc):
            p.poly([(-40, -110), (40, -110), (52, 0), (-52, 0)], fill=(NIGHT, COAT, (110, 60, 60))[k], ol=INK, w=4)
            p.circ(0, -150, 36, fill=SKIN, ol=INK, w=4)
            p.ell(0, -180, 40, 16, fill=(HOT, BLUE, YELLOW)[k], ol=INK, w=3)
    if CUR['prepass']:
        sfx(c90, 'pop'); sfx(csk, 'pop'); sfx(csw, 'pop'); sfx(cm, 'chime'); return
    pill(p, 250, -540, '1890s', 46, BLUE, WHITE, k=pop(tl, c90 - 0.1, 0.4))
    label(p, tl, csk - 0.1, -150, -560, 'Skansen, Stockholm', None, None, size=40, col=INK, tcol=WHITE)
    label(p, tl, csw, -60, -715, 'read in Swedish', None, None, size=40, col=common.GOLD, tcol=INK)
    label(p, tl, cm - 0.1, 215, -170, 'just before midnight', None, None, size=30, col=HOT, tcol=WHITE)

def st_name(p, tl, R, i):
    table(p)
    cn = R.cue(i, 'Nyårsklockan'); cb = R.cue(i, 'Bell')
    sw = ease((tl - cb + 0.1) / 0.5) if tl > cb - 0.1 else 0.0
    ang = 0.26 * math.sin(tl * 3.0) * sw
    bell_frame(p, 0, -10, 0.95, ang)
    if sw > 0: ringlines(p, 0, -10 - 0.95 * 300, tl, a=sw)
    if CUR['prepass']:
        sfx(cn, 'stamp'); sfx(cb, 'chime'); return
    kn = pop(tl, cn - 0.05, 0.4)
    if kn > 0:
        with p.at(0, -690, 0.6 + 0.4 * kn):
            txt = 'NYÅRSKLOCKAN'
            wd = tw(txt, 74) / 2 + 36
            p.rect(-wd + 8, -64 + 10, wd + 8, 64 + 10, fill=INK, r=20)
            p.rect(-wd, -64, wd, 64, fill=BLUE, ol=INK, w=6, r=20)
            p.text(0, 4, txt, 74, YELLOW)
    pill(p, 0, -575, '= "The New Year\'s Bell"', 38, common.GOLD, INK, k=pop(tl, cb - 0.5, 0.4))

def st_media(p, tl, R, i):
    table(p)
    cr = R.cue(i, 'Radio'); c20 = R.cue(i, '1920s'); c77 = R.cue(i, '1977'); cl = R.cue(i, 'live')
    radio(p, -200, -20, 1.15, a=fin(tl, 0.0, 0.3), t=tl, on=fin(tl, cr, 0.4))
    kt = pop(tl, c77 - 0.2, 0.45)
    if kt > 0:
        with p.at(200, -20, kt): tv(p, 0, 0, 1.0, t=tl)
    if CUR['prepass']:
        sfx(c20, 'pop'); sfx(c77, 'pop'); sfx(cl, 'pop'); return
    pill(p, -200, -520, '1920s: radio', 40, common.GOLD, INK, k=pop(tl, c20 - 0.1, 0.4))
    pill(p, 200, -560, '1977: live TV', 40, BLUE, WHITE, k=pop(tl, c77, 0.4))

def st_reader(p, tl, R, i):
    table(p)
    cf = R.cue(i, 'famous'); ca = R.cue(i, 'actor'); cb = R.cue(i, 'bells'); cn = R.cue(i, 'new')
    # soft spotlight
    p.poly([(-150, -760), (-90, -760), (60, 0), (-300, 0)], fill=(255, 236, 170, 70))
    actor(p, -120, -20, 1.35, a=fin(tl, 0.0, 0.3), t=tl if tl < cb - 0.3 else 0.0)
    clock(p, 250, -520, 80, a=fin(tl, 0.1, 0.3) * (1 - fin(tl, R.cue(i, 'new') - 0.15, 0.3)), mins=58 + 2 * ease((tl - R.cue(i, 'midnight')) / 0.6))
    cyr = R.cue(i, 'year', 2)
    if CUR['prepass']:
        sfx(cf, 'pop'); sfx(ca, 'pop'); sfx(cyr + 0.4, 'toll'); return
    with p.at(0, 0, 1.0, 1 - fin(tl, cn - 0.15, 0.3)):
        label(p, tl, cf - 0.1, -120, -715, 'a famous Swede', None, None, size=40, col=INK, tcol=WHITE)
        label(p, tl, ca - 0.1, -120, -620, 'usually an actor', None, None, size=34, col=common.GOLD, tcol=INK)
    kb = pop(tl, cb - 0.2, 0.45)
    if kb > 0:
        ang = 0.28 * math.sin(tl * 3.2)
        with p.at(250, -20, kb): bell_frame(p, 0, 0, 0.6, ang)
        ringlines(p, 250, -20 - 0.6 * 300, tl, a=kb)
    for j, (dt, fx, fy) in enumerate(((0.0, -200, -620), (0.35, 220, -600), (0.7, 0, -650))):
        firework(p, fx, fy, cn + dt, tl, FIRE[j % len(FIRE)], r=90)

def st_so(p, tl, R, i):
    table(p)
    cg = R.cue(i, 'grief'); cb = R.cue(i, 'biggest')
    ang = 0.22 * math.sin(tl * 2.8)
    bell_frame(p, 0, -10, 0.9, ang)
    ringlines(p, 0, -10 - 0.9 * 300, tl, a=0.7)
    for j in range(5):
        firework(p, (-300, 300, -260, 280, 0)[j], (-520, -540, -400, -380, -480)[j], j * 0.45, tl % 2.4, FIRE[j], r=80)
    if CUR['prepass']:
        sfx(cb, 'pop'); sfx(cg, 'chime'); return
    label(p, tl, cb - 0.1, 0, -715, 'a countdown', None, None, size=44, col=BLUE, tcol=WHITE)
    label(p, tl, cg - 0.3, 0, -620, 'born from grief', None, None, size=44, col=HOT, tcol=WHITE)

def st_q(p, tl, R, i):
    table(p)
    clock(p, -150, -300, 150, mins=59.0 + 0.0 * tl)
    stext(p, 250, -280 + 8 * math.sin(tl * 2.5), '?', 220, HOT, outline=INK, ow=5)
    if CUR['prepass']: sfx(R.cue(i, 'tradition'), 'chime'); return
    label(p, tl, R.cue(i, 'your'), 0, -715, 'Your New Year tradition?', None, None, size=44, col=BLUE, tcol=WHITE)
    label(p, tl, R.cue(i, 'tradition'), 250, -60, 'Tell me below', None, None, size=30, col=common.GOLD, tcol=INK)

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
    'name': 'bells', 'tag': 'SWEDEN, EXPLAINED',
    'beats': [('@0', st_hook), ('In', st_1850), ('long', st_friend), ('One', st_ring), ('In', st_skansen),
              ('In', st_name), ('Radio', st_media), ('Every', st_reader), ('So', st_so), ('What', st_q), ('@sign', st_sign)],
    'credits': {},
    'my_credits': {0: 'Sources: Skansen; Nordiska museet', 1: 'Sources: EBSCO Research Starters; Wikipedia',
                   2: 'Sources: EBSCO Research Starters; Wikipedia', 3: 'Sources: Poets.org; Wikipedia',
                   4: 'Sources: Skansen; TT/Skansen press release', 5: 'Sources: Skansen; Wikipedia',
                   6: 'Sources: Skansen; Nordiska museet', 7: 'Sources: Skansen; Nordiska museet'},
}

if __name__ == '__main__':
    raw, sign, work, out = sys.argv[1:5]
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    frames = [float(x) for x in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
    render(SPEC, RAW, raw, sign, work, out, overrides=OVR, frames_only=frames, workers=workers)
    if frames is None:
        # single-pass loudnorm lands near -15.8 LUFS; lift the mix 1.8 dB (-> about -14 LUFS) as in tools/zipper
        import subprocess, shutil
        tmp = out + '.tmp.mp4'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', out, '-map', '0', '-c:v', 'copy', '-af', 'volume=1.8dB', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp], check=True)
        shutil.move(tmp, out)
