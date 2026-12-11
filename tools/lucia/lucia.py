import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common_frozen import *

WORDS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'words.json')))
RAW = [(w['text'], w['start_ms'], w['end_ms']) for w in WORDS]
OVR = {}
NIGHT = (24, 26, 64)

def cal_page(p, x, y, day, mon='DEC', sc=1.0, a=1.0, sub=None, subcol=DARK):
    with p.at(x, y, sc, a):
        shadow(p, 0, 2, 110, 16)
        p.rect(-100, -260, 100, 0, fill=CREAM, r=14)
        p.rect(-100, -260, 100, -200, fill=FALU, r=14)
        p.rect(-100, -214, 100, -200, fill=FALU)
        p.circ(-50, -262, 9, fill=GREY); p.circ(50, -262, 9, fill=GREY)
        p.text(0, -230, mon, 30, WHITE)
        p.text(0, -120, day, 100, DARK)
        if sub: p.text(0, -36, sub, 22, subcol, weight='Bold')

def moon(p, x, y, r=46, a=1.0, bg=(50, 34, 68)):
    p.circ(x, y, r * 1.8, fill=(255, 240, 200, 22), a=a)
    p.circ(x, y, r, fill=(250, 240, 210), a=a)
    p.circ(x + r * 0.45, y - r * 0.2, r * 0.88, fill=bg, a=a)

def stamp(p, tl, t0, x, y, txt, col=RED, size=40, rot_w=230):
    if CUR['prepass']:
        sfx(t0, 'stamp'); return
    k = pop(tl, t0, 0.3)
    if k <= 0: return
    sc = 1.0 + 0.12 * (1 - clamp((tl - t0) / 0.18))
    with p.at(x, y, sc, clamp((tl - t0) / 0.1)):
        wdt = tw(txt, size) / 2 + 26
        p.rect(-wdt, -46, wdt, 46, fill=(255, 246, 236, 240), ol=col, w=8, r=12)
        p.text(0, 2, txt, size, col)

def cottage(p, x, y, sc=1.0, col=FALU, lit=1.0, t=0.0):
    with p.at(x, y, sc):
        shadow(p, 0, 4, 170, 20)
        p.rect(-150, -200, 150, 0, fill=col, r=4)
        p.poly([(-175, -196), (0, -330), (175, -196)], fill=(58, 46, 62))
        p.poly([(-175, -196), (0, -330), (175, -196), (160, -186), (0, -310), (-160, -186)], fill=SNOW, a=0.9)
        for wx in (-80, 80):
            p.rect(wx - 34, -150, wx + 34, -80, fill=(255, 214, 130) if lit else (40, 40, 60))
            p.rect(wx - 34, -150, wx + 34, -80, ol=WHITE, w=6)
            p.line([(wx, -150), (wx, -80)], WHITE, w=4)
            if lit: p.circ(wx, -115, 70, fill=(255, 200, 110, int(30 + 10 * math.sin(t * 3))))
        p.rect(-26, -100, 26, 0, fill=(110, 60, 40), r=4)
        p.rect(-150, -10, 150, 0, fill=SNOW, a=0.9)

def spirit(p, x, y, t, seed=0, a=1.0):
    bob = 10 * math.sin(t * 2 + seed)
    with p.at(x, y + bob, 1.0, a):
        p.circ(0, 0, 60, fill=(200, 220, 255, 26))
        p.poly([(-30, 0), (30, 0), (30, 50), (18, 40), (8, 55), (-4, 40), (-16, 55), (-30, 44)], fill=(220, 230, 255, 170))
        p.circ(0, 0, 30, fill=(220, 230, 255, 170))
        p.circ(-10, -2, 5, fill=DARK, a=0.8); p.circ(10, -2, 5, fill=DARK, a=0.8)

def watcher(p, x, y, t):
    with p.at(x, y):
        shadow(p, 0, 2, 44, 9)
        p.rect(-30, -120, 30, -10, fill=(86, 70, 120), r=24)
        p.rect(-22, -20, -6, 0, fill=DARK, r=6); p.rect(6, -20, 22, 0, fill=DARK, r=6)
        p.circ(0, -150, 30, fill=SKIN)
        p.ell(0, -170, 34, 18, fill=(150, 40, 40))
        p.circ(-10, -150, 3.5, fill=DARK); p.circ(10, -150, 3.5, fill=DARK)
        p.line([(-6, -140), (6, -140)], DARK, w=3)
        p.line([(28, -90), (60, -70)], (86, 70, 120), w=14)
        with p.at(68, -60):
            p.line([(0, -30), (0, -10)], GREY, w=3)
            p.rect(-16, -10, 16, 30, fill=(60, 50, 40), r=4)
            p.rect(-11, -4, 11, 24, fill=(255, 210, 120), r=3)
            p.circ(0, 10, 50, fill=(255, 196, 100, int(40 + 15 * math.sin(t * 9))))

# ---------------------------------------------------------------- beats
def st_hook(p, tl, R, i):
    platform(p); snowground(p)
    moon(p, 300, -700, 54)
    lucia(p, -150, 0, sc=1.55, t=tl)
    cal_page(p, 200, -10, '13', sub='LONGEST NIGHT?', subcol=FALU)
    cw = R.cue(i, 'wrong')
    if CUR['prepass']:
        sfx(cw, 'stamp'); return
    # the claim is on screen from frame 0; it punches when the narrator says "wrong"
    p.line([(115, -60), (285, -20)], RED, w=10)
    punch = 1.0 + 0.14 * math.exp(-max(0.0, tl - cw) * 6) * (1 if tl >= cw else 0)
    with p.at(170, -470, punch):
        wdt = tw('WRONG NIGHT', 46) / 2 + 26
        p.rect(-wdt, -46, wdt, 46, fill=(255, 246, 236, 245), ol=RED, w=8, r=12)
        p.text(0, 2, 'WRONG NIGHT', 46, RED)
    label(p, tl, R.cue(i, 'Lucia'), -150, -560, 'Lucia Day: 13 December', -150, -470, size=32)

def st_julian(p, tl, R, i):
    platform(p)
    cd = R.cue(i, 'darkest'); cdr = R.cue(i, 'drifted')
    with p.at(0, -40, pop(tl, 0.1, 0.5)):
        shadow(p, 0, 34, 330, 26)
        p.rect(-320, -520, 320, 20, fill=(236, 222, 196), r=18)
        p.rect(-320, -520, 320, -440, fill=(120, 70, 46), r=18)
        p.rect(-320, -456, 320, -440, fill=(120, 70, 46))
        p.text(0, -480, 'JULIAN CALENDAR', 38, CREAM)
        p.text(0, -405, 'DECEMBER', 26, (120, 70, 46), weight='Bold')
        days = [9, 10, 11, 12, 13, 14, 15]
        # dark highlight starts on 13, then drifts to 11 ("that calendar drifted")
        hl = fin(tl, cd - 0.1, 0.5)
        pos = 13 - 2 * eio((tl - cdr + 0.2) / 1.4)
        for j, dday in enumerate(days):
            cx = -264 + j * 88; cy = -250
            w8 = hl * clamp(1 - abs(dday - pos))
            p.rect(cx - 40, cy - 56, cx + 40, cy + 56, fill=(250, 242, 226), r=12)
            p.rect(cx - 40, cy - 56, cx + 40, cy + 56, ol=(190, 160, 120), w=3, r=12)
            p.text(cx, cy, str(dday), 44, DARK)
        if hl > 0:
            hx = -264 + (pos - 9) * 88
            p.rect(hx - 42, -308, hx + 42, -192, fill=NIGHT + (int(255 * hl),), r=12)
            p.text(hx, -250, str(int(round(pos))), 44, CREAM, a=hl)
    label(p, tl, R.cue(i, '1300s'), -150, -650, 'In the 1300s', -150, -560)
    label(p, tl, cdr, 140, -740, 'Then it drifted', None, None, col=CREAM, tcol=DARK)

def st_switch(p, tl, R, i):
    platform(p); snowground(p)
    cal_page(p, -190, -10, '13', sc=1.0)
    cal_page(p, 190, -10, '21', sc=1.0, a=fin(tl, R.cue(i, 'switched'), 0.4))
    cm = R.cue(i, 'sat')
    k = eio((tl - cm + 0.3) / 1.0)
    mx = lerp(-190, 190, k); my = -420 - 90 * math.sin(math.pi * k)
    moon(p, mx, my, 44)
    if tl > cm - 0.3:
        p.arc(0, -330, 230, 205, 335, CREAM, w=4, a=0.35 * fin(tl, cm - 0.3, 0.3))
    label(p, tl, R.cue(i, 'switched') + 0.2, 0, -720, '1753: new calendar', None, None)
    cl = R.cue(i, 'Lucia')
    lk = pop(tl, cl - 0.15, 0.5)
    if lk > 0:
        with p.at(-190, -280, lk):
            for j, cx in enumerate((-40, -20, 0, 20, 40)):
                candle(p, cx, 0, h=34, w=10, t=tl, seed=j)
        if CUR['prepass']: sfx(cl - 0.15)
    label(p, tl, cl + 0.3, -190, -580, 'Lucia stayed', -190, -360, col=GOLD)

def st_spirits(p, tl, R, i):
    platform(p); snowground(p)
    moon(p, -310, -760, 40)
    cottage(p, -110, -10, sc=1.0, t=tl)
    cs = R.cue(i, 'spirits')
    for j, (sx, sy) in enumerate(((150, -600), (340, -470), (-330, -500))):
        a = fin(tl, cs + j * 0.2, 0.5)
        if a > 0: spirit(p, sx, sy, tl, seed=j, a=a)
    if CUR['prepass']: sfx(cs)
    cw = R.cue(i, 'farms')
    with p.at(0, 0, 1.0, fin(tl, cw - 0.3, 0.4)):
        watcher(p, 210, 0, tl)
    label(p, tl, R.cue(i, 'believed'), -110, -520, 'Folklore', None, None, col=CREAM)
    label(p, tl, R.cue(i, 'watch'), 220, -320, 'Watch until morning', 250, -200)

def st_lux(p, tl, R, i):
    platform(p)
    k = pop(tl, 0.15, 0.6)
    with p.at(0, -20, k):
        p.circ(0, -380, 260, fill=(255, 190, 100, 26))
        p.circ(0, -380, 170, fill=(255, 200, 120, 34))
        candle(p, 0, -60, h=220, w=56, t=tl, seed=3, s=1.0)
        flame(p, 0, -285, 2.4, tl, 3)
    cl = R.cue(i, 'lux')
    kk = pop(tl, cl - 0.1, 0.5)
    if kk > 0:
        with p.at(0, -690, kk):
            p.text(4, 8, 'LUX', 150, (0, 0, 0, 90))
            p.text(0, 0, 'LUX', 150, GOLD)
        if CUR['prepass']: sfx(cl - 0.1)
    label(p, tl, R.cue(i, 'light'), 0, -560, 'Latin for "light"', None, None, col=CREAM)

def st_1764(p, tl, R, i):
    platform(p, rx=420); snowground(p, rx=420)
    with p.at(-90, -10, pop(tl, 0.1, 0.5)):
        shadow(p, 0, 4, 260, 22)
        p.rect(-240, -300, 240, 0, fill=(232, 196, 110), r=4)
        p.poly([(-270, -296), (0, -430), (270, -296)], fill=(70, 52, 66))
        p.poly([(-270, -296), (0, -430), (270, -296), (250, -286), (0, -412), (-250, -286)], fill=SNOW, a=0.9)
        for wx in (-170, -90, 90, 170):
            for wy in (-250, -140):
                p.rect(wx - 26, wy - 30, wx + 26, wy + 30, fill=(255, 220, 140))
                p.rect(wx - 26, wy - 30, wx + 26, wy + 30, ol=WHITE, w=5)
        p.rect(-40, -130, 40, 0, fill=(120, 70, 46), r=6)
        p.rect(-40, -130, 40, 0, fill=(255, 210, 130), r=6, a=fin(tl, R.cue(i, 'white') - 0.3, 0.4))
    cw = R.cue(i, 'white')
    lucia(p, -90, 0, sc=0.95, t=tl, a=fin(tl, cw - 0.2, 0.4))
    label(p, tl, R.cue(i, '1764'), 60, -560, '1764: first on record', -60, -330)

def st_1927(p, tl, R, i):
    platform(p, rx=420); snowground(p, rx=420)
    cn = R.cue(i, 'processions') - 0.3
    kn = pop(tl, cn - 0.2, 0.5)
    if kn > 0.02:
      with p.at(0, -470, kn):
        p.rect(-230, -160, 236, 166, fill=(0, 0, 0, 70), r=6)
        p.rect(-236, -166, 230, 160, fill=(244, 238, 226), r=6)
        p.text(-3, -125, 'STOCKHOLMS DAGBLAD', 30, DARK)
        p.line([(-210, -98), (204, -98)], DARK, w=3)
        p.text(-3, -45, 'WHO WILL BE', 40, DARK)
        p.text(-3, 10, 'LUCIA?', 60, FALU)
        p.rect(-200, 50, -20, 140, fill=(200, 190, 175), r=4)
        for yy in (60, 80, 100, 120): p.line([(10, yy), (200, yy)], GREY, w=3, a=0.6)
    if CUR['prepass']: sfx(cn - 0.2)
    cp = 0.0
    for j in range(4):
        x0 = -390 + j * 140 + min(tl, 4.0) * 25
        a = fin(tl, 0.05 + j * 0.15, 0.35)
        if a > 0:
            if j == 0: lucia(p, x0, 0, sc=0.85, t=tl + j, a=a)
            else: lucia(p, x0, 0, sc=0.72, t=tl + j, a=a, hair=(120, 80, 50) if j % 2 else (214, 170, 92), sash=(240, 240, 240) if j else RED)
    label(p, tl, R.cue(i, 'contest'), 150, -690, '1927: a newspaper contest', 160, -640, col=GOLD)

def st_away(p, tl, R, i):
    platform(p); snowground(p)
    lucia(p, -120, 0, sc=1.45, t=tl)
    cal_page(p, 220, -10, '13', sc=0.85)
    cm = R.cue(i, 'moved')
    k = eio((tl - cm + 0.2) / 1.4)
    moon(p, lerp(220, 520, k), lerp(-420, -760, k), 40, a=1 - 0.6 * k)
    label(p, tl, R.cue(i, 'candles'), 120, -620, 'Still on the 13th', 200, -290)

def st_q(p, tl, R, i):
    platform(p); snowground(p)
    lucia(p, 0, 0, sc=1.35, t=tl)
    for j, (qx, qy) in enumerate(((-300, -380), (290, -430), (-250, -250), (270, -260))):
        a = fin(tl, 0.3 + j * 0.25, 0.4)
        bob = 8 * math.sin(tl * 2 + j)
        p.text(qx, qy + bob, '?', 80 + 10 * (j % 2), CREAM, a=a * 0.9)
    label(p, tl, R.cue(i, 'tradition'), 0, -620, 'Tell me in the comments', None, None, col=GOLD)

def st_sign(p, tl, R, i):
    platform(p)
    teacup(p, 0, -20, sc=1.35, t=tl, a=fin(tl, 0.1, 0.4))
    p.text(0, -620, '@curiositea.tea', 50, CREAM, a=fin(tl, 0.4, 0.4))
    p.text(0, -556, 'Follow for one story a day', 30, GOLD, a=fin(tl, 0.7, 0.4))

SPEC = {
    'name': 'lucia', 'tag': 'SWEDEN, EXPLAINED',
    'beats': [('@0', st_hook), ('Back', st_julian), ('And', st_switch), ('People', st_spirits), ('Her', st_lux),
              ('The', st_1764), ('but', st_1927), ('So', st_away), ('What', st_q), ('@sign', st_sign)],
    'credits': {1: 'Julian calendar drift: about 1 day per 128 years', 5: 'Sources: Nordiska museet; Church of Sweden',
                6: 'Sources: Church of Sweden; Skansen'},
}

if __name__ == '__main__':
    raw, sign, work, out = sys.argv[1:5]
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    frames = [float(x) for x in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
    render(SPEC, RAW, raw, sign, work, out, overrides=OVR, frames_only=frames, workers=workers)
