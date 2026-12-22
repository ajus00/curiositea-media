import sys, os, math, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import common
from common import *

# Sweden, Explained: the three-point seatbelt (v4 renderer + white-paper look patched in here; common.py unchanged)
WORDS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'words.json')))
RAW = [(w['text'], w['start_ms'], w['end_ms']) for w in WORDS]
OVR = {}

INK = (24, 26, 34); PAPER = (250, 246, 238); BLUE = (0, 106, 167); YELLOW = (254, 204, 0)
BELT = (232, 150, 20); SEAT = (58, 64, 82); SOFTRED = (226, 70, 60); MUTE = (120, 116, 130)
CARC = (52, 128, 196)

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
                d.rounded_rectangle([x - 12, y - size * 0.64, x + wd + 12, y + size * 0.64], radius=16, fill=BLUE + (255,))
                d.text((x, y + 1), toks[k], font=f, fill=WHITE + (255,), anchor='lm')
            else:
                d.text((x, y), toks[k], font=f, fill=INK + ((255,) if spoken else (110,)), anchor='lm',
                       stroke_width=4, stroke_fill=PAPER + (255,))
            x += wd + sp

common.make_bg = paper_bg
common.draw_caption = ink_caption
common.bloom = lambda img, **kw: img
common.SNOW = (200, 190, 175)
common.CREAM = INK          # credits: ink text with paper outline below
common.GOLD = (240, 180, 40)

_orig_frame = common.Reel.frame
def _frame(self, t):
    img = _orig_frame(self, t)
    b = self.beat_at(t)
    cr = self.spec.get('my_credits', {}).get(b)
    if cr:
        a = fin(t, self.starts[b] + 0.6, 0.4) * (1 - fin(t, (self.starts[b + 1] if b + 1 < len(self.starts) else 1e9) - 0.2, 0.2))
        if a > 0:
            d = ImageDraw.Draw(img, 'RGBA'); f = font(28, 'SemiBold'); wd = f.getlength(cr) / 2 + 22
            d.rounded_rectangle([W / 2 - wd, 1552 - 24, W / 2 + wd, 1552 + 24], radius=24, fill=(255, 255, 255, int(235 * a)), outline=INK + (int(120 * a),), width=2)
            d.text((W / 2, 1553), cr, font=f, fill=INK + (int(255 * a),), anchor='mm')
    return img
common.Reel.frame = _frame

def platform(p, rx=400, ry=70):
    p.ell(0, 30, rx + 20, ry + 14, fill=(60, 40, 20, 26))
    p.ell(0, 0, rx, ry, fill=(238, 230, 216))
    p.ell(0, 0, rx, ry, ol=INK, w=4)

def stext(p, x, y, txt, size, col, outline=INK, ow=5):
    # bold text with a solid outline (drawn as offsets so it scales with the scene)
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-0.7, -0.7), (0.7, 0.7), (-0.7, 0.7), (0.7, -0.7)):
        p.text(x + dx * ow, y + dy * ow, txt, size, outline)
    p.text(x, y, txt, size, col)

# ---------------------------------------------------------------- props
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

def seat(p, x, y, s=1.0, a=1.0):
    with p.at(x, y, s, a):
        p.rect(-80, -250, 80, -20, fill=SEAT, r=30, ol=INK, w=4)
        p.rect(-46, -300, 46, -244, fill=SEAT, r=18, ol=INK, w=4)
        p.rect(-96, -40, 96, 10, fill=(72, 78, 98), r=16, ol=INK, w=4)

def rider(p, x, y, s=1.0, dx=0.0, a=1.0, skin=SKIN, shirt=(250, 250, 252), hair=(70, 45, 30), glasses=False, legs=False):
    """seated person, front view; returns nothing. body spans y -205..-30"""
    with p.at(x + dx, y, s, a):
        if legs:
            p.rect(-40, -50, -8, 40, fill=SEAT, ol=INK, w=4, r=8); p.rect(8, -50, 40, 40, fill=SEAT, ol=INK, w=4, r=8)
            p.ell(-26, 44, 26, 10, fill=INK); p.ell(26, 44, 26, 10, fill=INK)
        p.rect(-56, -200, 56, -30, fill=shirt, r=36, ol=INK, w=4)
        p.circ(0, -238, 40, fill=skin, ol=INK, w=4)
        p.ell(0, -262, 40, 20, fill=hair)
        p.circ(-14, -238, 4.5, fill=INK); p.circ(14, -238, 4.5, fill=INK)
        if glasses:
            p.rect(-28, -248, -4, -228, ol=INK, w=3, r=5); p.rect(4, -248, 28, -228, ol=INK, w=3, r=5)
        p.arc(0, -230, 12, 30, 150, INK, w=3)

def belt3(p, x, y, s=1.0, kc=1.0, kl=1.0, dots=0.0, col=BELT):
    """three-point belt over the rider: shoulder (right) -> left hip, then across the lap"""
    with p.at(x, y, s):
        sh = (44, -196); hip_l = (-52, -52); hip_r = (52, -52)
        if kc > 0:
            ex = (lerp(sh[0], hip_l[0], kc), lerp(sh[1], hip_l[1], kc))
            p.line([sh, ex], INK, w=26); p.line([sh, ex], col, w=18)
        if kl > 0:
            ex = (lerp(hip_r[0], hip_l[0], kl), hip_r[1])
            p.line([hip_r, ex], INK, w=26); p.line([hip_r, ex], col, w=18)
        if dots > 0:
            for q in (sh, hip_l, hip_r):
                p.circ(q[0], q[1], 13 * dots, fill=WHITE, ol=INK, w=4)
        if kc >= 1 and kl >= 1:
            p.rect(-66, -66, -38, -38, fill=(200, 205, 215), ol=INK, w=3, r=4)

def car(p, x, y, s=1.0, t=0.0, col=CARC, a=1.0, spin=True, flagged=False):
    with p.at(x, y, s, a):
        p.ell(0, 4, 250, 16, fill=(40, 30, 20, 40))
        p.poly([(-130, -120), (90, -120), (150, -66), (-170, -66)], fill=col, ol=INK, w=5)
        p.rect(-240, -76, 240, -18, fill=col, r=26, ol=INK, w=5)
        p.poly([(-112, -110), (-20, -110), (-20, -72), (-146, -72)], fill=(200, 230, 250), ol=INK, w=4)
        p.poly([(-4, -110), (82, -110), (126, -72), (-4, -72)], fill=(200, 230, 250), ol=INK, w=4)
        p.rect(212, -62, 240, -44, fill=YELLOW, r=6)
        for wx in (-150, 150):
            p.circ(wx, -16, 40, fill=INK); p.circ(wx, -16, 20, fill=(200, 205, 215))
            ang = -t * 9 if spin else 0
            p.line([(wx + 18 * math.cos(ang), -16 + 18 * math.sin(ang)), (wx - 18 * math.cos(ang), -16 - 18 * math.sin(ang))], INK, w=5)
        if flagged:
            p.line([(60, -120), (60, -190)], INK, w=5)
            with p.at(88, -175, 0.25): flag(p, 0, 0, t=t, amp=6)

def stamp(p, x, y, txt, k, size=64, col=SOFTRED):
    if k <= 0: return
    with p.at(x, y, 0.6 + 0.4 * k + (0.25 * (1 - k) if k < 1 else 0)):
        wd = tw(txt, size) / 2 + 30; h = size * 0.82
        p.rect(-wd, -h, wd, h, fill=(255, 250, 244, 240), ol=col, w=9, r=14)
        p.text(0, 3, txt, size, col)

def jet(p, x, y, s=1.0, a=1.0):
    with p.at(x, y, s, a):
        p.poly([(-160, -10), (120, -24), (170, 0), (120, 24), (-160, 10)], fill=(176, 186, 200), ol=INK, w=4)
        p.poly([(-30, -14), (20, -14), (-60, -90), (-90, -90)], fill=(150, 160, 178), ol=INK, w=4)
        p.poly([(-30, 14), (20, 14), (-60, 90), (-90, 90)], fill=(150, 160, 178), ol=INK, w=4)
        p.poly([(-150, -8), (-120, -8), (-150, -54), (-170, -54)], fill=(150, 160, 178), ol=INK, w=4)
        p.ell(90, -14, 34, 12, fill=(120, 190, 240), ol=INK, w=3)

def ej_seat(p, x, y, s=1.0, a=1.0):
    with p.at(x, y, s, a):
        p.rect(-22, -60, 22, 0, fill=SOFTRED, r=8, ol=INK, w=3)
        p.rect(-28, -6, 28, 10, fill=SOFTRED, r=6, ol=INK, w=3)
        p.circ(0, -78, 15, fill=SKIN, ol=INK, w=3)

def patent_doc(p, x, y, s=1.0, a=1.0, locked=1.0):
    with p.at(x, y, s, a):
        p.rect(-150, -380, 150, 0, fill=WHITE, ol=INK, w=5, r=10)
        p.text(0, -335, 'PATENT', 44, INK)
        p.line([(-110, -296), (110, -296)], INK, w=4)
        with p.at(0, -190, 0.62):
            rider(p, 0, 120, 1.0); belt3(p, 0, 120, 1.0)
        for k in range(3): p.line([(-110, -90 + k * 26), (110 - 40 * (k % 2), -90 + k * 26)], (170, 165, 160), w=5)
        # padlock
        with p.at(120, -40):
            p.rect(-36, -30, 36, 30, fill=common.GOLD, ol=INK, w=4, r=8)
            lift = 26 * (1 - locked)
            p.arc(0 + 14 * (1 - locked), -30 - lift, 22, 180, 360, INK, w=8)
            p.line([(-22 + 14 * (1 - locked), -30 - lift), (-22 + 14 * (1 - locked), -24 - lift * 0.2)], INK, w=8)
            p.line([(22 + 14 * (1 - locked), -30 - lift), (22 + 14 * (1 - locked), -14 - lift)], INK, w=8)

def heart(p, x, y, s=1.0, col=SOFTRED, a=1.0):
    with p.at(x, y, s, a):
        p.circ(-14, -8, 16, fill=col); p.circ(14, -8, 16, fill=col)
        p.poly([(-29, -2), (29, -2), (0, 30)], fill=col)

# ---------------------------------------------------------------- beats
def st_hook(p, tl, R, i):
    platform(p)
    seat(p, 0, 0, 1.4)
    rider(p, 0, -20, 1.4)
    belt3(p, 0, -20, 1.4)
    cf = R.cue(i, 'free')
    if CUR['prepass']:
        sfx(R.cue(i, 'Swedish'), 'pop'); sfx(cf, 'stamp'); return
    # hook text + flag visible from frame 0; flag waves from 0.0 s
    pulse = 1.0 + 0.10 * math.exp(-max(0, tl - R.cue(i, 'Swedish')) * 5) if tl >= R.cue(i, 'Swedish') else 1.0
    flag(p, -282, -615, 140, 88, t=tl)
    with p.at(85, -665, 1.0):
        stext(p, 0, 0, 'YOUR SEATBELT', 54, INK, outline=PAPER, ow=4)
    with p.at(85, -575, pulse):
        stext(p, 0, 0, 'IS SWEDISH', 76, YELLOW, outline=BLUE, ow=6)
    stamp(p, 250, -300, 'FREE', pop(tl, cf, 0.35), size=74)

def st_lap(p, tl, R, i):
    platform(p)
    cc = R.cue(i, 'crash'); ci = R.cue(i, 'insides')
    jolt = 0.0
    if tl > cc: jolt = 40 * math.exp(-(tl - cc) * 4) * math.sin((tl - cc) * 14)
    seat(p, 0, 0, 1.4)
    rider(p, 0, -20, 1.4, dx=jolt)
    with p.at(jolt, -20, 1.4):
        p.line([(52, -52), (-52, -52)], INK, w=26); p.line([(52, -52), (-52, -52)], BELT, w=18)
    if tl > ci - 0.1:
        a = fin(tl, ci - 0.1, 0.25) * (0.6 + 0.4 * math.sin(tl * 10))
        p.circ(0, -110, 50, fill=SOFTRED + (110,), a=a)
        p.text(0, -112, '!', 60, WHITE, a=a)
        if CUR['prepass']: sfx(ci)
    label(p, tl, R.cue(i, 'fifties'), 165, -470, '1950s: lap belt only', 55, -93, col=common.GOLD, tcol=INK)
    label(p, tl, ci + 0.2, 0, -620, 'Risky in a hard crash', None, None, size=38, col=SOFTRED, tcol=WHITE)

def st_bohlin(p, tl, R, i):
    platform(p)
    rider(p, -170, -50, 1.3, shirt=(236, 240, 246), glasses=True, legs=True)
    ce = R.cue(i, 'ejection')
    jet(p, 150, -360, 0.9, a=fin(tl, R.cue(i, 'aircraft'), 0.3))
    if tl > ce:
        u = clamp((tl - ce) / 1.0)
        ej_seat(p, 180, -400 - 200 * ease(u), 1.1)
        if u > 0.5:
            with p.at(180, -660 + 30 * (1 - ease((u - 0.5) * 2)), 1.0):
                p.arc(0, 0, 60, 180, 360, SOFTRED, w=14)
    if CUR['prepass']: sfx(ce, 'whoosh')
    label(p, tl, R.cue(i, '1958'), -170, -560, 'Volvo, 1958', None, None, size=40, col=CARC, tcol=WHITE)
    label(p, tl, R.cue(i, 'Nils'), -170, -460, 'Nils Bohlin', -170, -400, size=40, col=common.GOLD, tcol=INK)
    label(p, tl, ce + 0.3, 170, -180, 'Ejection seats', 170, -330, col=SOFTRED, tcol=WHITE)

def st_idea(p, tl, R, i):
    platform(p)
    seat(p, 0, 0, 1.4)
    rider(p, 0, -20, 1.4)
    cc = R.cue(i, 'chest'); ch = R.cue(i, 'hips'); cj = R.cue(i, 'joined'); ck = R.cue(i, 'click')
    kc = ease((tl - cc + 0.25) / 0.5); kl = ease((tl - ch + 0.25) / 0.5)
    belt3(p, 0, -20, 1.4, kc=kc, kl=kl, dots=pop(tl, cj, 0.4))
    if CUR['prepass']:
        sfx(cc); sfx(ch); sfx(cj); sfx(ck, 'stamp'); return
    if tl > ck - 0.05:
        k = pop(tl, ck - 0.05, 0.3)
        with p.at(-200, -120, k):
            for a2 in range(0, 360, 45):
                r0, r1 = 40, 70
                p.line([(r0 * math.cos(math.radians(a2)), r0 * math.sin(math.radians(a2))), (r1 * math.cos(math.radians(a2)), r1 * math.sin(math.radians(a2)))], SOFTRED, w=8)
        stext(p, -200, -220, 'CLICK!', 52, WHITE, outline=SOFTRED, ow=5) if k > 0 else None
    label(p, tl, cc, 190, -480, 'chest', 62, -300, col=BELT, tcol=INK)
    label(p, tl, ch, 230, -200, 'hips', 73, -93, col=BELT, tcol=INK)
    label(p, tl, cj + 0.1, 0, -640, '3 points', None, None, size=46, col=BLUE, tcol=WHITE)

def st_1959(p, tl, R, i):
    platform(p, rx=420)
    k = ease((tl - 0.0) / 1.2)
    car(p, lerp(-700, 0, k), -10, 1.05, t=tl if k < 1 else 0, flagged=True)
    cy = R.cue(i, '1959')
    k9 = pop(tl, cy, 0.45)
    if k9 > 0:
        with p.at(0, -560, k9):
            stext(p, 0, 0, '1959', 120, BLUE, outline=PAPER, ow=5)
    if CUR['prepass']: sfx(cy)
    label(p, tl, R.cue(i, 'first'), 0, -400, 'First car with it as standard', None, None, size=36, col=common.GOLD, tcol=INK)

def st_twist(p, tl, R, i):
    platform(p, rx=420)
    co = R.cue(i, 'opened'); cf = R.cue(i, 'free'); ca = R.cue(i, 'any')
    patent_doc(p, -150, -20, 1.0, a=fin(tl, 0.0, 0.3), locked=1 - ease((tl - co) / 0.4))
    cols = [SOFTRED, (80, 170, 110), (240, 180, 40), (150, 110, 200)]
    for k in range(4):
        a = fin(tl, ca + k * 0.18, 0.3)
        if a > 0:
            car(p, 230, -40 - k * 110, 0.34, t=tl, col=cols[k], a=a)
        if CUR['prepass']: sfx(ca + k * 0.18)
    if CUR['prepass']:
        sfx(co); sfx(cf, 'stamp'); return
    kt = pop(tl, R.cue(i, 'twist'), 0.4)
    if kt > 0:
        with p.at(0, -640, kt):
            stext(p, 0, 0, 'THE TWIST', 64, INK, outline=PAPER, ow=4)
    stamp(p, -150, -200, 'FREE FOR ALL', pop(tl, cf, 0.35), size=50)
    label(p, tl, ca + 0.1, 230, -520, 'Any carmaker', None, None, size=32, col=common.GOLD, tcol=INK)

def st_lives(p, tl, R, i):
    platform(p)
    cm = R.cue(i, 'million')
    k = ease((tl - 0.3) / max(0.6, cm - 0.1))
    n = int(1000000 * k)
    for j in range(15):
        row, colm = divmod(j, 5)
        a = fin(tl, 0.3 + j * 0.09, 0.25)
        if a > 0:
            with p.at(-240 + colm * 120, -260 + row * 100, 0.55, a):
                p.circ(0, -40, 22, fill=SKIN, ol=INK, w=4)
                p.rect(-30, -16, 30, 50, fill=CARC if j % 2 else (80, 170, 110), ol=INK, w=4, r=18)
    stext(p, 0, -560, '{:,}'.format(n) + ('+' if k >= 1 else ''), 92, SOFTRED, outline=PAPER, ow=5)
    p.text(0, -470, 'lives saved', 44, INK)
    heart(p, 0, -690, 1.6, a=fin(tl, cm, 0.3) * (0.85 + 0.15 * math.sin(tl * 6)))
    # hedge stays on screen for the whole beat
    with p.at(0, -400):
        wd = tw("Volvo's own estimate", 30) / 2 + 20
        p.rect(-wd, -24, wd, 24, fill=WHITE, ol=INK, w=3, r=24)
        p.text(0, 1, "Volvo's own estimate", 30, INK, weight='Bold')
    if CUR['prepass']: sfx(cm, 'chime')

def st_q(p, tl, R, i):
    platform(p)
    k1, k2 = pop(tl, 0.2, 0.4), pop(tl, 0.5, 0.4)
    if k1 > 0:
        with p.at(-190, -150, k1):
            p.rect(-150, -70, 150, 70, fill=WHITE, ol=INK, w=5, r=20)
            p.text(0, 2, 'KEEP IT', 46, INK)
    if k2 > 0:
        with p.at(190, -150, k2):
            p.rect(-170, -70, 170, 70, fill=common.GOLD, ol=INK, w=5, r=20)
            p.text(0, 2, 'GIVE IT AWAY', 38, INK)
    stext(p, 0, -470 + 8 * math.sin(tl * 2.5), '?', 200, BLUE, outline=PAPER, ow=5)
    if CUR['prepass']: sfx(0.2); sfx(0.5)
    label(p, tl, R.cue(i, 'given'), 0, -290, 'Tell me in the comments', None, None, col=BLUE, tcol=WHITE)

def st_sign(p, tl, R, i):
    platform(p)
    with p.at(0, -20, 1.35, fin(tl, 0.1, 0.4)):
        p.ell(0, 0, 150, 26, fill=(205, 150, 50), ol=INK, w=3)
        p.poly([(-110, -150), (110, -150), (90, -30), (60, -14), (-60, -14), (-90, -30)], fill=common.GOLD, ol=INK, w=4)
        p.ell(0, -150, 110, 22, fill=(120, 70, 40), ol=INK, w=3)
        p.arc(118, -100, 34, -80, 100, INK, w=20); p.arc(118, -100, 34, -80, 100, common.GOLD, w=12)
        p.text(0, -270 + 6 * math.sin(tl * 2.2), '?', 150, INK)
    p.text(0, -640, '@curiositea.tea', 56, INK, a=fin(tl, 0.4, 0.4))
    p.text(0, -570, 'Follow for one story a day', 32, BLUE, a=fin(tl, 0.7, 0.4))

SPEC = {
    'name': 'seatbelt', 'tag': 'SWEDEN, EXPLAINED',
    'beats': [('@0', st_hook), ('Back', st_lap), ('Then', st_bohlin), ('His', st_idea), ('In', st_1959),
              ('Then', st_twist), ('Today', st_lives), ('So', st_q), ('@sign', st_sign)],
    'credits': {}, 'my_credits': {0: 'Sources: Volvo Cars; Lemelson-MIT', 1: 'Source: Lemelson-MIT', 2: 'Sources: Lemelson-MIT; Volvo Cars', 3: 'Source: Lemelson-MIT',
                4: 'Sources: Volvo Cars; Swedish Patent Office (PRV)', 5: 'Sources: Volvo Cars; Volvo Group; Lemelson-MIT',
                6: 'Sources: Volvo Cars; Volvo Group (estimate)'},
}

if __name__ == '__main__':
    raw, sign, work, out = sys.argv[1:5]
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    frames = [float(x) for x in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
    render(SPEC, RAW, raw, sign, work, out, overrides=OVR, frames_only=frames, workers=workers)
