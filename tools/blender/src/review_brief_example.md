# Independent review: Curiositea reel "Sweden is moving a town" (Kiruna, photoreal 3D version)

You did not make this reel. It is posted on Instagram, YouTube Shorts, TikTok and Snapchat only if you give a PASS. Be strict, look at the pictures yourself, and do not take my word for anything.

## Files
- Final video: /home/claude/work/r2/review/kiruna/round3.mp4 (1080x1920, 30 fps, 38.7 s, 1161 frames)
- Sound stems (48 kHz): /home/claude/work/r2/out/kiruna_stems/{vo,music,sfx,mix}.wav
- Script as shown in captions: /home/claude/work/r2/kiruna/narration.txt (*word* = highlighted). Text sent to the voice: kiruna/spoken.txt (names respelled on purpose)
- Word timings in the final cut: /home/claude/work/r2/kiruna/build/timing.json ; raw voice: kiruna/build/vo.wav
- Post copy, claims with sources, on-screen text list, pronunciation: /home/claude/ajus00/curiositea-media/tools/blender/kiruna/post.md
- General checklist: /home/claude/ajus00/curiositea-media/tools/white/QA_CHECKLIST.md. It was written for the older white 2D look. Use it, but replace section 3 (look) with "Look" below.
- Pronunciation helper (noisy, one signal only): python3 /home/claude/reels2/lib/phon.py <wav> <start_s> <end_s> (may not exist; skip it then)

## Look: judge it as if it were filmed
Extract at least one frame every 1.5 s plus the first and last frame of every shot, and look at each with the Read tool at a size where you can see detail (crop in on edges). Shots (frames): k01 0-76 the church on trailers with flag, k02 -118 the church closer, from low down, k03 -223 cut through the ground with town and mine, k04 -268 mine shaft going down, k05 -324 ground cracks, k06 -412 map: little houses fly from the old centre to red plots in the new centre, k07 -516 church in the street, k08 -597 wooden wall and window (672 tonnes), k09 -668 224 wheels, k10 -748 the church rolling along the road, from the front and above, k11 -808 speed dial, k12 -864 crowd, k13 -909 the king, k14 -972 the bill with stamp, k15 -1087 model town with five questions, k16 -1161 teacup sign-off.
- Realism and light: does it look like a photograph or film (some shots are meant as a film-quality model)? Good, believable light, nothing murky (mean luma of the picture roughly 55-140), nothing blown out.
- Broken pictures: ghost edges or double outlines, torn or smeared patches, dotted edges, objects passing through each other, floating objects, black holes, flicker from frame to frame. Step frame by frame through places with fast motion: wheels in k02 and k09, little houses in k06 (they may pass in front of each other and of the church in the picture, but must not cut through anything), trailer shadows in k10, crown edges in k13, stamp in k14 (about frame 936-956), people in k12, stones and dust in k05, flag in k01.
- First frame (0.0 s) is also the cover: Swedish flag, the subject (the church on wheels) and the hook title must all be readable at phone size (view it at 270x480).
- Text: captions at least 60 px, labels at least 26 px, inside x 40-1040, nothing essential below y 1600 or above y 200, right rail (x > 950 for y > 880) free of essential text, no text overlapping other text, no label hiding what it names.
- Captions match the spoken word within about 0.15 s (check 5 places).
- LKAB may appear only as plain text, never as a logo. No other real brand logos anywhere.
- The model in k09 is said to have 224 wheels: check that nothing in the picture plainly contradicts that.

## Rules from the channel owner (they override the older checklist)
- Voice is a British male AI voice since 26 Dec 2026. Do not ask for the old female voice.
- The caption must say "Sources in the comments." and must NOT contain an AI-voice or "original animation" sentence; Instagram's AI label is switched on instead. So a missing AI-voice disclosure in the caption is correct.
- 🇸🇪 belongs in the first caption line. Max 5 hashtags. Sign-off "And that's the tea." + @curiositea.tea + "Follow for one story a day".

## Facts
Check every claim that is spoken, shown on screen or in the post copy yourself with web search. BLOCKER for anything wrong or unsupported.

## Output
VERDICT: PASS or FAIL (any BLOCKER or unresolved MAJOR = FAIL)
Then a table: check | result | measured value | severity (BLOCKER / MAJOR / MINOR / OK) | fix (specific, with frame numbers).
Do not edit any project files. Put your own frames in /home/claude/work/r2/review/kiruna/ (create the subfolder r3 there; do not open r1 and r2, they belong to earlier rounds of older versions).
Use WebSearch for facts, not WebFetch (WebFetch can hang waiting for a permission prompt).
The machine has only two processors: use light commands (single frames with -ss, no full re-encodes) and avoid running several heavy commands at once.
