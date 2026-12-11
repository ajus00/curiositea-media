import sys, os, math, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *

WORDS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'words.json')))
RAW = [(w['text'], w['start_ms'], w['end_ms']) for w in WORDS]
OVR = {}
YEL = (255, 222, 89); YELD = (232, 190, 50); PINKN = (255, 150, 180); BLUEN = (120, 200, 255); GREENN = (150, 230, 140)
LABC = (245, 248, 252)

def note(p, x, y, s=1.0, col=YEL, txt=None, rot=0.0, a=1.0, curl=True, tsize=34):
    with p.at(x, y, s, a):
        p.rect(-96, -96, 104, 104, fill=(0, 0, 0, 60), r=4)
        p.rect(-100, -100, 100, 100, fill=col, r=4)
        p.rect(-100, -100, 100, -70, fill=tuple(max(0, c - 18) for c in col), r=4)
        if curl: p.poly([(100, 60), (100, 100), (60, 100)], fill=tuple(max(0, c - 40) for c in col))
        if txt:
            for k, ln in enumerate(txt.split('\n')):
                p.text(0, -20 + k * 44, ln, tsize, (60, 50, 70), weight='Bold')

def glue_tube(p, x, y, s=1.0, a=1.0):
    with p.at(x, y, s, a):
        shadow(p, 0, 2, 70, 12)
        p.rect(-46, -230, 46, -20, fill=(240, 240, 246), r=18)
        p.rect(-46, -170, 46, -90, fill=SKY, r=4)
        p.text(0, -130, 'GLUE', 30, WHITE)
        p.rect(-20, -270, 20, -228, fill=(250, 120, 60), r=8)
        p.rect(-40, -24, 40, 0, fill=(200, 200, 210), r=4)

def chemist(p, x, y, s=1.0, t=0.0):
    with p.at(x, y, s):
        shadow(p, 0, 2, 50, 10)
        p.rect(-34, -124, 34, -8, fill=LABC, r=22)
        p.line([(0, -118), (0, -20)], (200, 205, 215), w=3)
        p.rect(-22, -16, -6, 0, fill=DARK, r=5); p.rect(6, -16, 22, 0, fill=DARK, r=5)
        p.circ(0, -152, 30, fill=SKIN)
        p.ell(0, -170, 32, 15, fill=(90, 60, 40))
        p.rect(-22, -160, -4, -146, fill=None, ol=DARK, w=3, r=4); p.rect(4, -160, 22, -146, fill=None, ol=DARK, w=3, r=4)
        p.arc(0, -140, 9, 30, 150, DARK, w=3)

def beaker(p, x, y, s=1.0, t=0.0, col=(120, 230, 200)):
    with p.at(x, y, s):
        p.poly([(-50, -160), (50, -160), (70, 0), (-70, 0)], fill=(220, 240, 255, 120))
        p.poly([(-58, -80), (58, -80), (70, 0), (-70, 0)], fill=col + (220,))
        for k in range(3):
            bx = -30 + k * 30; by = -40 - ((t * 40 + k * 23) % 60)
            p.circ(bx, by, 6, fill=(255, 255, 255, 150))
        p.rect(-56, -168, 56, -156, fill=(220, 240, 255, 200), r=4)

def meter(p, x, y, val, a=1.0, lab='STRENGTH'):
    with p.at(x, y, 1.0, a):
        p.rect(-40, -380, 40, 0, fill=(40, 30, 60), r=20)
        h = 370 * clamp(val)
        col = mix(RED, GREEN, clamp(val))
        if h > 4: p.rect(-34, -6 - h, 34, -6, fill=col, r=16)
        p.text(0, -404, lab, 22, CREAM, weight='Bold')

def book(p, x, y, s=1.0, a=1.0, open_=1.0):
    with p.at(x, y, s, a):
        shadow(p, 0, 4, 190, 20)
        p.poly([(-180, -150), (0, -130), (0, 0), (-180, -20)], fill=(250, 244, 230))
        p.poly([(180, -150), (0, -130), (0, 0), (180, -20)], fill=(244, 236, 220))
        p.line([(0, -130), (0, 0)], (200, 180, 150), w=4)
        for k in range(4):
            p.line([(-150, -110 + k * 22), (-30, -96 + k * 22)], (180, 170, 160), w=3)
            p.line([(30, -96 + k * 22), (150, -110 + k * 22)], (180, 170, 160), w=3)
        p.poly([(-188, -18), (0, 4), (188, -18), (188, -6), (0, 16), (-188, -6)], fill=(120, 40, 50))

def shelf_pad(p, x, y, col, s=1.0):
    with p.at(x, y, s):
        for k in range(5): p.rect(-50, -k * 6 - 10, 50, -k * 6, fill=tuple(max(0, c - 10 * (k % 2)) for c in col), r=2)
        p.rect(-50, -110, 50, -30, fill=col, r=3)

# ---------------------------------------------------------------- beats
def st_hook(p, tl, R, i):
    platform(p)
    note(p, 110, -250, 1.6, YEL, txt='call mum\nbuy milk', curl=True, tsize=36)
    glue_tube(p, -250, 0, 1.15)
    cf = R.cue(i, 'failed')
    if CUR['prepass']:
        sfx(cf, 'stamp'); return
    punch = 1.0 + (0.15 * math.exp(-(tl - cf) * 6) if tl >= cf else 0.0)
    with p.at(-250, -150, punch):
        p.line([(-80, -80), (80, 80)], RED, w=18); p.line([(80, -80), (-80, 80)], RED, w=18)
    with p.at(0, -640, punch):
        p.text(3, 7, 'THE GLUE', 64, (0, 0, 0, 90)); p.text(0, 0, 'THE GLUE', 64, CREAM)
        p.text(4, 92, 'FAILED', 104, (0, 0, 0, 90)); p.text(0, 85, 'FAILED', 104, ROSE)

def st_lab(p, tl, R, i):
    platform(p)
    chemist(p, -230, 0, 1.4, tl)
    beaker(p, 20, 0, 1.0, tl)
    cs = R.cue(i, 'super'); co = R.cue(i, 'opposite')
    v = 0.15 + 0.8 * ease((tl - cs + 0.2) / 0.8) - 0.85 * ease((tl - co + 0.2) / 0.8)
    meter(p, 260, -10, v, a=fin(tl, cs - 0.4, 0.3))
    label(p, tl, R.cue(i, '1968'), -110, -380, '1968: Spencer Silver', -230, -270)
    label(p, tl, co + 0.3, 260, -520, 'Barely held', 260, -400, col=ROSE, tcol=WHITE)
    label(p, tl, R.cue(i, 'clean'), 20, -640, 'Peels off clean', 20, -200, col=CREAM)

def st_wait(p, tl, R, i):
    platform(p)
    with p.at(-160, 0, pop(tl, 0.1, 0.5)):
        shadow(p, 0, 2, 90, 14)
        p.rect(-80, -230, 80, 0, fill=(220, 240, 255, 140), r=20)
        p.rect(-80, -120, 80, 0, fill=(120, 230, 200, 220), r=20)
        p.rect(-90, -250, 90, -226, fill=(150, 110, 80), r=6)
        p.rect(-70, -190, 70, -150, fill=CREAM, r=6)
        p.text(0, -170, 'SOLUTION', 26, DARK)
    p.text(-160, -330 + 8 * math.sin(tl * 2), '?', 90, CREAM, a=fin(tl, 0.6, 0.4))
    cy = R.cue(i, 'years')
    flips = int(5 * clamp((tl - cy + 0.1) / 1.6))
    with p.at(190, -10, pop(tl, cy - 0.3, 0.4)):
        shadow(p, 0, 2, 100, 14)
        p.rect(-90, -240, 90, 0, fill=CREAM, r=12)
        p.rect(-90, -240, 90, -184, fill=FALU, r=12)
        p.rect(-90, -198, 90, -184, fill=FALU)
        p.text(0, -212, '1968', 26, WHITE)
        for q in range(min(flips, 4)):
            p.rect(-80 + q * 6, -176 + q * 6, 80 - q * 6, -150 + q * 6, fill=(225, 210, 190), r=4)
        p.text(0, -80, 'YEARS PASS', 22, DARK, a=fin(tl, cy, 0.4))
    label(p, tl, R.cue(i, 'solution'), 0, -560, '"a solution waiting for a problem to solve"', None, None, size=28, col=CREAM)

def st_choir(p, tl, R, i):
    platform(p)
    person(p, -150, 0, 1.5, col=(150, 40, 60), hair=(120, 90, 60))
    with p.at(-40, -175, 0.55):
        book(p, 0, 0, 1.0)
    for k, nx in enumerate((-300, -240)):
        ny = -330 - 20 * math.sin(tl * 3 + k)
        p.ell(nx, ny, 14, 10, fill=GOLD, a=0.85); p.line([(nx + 12, ny), (nx + 12, ny - 50)], GOLD, w=5, a=0.85)
    label(p, tl, R.cue(i, 'Art'), -150, -460, 'Art Fry', -150, -340)
    cf = R.cue(i, 'slipping')
    last = None
    for k in range(3):
        t0 = cf - 0.3 + k * 0.35
        bx = -70 + k * 30
        if tl <= t0:
            p.rect(bx - 6, -230, bx + 6, -186, fill=WHITE, r=2)
        else:
            u = tl - t0
            fy = -208 + min(200, 260 * u * u)
            fx = bx + 50 * u
            p.rect(fx - 6, fy - 22, fx + 6, fy + 22, fill=WHITE, r=2)
            if k == 0: last = (fx, fy)
        if CUR['prepass']: sfx(t0)
    if last:
        label(p, tl, cf + 0.5, 190, -400, 'Bookmarks slip out', last[0], last[1] - 24, col=ROSE, tcol=WHITE)

def st_fix(p, tl, R, i):
    platform(p)
    book(p, -60, -20, 1.4)
    cc = R.cue(i, 'coated')
    for k, (bx, col) in enumerate(((-150, YEL), (-80, PINKN), (60, BLUEN))):
        if k == 2 and tl > R.cue(i, 'peeled'): continue
        a = fin(tl, cc + k * 0.25, 0.3)
        if a > 0:
            with p.at(bx, -205, 1.0, a):
                p.rect(-18, -70, 18, 30, fill=col, r=3)
        if CUR['prepass']: sfx(cc + k * 0.25)
    cp = R.cue(i, 'peeled')
    if tl > cp:
        u = ease(clamp((tl - cp) / 0.8))
        with p.at(60, -205 - 90 * u, 1.0):
            p.rect(-18, -70, 18, 30, fill=BLUEN, r=3)
    label(p, tl, R.cue(i, 'stayed'), -60, -460, 'It stays put', -100, -280)
    label(p, tl, cp + 0.3, 170, -560, 'and peels off clean', 60, -420, col=CREAM)

def st_launch(p, tl, R, i):
    platform(p, rx=420)
    with p.at(-210, -10, pop(tl, 0.1, 0.4)):
        p.rect(-130, -300, 130, 0, fill=(255, 255, 255, 24), r=16)
        pts = [(-100, -230), (-40, -200), (10, -150), (60, -90), (100, -40)]
        k = clamp((tl - 0.2) / 1.2); n = len(pts) - 1; up = k * n
        seg = [pts[0]] + [pts[j] for j in range(1, len(pts)) if j <= up]
        if len(seg) > 1: p.line(seg, ROSE, w=8)
        p.text(0, -270, 'TEST LAUNCH', 22, CREAM, weight='Bold')
    cf = R.cue(i, 'sold')
    if CUR['prepass']: sfx(cf, 'stamp')
    else:
        k2 = pop(tl, cf, 0.3)
        if k2 > 0:
            with p.at(-210, -330, k2):
                p.rect(-150, -36, 150, 36, fill=(255, 246, 236, 240), ol=RED, w=6, r=10)
                p.text(0, 2, 'BARELY SOLD', 36, RED)
    cb = R.cue(i, 'Boise')
    with p.at(170, 0, pop(tl, R.cue(i, 'samples') - 0.2, 0.4)):
        for k in range(3):
            note(p, -60 + k * 50, -60 - k * 14, 0.5, (YEL, PINKN, BLUEN)[k], curl=False)
        p.circ(40, -330, 34, fill=RED); p.poly([(14, -316), (66, -316), (40, -270)], fill=RED); p.circ(40, -332, 12, fill=WHITE)
    label(p, tl, cb, 170, -430, 'Free samples in Boise', 210, -360, col=GOLD)
    c90 = R.cue(i, '90')
    if tl > c90 - 0.2:
        a = fin(tl, c90 - 0.2, 0.3)
        p.circ(0, -620, 92, fill=(255, 255, 255, 30), a=a)
        p.arc(0, -620, 80, -90, -90 + 324 * ease((tl - c90 + 0.2) / 0.8), GREEN, w=16, a=a)
        p.text(0, -618, '90%', 50, CREAM, a=a)
        p.text(0, -500, 'said they would buy', 24, CREAM, weight='Bold', a=a)

def st_sale(p, tl, R, i):
    platform(p)
    with p.at(0, -10, pop(tl, 0.1, 0.5)):
        shadow(p, 0, 2, 300, 22)
        p.rect(-300, -420, 300, 0, fill=(150, 104, 70), r=10)
        p.rect(-280, -400, 280, -20, fill=(100, 70, 50), r=6)
        for row, yy in enumerate((-230, -40)):
            p.rect(-280, yy - 6, 280, yy, fill=(180, 130, 90))
            for k in range(4):
                shelf_pad(p, -195 + k * 130, yy - 8, (YEL, PINKN, BLUEN, GREENN)[(k + row) % 4], 1.0)
    label(p, tl, R.cue(i, '1980'), 0, -520, '1980: on sale', None, None, size=40)

def st_q(p, tl, R, i):
    platform(p)
    with p.at(0, -10):
        p.rect(-300, -200, 300, -170, fill=(150, 104, 70), r=6)
        p.rect(-270, -170, -240, 0, fill=(120, 80, 50)); p.rect(240, -170, 270, 0, fill=(120, 80, 50))
        p.rect(-160, -420, 160, -210, fill=(40, 44, 60), r=12)
        p.rect(-144, -404, 144, -226, fill=(110, 160, 220), r=6)
        p.rect(-14, -210, 14, -200, fill=(40, 44, 60))
    for k, (nx, ny, col) in enumerate(((-210, -360, YEL), (205, -390, PINKN), (-185, -255, BLUEN), (210, -270, GREENN), (0, -470, YEL))):
        a = fin(tl, 0.2 + k * 0.18, 0.3)
        if a > 0: note(p, nx, ny, 0.42, col, a=a)
        if CUR['prepass']: sfx(0.2 + k * 0.18)
    label(p, tl, R.cue(i, 'desk'), 0, -640, 'Tell me in the comments', None, None, col=GOLD)

def st_sign(p, tl, R, i):
    platform(p)
    teacup(p, 0, -20, sc=1.35, t=tl, a=fin(tl, 0.1, 0.4))
    p.text(0, -620, '@curiositea.tea', 50, CREAM, a=fin(tl, 0.4, 0.4))
    p.text(0, -556, 'Follow for one story a day', 30, GOLD, a=fin(tl, 0.7, 0.4))

SPEC = {
    'name': 'sticky', 'tag': 'EVERYDAY THINGS, EXPLAINED',
    'bg': {'top': (34, 30, 70), 'mid': (58, 40, 86), 'bot': (112, 70, 64), 'glow_col': (255, 210, 120)},
    'beats': [('@0', st_hook), ('In', st_lab), ('called', st_wait), ('Then', st_choir), ('So', st_fix),
              ('first', st_launch), ('1980', st_sale), ("what's", st_q), ('@sign', st_sign)],
    'credits': {1: 'Sources: AP; NPR; MNHS', 5: 'Source: Post-it brand history (3M)'},
}

if __name__ == '__main__':
    raw, sign, work, out = sys.argv[1:5]
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    frames = [float(x) for x in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
    render(SPEC, RAW, raw, sign, work, out, overrides=OVR, frames_only=frames, workers=workers)
