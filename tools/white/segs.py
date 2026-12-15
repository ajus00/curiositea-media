#!/usr/bin/env python3
"""segs.py <wav> [min_gap]: split on silence, print each segment's times and the IPA heard"""
import sys, subprocess, numpy as np, os, tempfile
from allosaurus.app import read_recognizer
wav = sys.argv[1]; gap = float(sys.argv[2]) if len(sys.argv) > 2 else 0.22
raw = subprocess.run(['ffmpeg','-v','error','-i',wav,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True,check=True).stdout
x = np.frombuffer(raw,np.int16).astype(np.float32)/32768
fr = 160; n = len(x)//fr; rms = np.sqrt((x[:n*fr].reshape(n,fr)**2).mean(1)); on = rms > rms.max()*0.04
segs = []; i = 0
while i < n:
    if on[i]:
        j = i; last = i
        while j < n and (on[j] or j - last < gap*100):
            if on[j]: last = j
            j += 1
        segs.append((i*0.01, (last+1)*0.01)); i = j
    else: i += 1
m = read_recognizer()
for a, b in segs:
    tmp = tempfile.mktemp(suffix='.wav')
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(max(0,a-0.04)),'-to',str(b+0.06),'-i',wav,'-ac','1','-ar','16000',tmp],check=True)
    print('%.2f-%.2f  %s' % (a, b, m.recognize(tmp))); os.remove(tmp)
