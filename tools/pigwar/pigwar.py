import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common_frozen import *

WORDS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'words.json')))
RAW = [(w['text'], w['start_ms'], w['end_ms']) for w in WORDS]
OVR = {}
PINK = (246, 170, 182); PINKD = (222, 130, 148); SEA = (70, 130, 200); LAND = (110, 176, 108)
NAVY = (36, 56, 120); REDCOAT = (196, 46, 46)

def pig(p, x, y, sc=1.0, t=0.0, a=1.0, halo=0.0, flip=False):
    with p.at(x, y, sc, a):
        f = -1 if flip else 1
        bob = 3 * math.sin(t * 4)
        shadow(p, 0, 2, 120, 16)
        for lx in (-60, -25, 30, 65):
            p.rect(lx - 11, -40, lx + 11, 0, fill=PINKD, r=6)
        p.ell(0, -85 + bob, 115, 70, fill=PINK)
        p.ell(f * 95, -110 + bob, 58, 52, fill=PINK)
        p.ell(f * 140, -100 + bob, 24, 18, fill=PINKD)
        p.circ(f * 133, -100 + bob, 4, fill=DARK); p.circ(f * 147, -100 + bob, 4, fill=DARK)
        p.circ(f * 100, -128 + bob, 6, fill=DARK)
        p.poly([(f * 70, -150 + bob), (f * 90, -185 + bob), (f * 105, -150 + bob)], fill=PINKD)
        p.arc(-f * 125, -100 + bob, 16, 0, 300, PINKD, w=5)
        p.circ(f * 118, -82 + bob, 9, fill=(240, 120, 140, 120))
        if halo > 0:
            p.ell(f * 95, -190 + bob, 70, 30, fill=(255, 220, 120, 60), a=halo)
            p.ell(f * 95, -190 + bob, 48, 13, ol=GOLD, w=10, a=halo)
            p.ell(-20, -160 + bob, 60, 26, fill=(255, 255, 255, 200), a=halo)
            p.ell(30, -168 + bob, 50, 22, fill=(255, 255, 255, 200), a=halo)

def soldier(p, x, y, sc=1.0, coat=NAVY, hat=DARK, a=1.0):
    with p.at(x, y, sc, a):
        shadow(p, 0, 2, 40, 8)
        p.rect(-26, -110, 26, -10, fill=coat, r=18)
        p.line([(0, -105), (0, -20)], GOLD, w=3, a=0.8)
        p.rect(-20, -20, -5, 0, fill=DARK, r=5); p.rect(5, -20, 20, 0, fill=DARK, r=5)
        p.circ(0, -138, 26, fill=SKIN)
        p.rect(-24, -176, 24, -154, fill=hat, r=6)
        p.rect(-30, -160, 30, -152, fill=hat, r=3)
        p.circ(-9, -138, 3, fill=DARK); p.circ(9, -138, 3, fill=DARK)

def cannon(p, x, y, sc=1.0, flip=False, a=1.0):
    with p.at(x, y, sc, a):
        f = -1 if flip else 1
        p.poly([(f * -60, -60), (f * 80, -88), (f * 84, -62), (f * -60, -36)], fill=(60, 60, 70))
        p.circ(f * 82, -75, 13, fill=(40, 40, 48))
        p.circ(-10, -24, 26, fill=WOOD); p.circ(-10, -24, 8, fill=(120, 80, 50))

def ship(p, x, y, sc=1.0, a=1.0, t=0.0, guns=True):
    with p.at(x, y + 5 * math.sin(t * 1.5 + x), sc, a):
        p.poly([(-150, -40), (150, -40), (120, 10), (-130, 10)], fill=(70, 46, 40))
        p.rect(-150, -50, 150, -40, fill=(230, 220, 200), r=3)
        if guns:
            for gx in range(-110, 120, 40): p.rect(gx - 8, -32, gx + 8, -22, fill=DARK, r=2)
        p.rect(-6, -250, 6, -50, fill=(90, 60, 40))
        p.poly([(-90, -230), (90, -230), (80, -90), (-80, -90)], fill=CREAM)
        p.poly([(-60, -80), (60, -80), (50, -60), (-50, -60)], fill=CREAM, a=0.0)
        p.rect(6, -250, 64, -218, fill=REDCOAT)
        p.rect(6, -250, 32, -234, fill=NAVY)

def flag_us(p, x, y, s=1.0, a=1.0):
    with p.at(x, y, s, a):
        p.rect(-4, -220, 4, 0, fill=GREY)
        for k in range(7): p.rect(4, -220 + k * 12, 124, -208 + k * 12, fill=RED if k % 2 == 0 else WHITE)
        p.rect(4, -220, 54, -184, fill=NAVY)
        for k in range(3):
            for j in range(2): p.circ(16 + k * 14, -210 + j * 14, 3, fill=WHITE)

def flag_uk(p, x, y, s=1.0, a=1.0):
    with p.at(x, y, s, a):
        p.rect(-4, -220, 4, 0, fill=GREY)
        p.rect(4, -220, 124, -136, fill=NAVY)
        for dx, col in ((16, WHITE), (6, RED)):
            p.poly([(4, -220), (4 + dx, -220), (124, -136), (124 - dx, -136)], fill=col)
            p.poly([(124, -220), (124 - dx, -220), (4, -136), (4 + dx, -136)], fill=col)
        p.rect(54, -220, 74, -136, fill=WHITE); p.rect(4, -188, 124, -168, fill=WHITE)
        p.rect(58, -220, 70, -136, fill=RED); p.rect(4, -184, 124, -172, fill=RED)

def sea(p, x0, x1, y=-6):
    p.rect(x0, y - 70, x1, y + 6, fill=(60, 120, 190), r=30)
    for k in range(int((x1 - x0) / 60)):
        p.arc(x0 + 30 + k * 60, y - 56, 16, 200, 340, (200, 230, 255), w=3, a=0.6)

def bubble(p, tl, t0, x, y, txt, size=34, col=CREAM, tcol=DARK, tail=(0, 1)):
    if CUR['prepass']: sfx(t0); return
    k = pop(tl, t0, 0.45)
    if k <= 0: return
    with p.at(x, y, k):
        wdt = tw(txt, size) / 2 + 30
        p.rect(-wdt, -48, wdt, 48, fill=col, r=24)
        p.poly([(-20, 40), (10, 40), (-30 * tail[0] - 20, 90)], fill=col)
        p.text(0, 1, txt, size, tcol)

def counter(p, tl, t0, x, y, n, lab, col=CREAM, size=70, dur=0.9):
    k = clamp((tl - t0) / dur)
    if tl < t0 - 0.2: return
    a = fin(tl, t0 - 0.2, 0.3)
    p.text(x, y, str(int(round(n * ease(k)))), size, col, a=a)
    p.text(x, y + size * 0.75, lab, 26, col, weight='Bold', a=a)

# ---------------------------------------------------------------- beats
def st_hook(p, tl, R, i):
    platform(p)
    cannon(p, -300, 0, 1.2)
    cannon(p, 300, 0, 1.2, flip=True)
    flag_us(p, -360, -60, 0.9); flag_uk(p, 250, -60, 0.9)
    pig(p, 0, 0, 1.15 + 0.12 * ease(tl / 3.0), tl)
    # the claim is on screen from frame 0
    cp = R.cue(i, 'pig')
    punch = 1.0 + (0.12 * math.exp(-(tl - cp) * 6) if tl >= cp else 0.0)
    with p.at(0, -600, punch):
        p.text(4, 8, 'WAR', 120, (0, 0, 0, 90)); p.text(0, 0, 'WAR', 120, ROSE)
        p.text(3, 116, 'OVER A PIG?', 70, (0, 0, 0, 90)); p.text(0, 110, 'OVER A PIG?', 70, CREAM)
    if CUR['prepass']: sfx(cp)

def st_map(p, tl, R, i):
    platform(p, col=(70, 110, 170))
    with p.at(0, -40, pop(tl, 0.1, 0.5)):
        p.rect(-360, -520, 360, 0, fill=SEA, r=26)
        p.poly([(-360, -520), (-200, -520), (-250, -300), (-180, -120), (-260, 0), (-360, 0)], fill=LAND)
        p.poly([(360, -520), (220, -520), (250, -360), (190, -200), (260, 0), (360, 0)], fill=LAND)
        p.poly([(-60, -340), (40, -380), (90, -280), (50, -180), (-40, -170), (-90, -250)], fill=(140, 196, 120))
        p.text(-300, -480, 'BRITISH', 22, DARK, weight='Bold')
        p.text(295, -480, 'US', 22, DARK, weight='Bold')
        cl = R.cue(i, 'vague')
        a = fin(tl, cl, 0.4)
        p.line([(-150, -500), (-120, -260), (-150, -30)], (255, 255, 255), w=5, a=a * 0.85)
        p.line([(150, -500), (140, -260), (160, -30)], (255, 255, 255), w=5, a=a * 0.85)
        p.text(-150, -270, '?', 60, WHITE, a=a); p.text(150, -270, '?', 60, WHITE, a=a)
    label(p, tl, R.cue(i, 'Island'), 0, -640, 'San Juan Island', 0, -320)
    label(p, tl, R.cue(i, 'claimed'), 0, -730, 'Both claimed it', None, None, col=CREAM)

def st_garden(p, tl, R, i):
    platform(p, col=(110, 80, 60))
    with p.at(80, 0):
        for k in range(4):
            for j in range(2):
                px, py = -150 + k * 90, -60 + j * 40
                p.ell(px, py, 32, 12, fill=(80, 56, 40))
                p.poly([(px - 6, py - 8), (px, py - 50), (px + 6, py - 8)], fill=GREEN)
                p.ell(px - 18, py - 36, 16, 8, fill=GREEN); p.ell(px + 18, py - 36, 16, 8, fill=GREEN)
    cs = R.cue(i, 'shot')
    shot = tl >= cs
    pig(p, 120, -10, 0.95, tl, halo=fin(tl, cs + 0.3, 0.5) if shot else 0.0, a=1.0)
    person(p, -220, 0, 1.25, col=(120, 90, 60), hair=(90, 60, 30))
    label(p, tl, R.cue(i, 'farmer'), -170, -330, 'American farmer', -220, -240)
    label(p, tl, R.cue(i, "company's"), 140, -440, "British company's pig", 170, -230, col=PINK)
    if shot and not CUR['prepass']:
        k = pop(tl, cs, 0.3)
        with p.at(-40, -560, k, 1 - fin(tl, cs + 1.0, 0.4)):
            p.text(0, 0, 'BANG!', 70, RED)
        u = tl - cs
        for q in range(4):
            p.circ(-150 + 30 * q + 20 * u, -90 - 40 * u - 10 * q, 22 + 18 * u, fill=(235, 235, 240, int(150 * max(0, 1 - u / 1.2))))
    if CUR['prepass']: sfx(cs, 'stamp')

def st_escalate(p, tl, R, i):
    platform(p, rx=420)
    person(p, -360, 0, 1.0, col=(70, 60, 80), hair=(60, 40, 30))
    bubble(p, tl, R.cue(i, 'threatened'), -260, -330, 'Arrest him!', size=32)
    c64 = R.cue(i, '64')
    for k in range(5):
        a = fin(tl, c64 - 0.3 + k * 0.08, 0.3)
        if a > 0: soldier(p, -250 + k * 55, 0, 0.85, a=a)
    label(p, tl, c64 + 0.1, -110, -470, '64 US soldiers', -140, -170, col=SKY, tcol=WHITE)
    cw = R.cue(i, 'warships')
    a = fin(tl, cw - 0.6, 0.4)
    if a > 0:
        with p.at(0, 0, 1.0, a): sea(p, 60, 400, y=-4)
        ship(p, lerp(520, 250, ease((tl - cw + 0.4) / 0.9)), -40, 0.55, a=a, t=tl)
    if CUR['prepass']: sfx(cw - 0.2, 'whoosh')

def st_standoff(p, tl, R, i):
    platform(p, rx=420, col=(96, 120, 70))
    sea(p, 30, 410, y=-2)
    for k in range(5): soldier(p, -370 + k * 62, 0, 0.8)
    ship(p, 200, -30, 0.55, t=tl)
    ship(p, 330, -60, 0.4, t=tl + 1)
    counter(p, tl, R.cue(i, '461'), -230, -470, 461, 'US soldiers dug in')
    cd = R.cue(i, 'dozens')
    label(p, tl, cd, 250, -400, 'Dozens of guns', 230, -200, col=GOLD)
    if CUR['prepass']: sfx(R.cue(i, '461'))

def st_admiral(p, tl, R, i):
    platform(p)
    sea(p, 60, 400, y=-2)
    ship(p, 240, -30, 0.55, t=tl)
    with p.at(-120, 0):
        soldier(p, 0, 0, 1.5, coat=(30, 34, 70), hat=(30, 30, 40))
        p.rect(-40, -275, 40, -258, fill=(30, 30, 40), r=4)
        p.circ(0, -245, 7, fill=GOLD)
        for ex in (-22, 22): p.rect(ex - 14, -165, ex + 14, -158, fill=GOLD, r=3)
    label(p, tl, R.cue(i, 'admiral'), -120, -420, 'British admiral', -120, -330, col=CREAM)
    bubble(p, tl, R.cue(i, 'squabble') - 0.2, 110, -560, '"a squabble about a pig"', size=34, tail=(1, 1))

def st_share(p, tl, R, i):
    platform(p, col=(70, 110, 170))
    with p.at(0, 0, pop(tl, 0.1, 0.5)):
        p.ell(0, -6, 360, 64, fill=(140, 196, 120))
        flag_uk(p, -170, -20, 0.75); flag_us(p, 130, -20, 0.75)
        p.text(-70, -36, 'English Camp', 22, DARK, weight='Bold')
        p.text(235, -36, 'American Camp', 22, DARK, weight='Bold')
    cy = R.cue(i, '12')
    yr = 1860 + int(12 * clamp((tl - cy + 0.2) / 2.0))
    if tl > cy - 0.3:
        p.text(0, -560, str(yr), 74, CREAM, a=fin(tl, cy - 0.3, 0.3))
    ck = R.cue(i, 'Kaiser')
    label(p, tl, ck, 0, -680, "Kaiser's arbitrators, 1872", None, None, col=GOLD)
    stamp_t = R.cue(i, 'United')
    if CUR['prepass']: sfx(stamp_t, 'stamp')
    else:
        k = pop(tl, stamp_t, 0.3)
        if k > 0:
            with p.at(0, -360, k):
                p.rect(-150, -42, 150, 42, fill=(255, 246, 236, 235), ol=NAVY, w=7, r=10)
                p.text(0, 2, 'TO THE US', 40, NAVY)

def st_casualty(p, tl, R, i):
    platform(p);
    pig(p, 0, -40 - 20 * math.sin(tl * 1.6), 1.25, tl, halo=1.0)
    label(p, tl, R.cue(i, 'casualty'), 0, -520, 'Casualties: 1 pig', None, None, size=40, col=GOLD)

def st_q(p, tl, R, i):
    platform(p)
    pig(p, 0, 0, 1.1, tl)
    for j, (qx, qy) in enumerate(((-260, -330), (260, -380), (-170, -520), (200, -560))):
        p.text(qx, qy + 8 * math.sin(tl * 2 + j), '?', 80, CREAM, a=fin(tl, 0.2 + j * 0.2, 0.4) * 0.9)
    label(p, tl, R.cue(i, 'paid'), 0, -680, 'Farmer or company?', None, None, col=GOLD)

def st_sign(p, tl, R, i):
    platform(p)
    teacup(p, 0, -20, sc=1.35, t=tl, a=fin(tl, 0.1, 0.4))
    p.text(0, -620, '@curiositea.tea', 50, CREAM, a=fin(tl, 0.4, 0.4))
    p.text(0, -556, 'Follow for one story a day', 30, GOLD, a=fin(tl, 0.7, 0.4))

SPEC = {
    'name': 'pigwar', 'tag': 'HISTORY, EXPLAINED',
    'bg': {'top': (28, 34, 74), 'mid': (52, 40, 86), 'bot': (104, 62, 70), 'glow_col': (255, 196, 130)},
    'beats': [('@0', st_hook), ('It', st_map), ('One', st_garden), ('The', st_escalate), ('By', st_standoff),
              ('Then', st_admiral), ('Both', st_share), ('only', st_casualty), ('So', st_q), ('@sign', st_sign)],
    'credits': {3: 'Source: US National Park Service, San Juan Island', 4: 'Source: US National Park Service',
                5: 'Rear Adm. Robert L. Baynes, quoted by the US National Park Service', 6: 'Ruling: 21 Oct 1872 (arbitration commission, Geneva)'},
}

if __name__ == '__main__':
    raw, sign, work, out = sys.argv[1:5]
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    frames = [float(x) for x in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
    render(SPEC, RAW, raw, sign, work, out, overrides=OVR, frames_only=frames, workers=workers)
