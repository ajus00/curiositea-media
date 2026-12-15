#!/usr/bin/env python3
"""phon.py <wav> <start_s> <end_s> [...pairs]  -> IPA heard in each span (allosaurus universal phone recognizer)"""
import sys, subprocess, os, tempfile
from allosaurus.app import read_recognizer
m = read_recognizer()
wav = sys.argv[1]; a = [float(x) for x in sys.argv[2:]]
for i in range(0, len(a), 2):
    tmp = tempfile.mktemp(suffix='.wav')
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(max(0,a[i]-0.05)),'-to',str(a[i+1]+0.08),'-i',wav,'-ac','1','-ar','16000',tmp],check=True)
    print('%.2f-%.2f  %s' % (a[i], a[i+1], m.recognize(tmp))); os.remove(tmp)
