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
