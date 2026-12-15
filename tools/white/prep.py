#!/usr/bin/env python3
"""prep.py <reeldir> [voice_timing args] : needs raw_main.wav, narration.txt (display text, *kw*), spoken.txt (text sent to TTS).
optional oov.txt ('word=PH ON;word2=...'). Builds raw_vo.wav (main + gap + sign-off), asr.json (local forced alignment), timing.json."""
import sys, json, subprocess, numpy as np, os, wave
d = sys.argv[1]; extra = sys.argv[2:]
L = '/home/claude/reels2/lib'
S = '/root/.claude/skills/synced/9447a69c-9418-4540-afc6-95c50b7cd25f_499fbc67-7a21-4212-9125-cc93302e3d20/reel-maker/scripts'
def load(p):
    raw = subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','48000','-f','s16le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.int16).astype(np.float32)/32768
oov = open(f'{d}/oov.txt').read().strip() if os.path.exists(f'{d}/oov.txt') else ''
subprocess.run(['python3', f'{L}/align.py', f'{d}/raw_main.wav', f'{d}/spoken.txt', f'{d}/asr_main.json', oov], check=True)
asr = json.load(open(f'{d}/asr_main.json'))
# --- snap word boundaries to real silences (the aligner sometimes ends a word early or parks a short word inside a pause)
_x = load(f'{d}/raw_main.wav'); _fr = 480; _n = len(_x)//_fr
_rms = np.sqrt((_x[:_n*_fr].reshape(_n,_fr)**2).mean(1)); _sil = _rms < _rms.max()*0.03
def _silfrac(a, b):
    i, j = int(a/10), max(int(a/10)+1, int(b/10)); return float(_sil[i:j].mean()) if j <= _n else 1.0
_runs = []; i = 0
while i < _n:
    if _sil[i]:
        j = i
        while j < _n and _sil[j]: j += 1
        if (j-i) >= 18: _runs.append((i*10, j*10))
        i = j
    else: i += 1
for k, w in enumerate(asr):
    if w[2]-w[1] > 150 and _silfrac(w[1], w[2]) > 0.6:
        first = k == 0 or asr[k-1][0][-1] in '.?!:'
        if first and k+1 < len(asr):
            ns = asr[k+1][1]; j = int(ns/10)
            while j > 0 and not _sil[j-1] and ns - j*10 < 400: j -= 1
            w[1] = min(j*10, ns-30); w[2] = ns; print('moved misplaced word', w, file=sys.stderr)
        elif k > 0:
            w[1] = asr[k-1][2]; w[2] = w[1] + 120
def _dist(t, a, b): return 0 if a <= t <= b else min(abs(t-a), abs(t-b))
used = set()
# sentence boundaries first: the real boundary is the nearest long silence
for k in range(len(asr)-1):
    if asr[k][0][-1] in '.?!:':
        bt = (asr[k][2] + asr[k+1][1]) / 2
        cand = sorted((( _dist(bt, a, b), a, b) for a, b in _runs if (b-a) >= 220), key=lambda r: r[0])
        if cand and cand[0][0] <= 700:
            _, a, b = cand[0]; used.add((a, b))
            asr[k][2] = a; asr[k+1][1] = b
            if asr[k][1] >= a - 40: asr[k][1] = max(asr[k-1][2] if k else 0, a - 250)
            if asr[k+1][2] <= b + 30:
                nxt = asr[k+2][1] if k+2 < len(asr) else b + 200
                asr[k+1][2] = max(b + 40, min(nxt, b + 250))
                if k+2 < len(asr) and asr[k+2][1] < asr[k+1][2]: asr[k+2][1] = asr[k+1][2]
for a, b in _runs:
    if (a, b) in used: continue
    best = None
    for k in range(len(asr)-1):
        e, s = asr[k][2], asr[k+1][1]
        if e <= b + 60 and s >= a - 60:
            best = k; break
    if best is not None:
        if a > asr[best][1] + 50: asr[best][2] = a
        if b < asr[best+1][2] - 30: asr[best+1][1] = b
for k in range(1, len(asr)):
    if asr[k][1] < asr[k-1][2]: asr[k][1] = asr[k-1][2]
    if asr[k][2] <= asr[k][1]: asr[k][2] = asr[k][1] + 40
disp = open(f'{d}/narration.txt').read().replace('*', '').split()
assert len(disp) == len(asr), ('display vs spoken word count', len(disp), len(asr))
asr = [[dw, a, b] for dw, (_, a, b) in zip(disp, asr)]
main = load(f'{d}/raw_main.wav'); sign = load('/home/claude/reels2/sign.wav')
main = main[:int((asr[-1][2]/1000 + 0.15)*48000)]
gap = 0.75
sg = sign[int(0.03*48000):int(0.95*48000)]
full = np.concatenate([main, np.zeros(int(gap*48000), np.float32), sg])
off = (len(main)/48000 + gap - 0.03)*1000
asr += [['And', off+50, off+200], ["that's", off+200, off+430], ['the', off+430, off+520], ['tea.', off+520, off+840]]
with wave.open(f'{d}/raw_vo.wav','wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes((np.clip(full,-1,1)*32767).astype(np.int16).tobytes())
json.dump(asr, open(f'{d}/asr.json','w'))
open(f'{d}/narration_full.txt','w').write(open(f'{d}/narration.txt').read().rstrip()+"\nAnd that's the tea.\n")
os.makedirs(f'{d}/build', exist_ok=True)
subprocess.run(['python3', f'{S}/voice_timing.py', '--script', f'{d}/narration_full.txt', '--audio', f'{d}/raw_vo.wav', '--asr', f'{d}/asr.json', '--out', f'{d}/build/timing.json'] + (extra or ['--sentence-gap','0.32','--max-pause','0.5','--comma-gap','0.12']), check=True)

# --- validate: every sentence start in the final vo.wav must sit on a voiced onset
t = json.load(open(f'{d}/build/timing.json'))
x = load(f'{d}/build/vo.wav'); fr = 480; n = len(x)//fr
rms = np.sqrt((x[:n*fr].reshape(n,fr)**2).mean(1)); on = rms > rms.max()*0.04
W = t['words']; bad = []
for i, w in enumerate(W):
    if i == 0 or W[i-1]['text'][-1] in '.?!:':
        k = int(w['s']*100); onset = None
        for q in range(max(0, k-60), min(n, k+120)):
            if on[q] and (q == 0 or not on[max(0, q-6):q].any()):
                if onset is None or abs(q-k) < abs(onset-k): onset = q
        dd = None if onset is None else (onset-k)/100
        if dd is None or abs(dd) > 0.12: bad.append((w['text'], round(w['s'], 2), dd))
# holes: digital silence inside a word
for w in W:
    i, j = int(w['s']*100)+3, int(w['e']*100)-3
    if j - i > 12 and (rms[i:j] < 1e-5).sum() > 10: bad.append(('HOLE in', w['text'], round(w['s'], 2)))
print('ALIGNMENT CHECK:', 'OK' if not bad else bad)
