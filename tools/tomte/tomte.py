import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common_frozen import *

WORDS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'words.json')))
RAW = [(w['text'], w['start_ms'], w['end_ms']) for w in WORDS]
OVR = {}
BUTTER = (255, 222, 96); PORR = (246, 236, 214); BOWL = (150, 96, 60); TUNIC = (120, 124, 140)
SANTA = (206, 50, 50); COWW = (250, 246, 238); COWB = (70, 50, 44); SEA = (56, 96, 160); LAND = (112, 170, 120)

def tomte(p, x, y, sc=1.0, t=0.0, a=1.0, angry=False, flip=False, sack=0.0):
    """small farm spirit: grey tunic, red pointed cap, big white beard"""
    bob = (5 * abs(math.sin(t * 7))) if angry else 2 * math.sin(t * 2.4)
    with p.at(x, y - bob, sc, a):
        f = -1 if flip else 1
        shadow(p, 0, 2 + bob, 60, 11)
        if sack > 0:
            with p.at(-f * 62, -6, sack):
                p.ell(0, -44, 46, 50, fill=(150, 104, 62))
                p.poly([(-16, -88), (16, -88), (8, -104), (-8, -104)], fill=(150, 104, 62))
                p.line([(-14, -90), (14, -90)], GOLD, w=5)
                p.rect(-30, -130, -2, -102, fill=RED, r=3); p.line([(-16, -130), (-16, -102)], GOLD, w=4)
                p.rect(2, -138, 26, -112, fill=TEAL, r=3); p.line([(14, -138), (14, -112)], CREAM, w=4)
        p.rect(-24, -16, -6, 0, fill=DARK, r=6); p.rect(6, -16, 24, 0, fill=DARK, r=6)
        p.rect(-40, -96, 40, -10, fill=TUNIC, r=26)
        p.rect(-40, -44, 40, -34, fill=(70, 50, 44))
        p.circ(0, -110, 34, fill=SKIN)
        p.poly([(-36, -104), (36, -104), (22, -44), (0, -26), (-22, -44)], fill=WHITE)
        p.circ(-24, -100, 16, fill=WHITE); p.circ(24, -100, 16, fill=WHITE)
        p.circ(0, -104, 9, fill=(236, 160, 140))
        p.poly([(-40, -124), (40, -124), (f * 10, -226)], fill=RED)
        p.rect(-42, -132, 42, -118, fill=(190, 40, 40), r=7)
        ey = -122
        p.circ(-13, ey + 6, 4.5, fill=DARK); p.circ(13, ey + 6, 4.5, fill=DARK)
        if angry:
            p.line([(-24, ey - 8), (-6, ey + 0)], DARK, w=5); p.line([(24, ey - 8), (6, ey + 0)], DARK, w=5)
            p.line([(-44, -70), (-70, -96)], TUNIC, w=14); p.line([(44, -70), (70, -96)], TUNIC, w=14)
            p.circ(-72, -100, 10, fill=SKIN); p.circ(72, -100, 10, fill=SKIN)
        else:
            p.circ(-22, -98, 6, fill=(240, 150, 150, 130)); p.circ(22, -98, 6, fill=(240, 150, 150, 130))

def bowl(p, x, y, sc=1.0, butter=0.0, a=1.0, t=0.0, steam=True):
    with p.at(x, y, sc, a):
        shadow(p, 0, 2, 90, 12)
        p.poly([(-84, -60), (84, -60), (54, 0), (-54, 0)], fill=BOWL)
        p.ell(0, -60, 84, 22, fill=(120, 74, 46))
        p.ell(0, -62, 74, 17, fill=PORR)
        if butter > 0:
            dy = -130 * (1 - clamp(butter))
            p.rect(-18, -80 + dy, 18, -58 + dy, fill=BUTTER, r=5)
            p.rect(-18, -80 + dy, 18, -72 + dy, fill=(255, 240, 160), r=5)
        if steam:
            for j in (-26, 0, 26):
                yy = -100 - 12 * ((t * 0.9 + j * 0.02) % 1.0) * 3
                p.arc(j, yy, 12, 200, 340, CREAM, w=4, a=0.35)

def cow(p, x, y, sc=1.0, t=0.0, a=1.0, scared=False, halo=0.0, flip=False):
    with p.at(x, y, sc, a):
        f = -1 if flip else 1
        sh = (3 * math.sin(t * 30)) if scared else 0
        shadow(p, 0, 2, 130, 16)
        for lx in (-70, -40, 40, 70):
            p.rect(lx - 10, -70, lx + 10, 0, fill=COWW, r=5); p.rect(lx - 10, -12, lx + 10, 0, fill=COWB, r=4)
        p.ell(sh, -110, 120, 62, fill=COWW)
        p.ell(-30 + sh, -124, 40, 28, fill=COWB); p.ell(50 + sh, -90, 28, 20, fill=COWB)
        p.ell(f * 118 + sh, -150, 46, 42, fill=COWW)
        p.ell(f * 138 + sh, -132, 26, 20, fill=(244, 180, 180))
        p.circ(f * 130 + sh, -132, 3.5, fill=DARK); p.circ(f * 146 + sh, -132, 3.5, fill=DARK)
        r = 9 if scared else 5
        p.circ(f * 108 + sh, -160, r, fill=WHITE if scared else DARK); p.circ(f * 108 + sh, -160, 4, fill=DARK)
        p.poly([(f * 86 + sh, -180), (f * 70 + sh, -200), (f * 96 + sh, -192)], fill=COWB)
        p.poly([(f * 118 + sh, -190), (f * 122 + sh, -214), (f * 132 + sh, -190)], fill=(230, 220, 200))
        p.line([(-f * 118 + sh, -120), (-f * 140 + sh, -70)], COWB, w=6)
        if halo > 0:
            p.ell(f * 118, -236, 52, 14, ol=GOLD, w=9, a=halo)

def barn(p, x, y, sc=1.0, t=0.0, a=1.0):
    with p.at(x, y, sc, a):
        shadow(p, 0, 4, 200, 20)
        p.rect(-170, -230, 170, 0, fill=FALU, r=4)
        p.poly([(-195, -226), (0, -360), (195, -226)], fill=(58, 46, 62))
        p.poly([(-195, -226), (0, -360), (195, -226), (178, -216), (0, -340), (-178, -216)], fill=SNOW, a=0.92)
        p.rect(-60, -150, 60, 0, fill=(120, 40, 36), r=4)
        p.rect(-60, -150, 60, 0, ol=WHITE, w=6, r=4)
        p.line([(-60, -150), (60, 0)], WHITE, w=5); p.line([(60, -150), (-60, 0)], WHITE, w=5)
        p.rect(-22, -210, 22, -176, fill=(255, 214, 130)); p.rect(-22, -210, 22, -176, ol=WHITE, w=5)
        p.circ(0, -193, 60, fill=(255, 200, 110, int(28 + 8 * math.sin(t * 3))))
        p.rect(-170, -10, 170, 0, fill=SNOW, a=0.9)

def stampbox(p, x, y, txt, col=RED, size=44, punch=1.0, a=1.0):
    with p.at(x, y, punch, a):
        wdt = tw(txt, size) / 2 + 26
        p.rect(-wdt + 4, -42, wdt + 4, 50, fill=(0, 0, 0, 80), r=12)
        p.rect(-wdt, -46, wdt, 46, fill=(255, 246, 236, 245), ol=col, w=8, r=12)
        p.text(0, 2, txt, size, col)

def santa(p, x, y, sc=1.0, t=0.0, a=1.0):
    """generic Santa: red suit, white trim, round belly"""
    with p.at(x, y, sc, a):
        shadow(p, 0, 2, 100, 16)
        p.rect(-46, -30, -10, 0, fill=DARK, r=8); p.rect(10, -30, 46, 0, fill=DARK, r=8)
        p.ell(0, -130, 92, 104, fill=SANTA)
        p.rect(-12, -226, 12, -30, fill=WHITE)
        p.rect(-92, -128, 92, -104, fill=DARK); p.rect(-16, -134, 16, -98, fill=GOLD, r=4); p.rect(-8, -126, 8, -106, fill=DARK, r=2)
        p.rect(-92, -44, 92, -26, fill=WHITE, r=9)
        p.line([(-80, -180), (-120, -120)], SANTA, w=34); p.line([(80, -180), (120, -120)], SANTA, w=34)
        p.circ(-122, -112, 18, fill=WHITE); p.circ(122, -112, 18, fill=WHITE)
        p.circ(0, -262, 48, fill=SKIN)
        p.poly([(-50, -256), (50, -256), (34, -196), (0, -172), (-34, -196)], fill=WHITE)
        p.circ(-32, -250, 22, fill=WHITE); p.circ(32, -250, 22, fill=WHITE)
        p.circ(0, -256, 10, fill=(236, 150, 130))
        p.circ(-17, -272, 5, fill=DARK); p.circ(17, -272, 5, fill=DARK)
        p.circ(-30, -258, 9, fill=(244, 130, 130, 170)); p.circ(30, -258, 9, fill=(244, 130, 130, 170))
        p.poly([(-48, -284), (48, -284), (64, -352)], fill=SANTA)
        p.circ(66, -354, 15, fill=WHITE)
        p.rect(-54, -298, 54, -276, fill=WHITE, r=11)

def easel(p, x, y, sc=1.0, a=1.0):
    with p.at(x, y, sc, a):
        p.line([(-90, 0), (-40, -420)], WOOD, w=12); p.line([(90, 0), (40, -420)], WOOD, w=12)
        p.rect(-130, -400, 130, -90, fill=(0, 0, 0, 70), r=4)
        p.rect(-136, -406, 124, -96, fill=CREAM, r=4)
        p.rect(-150, -100, 140, -84, fill=WOOD, r=4)

def painter(p, x, y, sc=1.0, t=0.0, a=1.0):
    with p.at(x, y, sc, a):
        shadow(p, 0, 2, 50, 10)
        p.rect(-32, -130, 32, -10, fill=(84, 110, 150), r=26)
        p.rect(-24, -22, -6, 0, fill=DARK, r=6); p.rect(6, -22, 24, 0, fill=DARK, r=6)
        p.circ(0, -162, 32, fill=SKIN)
        p.ell(0, -182, 33, 16, fill=(90, 62, 40))
        p.circ(-10, -162, 3.5, fill=DARK); p.circ(10, -162, 3.5, fill=DARK)
        p.arc(0, -158, 10, 30, 150, DARK, w=3)
        ang = math.sin(t * 5) * 14
        p.line([(-28, -100), (-76, -130 + ang)], (84, 110, 150), w=15)
        p.line([(-76, -130 + ang), (-112, -150 + ang)], WOOD, w=6)
        p.circ(-114, -151 + ang, 7, fill=SANTA)

def bottle(p, x, y, sc=1.0, a=1.0):
    """plain unbranded cola bottle"""
    with p.at(x, y, sc, a):
        shadow(p, 0, 2, 34, 7)
        p.rect(-24, -110, 24, 0, fill=(70, 34, 26), r=12)
        p.poly([(-24, -100), (24, -100), (10, -150), (-10, -150)], fill=(70, 34, 26))
        p.rect(-10, -176, 10, -146, fill=(70, 34, 26), r=3)
        p.rect(-12, -186, 12, -172, fill=RED, r=3)
        p.rect(-24, -78, 24, -36, fill=RED)
        p.rect(-14, -98, -8, -14, fill=(255, 255, 255, 60), r=3)

def cookies(p, x, y, sc=1.0, a=1.0):
    with p.at(x, y, sc, a):
        shadow(p, 0, 2, 100, 12)
        p.ell(0, -8, 96, 20, fill=CREAM); p.ell(0, -10, 74, 14, fill=(230, 220, 204))
        for cx, cy in ((-34, -18), (26, -18), (-4, -32)):
            p.ell(cx, cy, 30, 13, fill=(196, 140, 80))
            for dx in (-12, 2, 14): p.circ(cx + dx, cy - 2 + (dx % 5), 3.5, fill=(90, 54, 34))
        p.rect(96, -100, 150, 0, fill=(255, 255, 255, 70), r=8)
        p.rect(100, -76, 146, -4, fill=WHITE, r=6)
        p.rect(96, -100, 150, 0, ol=(90, 120, 170), w=4, r=8)


# ---------------------------------------------------------------- winter-night look (replaces the plum studio)
import common_frozen as _cf
import numpy as _np
from PIL import Image as _Im, ImageDraw as _ID, ImageFilter as _IF

def winter_bg(**kw):
    y = _np.linspace(0, 1, H)[:, None, None]
    top = _np.array((10, 18, 48), _np.float32); mid = _np.array((16, 52, 86), _np.float32); low = _np.array((40, 96, 112), _np.float32)
    g = _np.where(y < 0.5, top * (1 - y * 2) + mid * (y * 2), mid * (2 - y * 2) + low * (y * 2 - 1))
    img = _Im.fromarray(_np.clip(_np.repeat(g, W, axis=1), 0, 255).astype(_np.uint8), 'RGB')
    # aurora ribbons
    au = _Im.new('RGB', (W // 4, H // 4), (0, 0, 0)); d = _ID.Draw(au)
    for k, (col, y0, amp, ph) in enumerate((((40, 220, 150), 150, 26, 0.0), ((60, 200, 210), 190, 20, 1.3), ((150, 110, 230), 120, 16, 2.4))):
        pts = [(x, y0 + amp * math.sin(x / 38.0 + ph) + 10 * math.sin(x / 13.0 + ph * 2)) for x in range(-10, W // 4 + 12, 6)]
        for (x, yy) in pts:
            d.rectangle([x - 4, yy - 46, x + 4, yy + 6], fill=col)
    au = au.filter(_IF.GaussianBlur(10)).resize((W, H), _Im.BILINEAR)
    au = _Im.eval(au, lambda v: int(v * 0.62))
    img = ImageChops.screen(img, au)
    d = _ID.Draw(img, 'RGBA'); rng = _np.random.default_rng(5)
    for _ in range(120):
        x, yv, r = rng.uniform(0, W), rng.uniform(0, H * 0.62), rng.uniform(0.7, 2.2)
        d.ellipse([x - r, yv - r, x + r, yv + r], fill=(255, 250, 235, int(rng.uniform(60, 170))))
    # far hills, pine forest, snowfield
    d.polygon([(0, 1400), (180, 1330), (420, 1392), (700, 1310), (930, 1380), (1080, 1340), (1080, 1560), (0, 1560)], fill=(52, 82, 122))
    for x in range(-20, 1110, 46):
        hgt = 70 + 46 * ((x * 37) % 5) / 4.0; by = 1452 + 10 * math.sin(x / 90.0)
        for j in range(3):
            w2 = 30 - j * 7; yy = by - hgt * (j / 3.0)
            d.polygon([(x - w2, yy), (x + w2, yy), (x, yy - hgt * 0.55)], fill=(18, 50, 62))
        d.polygon([(x - 9, by - hgt * 0.9), (x + 9, by - hgt * 0.9), (x, by - hgt * 1.22)], fill=(214, 228, 244, 200))
    sn = _np.linspace(0, 1, H - 1448)[:, None, None]
    snow = (_np.array((96, 128, 176), _np.float32) * (1 - sn) + _np.array((42, 60, 104), _np.float32) * sn)
    img.paste(_Im.fromarray(_np.repeat(snow, W, axis=1).astype(_np.uint8), 'RGB'), (0, 1448))
    d = _ID.Draw(img, 'RGBA')
    d.ellipse([-200, 1424, 700, 1500], fill=(120, 150, 196)); d.ellipse([500, 1430, 1300, 1500], fill=(110, 140, 188))
    return img
_cf.make_bg = winter_bg

def platform(p, rx=400, ry=74, col=None):
    """snow mound instead of the plum stage"""
    p.ell(0, 40, rx + 20, ry + 14, fill=(10, 20, 50, 90))
    p.ell(0, 14, rx, ry, fill=(150, 176, 214))
    p.ell(0, 0, rx, ry, fill=(226, 236, 250))
    p.ell(-60, -12, rx * 0.6, ry * 0.45, fill=(255, 255, 255, 150))

def snowground(p, rx=400, ry=74):
    return

# ---------------------------------------------------------------- beats
def st_hook(p, tl, R, i):
    platform(p); snowground(p)
    barn(p, -285, -10, sc=0.8, t=tl)
    ck = R.cue(i, 'kill')
    cow(p, 270, 0, sc=0.92, t=tl, scared=tl >= ck - 0.1)
    tomte(p, -90, 0, sc=1.5, t=tl, angry=True)
    bowl(p, 50, 0, sc=0.72, t=tl, steam=False)
    if CUR['prepass']:
        sfx(ck, 'stamp'); return
    # claim visible from frame 0, punches on "kill"
    punch = 1.0 + 0.10 * math.exp(-tl * 5) + 0.14 * math.exp(-max(0.0, tl - ck) * 6) * (1 if tl >= ck else 0)
    stampbox(p, 0, -670, 'FORGOT THE BUTTER?', punch=1.0 + 0.10 * math.exp(-tl * 5))
    stampbox(p, 0, -560, 'GOODBYE, COW.', size=38, punch=punch)
    p.line([(24, -66), (76, -44)], RED, w=9); p.line([(76, -66), (24, -44)], RED, w=9)
    label(p, tl, R.cue(i, 'tiny'), -90, -420, 'Tiny. Furious.', -90, -350, size=32)
    label(p, tl, ck + 0.25, 230, -310, 'The cow is nervous', 270, -215, size=30, col=CREAM)

def st_meet(p, tl, R, i):
    platform(p); snowground(p)
    cg = R.cue(i, 'grumpy'); cp = R.cue(i, 'porridge'); cb = R.cue(i, 'butter')
    with p.at(0, 0, 1.0, fin(tl, cg - 0.2, 0.4)):
        barn(p, 215, -10, sc=0.86, t=tl)
    tomte(p, -140, 0, sc=1.75, t=tl, angry=tl < cp)
    kb = pop(tl, cp - 0.1, 0.45)
    if kb > 0:
        bowl(p, -330, 0, sc=0.95 * kb, t=tl, butter=clamp((tl - cb + 0.1) / 0.3) if tl >= cb - 0.1 else 0.0)
    if CUR['prepass']: sfx(cp - 0.1); sfx(cb + 0.2)
    label(p, tl, R.cue(i, 'tomte'), -220, -640, 'Sweden: tomte', -150, -410, size=34)
    label(p, tl, R.cue(i, 'nisse'), 120, -720, 'Norway + Denmark: nisse', None, None, size=30, col=CREAM)
    label(p, tl, cg + 0.3, 215, -480, 'Guards the farm', 215, -330, size=30)
    label(p, tl, cb + 0.3, -215, -250, 'Butter ON TOP', -320, -95, size=30, col=BUTTER)

def st_tale(p, tl, R, i):
    platform(p); snowground(p)
    ch = R.cue(i, 'hides'); cu = R.cue(i, 'underneath'); cg = R.cue(i, 'Goodbye')
    # cutaway bowl: butter hidden at the bottom
    with p.at(-200, 0, 1.5):
        shadow(p, 0, 2, 90, 12)
        p.poly([(-84, -60), (84, -60), (54, 0), (-54, 0)], fill=BOWL)
        p.poly([(-70, -54), (70, -54), (46, -8), (-46, -8)], fill=PORR)
        p.ell(0, -60, 84, 20, fill=(120, 74, 46)); p.ell(0, -62, 74, 15, fill=PORR)
        kb = fin(tl, ch, 0.4)
        p.rect(-18, -30, 18, -10, fill=BUTTER, r=5, a=kb)
        if tl >= cu and not CUR['prepass']:
            p.line([(96, -20), (30, -20)], GOLD, w=5, a=fin(tl, cu, 0.2))
            p.poly([(30, -20), (46, -30), (46, -10)], fill=GOLD, a=fin(tl, cu, 0.2))
    tomte(p, 60, 0, sc=1.35, t=tl, angry=True)
    gone = clamp((tl - cg) / 0.9) if tl >= cg else 0.0
    cow(p, 280, -260 * ease(gone), sc=0.8, t=tl, scared=tl < cg, halo=gone, a=1 - 0.35 * gone, flip=True)
    if CUR['prepass']: sfx(ch); sfx(cg, 'chime')
    label(p, tl, 0.5, 0, -680, 'An old folktale', None, None, size=34, col=CREAM)
    label(p, tl, cu + 0.1, -200, -250, 'Butter hidden below', -200, -150, size=30, col=BUTTER)
    label(p, tl, cg + 0.3, 250, -560, 'Goodbye, cow', None, None, size=32)

def st_card(p, tl, R, i):
    platform(p)
    cr = R.cue(i, 'red'); cw = R.cue(i, 'white'); cs = R.cue(i, 'bringing')
    with p.at(0, -30, pop(tl, 0.1, 0.5)):
        # vintage Christmas card
        p.rect(-244, -596, 256, 16, fill=(0, 0, 0, 70), r=10)
        p.rect(-250, -600, 250, 10, fill=(244, 232, 208), r=10)
        p.rect(-226, -576, 226, -70, fill=(52, 70, 120), r=6)
        p.ell(0, -110, 240, 60, fill=SNOW)
        p.rect(-226, -110, 226, -70, fill=SNOW)
        p.circ(150, -480, 34, fill=(250, 240, 210))
        for sx, sy in ((-170, -500), (-90, -430), (60, -520), (180, -380), (-190, -330), (120, -300)):
            p.circ(sx, sy + (tl * 14 + sx) % 40, 4, fill=WHITE, a=0.8)
        p.text(0, -30, 'GOD JUL', 38, FALU, a=fin(tl, cs, 0.4))
        tomte(p, 20, -100, sc=1.7, t=tl, sack=pop(tl, cs - 0.1, 0.5))
    if CUR['prepass']: sfx(cs - 0.1)
    label(p, tl, R.cue(i, 'Jenny'), 0, -700, 'Jenny Nyström, 1881', None, None, size=34)
    label(p, tl, cr, -290, -470, 'Red cap', -60, -420, size=30, col=ROSE, tcol=WHITE)
    label(p, tl, cw, 300, -330, 'White beard', 80, -260, size=30, col=CREAM)
    label(p, tl, cs + 0.3, -250, -150, 'Now he brings gifts', -110, -170, size=28)

def st_coke(p, tl, R, i):
    platform(p, rx=420)
    cc = R.cue(i, 'Coca'); ch = R.cue(i, 'Haddon'); ca = R.cue(i, 'already'); cg = R.cue(i, 'rosy'); cwd = R.cue(i, 'world')
    easel(p, -150, 0, sc=1.0, a=fin(tl, 0.1, 0.4))
    # Santa on the canvas, then steps out life-size
    ks = clamp((tl - cg + 0.2) / 0.7) if tl >= cg - 0.2 else 0.0
    paint = fin(tl, cc + 0.5, 1.2)
    if ks <= 0:
        santa(p, -155, -150, sc=0.62, t=tl, a=paint)
    else:
        k2 = ease(ks)
        santa(p, lerp(-155, 40, k2), lerp(-150, 0, k2), sc=lerp(0.62, 1.25, k2), t=tl)
    painter(p, 250 + 90 * (ease(ks)), 0, sc=1.0, t=tl if ks <= 0 else 0, a=fin(tl, ch - 0.2, 0.4))
    kb = pop(tl, cc - 0.1, 0.45)
    if kb > 0: bottle(p, -350, 0, sc=1.05 * kb)
    if CUR['prepass']: sfx(cc - 0.1); sfx(cg - 0.2, 'chime')
    label(p, tl, R.cue(i, '1931') if False else 0.35, -260, -700, '1931', None, None, size=40)
    label(p, tl, ch + 0.2, 130, -640, 'Painter: Haddon Sundblom', 250, -230, size=28, col=CREAM)
    label(p, tl, ca, -170, -550, 'Already red before the ads', None, None, size=28, col=ROSE, tcol=WHITE)
    label(p, tl, cwd, -210, -465, "The world's Santa", None, None, size=30)

def st_map(p, tl, R, i):
    platform(p, rx=420)
    ca = R.cue(i, 'Åland'); cs = R.cue(i, 'Sweden'); csp = R.cue(i, 'Swedish')
    with p.at(0, -40, pop(tl, 0.1, 0.5)):
        p.rect(-344, -596, 356, 16, fill=(0, 0, 0, 70), r=18)
        p.rect(-350, -600, 350, 10, fill=SEA, r=18)
        # Sweden (left), Finland (right), simplified
        p.poly([(-350, -600), (-150, -600), (-110, -480), (-140, -360), (-80, -260), (-150, -150), (-230, -60), (-350, -40)], fill=LAND)
        p.poly([(350, -600), (170, -600), (130, -470), (150, -330), (110, -250), (190, -200), (350, -180)], fill=LAND)
        p.poly([(350, 10), (350, -60), (200, -30), (120, 10)], fill=LAND)
        p.text(-250, -400, 'SWEDEN', 30, DARK); p.text(262, -420, 'FINLAND', 28, DARK)
        p.text(10, -110, 'Baltic Sea', 24, CREAM, weight='SemiBold', a=0.8)
        # Åland islands
        for ix, iy, r in ((10, -300, 22), (40, -280, 13), (-14, -270, 11), (56, -310, 9), (30, -330, 8)):
            p.circ(ix, iy, r, fill=(150, 200, 130))
        ka = pop(tl, ca - 0.1, 0.45)
        if ka > 0:
            with p.at(20, -306, ka):
                p.poly([(0, 0), (-20, -46), (20, -46)], fill=RED); p.circ(0, -56, 26, fill=RED); p.circ(0, -56, 10, fill=WHITE)
            p.circ(20, -300, 40 + 30 * ((tl * 1.2) % 1.0), ol=WHITE, w=4, a=0.6 * (1 - (tl * 1.2) % 1.0))
        ksw = pop(tl, cs - 0.1, 0.45)
        if ksw > 0:
            with p.at(-190, -250, ksw):
                p.poly([(0, 0), (-18, -42), (18, -42)], fill=GOLD); p.circ(0, -50, 23, fill=GOLD); p.circ(0, -50, 9, fill=DARK)
    if CUR['prepass']: sfx(ca - 0.1); sfx(cs - 0.1)
    label(p, tl, csp, 0, -720, 'A Swedish-speaking home', None, None, size=32)
    label(p, tl, ca + 0.15, 120, -560, 'Father: Åland', 26, -420, size=30, col=CREAM)
    label(p, tl, cs - 0.3, -200, -190, 'Mother: Sweden', -190, -290, size=30)

def st_q(p, tl, R, i):
    platform(p, rx=420); snowground(p, rx=420)
    cc = R.cue(i, 'cookies'); cp = R.cue(i, 'porridge'); cb = R.cue(i, 'butter')
    kc = pop(tl, cc - 0.1, 0.45); kp = pop(tl, cp - 0.1, 0.45)
    if kc > 0: cookies(p, -270, 0, sc=1.0 * kc)
    if kp > 0: bowl(p, 270, 0, sc=1.15 * kp, t=tl, butter=clamp((tl - cb) / 0.3) if tl >= cb else 0.0)
    tomte(p, 0, 0, sc=1.6, t=tl, angry=False)
    if CUR['prepass']: sfx(cc - 0.1); sfx(cp - 0.1); sfx(cb + 0.25, 'chime')
    label(p, tl, cc + 0.1, -250, -260, 'Cookies for Santa?', -260, -110, size=30, col=CREAM)
    label(p, tl, cp + 0.1, 190, -340, 'Porridge for the tomte?', 270, -190, size=28)
    label(p, tl, cb + 0.3, 0, -640, 'Tell me in the comments', None, None, size=34, col=GOLD)

def st_sign(p, tl, R, i):
    platform(p)
    teacup(p, 0, -20, sc=1.35, t=tl, a=fin(tl, 0.1, 0.4))
    p.text(0, -620, '@curiositea.tea', 50, CREAM, a=fin(tl, 0.4, 0.4))
    p.text(0, -556, 'Follow for one story a day', 30, GOLD, a=fin(tl, 0.7, 0.4))

SPEC = {
    'name': 'tomte', 'tag': 'SWEDEN, EXPLAINED',
    'beats': [('@0', st_hook), ("He's", st_meet), ('old', st_tale), ('1881', st_card), ('1931', st_coke),
              ('parents', st_map), ('So', st_q), ('@sign', st_sign)],
    'credits': {2: 'Nordic folktale; versions differ', 3: 'Illustration for Viktor Rydberg\'s poem "Tomten"',
                4: 'Red-suited Santa in ads since 1868; Thomas Nast, 1881', 5: 'Sources: Wikipedia; Visit Åland'},
}

if __name__ == '__main__':
    raw, sign, work, out = sys.argv[1:5]
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    frames = [float(x) for x in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
    render(SPEC, RAW, raw, sign, work, out, overrides=OVR, frames_only=frames, workers=workers)
