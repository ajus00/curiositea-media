import sys, os, math, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import common
from common import *

# Sweden, Explained: the Celsius scale started out upside down (Anders Celsius, Uppsala, 1742)
# v4 renderer (common.py) with the white-paper look patched in here; common.py unchanged.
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
common.synth_fx = lambda *a, **k: _sfx(*a, **k) * 0.63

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

TOP, BOT = -430, -110          # tube marks (local, thermometer at y=0 bulb centre +40)

def thermo(p, x, y, s=1.0, level=0.5, top_lbl='0°', bot_lbl='100°', swap=0.0, ticks=0, a=1.0, lsize=46):
    """big glass thermometer; marks at TOP (hot end) and BOT (cold end); labels right of the tube.
    swap 0..1 animates the two numbers trading places along arcs (the flip)."""
    with p.at(x, y, s, a):
        p.rect(-46, -500, 46, 0, fill=(255, 255, 255), ol=INK, w=6, r=46)
        p.circ(0, 40, 78, fill=(255, 255, 255), ol=INK, w=6)
        p.circ(0, 40, 58, fill=HOT)
        ly = lerp(BOT + 40, TOP - 20, clamp(level))
        p.rect(-22, ly, 22, 30, fill=HOT, r=18)
        p.circ(-18, 22, 16, fill=(255, 170, 160))
        p.line([(-28, -470), (-28, -60)], (255, 255, 255), w=8, a=0.8)
        for yy in (TOP, BOT):
            p.line([(46, yy), (92, yy)], INK, w=7)
        if ticks:
            n = int(ticks)
            for k in range(n + 1):
                yy = lerp(BOT, TOP, k / 100.0)
                L = 30 if k % 10 == 0 else 16
                p.line([(46, yy), (46 + L, yy)], INK, w=3 if k % 10 else 5)
        if top_lbl:
            # swap: top label travels down on the right, bottom label travels up on the left
            u = eio(swap)
            mid = (TOP + BOT) / 2; r = (BOT - TOP) / 2
            ang = math.pi * u
            tx = 150 + 140 * math.sin(ang); ty = mid - r * math.cos(ang)
            bx = 150; by = mid + r * math.cos(ang)
            p.text(bx, by, bot_lbl, lsize, BLUE, anchor='mm')
            p.text(tx, ty, top_lbl, lsize, HOT, anchor='mm')

def kettle(p, x, y, s=1.0, t=0.0, a=1.0, steam=True):
    with p.at(x, y, s, a):
        p.ell(0, 0, 110, 16, fill=(60, 40, 20, 40))
        p.poly([(-90, 0), (90, 0), (70, -120), (-70, -120)], fill=STEEL, ol=INK, w=5)
        p.ell(0, -122, 72, 18, fill=(220, 225, 232), ol=INK, w=4)
        p.circ(0, -146, 14, fill=INK)
        p.poly([(80, -50), (150, -110), (160, -96), (90, -26)], fill=STEEL, ol=INK, w=4)
        p.arc(-78, -62, 40, 90, 270, INK, w=10)
        p.line([(-50, -90), (-50, -20)], WHITE, w=8, a=0.7)
        if steam == 'static':
            for j, (sx, sy, r) in enumerate(((160, -138, 16), (172, -180, 21), (160, -226, 26))):
                p.circ(sx + 6 * math.sin(t * 2.2 + j), sy + 5 * math.sin(t * 2.7 + j * 1.3), r, fill=(214, 218, 226))
        elif steam:
            for j in range(3):
                u = ((t * 0.6) + j / 3) % 1.0
                p.circ(170 + 30 * u + 10 * math.sin(u * 8 + j), -120 - 120 * u, 16 + 26 * u, fill=(210, 214, 222), a=0.85 * math.sin(math.pi * u))

def ice(p, x, y, s=1.0, a=1.0, t=0.0):
    with p.at(x, y, s, a):
        p.ell(0, 4, 90, 14, fill=(60, 40, 20, 40))
        p.poly([(-70, -10), (40, 0), (80, -40), (-30, -50)], fill=(200, 232, 250), ol=INK, w=4)
        p.poly([(-70, -10), (-70, -110), (40, -100), (40, 0)], fill=ICE, ol=INK, w=4)
        p.poly([(40, 0), (40, -100), (80, -140), (80, -40)], fill=(120, 190, 226), ol=INK, w=4)
        p.poly([(-70, -110), (-30, -150), (80, -140), (40, -100)], fill=(214, 240, 252), ol=INK, w=4)
        p.line([(-50, -90), (-50, -40)], WHITE, w=8, a=0.8)
        sp = 0.6 + 0.4 * math.sin(t * 4)
        p.poly([(60, -170), (66, -154), (82, -148), (66, -142), (60, -126), (54, -142), (38, -148), (54, -154)], fill=WHITE, a=sp)

def calendar(p, x, y, s=1.0, a=1.0, year='1742', col=BLUE):
    with p.at(x, y, s, a):
        p.rect(-120, -240, 120, 0, fill=WHITE, ol=INK, w=5, r=14)
        p.rect(-120, -240, 120, -170, fill=col, ol=INK, w=5, r=14)
        p.text(0, -205, 'YEAR', 40, WHITE)
        p.text(0, -86, year, 76, INK)
        for k in (-60, 60): p.rect(k - 8, -264, k + 8, -222, fill=STEEL, ol=INK, w=3, r=6)

def astronomer(p, x, y, s=1.0, a=1.0, t=0.0):
    """18th-century scholar: powdered wig, blue coat, holding a thermometer (generic figure)"""
    with p.at(x, y, s, a):
        p.ell(0, 4, 90, 14, fill=(60, 40, 20, 40))
        p.poly([(-70, -190), (70, -190), (94, 0), (-94, 0)], fill=COAT, ol=INK, w=5)
        p.poly([(-20, -190), (20, -190), (10, -110), (-10, -110)], fill=WHITE, ol=INK, w=3)
        for k in range(4): p.circ(0, -96 + k * 26, 5, fill=common.GOLD)
        p.circ(0, -250, 58, fill=SKIN, ol=INK, w=4)
        for cx, cy, r in ((-56, -262, 26), (56, -262, 26), (-58, -224, 22), (58, -224, 22), (-40, -300, 28), (40, -300, 28), (0, -312, 30)):
            p.circ(cx, cy, r, fill=(244, 244, 248), ol=INK, w=3)
        p.circ(-20, -248, 6, fill=INK); p.circ(20, -248, 6, fill=INK)
        p.arc(0, -232, 16, 30, 150, INK, w=4)
        blink = 1.0
        p.circ(-30, -228, 9, fill=(240, 150, 150, 90)); p.circ(30, -228, 9, fill=(240, 150, 150, 90))

def observatory(p, x, y, s=1.0, a=1.0):
    with p.at(x, y, s, a):
        p.rect(-130, -150, 130, 0, fill=(246, 220, 190), ol=INK, w=5, r=6)
        p.ell(0, -150, 100, 100, fill=(200, 205, 215), ol=INK, w=5)
        p.rect(-134, -156, 134, -140, fill=(236, 226, 208), ol=INK, w=4, r=4)
        p.rect(-18, -240, 18, -170, fill=INK, r=6)
        p.line([(10, -200), (90, -280)], INK, w=16)
        for k in (-80, 80): p.rect(k - 24, -110, k + 24, -50, fill=(160, 200, 230), ol=INK, w=4, r=20)
        p.rect(-30, -80, 30, 0, fill=(150, 100, 70), ol=INK, w=4, r=12)

def sun(p, x, y, r=70, t=0.0, a=1.0):
    with p.at(x, y, 1.0, a):
        for k in range(10):
            ang = k * math.pi / 5 + t * 0.6
            p.line([(math.cos(ang) * (r + 16), math.sin(ang) * (r + 16)), (math.cos(ang) * (r + 46), math.sin(ang) * (r + 46))], (250, 170, 30), w=10)
        p.circ(0, 0, r, fill=YELLOW, ol=INK, w=5)
        p.circ(-20, -10, 6, fill=INK); p.circ(20, -10, 6, fill=INK); p.arc(0, 8, 22, 20, 160, INK, w=5)

def flower(p, x, y, s=1.0, a=1.0, t=0.0):
    """twin pink bells on a stem (a nod to Linnaeus's favourite flower)"""
    with p.at(x, y, s, a):
        p.line([(0, 0), (0, -170)], LEAF, w=8)
        p.line([(0, -170), (-50, -200)], LEAF, w=6); p.line([(0, -170), (50, -200)], LEAF, w=6)
        sw = 6 * math.sin(t * 2.5)
        for sx in (-1, 1):
            with p.at(sx * 54 + sw, -196, 1.0):
                p.poly([(-24, 0), (24, 0), (30, 48), (-30, 48)], fill=(244, 160, 190), ol=INK, w=4)
                p.ell(0, 48, 30, 10, fill=(250, 200, 215), ol=INK, w=3)
        p.ell(-40, -40, 40, 16, fill=LEAF, ol=INK, w=3); p.ell(40, -60, 40, 16, fill=LEAF, ol=INK, w=3)

def globe(p, x, y, r=230, t=0.0, a=1.0):
    with p.at(x, y, 1.0, a):
        p.circ(0, 0, r, fill=(150, 200, 238), ol=INK, w=6)
        sh = (t * 18) % 60
        # simple continents (not to scale)
        p.poly([(-170, -120), (-90, -150), (-60, -80), (-110, -20), (-150, -50)], fill=(120, 184, 120), ol=INK, w=3)   # N. America
        p.poly([(-100, 20), (-60, 30), (-70, 150), (-110, 110)], fill=(120, 184, 120), ol=INK, w=3)                     # S. America
        p.poly([(10, -150), (90, -160), (110, -100), (40, -80), (0, -110)], fill=(120, 184, 120), ol=INK, w=3)           # Europe
        p.poly([(20, -60), (110, -60), (100, 80), (50, 140), (20, 40)], fill=(120, 184, 120), ol=INK, w=3)               # Africa
        p.poly([(120, -140), (210, -90), (190, 0), (130, -40)], fill=(120, 184, 120), ol=INK, w=3)                       # Asia
        p.poly([(130, 90), (190, 80), (190, 140), (140, 140)], fill=(120, 184, 120), ol=INK, w=3)                        # Australia
        p.ell(-60, -170, 60, 18, fill=(255, 255, 255, 110))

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

# ---------------------------------------------------------------- beats
def st_hook(p, tl, R, i):
    table(p)
    cu = R.cue(i, 'upside'); cz = R.cue(i, 'zero'); ch = R.cue(i, 'hundred')
    if CUR['prepass']:
        sfx(cu, 'stamp'); sfx(cz, 'pop'); sfx(ch, 'pop'); return
    bob = 6 * math.sin(tl * 2.4)
    thermo(p, -40, -100 + bob * 0.3, 0.9, level=0.15 + 0.05 * math.sin(tl * 1.7), top_lbl='0°', bot_lbl='100°', lsize=58)
    kettle(p, 215, -330, 0.8, t=tl, steam='static')
    ice(p, -280, -10, 0.85, t=tl)
    pill(p, 215, -290, 'BOILING', 30, HOT, WHITE)
    pill(p, -280, -200, 'FREEZING', 30, BLUE, WHITE)
    # hook text + flag visible from frame 0; flag waves from 0.0 s; stamp punches on "upside"
    flag(p, -290, -760, 130, 82, t=tl)
    stext(p, 70, -762, 'CELSIUS STARTED', 54, INK, outline=PAPER, ow=4)
    pulse = 1.0 + (0.18 * math.exp(-(tl - cu) * 5) if tl >= cu else 0.0)
    with p.at(0, -650, pulse):
        wd = tw('UPSIDE DOWN', 78) / 2 + 34
        p.rect(-wd + 6, -58 + 8, wd + 6, 58 + 8, fill=INK, r=22)
        p.rect(-wd, -58, wd, 58, fill=HOT, ol=INK, w=5, r=22)
        p.text(0, 3, 'UPSIDE DOWN', 78, WHITE)

def st_1742(p, tl, R, i):
    table(p)
    astronomer(p, -170, -20, 1.3, a=fin(tl, 0.0, 0.3), t=tl)
    calendar(p, 220, -40, 1.0, a=fin(tl, 0.0, 0.3))
    if CUR['prepass']:
        sfx(R.cue(i, 'Anders')); sfx(R.cue(i, 'Uppsala'), 'pop'); sfx(R.cue(i, 'proposed'), 'chime'); return
    label(p, tl, R.cue(i, 'Anders'), -170, -620, 'Anders Celsius', None, None, size=42, col=BLUE, tcol=WHITE)
    label(p, tl, R.cue(i, 'astronomer') , -170, -525, 'astronomer', None, None, size=32, col=common.GOLD, tcol=INK)
    ku = pop(tl, R.cue(i, 'Uppsala') - 0.1, 0.45)
    if ku > 0:
        with p.at(220, -330, ku * 0.95): observatory(p, 0, 0)
        pill(p, 220, -630, 'Uppsala, Sweden', 32, YELLOW, INK, k=ku)

def st_points(p, tl, R, i):
    table(p)
    thermo(p, 0, -110, 1.0, level=0.5, top_lbl='', bot_lbl='')
    cf = R.cue(i, 'freezing'); cb = R.cue(i, 'boiling')
    kf = pop(tl, cf - 0.1, 0.45); kb = pop(tl, cb - 0.1, 0.45)
    if CUR['prepass']: sfx(cf - 0.1); sfx(cb - 0.1); return
    if kf > 0:
        with p.at(-250, -10, kf): ice(p, 0, 0, 1.15, t=tl)
        arrow(p, -150, -150, -70, -120, BLUE, a=kf)
        pill(p, -230, -260, 'freezing water', 32, BLUE, WHITE, k=kf)
    if kb > 0:
        with p.at(240, -330, kb): kettle(p, 0, 0, 0.95, t=tl)
        arrow(p, 150, -430, 70, -450, HOT, a=kb)
        pill(p, 230, -290, 'boiling water', 32, HOT, WHITE, k=kb)
    label(p, tl, R.cue(i, 'two'), 0, -715, '2 points anyone can test', None, None, size=42, col=common.GOLD, tcol=INK)

def st_steps(p, tl, R, i):
    table(p)
    ch = R.cue(i, 'hundred'); cbut = R.cue(i, 'But'); cz = R.cue(i, 'zero'); cboil = R.cue(i, 'boil')
    n = 0 if tl < ch - 0.6 else min(100, int((tl - ch + 0.6) / 1.2 * 100))
    showlbl = tl >= cz - 0.1
    thermo(p, -80, -110, 1.0, level=0.5, top_lbl='0°' if showlbl else '', bot_lbl='100°' if showlbl else '', ticks=n, lsize=58)
    if CUR['prepass']: sfx(ch, 'pop'); sfx(cboil, 'stamp'); return
    label(p, tl, ch - 0.1, 230, -300, '100 steps', None, None, size=46, col=common.GOLD, tcol=INK)
    stamp(p, 0, -715, '0° = BOILING', pop(tl, cboil, 0.35), size=66)

def st_lower(p, tl, R, i):
    table(p)
    ch = R.cue(i, 'hotter'); cl = R.cue(i, 'lower'); cw = R.cue(i, 'warm'); c7 = R.cue(i, 'seventy')
    heat = clamp((tl - ch + 0.2) / 2.0)
    lev = 0.2 + 0.45 * ease(heat)
    if tl > cw - 0.2: lev = lerp(0.65, 0.32, fin(tl, cw - 0.2, 0.6))   # 75 on his scale = near the cold end
    thermo(p, -150, -110, 1.0, level=lev, top_lbl='0°', bot_lbl='100°', lsize=54)
    if CUR['prepass']: sfx(ch, 'whoosh'); sfx(cw, 'pop'); sfx(c7, 'stamp'); return
    if tl < cw - 0.2:
        a = fin(tl, ch, 0.3)
        p.text(180, -620, 'HOTTER', 56, HOT, a=a); arrow(p, 180, -380, 180, -580, HOT, w=14, a=a)
        a2 = fin(tl, cl, 0.3)
        p.text(180, -120, 'NUMBER', 50, BLUE, a=a2); arrow(p, 180, -400, 180, -180, BLUE, w=14, a=a2)
    else:
        ks = pop(tl, cw - 0.2, 0.45)
        if ks > 0:
            with p.at(190, -540, ks * 1.2): sun(p, 0, 0, 70, t=tl)
        k7 = pop(tl, c7, 0.4)
        if k7 > 0:
            with p.at(190, -290, k7):
                stext(p, 0, 0, '75°', 140, HOT, outline=INK, ow=5)
        pill(p, 190, -130, 'a warm day', 36, common.GOLD, INK, k=k7)
        pill(p, 0, -715, "Today's 25 °C", 40, BLUE, WHITE, k=pop(tl, c7 + 0.4, 0.4))

def st_flip(p, tl, R, i):
    table(p)
    cf = R.cue(i, 'flipped'); cl = R.cue(i, 'Linnaeus'); cb = R.cue(i, 'botanist')
    sw = clamp((tl - cf + 0.1) / 1.0)
    thermo(p, -170, -110, 1.0, level=0.5, top_lbl='0°', bot_lbl='100°', swap=sw, lsize=56)
    if CUR['prepass']: sfx(cf, 'whoosh'); sfx(cf + 0.9, 'stamp'); sfx(cb, 'pop'); return
    stamp(p, 0, -715, 'FLIPPED', pop(tl, cf + 0.9, 0.35), size=70, col=BLUE)
    kf = pop(tl, cb - 0.1, 0.45)
    if kf > 0:
        with p.at(220, -20, kf): flower(p, 0, 0, 1.5, t=tl)
    label(p, tl, cl - 0.1, 215, -470, 'Linnaeus', None, None, size=38, col=LEAF, tcol=WHITE)
    label(p, tl, cl + 0.5, 210, -390, 'some credit him', None, None, size=30, col=common.GOLD, tcol=INK)

def st_name(p, tl, R, i):
    table(p)
    cc = R.cue(i, 'centigrade'); c48 = R.cue(i, '1948'); cn = R.cue(i, 'named')
    with p.at(0, -260, 1.15, fin(tl, 0.0, 0.3)):
        p.rect(-12, 0, 12, 226, fill=(150, 100, 70), ol=INK, w=4)
        p.rect(-330, -110, 330, 40, fill=WHITE, ol=INK, w=6, r=16)
        if tl < cn - 0.1:
            p.text(0, -36, 'CENTIGRADE', 70, INK)
            if tl > c48:
                u = clamp((tl - c48) / 0.5)
                p.line([(-290, -36), (lerp(-290, 290, u), -36)], HOT, w=12)
        else:
            k = pop(tl, cn - 0.1, 0.4)
            with p.at(0, -36, k): p.text(0, 0, 'CELSIUS', 82, BLUE)
    if CUR['prepass']: sfx(cc, 'pop'); sfx(c48, 'pop'); sfx(cn, 'stamp'); return
    label(p, tl, c48, 0, -660, '1948: official name', None, None, size=44, col=common.GOLD, tcol=INK)
    if tl > cn:
        p.text(0, -510, '°C', 80, BLUE, a=fin(tl, cn, 0.3))

def st_world(p, tl, R, i):
    table(p)
    ce = R.cue(i, 'Except')
    with p.at(0, -330, 270 / 230.0): globe(p, 0, 0, 230, t=tl, a=fin(tl, 0.0, 0.3))
    if CUR['prepass']: sfx(R.cue(i, 'every'), 'chime'); sfx(ce, 'stamp'); return
    spots = [(70, -505), (210, -435), (105, -260), (200, -295), (-105, -210), (175, -175)]
    for j, (x, y) in enumerate(spots):
        pill(p, x, y, '°C', 30, BLUE, WHITE, k=pop(tl, R.cue(i, 'almost') + j * 0.12, 0.4))
    kf = pop(tl, ce, 0.4)
    if kf > 0:
        pill(p, -150, -485, '°F', 44, HOT, WHITE, k=kf)
        label(p, tl, ce + 0.3, -60, -700, 'USA and a few others', -150, -530, size=36, col=HOT, tcol=WHITE)

def st_q(p, tl, R, i):
    table(p)
    thermo(p, -170, -110, 1.0, level=0.4 + 0.05 * math.sin(tl * 2), top_lbl='0°', bot_lbl='100°', swap=clamp((tl - R.cue(i, 'flipped')) / 0.9) * (1 - clamp((tl - R.cue(i, 'upside')) / 0.9)), lsize=54)
    stext(p, 250, -190 + 8 * math.sin(tl * 2.5), '?', 220, HOT, outline=INK, ow=5)
    if CUR['prepass']: sfx(R.cue(i, 'flipped'), 'chime'); return
    label(p, tl, R.cue(i, 'flipped'), 0, -715, 'Flip it or keep it?', None, None, size=46, col=BLUE, tcol=WHITE)
    label(p, tl, R.cue(i, 'upside'), 0, -110 + 140, 'Tell me in the comments', None, None, size=30, col=common.GOLD, tcol=INK)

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
    'name': 'celsius', 'tag': 'SWEDEN, EXPLAINED',
    'beats': [('@0', st_hook), ('In', st_1742), ('He', st_points), ('Then', st_steps), ('So', st_lower),
              ('Around', st_flip), ('was', st_name), ('Today', st_world), ('Would', st_q), ('@sign', st_sign)],
    'credits': {},
    'my_credits': {0: 'Sources: Uppsala University; Wikipedia', 1: 'Sources: Linda Hall Library; Uppsala University',
                   2: 'Sources: Physics World; Wikipedia', 3: 'Sources: Physics World; Uppsala University',
                   4: 'On his scale: 100 − 25 = 75', 5: 'Sources: Linda Hall Library; Wikipedia',
                   6: 'Sources: BIPM (CIPM 1948); Wikipedia', 7: 'Sources: Wikipedia; WorldAtlas'},
}

if __name__ == '__main__':
    raw, sign, work, out = sys.argv[1:5]
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    frames = [float(x) for x in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
    render(SPEC, RAW, raw, sign, work, out, overrides=OVR, frames_only=frames, workers=workers)
