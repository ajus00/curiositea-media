#!/usr/bin/env python3
"""align.py <wav> <spoken.txt> <out asr.json> [oov 'WORD=PH ON EMES;...']
Forced alignment with pocketsphinx (bundled en-US model). spoken.txt = the words as synthesized.
Writes [[word,start_ms,end_ms],...] using the tokens of spoken.txt."""
import sys, re, json, subprocess, os, tempfile
from pocketsphinx import Decoder, get_model_path
wav, txt, out = sys.argv[1:4]
extra = sys.argv[4] if len(sys.argv) > 4 else ''
NUM = {'0':'zero','1':'one','2':'two','3':'three','4':'four','5':'five','6':'six','7':'seven','8':'eight','9':'nine'}
toks = open(txt).read().split()
def norm(w):
    w = w.lower().replace('’', "'")
    w = re.sub(r"[^a-z0-9'\-]", '', w).strip("-'")
    return w
mp = get_model_path()
dic = {}
for line in open(os.path.join(mp, 'en-us', 'cmudict-en-us.dict')):
    p = line.split(None, 1)
    if len(p) == 2: dic.setdefault(p[0], p[1].strip())
for e in extra.split(';'):
    if '=' in e:
        k, v = e.split('=', 1); dic[k.strip().lower()] = v.strip()
VOW = {'a':'AE','e':'EH','i':'IH','o':'OW','u':'UW','y':'IY'}
CON = {'b':'B','c':'K','d':'D','f':'F','g':'G','h':'HH','j':'JH','k':'K','l':'L','m':'M','n':'N','p':'P','q':'K','r':'R','s':'S','t':'T','v':'V','w':'W','x':'K S','z':'Z'}
DIG = {'ch':'CH','sh':'SH','th':'TH','oo':'UW','ee':'IY','ah':'AA','uh':'AH','ih':'IH','eh':'EH','ng':'NG','ck':'K','ph':'F','ou':'AW','ai':'EY','ay':'EY','oa':'OW','ur':'ER','er':'ER','ar':'AA R','or':'AO R','tch':'CH'}
def g2p(w):
    w = re.sub(r"[^a-z]", '', w); o = []; i = 0
    while i < len(w):
        if w[i:i+3] in DIG: o.append(DIG[w[i:i+3]]); i += 3
        elif w[i:i+2] in DIG: o.append(DIG[w[i:i+2]]); i += 2
        elif w[i] in VOW: o.append(VOW[w[i]]); i += 1
        elif w[i] in CON:
            if not (i and w[i-1] == w[i]): o.append(CON[w[i]])
            i += 1
        else: i += 1
    return ' '.join(o) or 'AH'
seq = []; own = []
for k, t in enumerate(toks):
    parts = [p for p in re.split(r'-', norm(t)) if p] if norm(t) not in dic else [norm(t)]
    if not parts: continue
    for p in parts:
        if p not in dic:
            if p.isdigit(): 
                raise SystemExit('spell out number: ' + t)
            dic[p] = g2p(p); print('g2p', p, '->', dic[p], file=sys.stderr)
        seq.append(p); own.append(k)
dpath = tempfile.mktemp(suffix='.dict')
with open(dpath, 'w') as f:
    for k, v in dic.items(): f.write('%s %s\n' % (k, v))
raw = subprocess.run(['ffmpeg','-v','error','-i',wav,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True,check=True).stdout
d = Decoder(hmm=os.path.join(mp, 'en-us', 'en-us'), dict=dpath, lm=None, beam=1e-80, wbeam=1e-60, pbeam=1e-80, loglevel='FATAL')
d.set_align_text(' '.join(seq))
d.start_utt(); d.process_raw(raw, full_utt=True); d.end_utt()
segs = [(s.word, s.start_frame*10, s.end_frame*10) for s in d.seg() if s.word not in ('<sil>', '<s>', '</s>', '(NULL)') and not s.word.startswith('<')]
segs = [(re.sub(r'\(\d+\)$', '', w), a, b) for w, a, b in segs]
assert len(segs) == len(seq), (len(segs), len(seq))
res = {}
for (w, a, b), k in zip(segs, own):
    if k in res: res[k][2] = b
    else: res[k] = [toks[k], a, b]
json.dump([res[k] for k in sorted(res)], open(out, 'w'))
print('aligned', len(res), 'words; last ends', segs[-1][2]/1000)
