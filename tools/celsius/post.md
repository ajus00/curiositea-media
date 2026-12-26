# The Celsius scale started out upside down (Anders Celsius, Uppsala, 1742) — post copy

Sweden, Explained. Daily task, 26 Dec 2026. v4 renderer (common.py) with the white-paper look patched in `celsius.py`. First daily-task reel with the new male voice (Speko, Azure `en-GB-Harry:MAI-Voice-2.1`, speed 1.04; 0.92 measured only ~127 wpm raw and pushed the reel past 60 s). No tempo change after synthesis; only gaps > 0.65 s trimmed (common.py). Measured: 121 words in 49.2 s voice = 147 wpm.

## Script (as narrated)
The Celsius scale started out upside down. Water boiled at zero, and froze at a hundred. In 1742, the Swedish astronomer Anders Celsius, from Uppsala, proposed his scale. He picked two points anyone could test: freezing water and boiling water. Then he split the gap into a hundred steps. But he put zero at the boil. So the hotter it got, the lower the number. A warm summer day would read about seventy-five degrees. Around the time he died, scientists flipped it, and some credit the botanist Linnaeus. It was long called centigrade. In 1948, it was officially named after him. Today almost every country uses it. Except the United States. Would you have flipped it, or kept it upside down?
(sign-off) And that's the tea.

TTS text (spoken.txt): years spelled out ("seventeen forty-two", "nineteen forty-eight"). No respelling needed; Speko transcript of the take (transcript2.json, synthesis 1aeaa756-5a10-4b06-9c9a-1756c16ff9da) matches the script word for word (it writes numerals: "100", "1742", "75", "1948"). Phone check (allosaurus): Anders ≈ ɒndɹs, Uppsala ≈ …ab-ʂɒ-lə, Linnaeus ≈ le-na-ʌs, centigrade ≈ sænsəgɹejt.
words.json: transcript timings with script spelling; each transcribed "100" is split into "a" + "hundred" (30/70 of its span).

## Claims and sources
1. Celsius's original scale had 0 at the boiling point of water and 100 at the freezing point (the reverse of today). — Uppsala University, "Anders Celsius and the Celsius temperature scale": https://www.uu.se/en/about-uu/history/celsius ; Linda Hall Library, Scientist of the Day: https://www.lindahall.org/about/news/scientist-of-the-day/anders-celsius ; Wikipedia "Celsius": https://en.wikipedia.org/wiki/Celsius ; Physics World: https://physicsworld.com/a/setting-the-scale-the-life-and-work-of-anders-celsius/
2. 1742; Anders Celsius was a Swedish astronomer at Uppsala (he built Uppsala's observatory). — Linda Hall Library (introduced 1742) ; Wikipedia "Celsius" (published 1742) ; Uppsala University page (astronomer, Uppsala observatory)
3. His two fixed points were the freezing and boiling points of water; he divided the gap into 100 steps. — Physics World ("divided the length between them into 100 steps") ; Wikipedia "Celsius" (centigrade, 100 gradations between freezing and boiling) ; Uppsala University
4. On his scale higher temperature = lower number; a warm day (25 °C today) would read 75 (100 − 25). — arithmetic from claim 1 (shown on screen as "On his scale: 100 − 25 = 75").
5. It was reversed around the time of his death (he died in 1744); some credit Carl Linnaeus. — Linda Hall Library ("not too long after his death… some credit Carl von Linné") ; Wikipedia "Celsius" (Christin inverted it in 1743; Linnaeus reversed it in 1744, around the time Celsius died). (The script avoids naming one inventor and avoids his age, which sources give as 42 or 43.)
6. It was long called "centigrade"; in 1948 it was officially named "degree Celsius". — BIPM, CIPM 1948 resolution: https://www.bipm.org/en/committees/ci/cipm/42-1948/resolution- ("the CIPM has chosen 'degree Celsius'"; also adopted by the 9th CGPM) ; Wikipedia "Celsius"
7. Almost every country uses Celsius; the US is the big exception (a few small nations/territories also use Fahrenheit, so the on-screen label says "USA and a few others"). — Wikipedia "Celsius" (all countries except the US, some island territories and Liberia) ; WorldAtlas, "Countries That Use Fahrenheit": https://www.worldatlas.com/articles/countries-that-use-fahrenheit.html ("Only a few countries around the world use the Fahrenheit scale")

## Instagram caption
The Celsius scale started out upside down: water boiled at 0° and froze at 100° 🇸🇪🌡️

In 1742 the Swedish astronomer Anders Celsius, from Uppsala, proposed a temperature scale with two points anyone could test: freezing water and boiling water, split into a hundred steps. But he put zero at the boil, so the hotter it got, the lower the number. A warm summer day would have read about 75 degrees. Around the time he died, scientists flipped it (some credit the botanist Linnaeus). For years it was called centigrade, and in 1948 it was officially named after him. Today almost every country uses it, the big exception being the United States.

Would you have flipped it, or kept it upside down? 👇

Send this to the friend who still thinks in Fahrenheit.

Sources in the comments.

#sweden #celsius #science #didyouknow #history

## Sources comment
Sources: Uppsala University, "Anders Celsius and the Celsius temperature scale" (0 at boiling, 100 at freezing) · Linda Hall Library, Scientist of the Day: Anders Celsius (1742; inverted not long after his death; some credit Linnaeus) · Physics World, "Setting the scale: the life and work of Anders Celsius" (freezing and boiling points, 100 steps) · BIPM, CIPM 1948 resolution ("degree Celsius") · Wikipedia, "Celsius" · WorldAtlas, "Countries That Use Fahrenheit".

## Thumbnail
thumb_offset = 2600 ms (frame 78 at 30 fps): Swedish flag + "CELSIUS STARTED" + red "UPSIDE DOWN" banner, thermometer labelled 0° at the top (boiling, kettle) and 100° at the bottom (freezing, ice cube); caption "out upside down." File: thumb.png (the mp4 frame at 2.6 s).

## Review log
- Round 1 FAIL (MAJOR: in the 75° beat the thermometer column read ~35 on the upside-down scale, not 75). Fixed: column settles to level 0.32 on "warm". Minor fix: question-beat labels swap once and stay clear of the tube and the "?".
- Round 2 PASS. Minor notes left for later reels: loudness −15.8 LUFS (near the −16 floor; use two-pass loudnorm), cover has the caption fragment above the headline, "Except the United States" could be "The big holdout? The United States."
