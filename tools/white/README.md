# White-look pipeline (Dec 2026)
Reels from 16 Dec 2026 use the reel-maker skill engine (HTML/Playwright) with `lib.js` (white/paper look) in front of each reel's `scene.js`.
- `prep.py` (voice: local forced alignment with pocketsphinx via `align.py`, then voice_timing), `build.sh` (stills / video / final + auto QA), `phon.py` + `segs.py` (pronunciation check with allosaurus), `QA_CHECKLIST.md` (reviewer gate v5).
- Voice: Speko → Inworld `inworld-tts-2`, voice Olivia, speed ≈1.0 (measures 143–162 wpm). Foreign names are respelled phonetically in `spoken.txt`; captions keep the real spelling (`narration.txt`).
